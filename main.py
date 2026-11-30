import hashlib
import hmac
import json
import os
import secrets
import sqlite3
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.responses import FileResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

DATABASE_URL = os.environ.get("DATABASE_URL", "").strip()
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)
IS_POSTGRES = bool(DATABASE_URL)

if IS_POSTGRES:
    import psycopg
    from psycopg.rows import dict_row

app = FastAPI()
templates = Jinja2Templates(directory="templates")
DB_NAME = "daydial.db"
COOKIE_NAME = "daydial_session"
UPLOAD_DIR = Path("uploads")
MAX_MEDIA_BYTES = 10 * 1024 * 1024  # 10 MB per attachment

ALLOWED_THEMES = {"red", "brown", "burgundy", "violet"}
ALLOWED_SHIFTS = {10, 15, 30}
ALLOWED_VISIBILITY = {"minimal", "open"}
ALLOWED_MEDIA_EXTS = {
    ".jpg", ".jpeg", ".png", ".gif", ".webp",
    ".mp4", ".webm", ".mov", ".m4v",
    ".mp3", ".wav", ".ogg", ".m4a", ".aac",
    ".pdf",
}
MIME_TO_EXT = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/gif": ".gif",
    "image/webp": ".webp",
    "video/mp4": ".mp4",
    "video/webm": ".webm",
    "video/quicktime": ".mov",
    "audio/mpeg": ".mp3",
    "audio/wav": ".wav",
    "audio/ogg": ".ogg",
    "audio/webm": ".webm",
    "audio/mp4": ".m4a",
    "application/pdf": ".pdf",
}


class RegisterBody(BaseModel):
    username: str
    password: str
    display_name: str = ""


class LoginBody(BaseModel):
    username: str
    password: str


class TaskCreate(BaseModel):
    title: str
    category: str = "Deep Work"
    duration_mins: int = 45
    is_essential: bool = True
    is_shared: bool = False
    notes: str = ""


class TaskNotesUpdate(BaseModel):
    notes: str = ""


class TaskReorderBody(BaseModel):
    task_ids: list[int]


class HabitCreate(BaseModel):
    title: str
    icon: str = "✨"


class HabitToggle(BaseModel):
    log_date: str


class TemplateCreate(BaseModel):
    name: str


class LowEnergyUpdate(BaseModel):
    low_energy: bool


class CoupleJoinBody(BaseModel):
    code: str


class CoupleVisibilityBody(BaseModel):
    visibility: str


class CoupleMessageBody(BaseModel):
    text: str


class SettingsUpdate(BaseModel):
    user_name: str = ""
    daily_motto: str = ""
    wake_time: str = "07:00"
    bed_time: str = "23:00"
    accent_theme: str = "red"
    shift_mins: int = 15
    cat_deep_work: str = "Deep Work"
    cat_health: str = "Health"
    cat_buffer: str = "Buffer"
    cat_recharge: str = "Recharge"
    couple_visibility: str = "minimal"


class DB:
    """Unified wrapper that uses Neon Postgres in the cloud and SQLite locally."""

    def __init__(self):
        if IS_POSTGRES:
            self.conn = psycopg.connect(DATABASE_URL, row_factory=dict_row)
        else:
            self.conn = sqlite3.connect(DB_NAME)
            self.conn.row_factory = sqlite3.Row

    def execute(self, sql: str, params=()):
        if IS_POSTGRES:
            cur = self.conn.cursor()
            cur.execute(sql.replace("?", "%s"), params)
            return cur
        return self.conn.execute(sql, params)

    def executemany(self, sql: str, seq_of_params):
        if IS_POSTGRES:
            cur = self.conn.cursor()
            cur.executemany(sql.replace("?", "%s"), seq_of_params)
            return cur
        return self.conn.executemany(sql, seq_of_params)

    def commit(self):
        self.conn.commit()

    def close(self):
        self.conn.close()


def get_db():
    return DB()


def hash_password(password: str) -> str:
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 200_000).hex()
    return f"{salt}${digest}"


def verify_password(password: str, stored: str) -> bool:
    try:
        salt, expected = stored.split("$", 1)
    except ValueError:
        return False
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 200_000).hex()
    return hmac.compare_digest(digest, expected)


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def parse_iso_date(date_str: str) -> date:
    try:
        return date.fromisoformat(date_str.strip())
    except ValueError:
        return datetime.now(timezone.utc).date()


def init_db():
    pk = "SERIAL PRIMARY KEY" if IS_POSTGRES else "INTEGER PRIMARY KEY AUTOINCREMENT"
    blob_type = "BYTEA" if IS_POSTGRES else "BLOB"

    conn = get_db()
    conn.execute(f"""
        CREATE TABLE IF NOT EXISTS users (
            id {pk},
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            partner_id INTEGER DEFAULT NULL,
            low_energy INTEGER NOT NULL DEFAULT 0,
            last_active TEXT NOT NULL DEFAULT ''
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS sessions (
            token TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL,
            expires_at TEXT NOT NULL
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS user_settings (
            user_id INTEGER PRIMARY KEY,
            user_name TEXT NOT NULL DEFAULT '',
            daily_motto TEXT NOT NULL DEFAULT '',
            wake_time TEXT NOT NULL DEFAULT '07:00',
            bed_time TEXT NOT NULL DEFAULT '23:00',
            accent_theme TEXT NOT NULL DEFAULT 'red',
            shift_mins INTEGER NOT NULL DEFAULT 15,
            cat_deep_work TEXT NOT NULL DEFAULT 'Deep Work',
            cat_health TEXT NOT NULL DEFAULT 'Health',
            cat_buffer TEXT NOT NULL DEFAULT 'Buffer',
            cat_recharge TEXT NOT NULL DEFAULT 'Recharge',
            couple_visibility TEXT NOT NULL DEFAULT 'minimal'
        )
    """)

    conn.execute(f"""
        CREATE TABLE IF NOT EXISTS user_tasks (
            id {pk},
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            duration_mins INTEGER NOT NULL,
            is_essential INTEGER NOT NULL DEFAULT 1,
            completed INTEGER NOT NULL DEFAULT 0,
            position INTEGER NOT NULL,
            shared_group_id TEXT DEFAULT NULL,
            notes TEXT NOT NULL DEFAULT ''
        )
    """)

    conn.execute(f"""
        CREATE TABLE IF NOT EXISTS user_templates (
            id {pk},
            user_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            tasks_json TEXT NOT NULL,
            UNIQUE(user_id, name)
        )
    """)

    conn.execute("""
        CREATE TABLE IF NOT EXISTS couple_invites (
            code TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL UNIQUE,
            expires_at TEXT NOT NULL
        )
    """)

    conn.execute(f"""
        CREATE TABLE IF NOT EXISTS couple_messages (
            id {pk},
            sender_id INTEGER NOT NULL,
            receiver_id INTEGER NOT NULL,
            text TEXT NOT NULL DEFAULT '',
            media_path TEXT DEFAULT NULL,
            media_name TEXT DEFAULT NULL,
            media_type TEXT DEFAULT NULL,
            media_data {blob_type} DEFAULT NULL,
            created_at TEXT NOT NULL,
            seen INTEGER NOT NULL DEFAULT 0
        )
    """)

    conn.execute(f"""
        CREATE TABLE IF NOT EXISTS user_habits (
            id {pk},
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            icon TEXT NOT NULL DEFAULT '✨',
            created_at TEXT NOT NULL
        )
    """)

    conn.execute(f"""
        CREATE TABLE IF NOT EXISTS habit_logs (
            id {pk},
            habit_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            log_date TEXT NOT NULL,
            UNIQUE(habit_id, log_date)
        )
    """)
    conn.execute(f"""
            CREATE TABLE IF NOT EXISTS user_habits (
                id {pk},
                user_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                icon TEXT NOT NULL DEFAULT '✨',
                created_at TEXT NOT NULL
            )
        """)

    conn.execute(f"""
            CREATE TABLE IF NOT EXISTS habit_logs (
                id {pk},
                habit_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                log_date TEXT NOT NULL,
                UNIQUE(habit_id, log_date)
            )
        """)

    # Safe migrations for existing Neon Postgres and SQLite databases
    if IS_POSTGRES:
        conn.execute("ALTER TABLE couple_messages ADD COLUMN IF NOT EXISTS media_data BYTEA DEFAULT NULL")
        conn.execute("ALTER TABLE user_tasks ADD COLUMN IF NOT EXISTS notes TEXT NOT NULL DEFAULT ''")
    else:
        msg_cols = {row["name"] for row in conn.execute("PRAGMA table_info(couple_messages)").fetchall()}
        if "media_data" not in msg_cols:
            conn.execute("ALTER TABLE couple_messages ADD COLUMN media_data BLOB DEFAULT NULL")
        task_cols = {row["name"] for row in conn.execute("PRAGMA table_info(user_tasks)").fetchall()}
        if "notes" not in task_cols:
            conn.execute("ALTER TABLE user_tasks ADD COLUMN notes TEXT NOT NULL DEFAULT ''")

    conn.commit()
    conn.close()


init_db()


def seed_new_user_data(conn, user_id: int, display_name: str):
    conn.execute(
        """
        INSERT INTO user_settings (
            user_id, user_name, daily_motto, wake_time, bed_time, accent_theme, shift_mins,
            cat_deep_work, cat_health, cat_buffer, cat_recharge, couple_visibility
        )
        VALUES (?, ?, '', '07:00', '23:00', 'red', 15, 'Deep Work', 'Health', 'Buffer', 'Recharge', 'minimal')
        ON CONFLICT (user_id) DO NOTHING
        """,
        (user_id, display_name),
    )

    starter_tasks = [
        (user_id, "Project Coding", "Deep Work", 90, 1, 0, 1, ""),
        (user_id, "Gym & Mobility", "Health", 60, 1, 0, 2, ""),
        (user_id, "Admin & Follow-Ups", "Deep Work", 45, 0, 0, 3, ""),
        (user_id, "Flex Catch-Up Buffer", "Buffer", 60, 0, 0, 4, ""),
        (user_id, "Evening Wind-Down", "Recharge", 60, 1, 0, 5, ""),
    ]
    conn.executemany(
        """
        INSERT INTO user_tasks (user_id, title, category, duration_mins, is_essential, completed, position, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        starter_tasks,
    )

    starter_templates = [
        (
            user_id,
            "Balanced Day",
            json.dumps([
                {"title": "Core Deep Session", "category": "Deep Work", "duration_mins": 90, "is_essential": True, "notes": ""},
                {"title": "Workout & Recovery", "category": "Health", "duration_mins": 60, "is_essential": True, "notes": ""},
                {"title": "Admin & Follow-Ups", "category": "Deep Work", "duration_mins": 45, "is_essential": False, "notes": ""},
                {"title": "Flex Catch-Up Buffer", "category": "Buffer", "duration_mins": 60, "is_essential": False, "notes": ""},
                {"title": "Evening Wind-Down", "category": "Recharge", "duration_mins": 60, "is_essential": True, "notes": ""},
            ]),
        ),
        (
            user_id,
            "Light Weekend",
            json.dumps([
                {"title": "Workout / Walk", "category": "Health", "duration_mins": 60, "is_essential": True, "notes": ""},
                {"title": "Weekly Plan & Reset", "category": "Deep Work", "duration_mins": 30, "is_essential": True, "notes": ""},
                {"title": "Open Buffer", "category": "Buffer", "duration_mins": 45, "is_essential": False, "notes": ""},
                {"title": "Hobbies & Recharge", "category": "Recharge", "duration_mins": 120, "is_essential": True, "notes": ""},
            ]),
        ),
    ]
    conn.executemany(
        """
        INSERT INTO user_templates (user_id, name, tasks_json)
        VALUES (?, ?, ?)
        ON CONFLICT (user_id, name) DO NOTHING
        """,
        starter_templates,
    )


def set_session_cookie(request: Request, response: Response, token: str):
    is_https = request.url.scheme == "https" or request.headers.get("x-forwarded-proto") == "https"
    response.set_cookie(
        key=COOKIE_NAME,
        value=token,
        httponly=True,
        samesite="lax",
        secure=is_https,
        max_age=60 * 60 * 24 * 30,
        path="/",
    )


def create_session(conn, user_id: int) -> str:
    token = secrets.token_urlsafe(32)
    expires = (datetime.now(timezone.utc) + timedelta(days=30)).isoformat()
    conn.execute("INSERT INTO sessions (token, user_id, expires_at) VALUES (?, ?, ?)", (token, user_id, expires))
    return token


def get_current_user(request: Request):
    token = request.cookies.get(COOKIE_NAME)
    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated")

    conn = get_db()
    row = conn.execute(
        """
        SELECT u.id, u.username, u.partner_id, u.low_energy, s.expires_at
        FROM sessions s
        JOIN users u ON u.id = s.user_id
        WHERE s.token = ?
        """,
        (token,),
    ).fetchone()

    if not row:
        conn.close()
        raise HTTPException(status_code=401, detail="Invalid session")

    if datetime.fromisoformat(row["expires_at"]) < datetime.now(timezone.utc):
        conn.execute("DELETE FROM sessions WHERE token = ?", (token,))
        conn.commit()
        conn.close()
        raise HTTPException(status_code=401, detail="Session expired")

    conn.execute("UPDATE users SET last_active = ? WHERE id = ?", (utc_now_iso(), row["id"]))
    conn.commit()
    conn.close()
    return dict(row)


def category_display_name(settings_row, key: str) -> str:
    if not settings_row:
        return key
    mapping = {
        "Deep Work": settings_row["cat_deep_work"] or "Deep Work",
        "Health": settings_row["cat_health"] or "Health",
        "Buffer": settings_row["cat_buffer"] or "Buffer",
        "Recharge": settings_row["cat_recharge"] or "Recharge",
    }
    return mapping.get(key, key)


def serialize_message(row, current_user_id: int) -> dict:
    has_media = bool(row["has_media"])
    return {
        "id": row["id"],
        "is_mine": row["sender_id"] == current_user_id,
        "text": row["text"],
        "has_media": has_media,
        "media_url": f"/api/couple/media/{row['id']}" if has_media else None,
        "media_name": row["media_name"],
        "media_type": row["media_type"],
        "created_at": row["created_at"],
        "seen": bool(row["seen"]),
    }


# --- PWA & Static Assets ---

@app.get("/manifest.json")
def pwa_manifest():
    return JSONResponse(
        content={
            "name": "DayDial — Adaptive Queue",
            "short_name": "DayDial",
            "description": "Self-healing adaptive daily queue, habits tracker, and Couple Mode.",
            "start_url": "/",
            "display": "standalone",
            "background_color": "#0b111a",
            "theme_color": "#0b111a",
            "icons": [
                {
                    "src": "/icon.svg",
                    "sizes": "any",
                    "type": "image/svg+xml",
                    "purpose": "any maskable",
                }
            ],
        },
        media_type="application/manifest+json",
    )


@app.get("/icon.svg")
def pwa_icon():
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">
      <rect width="512" height="512" rx="116" fill="#0b111a"/>
      <circle cx="256" cy="256" r="154" fill="none" stroke="#1c2839" stroke-width="44"/>
      <circle cx="256" cy="256" r="154" fill="none" stroke="#f04438" stroke-width="44"
              stroke-linecap="round" stroke-dasharray="230 968" transform="rotate(-90 256 256)"/>
      <circle cx="256" cy="256" r="154" fill="none" stroke="#a78bfa" stroke-width="44"
              stroke-linecap="round" stroke-dasharray="190 968" stroke-dashoffset="-265" transform="rotate(-90 256 256)"/>
      <circle cx="256" cy="256" r="154" fill="none" stroke="#b07850" stroke-width="44"
              stroke-linecap="round" stroke-dasharray="170 968" stroke-dashoffset="-490" transform="rotate(-90 256 256)"/>
      <circle cx="256" cy="256" r="154" fill="none" stroke="#b02850" stroke-width="44"
              stroke-linecap="round" stroke-dasharray="180 968" stroke-dashoffset="-695" transform="rotate(-90 256 256)"/>
      <circle cx="256" cy="256" r="34" fill="#eef4ff"/>
    </svg>"""
    return Response(content=svg, media_type="image/svg+xml")


@app.get("/sw.js")
def service_worker():
    js = """
    self.addEventListener('install', () => self.skipWaiting());
    self.addEventListener('activate', (event) => event.waitUntil(self.clients.claim()));
    self.addEventListener('fetch', (event) => {
      event.respondWith(fetch(event.request));
    });
    """
    return Response(content=js.strip(), media_type="application/javascript")


@app.get("/cute-bg.js")
def cute_bg_script():
    return FileResponse("cute_bg.js", media_type="application/javascript")


# --- App Route & Health Check ---

@app.get("/")
def home(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")


@app.api_route("/health", methods=["GET", "HEAD"])
def health():
    return {"status": "ok", "db": "postgres" if IS_POSTGRES else "sqlite"}


# --- Auth API ---

@app.get("/api/auth/me")
def auth_me(user=Depends(get_current_user)):
    return {
        "id": user["id"],
        "username": user["username"],
        "low_energy": bool(user["low_energy"]),
        "paired": user["partner_id"] is not None,
    }


@app.post("/api/auth/register")
def auth_register(data: RegisterBody, request: Request, response: Response):
    username = data.username.strip().lower()
    password = data.password
    display_name = data.display_name.strip() or username.capitalize()

    if len(username) < 3 or not all(c.isalnum() or c in "_-" for c in username):
        raise HTTPException(status_code=400, detail="Username must be 3+ letters/numbers (no spaces)")
    if len(password) < 6:
        raise HTTPException(status_code=400, detail="Password must be at least 6 characters")

    conn = get_db()
    existing = conn.execute("SELECT id FROM users WHERE username = ?", (username,)).fetchone()
    if existing:
        conn.close()
        raise HTTPException(status_code=400, detail="Username is already taken")

    row = conn.execute(
        "INSERT INTO users (username, password_hash, last_active) VALUES (?, ?, ?) RETURNING id",
        (username, hash_password(password), utc_now_iso()),
    ).fetchone()
    user_id = row["id"]
    seed_new_user_data(conn, user_id, display_name)
    token = create_session(conn, user_id)
    conn.commit()
    conn.close()

    set_session_cookie(request, response, token)
    return {"status": "registered", "username": username}


@app.post("/api/auth/login")
def auth_login(data: LoginBody, request: Request, response: Response):
    username = data.username.strip().lower()
    conn = get_db()
    row = conn.execute("SELECT id, username, password_hash FROM users WHERE username = ?", (username,)).fetchone()
    if not row or not verify_password(data.password, row["password_hash"]):
        conn.close()
        raise HTTPException(status_code=401, detail="Invalid username or password")

    token = create_session(conn, row["id"])
    conn.execute("UPDATE users SET last_active = ? WHERE id = ?", (utc_now_iso(), row["id"]))
    conn.commit()
    conn.close()

    set_session_cookie(request, response, token)
    return {"status": "logged_in", "username": row["username"]}


@app.post("/api/auth/logout")
def auth_logout(request: Request, response: Response):
    token = request.cookies.get(COOKIE_NAME)
    if token:
        conn = get_db()
        conn.execute("DELETE FROM sessions WHERE token = ?", (token,))
        conn.commit()
        conn.close()
    response.delete_cookie(COOKIE_NAME, path="/")
    return {"status": "logged_out"}


# --- Tasks API ---

@app.get("/api/tasks")
def get_tasks(user=Depends(get_current_user)):
    conn = get_db()
    rows = conn.execute(
        "SELECT * FROM user_tasks WHERE user_id = ? ORDER BY completed ASC, position ASC",
        (user["id"],),
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


@app.post("/api/tasks")
def add_task(task: TaskCreate, user=Depends(get_current_user)):
    title = task.title.strip()
    notes = task.notes.strip()[:2000]
    if not title:
        raise HTTPException(status_code=400, detail="Enter a block title")

    conn = get_db()
    max_pos = conn.execute(
        "SELECT COALESCE(MAX(position), 0) AS max_pos FROM user_tasks WHERE user_id = ?",
        (user["id"],),
    ).fetchone()["max_pos"]

    shared_group_id = None
    synced_with_partner = False
    if task.is_shared and user["partner_id"] is not None:
        shared_group_id = secrets.token_hex(6)
        synced_with_partner = True

    conn.execute(
        """
        INSERT INTO user_tasks (user_id, title, category, duration_mins, is_essential, completed, position, shared_group_id, notes)
        VALUES (?, ?, ?, ?, ?, 0, ?, ?, ?)
        """,
        (user["id"], title, task.category, max(5, task.duration_mins), int(task.is_essential), max_pos + 1, shared_group_id, notes),
    )

    if synced_with_partner:
        partner_id = user["partner_id"]
        p_max_pos = conn.execute(
            "SELECT COALESCE(MAX(position), 0) AS max_pos FROM user_tasks WHERE user_id = ?",
            (partner_id,),
        ).fetchone()["max_pos"]
        conn.execute(
            """
            INSERT INTO user_tasks (user_id, title, category, duration_mins, is_essential, completed, position, shared_group_id, notes)
            VALUES (?, ?, ?, ?, 1, 0, ?, ?, ?)
            """,
            (partner_id, title, task.category, max(5, task.duration_mins), p_max_pos + 1, shared_group_id, notes),
        )

    conn.commit()
    conn.close()
    return {"status": "added", "synced_with_partner": synced_with_partner}


@app.post("/api/tasks/reorder")
def reorder_tasks(data: TaskReorderBody, user=Depends(get_current_user)):
    if not data.task_ids:
        return {"status": "unchanged"}

    conn = get_db()
    rows = conn.execute(
        "SELECT id, position FROM user_tasks WHERE user_id = ? ORDER BY position ASC",
        (user["id"],),
    ).fetchall()
    pos_by_id = {row["id"]: row["position"] for row in rows}

    seen = set()
    valid_ids = []
    for tid in data.task_ids:
        if tid in pos_by_id and tid not in seen:
            seen.add(tid)
            valid_ids.append(tid)

    if len(valid_ids) >= 2:
        target_slots = sorted(pos_by_id[tid] for tid in valid_ids)
        for tid, new_pos in zip(valid_ids, target_slots):
            conn.execute(
                "UPDATE user_tasks SET position = ? WHERE id = ? AND user_id = ?",
                (new_pos, tid, user["id"]),
            )
        conn.commit()

    conn.close()
    return {"status": "reordered"}


@app.post("/api/tasks/{task_id}/notes")
def update_task_notes(task_id: int, data: TaskNotesUpdate, user=Depends(get_current_user)):
    notes = data.notes.strip()[:2000]
    conn = get_db()
    conn.execute(
        "UPDATE user_tasks SET notes = ? WHERE id = ? AND user_id = ?",
        (notes, task_id, user["id"]),
    )
    conn.commit()
    conn.close()
    return {"status": "saved", "notes": notes}


@app.post("/api/tasks/{task_id}/complete")
def complete_task(task_id: int, user=Depends(get_current_user)):
    conn = get_db()
    conn.execute("UPDATE user_tasks SET completed = 1 WHERE id = ? AND user_id = ?", (task_id, user["id"]))
    conn.commit()
    conn.close()
    return {"status": "completed"}


@app.delete("/api/tasks/{task_id}")
def delete_task(task_id: int, user=Depends(get_current_user)):
    conn = get_db()
    conn.execute("DELETE FROM user_tasks WHERE id = ? AND user_id = ?", (task_id, user["id"]))
    conn.commit()
    conn.close()
    return {"status": "deleted"}


@app.post("/api/shift")
def domino_shift(low_energy: bool = False, user=Depends(get_current_user)):
    conn = get_db()
    settings_row = conn.execute(
        "SELECT shift_mins, cat_buffer FROM user_settings WHERE user_id = ?",
        (user["id"],),
    ).fetchone()
    step = settings_row["shift_mins"] if settings_row and settings_row["shift_mins"] in ALLOWED_SHIFTS else 15
    buffer_name = (settings_row["cat_buffer"] if settings_row and settings_row["cat_buffer"] else "Buffer").strip()

    query = "SELECT * FROM user_tasks WHERE user_id = ? AND completed = 0"
    if low_energy:
        query += " AND is_essential = 1"
    query += " ORDER BY position ASC LIMIT 1"

    active = conn.execute(query, (user["id"],)).fetchone()
    if not active:
        conn.close()
        return {"message": "No active task to shift.", "added_mins": 0}

    conn.execute(
        "UPDATE user_tasks SET duration_mins = duration_mins + ? WHERE id = ? AND user_id = ?",
        (step, active["id"], user["id"]),
    )

    buffer_task = conn.execute(
        """
        SELECT * FROM user_tasks
        WHERE user_id = ? AND completed = 0 AND category = 'Buffer' AND id != ? AND duration_mins > 0
        ORDER BY position ASC LIMIT 1
        """,
        (user["id"], active["id"]),
    ).fetchone()

    absorbed = 0
    if buffer_task:
        absorbed = min(step, buffer_task["duration_mins"])
        new_buffer = buffer_task["duration_mins"] - absorbed
        conn.execute(
            "UPDATE user_tasks SET duration_mins = ?, completed = ? WHERE id = ? AND user_id = ?",
            (new_buffer, 1 if new_buffer == 0 else 0, buffer_task["id"], user["id"]),
        )

    conn.commit()
    conn.close()

    if absorbed == step:
        msg = f"+{step}m added — absorbed by your {buffer_name} (finish time protected)"
    elif absorbed > 0:
        msg = f"+{step}m added — {absorbed}m absorbed by {buffer_name}"
    else:
        msg = f"+{step}m added — queue finish time shifted"

    return {"message": msg, "added_mins": step}


@app.post("/api/reset")
def reset_day(user=Depends(get_current_user)):
    conn = get_db()
    conn.execute("UPDATE user_tasks SET completed = 0 WHERE user_id = ?", (user["id"],))
    conn.commit()
    conn.close()
    return {"status": "reset"}


@app.post("/api/state/low-energy")
def set_low_energy(data: LowEnergyUpdate, user=Depends(get_current_user)):
    conn = get_db()
    conn.execute("UPDATE users SET low_energy = ? WHERE id = ?", (int(data.low_energy), user["id"]))
    conn.commit()
    conn.close()
    return {"status": "updated", "low_energy": data.low_energy}


# --- Daily Habits & Streaks API ---

@app.get("/api/habits")
def get_habits(today: str = "", user=Depends(get_current_user)):
    ref_day = parse_iso_date(today) if today else datetime.now(timezone.utc).date()
    today_str = ref_day.isoformat()
    last_7_dates = [(ref_day - timedelta(days=i)).isoformat() for i in range(6, -1, -1)]

    conn = get_db()
    habits = conn.execute(
        "SELECT id, title, icon FROM user_habits WHERE user_id = ? ORDER BY id ASC",
        (user["id"],),
    ).fetchall()
    logs = conn.execute(
        "SELECT habit_id, log_date FROM habit_logs WHERE user_id = ?",
        (user["id"],),
    ).fetchall()
    conn.close()

    dates_by_habit: dict[int, set[str]] = {}
    for row in logs:
        dates_by_habit.setdefault(row["habit_id"], set()).add(row["log_date"])

    result = []
    for h in habits:
        h_dates = dates_by_habit.get(h["id"], set())
        done_today = today_str in h_dates

        streak = 0
        cursor = ref_day if done_today else (ref_day - timedelta(days=1))
        while cursor.isoformat() in h_dates:
            streak += 1
            cursor -= timedelta(days=1)

        result.append({
            "id": h["id"],
            "title": h["title"],
            "icon": h["icon"] or "✨",
            "done_today": done_today,
            "streak": streak,
            "last_7": [d in h_dates for d in last_7_dates],
        })
    return result


@app.post("/api/habits")
def add_habit(data: HabitCreate, user=Depends(get_current_user)):
    title = data.title.strip()[:40]
    icon = (data.icon.strip() or "✨")[:4]
    if not title:
        raise HTTPException(status_code=400, detail="Enter a habit name")

    conn = get_db()
    row = conn.execute(
        "INSERT INTO user_habits (user_id, title, icon, created_at) VALUES (?, ?, ?, ?) RETURNING id",
        (user["id"], title, icon, utc_now_iso()),
    ).fetchone()
    conn.commit()
    conn.close()
    return {"id": row["id"], "title": title, "icon": icon}


@app.post("/api/habits/{habit_id}/toggle")
def toggle_habit(habit_id: int, data: HabitToggle, user=Depends(get_current_user)):
    day_str = parse_iso_date(data.log_date).isoformat()
    conn = get_db()
    owned = conn.execute(
        "SELECT id FROM user_habits WHERE id = ? AND user_id = ?",
        (habit_id, user["id"]),
    ).fetchone()
    if not owned:
        conn.close()
        raise HTTPException(status_code=404, detail="Habit not found")

    existing = conn.execute(
        "SELECT id FROM habit_logs WHERE habit_id = ? AND user_id = ? AND log_date = ?",
        (habit_id, user["id"], day_str),
    ).fetchone()

    if existing:
        conn.execute("DELETE FROM habit_logs WHERE id = ?", (existing["id"],))
        done = False
    else:
        conn.execute(
            "INSERT INTO habit_logs (habit_id, user_id, log_date) VALUES (?, ?, ?) ON CONFLICT (habit_id, log_date) DO NOTHING",
            (habit_id, user["id"], day_str),
        )
        done = True

    conn.commit()
    conn.close()
    return {"done_today": done}


@app.delete("/api/habits/{habit_id}")
def delete_habit(habit_id: int, user=Depends(get_current_user)):
    conn = get_db()
    conn.execute("DELETE FROM habit_logs WHERE habit_id = ? AND user_id = ?", (habit_id, user["id"]))
    conn.execute("DELETE FROM user_habits WHERE id = ? AND user_id = ?", (habit_id, user["id"]))
    conn.commit()
    conn.close()
    return {"status": "deleted"}


# --- Routine Blueprints API ---

@app.get("/api/templates")
def get_templates(user=Depends(get_current_user)):
    conn = get_db()
    rows = conn.execute(
        "SELECT id, name, tasks_json FROM user_templates WHERE user_id = ? ORDER BY id ASC",
        (user["id"],),
    ).fetchall()
    conn.close()

    result = []
    for row in rows:
        items = json.loads(row["tasks_json"])
        result.append({
            "id": row["id"],
            "name": row["name"],
            "task_count": len(items),
            "total_mins": sum(int(i.get("duration_mins", 0)) for i in items),
        })
    return result


@app.post("/api/templates")
def save_template(data: TemplateCreate, user=Depends(get_current_user)):
    name = data.name.strip()
    if not name:
        raise HTTPException(status_code=400, detail="Enter a blueprint name first")

    conn = get_db()
    rows = conn.execute(
        "SELECT title, category, duration_mins, is_essential, notes FROM user_tasks WHERE user_id = ? ORDER BY position ASC",
        (user["id"],),
    ).fetchall()
    if not rows:
        conn.close()
        raise HTTPException(status_code=400, detail="Add at least one block before saving a blueprint")

    items = [
        {
            "title": row["title"],
            "category": row["category"],
            "duration_mins": int(row["duration_mins"]),
            "is_essential": bool(row["is_essential"]),
            "notes": row["notes"] or "",
        }
        for row in rows
    ]

    conn.execute(
        """
        INSERT INTO user_templates (user_id, name, tasks_json)
        VALUES (?, ?, ?)
        ON CONFLICT (user_id, name) DO UPDATE SET tasks_json = excluded.tasks_json
        """,
        (user["id"], name, json.dumps(items)),
    )
    conn.commit()
    conn.close()
    return {"status": "saved", "name": name}


@app.post("/api/templates/{template_id}/load")
def load_template(template_id: int, user=Depends(get_current_user)):
    conn = get_db()
    row = conn.execute(
        "SELECT name, tasks_json FROM user_templates WHERE id = ? AND user_id = ?",
        (template_id, user["id"]),
    ).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Blueprint not found")

    items = json.loads(row["tasks_json"])
    conn.execute("DELETE FROM user_tasks WHERE user_id = ?", (user["id"],))
    for idx, item in enumerate(items, start=1):
        conn.execute(
            """
            INSERT INTO user_tasks (user_id, title, category, duration_mins, is_essential, completed, position, notes)
            VALUES (?, ?, ?, ?, ?, 0, ?, ?)
            """,
            (
                user["id"],
                item["title"],
                item["category"],
                max(5, int(item["duration_mins"])),
                int(bool(item["is_essential"])),
                idx,
                str(item.get("notes", "") or "")[:2000],
            ),
        )
    conn.commit()
    conn.close()
    return {"status": "loaded", "name": row["name"]}


@app.delete("/api/templates/{template_id}")
def delete_template(template_id: int, user=Depends(get_current_user)):
    conn = get_db()
    conn.execute("DELETE FROM user_templates WHERE id = ? AND user_id = ?", (template_id, user["id"]))
    conn.commit()
    conn.close()
    return {"status": "deleted"}


# --- Settings API ---

@app.get("/api/settings")
def get_settings(user=Depends(get_current_user)):
    conn = get_db()
    row = conn.execute("SELECT * FROM user_settings WHERE user_id = ?", (user["id"],)).fetchone()
    conn.close()
    if row:
        data = dict(row)
        if data.get("accent_theme") not in ALLOWED_THEMES:
            data["accent_theme"] = "red"
        if data.get("couple_visibility") not in ALLOWED_VISIBILITY:
            data["couple_visibility"] = "minimal"
        return data
    return {
        "user_name": user["username"],
        "daily_motto": "",
        "wake_time": "07:00",
        "bed_time": "23:00",
        "accent_theme": "red",
        "shift_mins": 15,
        "cat_deep_work": "Deep Work",
        "cat_health": "Health",
        "cat_buffer": "Buffer",
        "cat_recharge": "Recharge",
        "couple_visibility": "minimal",
    }


@app.post("/api/settings")
def update_settings(data: SettingsUpdate, user=Depends(get_current_user)):
    theme = data.accent_theme if data.accent_theme in ALLOWED_THEMES else "red"
    shift = data.shift_mins if data.shift_mins in ALLOWED_SHIFTS else 15
    vis = data.couple_visibility if data.couple_visibility in ALLOWED_VISIBILITY else "minimal"

    conn = get_db()
    conn.execute(
        """
        UPDATE user_settings
        SET user_name = ?, daily_motto = ?, wake_time = ?, bed_time = ?,
            accent_theme = ?, shift_mins = ?,
            cat_deep_work = ?, cat_health = ?, cat_buffer = ?, cat_recharge = ?,
            couple_visibility = ?
        WHERE user_id = ?
        """,
        (
            data.user_name.strip(),
            data.daily_motto.strip(),
            data.wake_time.strip() or "07:00",
            data.bed_time.strip() or "23:00",
            theme,
            shift,
            data.cat_deep_work.strip() or "Deep Work",
            data.cat_health.strip() or "Health",
            data.cat_buffer.strip() or "Buffer",
            data.cat_recharge.strip() or "Recharge",
            vis,
            user["id"],
        ),
    )
    conn.commit()
    conn.close()
    return {"status": "saved"}


# --- Couple Mode Status & Pairing API ---

@app.get("/api/couple/status")
def couple_status(user=Depends(get_current_user)):
    conn = get_db()
    my_settings = conn.execute("SELECT couple_visibility FROM user_settings WHERE user_id = ?", (user["id"],)).fetchone()
    my_visibility = my_settings["couple_visibility"] if my_settings else "minimal"

    if user["partner_id"] is None:
        invite = conn.execute("SELECT code, expires_at FROM couple_invites WHERE user_id = ?", (user["id"],)).fetchone()
        active_code = None
        if invite:
            if datetime.fromisoformat(invite["expires_at"]) > datetime.now(timezone.utc):
                active_code = invite["code"]
            else:
                conn.execute("DELETE FROM couple_invites WHERE user_id = ?", (user["id"],))
                conn.commit()
        conn.close()
        return {
            "paired": False,
            "my_visibility": my_visibility,
            "invite_code": active_code,
            "unread_count": 0,
        }

    partner_id = user["partner_id"]
    p_user = conn.execute("SELECT id, username, low_energy, last_active FROM users WHERE id = ?", (partner_id,)).fetchone()
    if not p_user:
        conn.execute("UPDATE users SET partner_id = NULL WHERE id = ?", (user["id"],))
        conn.commit()
        conn.close()
        return {"paired": False, "my_visibility": my_visibility, "invite_code": None, "unread_count": 0}

    p_settings = conn.execute("SELECT * FROM user_settings WHERE user_id = ?", (partner_id,)).fetchone()
    p_vis = p_settings["couple_visibility"] if p_settings and p_settings["couple_visibility"] in ALLOWED_VISIBILITY else "minimal"
    p_name = (p_settings["user_name"] if p_settings and p_settings["user_name"] else p_user["username"]).strip()

    p_query = "SELECT * FROM user_tasks WHERE user_id = ? AND completed = 0"
    if p_user["low_energy"]:
        p_query += " AND is_essential = 1"
    p_query += " ORDER BY position ASC"
    p_tasks = conn.execute(p_query, (partner_id,)).fetchall()

    remaining_mins = sum(int(t["duration_mins"]) for t in p_tasks)
    shared_offsets = {}
    cursor_mins = 0
    for t in p_tasks:
        if t["shared_group_id"]:
            shared_offsets[t["shared_group_id"]] = cursor_mins
        cursor_mins += int(t["duration_mins"])

    active = p_tasks[0] if p_tasks else None
    active_category_label = category_display_name(p_settings, active["category"]) if active else "Free"
    active_title = active["title"] if (active and p_vis == "open") else None

    upcoming = []
    if p_vis == "open" and len(p_tasks) > 1:
        for t in p_tasks[1:4]:
            upcoming.append({
                "title": t["title"],
                "category": category_display_name(p_settings, t["category"]),
                "duration_mins": int(t["duration_mins"]),
                "is_shared": bool(t["shared_group_id"]),
            })

    unread_count = conn.execute(
        "SELECT COUNT(*) AS cnt FROM couple_messages WHERE sender_id = ? AND receiver_id = ? AND seen = 0",
        (partner_id, user["id"]),
    ).fetchone()["cnt"]

    conn.close()
    return {
        "paired": True,
        "my_visibility": my_visibility,
        "unread_count": unread_count,
        "partner": {
            "name": p_name,
            "username": p_user["username"],
            "visibility": p_vis,
            "low_energy": bool(p_user["low_energy"]),
            "wake_time": p_settings["wake_time"] if p_settings else "07:00",
            "bed_time": p_settings["bed_time"] if p_settings else "23:00",
            "remaining_mins": remaining_mins,
            "active_category": active_category_label,
            "active_title": active_title,
            "active_mins": int(active["duration_mins"]) if active else 0,
            "tasks_left": len(p_tasks),
            "upcoming": upcoming,
            "shared_offsets": shared_offsets,
        },
    }


@app.post("/api/couple/code")
def generate_couple_code(user=Depends(get_current_user)):
    if user["partner_id"] is not None:
        raise HTTPException(status_code=400, detail="You are already paired")

    raw = f"{secrets.randbelow(1_000_000):06d}"
    formatted = f"{raw[:3]}-{raw[3:]}"
    expires = (datetime.now(timezone.utc) + timedelta(hours=24)).isoformat()

    conn = get_db()
    conn.execute(
        """
        INSERT INTO couple_invites (code, user_id, expires_at)
        VALUES (?, ?, ?)
        ON CONFLICT (user_id) DO UPDATE SET code = excluded.code, expires_at = excluded.expires_at
        """,
        (formatted, user["id"], expires),
    )
    conn.commit()
    conn.close()
    return {"code": formatted}


@app.post("/api/couple/join")
def join_couple(data: CoupleJoinBody, user=Depends(get_current_user)):
    if user["partner_id"] is not None:
        raise HTTPException(status_code=400, detail="Unlink your current partner first")

    digits = "".join(c for c in data.code if c.isdigit())
    if len(digits) != 6:
        raise HTTPException(status_code=400, detail="Enter a valid 6-digit code")
    formatted = f"{digits[:3]}-{digits[3:]}"

    conn = get_db()
    invite = conn.execute("SELECT user_id, expires_at FROM couple_invites WHERE code = ?", (formatted,)).fetchone()
    if not invite:
        conn.close()
        raise HTTPException(status_code=404, detail="Pairing code not found")
    if datetime.fromisoformat(invite["expires_at"]) < datetime.now(timezone.utc):
        conn.execute("DELETE FROM couple_invites WHERE code = ?", (formatted,))
        conn.commit()
        conn.close()
        raise HTTPException(status_code=400, detail="Pairing code expired — generate a new one")

    partner_id = invite["user_id"]
    if partner_id == user["id"]:
        conn.close()
        raise HTTPException(status_code=400, detail="You cannot pair with your own code")

    partner_row = conn.execute("SELECT partner_id FROM users WHERE id = ?", (partner_id,)).fetchone()
    if not partner_row or partner_row["partner_id"] is not None:
        conn.close()
        raise HTTPException(status_code=400, detail="That user is already paired")

    conn.execute("UPDATE users SET partner_id = ? WHERE id = ?", (partner_id, user["id"]))
    conn.execute("UPDATE users SET partner_id = ? WHERE id = ?", (user["id"], partner_id))
    conn.execute("DELETE FROM couple_invites WHERE user_id IN (?, ?)", (user["id"], partner_id))
    conn.commit()
    conn.close()
    return {"status": "paired"}


@app.post("/api/couple/unlink")
def unlink_couple(user=Depends(get_current_user)):
    if user["partner_id"] is None:
        return {"status": "unlinked"}
    partner_id = user["partner_id"]
    conn = get_db()
    conn.execute("UPDATE users SET partner_id = NULL WHERE id IN (?, ?)", (user["id"], partner_id))
    conn.execute("UPDATE user_tasks SET shared_group_id = NULL WHERE user_id IN (?, ?)", (user["id"], partner_id))
    conn.commit()
    conn.close()
    return {"status": "unlinked"}


@app.post("/api/couple/visibility")
def update_couple_visibility(data: CoupleVisibilityBody, user=Depends(get_current_user)):
    vis = data.visibility if data.visibility in ALLOWED_VISIBILITY else "minimal"
    conn = get_db()
    conn.execute("UPDATE user_settings SET couple_visibility = ? WHERE user_id = ?", (vis, user["id"]))
    conn.commit()
    conn.close()
    return {"status": "updated", "visibility": vis}


# --- Couple Chat & Cloud Media API ---

@app.get("/api/couple/messages")
def get_couple_messages(mark_read: bool = False, user=Depends(get_current_user)):
    if user["partner_id"] is None:
        return {"messages": [], "unread_count": 0}

    partner_id = user["partner_id"]
    conn = get_db()

    if mark_read:
        conn.execute(
            "UPDATE couple_messages SET seen = 1 WHERE sender_id = ? AND receiver_id = ? AND seen = 0",
            (partner_id, user["id"]),
        )
        conn.commit()

    rows = conn.execute(
        """
        SELECT id, sender_id, receiver_id, text, media_name, media_type,
               (media_data IS NOT NULL OR media_path IS NOT NULL) AS has_media,
               created_at, seen
        FROM couple_messages
        WHERE (sender_id = ? AND receiver_id = ?) OR (sender_id = ? AND receiver_id = ?)
        ORDER BY id DESC LIMIT 120
        """,
        (user["id"], partner_id, partner_id, user["id"]),
    ).fetchall()
    rows = list(reversed(rows))

    unread_count = conn.execute(
        "SELECT COUNT(*) AS cnt FROM couple_messages WHERE sender_id = ? AND receiver_id = ? AND seen = 0",
        (partner_id, user["id"]),
    ).fetchone()["cnt"]

    conn.close()
    return {
        "messages": [serialize_message(r, user["id"]) for r in rows],
        "unread_count": unread_count,
    }


@app.post("/api/couple/messages")
def send_couple_message(data: CoupleMessageBody, user=Depends(get_current_user)):
    if user["partner_id"] is None:
        raise HTTPException(status_code=400, detail="Pair with a partner first")

    text = data.text.strip()
    if not text:
        raise HTTPException(status_code=400, detail="Message cannot be empty")
    if len(text) > 2000:
        raise HTTPException(status_code=400, detail="Message is too long (max 2000 characters)")

    conn = get_db()
    msg_id = conn.execute(
        """
        INSERT INTO couple_messages (sender_id, receiver_id, text, created_at, seen)
        VALUES (?, ?, ?, ?, 0)
        RETURNING id
        """,
        (user["id"], user["partner_id"], text, utc_now_iso()),
    ).fetchone()["id"]

    row = conn.execute(
        """
        SELECT id, sender_id, receiver_id, text, media_name, media_type,
               (media_data IS NOT NULL OR media_path IS NOT NULL) AS has_media,
               created_at, seen
        FROM couple_messages WHERE id = ?
        """,
        (msg_id,),
    ).fetchone()
    conn.commit()
    conn.close()
    return serialize_message(row, user["id"])


@app.post("/api/couple/media")
async def upload_couple_media(
    request: Request,
    filename: str = "attachment",
    caption: str = "",
    user=Depends(get_current_user),
):
    if user["partner_id"] is None:
        raise HTTPException(status_code=400, detail="Pair with a partner first")

    content_type = request.headers.get("content-type", "application/octet-stream").split(";")[0].strip().lower()
    if content_type == "image/svg+xml" or not (
        content_type.startswith("image/")
        or content_type.startswith("video/")
        or content_type.startswith("audio/")
        or content_type == "application/pdf"
    ):
        raise HTTPException(status_code=400, detail="Only photos, videos, audio, and PDFs are supported")

    body = await request.body()
    if not body:
        raise HTTPException(status_code=400, detail="Empty file")
    if len(body) > MAX_MEDIA_BYTES:
        raise HTTPException(status_code=413, detail="File is too large (10 MB max)")

    clean_name = Path(filename).name[:120] or "attachment"
    ext = Path(clean_name).suffix.lower()
    if ext not in ALLOWED_MEDIA_EXTS:
        ext = MIME_TO_EXT.get(content_type, ".bin")
        clean_name = f"{Path(clean_name).stem}{ext}"

    conn = get_db()
    msg_id = conn.execute(
        """
        INSERT INTO couple_messages (sender_id, receiver_id, text, media_name, media_type, media_data, created_at, seen)
        VALUES (?, ?, ?, ?, ?, ?, ?, 0)
        RETURNING id
        """,
        (user["id"], user["partner_id"], caption.strip()[:1000], clean_name, content_type, body, utc_now_iso()),
    ).fetchone()["id"]

    row = conn.execute(
        """
        SELECT id, sender_id, receiver_id, text, media_name, media_type,
               (media_data IS NOT NULL OR media_path IS NOT NULL) AS has_media,
               created_at, seen
        FROM couple_messages WHERE id = ?
        """,
        (msg_id,),
    ).fetchone()
    conn.commit()
    conn.close()
    return serialize_message(row, user["id"])


@app.get("/api/couple/media/{message_id}")
def get_couple_media(message_id: int, user=Depends(get_current_user)):
    conn = get_db()
    row = conn.execute(
        "SELECT sender_id, receiver_id, media_path, media_name, media_type, media_data FROM couple_messages WHERE id = ?",
        (message_id,),
    ).fetchone()
    conn.close()

    if not row or (row["media_data"] is None and not row["media_path"]):
        raise HTTPException(status_code=404, detail="Media not found")
    if user["id"] not in (row["sender_id"], row["receiver_id"]):
        raise HTTPException(status_code=403, detail="Not authorized")

    safe_name = "".join(c for c in (row["media_name"] or "file") if 32 <= ord(c) < 127 and c not in '"\\') or "file"
    headers = {
        "Content-Disposition": f'inline; filename="{safe_name}"',
        "X-Content-Type-Options": "nosniff",
        "Cache-Control": "private, max-age=86400",
    }

    if row["media_data"] is not None:
        return Response(
            content=bytes(row["media_data"]),
            media_type=row["media_type"] or "application/octet-stream",
            headers=headers,
        )

    file_path = UPLOAD_DIR / row["media_path"]
    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Media file missing")
    return FileResponse(path=file_path, media_type=row["media_type"] or "application/octet-stream", filename=safe_name)


@app.delete("/api/couple/messages/{message_id}")
def delete_couple_message(message_id: int, user=Depends(get_current_user)):
    conn = get_db()
    row = conn.execute(
        "SELECT media_path FROM couple_messages WHERE id = ? AND sender_id = ?",
        (message_id, user["id"]),
    ).fetchone()
    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Message not found")

    conn.execute("DELETE FROM couple_messages WHERE id = ? AND sender_id = ?", (message_id, user["id"]))
    conn.commit()
    conn.close()

    if row["media_path"]:
        file_path = UPLOAD_DIR / row["media_path"]
        if file_path.exists():
            try:
                file_path.unlink()
            except OSError:
                pass
    return {"status": "deleted"}

# --- Cute Background Engine Script ---

@app.get("/cute-bg.js")
def cute_bg_script():
    return FileResponse("cute_bg.js", media_type="application/javascript")


# --- Daily Habits & Streaks API ---

def parse_iso_date(date_str: str) -> date:
    try:
        return date.fromisoformat(date_str.strip())
    except ValueError:
        return datetime.now(timezone.utc).date()


@app.get("/api/habits")
def get_habits(today: str = "", user=Depends(get_current_user)):
    ref_day = parse_iso_date(today) if today else datetime.now(timezone.utc).date()
    today_str = ref_day.isoformat()
    last_7_dates = [(ref_day - timedelta(days=i)).isoformat() for i in range(6, -1, -1)]

    conn = get_db()
    habits = conn.execute(
        "SELECT id, title, icon FROM user_habits WHERE user_id = ? ORDER BY id ASC",
        (user["id"],),
    ).fetchall()
    logs = conn.execute(
        "SELECT habit_id, log_date FROM habit_logs WHERE user_id = ?",
        (user["id"],),
    ).fetchall()
    conn.close()

    dates_by_habit: dict[int, set[str]] = {}
    for row in logs:
        dates_by_habit.setdefault(row["habit_id"], set()).add(row["log_date"])

    result = []
    for h in habits:
        h_dates = dates_by_habit.get(h["id"], set())
        done_today = today_str in h_dates

        streak = 0
        cursor = ref_day if done_today else (ref_day - timedelta(days=1))
        while cursor.isoformat() in h_dates:
            streak += 1
            cursor -= timedelta(days=1)

        result.append({
            "id": h["id"],
            "title": h["title"],
            "icon": h["icon"] or "✨",
            "done_today": done_today,
            "streak": streak,
            "last_7": [d in h_dates for d in last_7_dates],
        })
    return result


@app.post("/api/habits")
def add_habit(data: HabitCreate, user=Depends(get_current_user)):
    title = data.title.strip()[:40]
    icon = (data.icon.strip() or "✨")[:4]
    if not title:
        raise HTTPException(status_code=400, detail="Enter a habit name")

    conn = get_db()
    row = conn.execute(
        "INSERT INTO user_habits (user_id, title, icon, created_at) VALUES (?, ?, ?, ?) RETURNING id",
        (user["id"], title, icon, utc_now_iso()),
    ).fetchone()
    conn.commit()
    conn.close()
    return {"id": row["id"], "title": title, "icon": icon}


@app.post("/api/habits/{habit_id}/toggle")
def toggle_habit(habit_id: int, data: HabitToggle, user=Depends(get_current_user)):
    day_str = parse_iso_date(data.log_date).isoformat()
    conn = get_db()
    owned = conn.execute(
        "SELECT id FROM user_habits WHERE id = ? AND user_id = ?",
        (habit_id, user["id"]),
    ).fetchone()
    if not owned:
        conn.close()
        raise HTTPException(status_code=404, detail="Habit not found")

    existing = conn.execute(
        "SELECT id FROM habit_logs WHERE habit_id = ? AND user_id = ? AND log_date = ?",
        (habit_id, user["id"], day_str),
    ).fetchone()

    if existing:
        conn.execute("DELETE FROM habit_logs WHERE id = ?", (existing["id"],))
        done = False
    else:
        conn.execute(
            "INSERT INTO habit_logs (habit_id, user_id, log_date) VALUES (?, ?, ?) ON CONFLICT (habit_id, log_date) DO NOTHING",
            (habit_id, user["id"], day_str),
        )
        done = True

    conn.commit()
    conn.close()
    return {"done_today": done}


@app.delete("/api/habits/{habit_id}")
def delete_habit(habit_id: int, user=Depends(get_current_user)):
    conn = get_db()
    conn.execute("DELETE FROM habit_logs WHERE habit_id = ? AND user_id = ?", (habit_id, user["id"]))
    conn.execute("DELETE FROM user_habits WHERE id = ? AND user_id = ?", (habit_id, user["id"]))
    conn.commit()
    conn.close()
    return {"status": "deleted"}