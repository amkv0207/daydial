/* DayDial Cute Background Engine — 56 Retina Vector Animations */
(() => {
  const canvas = document.getElementById("cuteBgCanvas");
  if (!canvas) return;
  const ctx = canvas.getContext("2d");

  const PACKS = {
    all: null,
    critters: [
      "cat", "persian", "bunny", "bear", "panda", "frog", "shiba", "duck",
      "penguin", "hamster", "whale", "jellyfish", "octopus", "axolotl",
      "butterfly", "bee", "chick", "owl", "fox", "seal"
    ],
    cafe: [
      "boba", "mochi", "donut", "cupcake", "coffee", "ramen",
      "strawberry", "peach", "croissant", "icecream"
    ],
    space: [
      "cloud", "moon", "star", "shootingStar", "planet", "ufo",
      "rocket", "rainbow", "ghost", "lantern"
    ],
    nature: [
      "sakura", "mushroom", "sprout", "sunflower", "cactus", "clover",
      "snowflake", "raindrop", "umbrella", "heart", "paperPlane",
      "crane", "paperBoat", "balloon", "musicNote", "crown"
    ]
  };

  let W = 0, H = 0, DPR = 1;
  let mode = localStorage.getItem("dd_bg_mode") || "on";     // on | subtle | off
  let pack = localStorage.getItem("dd_bg_pack") || "all";    // all | critters | cafe | space | nature
  let entities = [];
  let stars = [];
  let bursts = [];
  let lastTs = 0;

  // --- Drawing Helpers ---
  const rrect = (c, x, y, w, h, r) => {
    const rad = Math.min(r, Math.abs(w) / 2, Math.abs(h) / 2);
    c.beginPath();
    c.moveTo(x + rad, y);
    c.arcTo(x + w, y, x + w, y + h, rad);
    c.arcTo(x + w, y + h, x, y + h, rad);
    c.arcTo(x, y + h, x, y, rad);
    c.arcTo(x, y, x + w, y, rad);
    c.closePath();
  };

  const glow = (c, x, y, r, color) => {
    const g = c.createRadialGradient(x, y, 0, x, y, r);
    g.addColorStop(0, color);
    g.addColorStop(1, "rgba(0,0,0,0)");
    c.fillStyle = g;
    c.beginPath();
    c.arc(x, y, r, 0, Math.PI * 2);
    c.fill();
  };

  const face = (c, x, y, s, expr = "happy", t = 0) => {
    const blink = Math.sin(t * 2.1 + x * 0.1) > 0.96;
    c.save();
    c.translate(x, y);
    // Rosy cheeks
    c.fillStyle = "rgba(255, 130, 165, 0.55)";
    c.beginPath(); c.ellipse(-s * 0.52, s * 0.14, s * 0.22, s * 0.12, 0, 0, Math.PI * 2); c.fill();
    c.beginPath(); c.ellipse(s * 0.52, s * 0.14, s * 0.22, s * 0.12, 0, 0, Math.PI * 2); c.fill();

    // Eyes
    c.fillStyle = "#1f2436";
    c.strokeStyle = "#1f2436";
    c.lineWidth = Math.max(1.2, s * 0.12);
    c.lineCap = "round";

    if (expr === "sleepy" || blink) {
      c.beginPath(); c.arc(-s * 0.34, -s * 0.04, s * 0.13, 0.15 * Math.PI, 0.85 * Math.PI); c.stroke();
      c.beginPath(); c.arc(s * 0.34, -s * 0.04, s * 0.13, 0.15 * Math.PI, 0.85 * Math.PI); c.stroke();
    } else if (expr === "wink") {
      c.beginPath(); c.arc(-s * 0.34, -s * 0.05, s * 0.12, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#fff";
      c.beginPath(); c.arc(-s * 0.38, -s * 0.09, s * 0.045, 0, Math.PI * 2); c.fill();
      c.beginPath(); c.arc(s * 0.34, -s * 0.02, s * 0.13, 1.15 * Math.PI, 1.85 * Math.PI); c.stroke();
    } else {
      c.beginPath(); c.arc(-s * 0.34, -s * 0.05, s * 0.12, 0, Math.PI * 2); c.fill();
      c.beginPath(); c.arc(s * 0.34, -s * 0.05, s * 0.12, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#fff";
      c.beginPath(); c.arc(-s * 0.38, -s * 0.09, s * 0.045, 0, Math.PI * 2); c.fill();
      c.beginPath(); c.arc(s * 0.30, -s * 0.09, s * 0.045, 0, Math.PI * 2); c.fill();
    }

    // Mouth
    c.beginPath();
    if (expr === "cat") {
      c.arc(-s * 0.1, s * 0.1, s * 0.1, 0, Math.PI);
      c.arc(s * 0.1, s * 0.1, s * 0.1, 0, Math.PI);
    } else if (expr === "o") {
      c.arc(0, s * 0.16, s * 0.08, 0, Math.PI * 2);
    } else {
      c.arc(0, s * 0.08, s * 0.14, 0.15 * Math.PI, 0.85 * Math.PI);
    }
    c.stroke();
    c.restore();
  };

  // --- 56 Distinct Cute Sprites ---
  const SPRITES = {
    // 1–20: COZY CRITTERS & OCEAN
    cat(c, t) {
      glow(c, 0, 0, 26, "rgba(255,190,140,0.22)");
      c.fillStyle = "#ffbe88";
      c.beginPath(); c.moveTo(-14, -6); c.lineTo(-16, -21); c.lineTo(-3, -14); c.closePath(); c.fill();
      c.beginPath(); c.moveTo(14, -6); c.lineTo(16, -21); c.lineTo(3, -14); c.closePath(); c.fill();
      c.fillStyle = "#ff9ebb";
      c.beginPath(); c.moveTo(-12, -9); c.lineTo(-13, -17); c.lineTo(-6, -13); c.closePath(); c.fill();
      c.beginPath(); c.moveTo(12, -9); c.lineTo(13, -17); c.lineTo(6, -13); c.closePath(); c.fill();
      c.fillStyle = "#ffbe88";
      c.beginPath(); c.ellipse(0, 0, 17, 14, 0, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#e58c50";
      rrect(c, -2, -13, 4, 5, 2); c.fill();
      face(c, 0, 2, 13, "cat", t);
    },
    persian(c, t) {
      glow(c, 0, 0, 28, "rgba(255,245,250,0.24)");
      c.fillStyle = "#fff7fb";
      for (let i = 0; i < 10; i++) {
        const a = (i / 10) * Math.PI * 2;
        c.beginPath(); c.arc(Math.cos(a) * 12, Math.sin(a) * 10, 7, 0, Math.PI * 2); c.fill();
      }
      c.beginPath(); c.moveTo(-13, -6); c.lineTo(-15, -20); c.lineTo(-4, -13); c.closePath(); c.fill();
      c.beginPath(); c.moveTo(13, -6); c.lineTo(15, -20); c.lineTo(4, -13); c.closePath(); c.fill();
      c.beginPath(); c.ellipse(0, 0, 16, 13, 0, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#f472b6"; rrect(c, -10, 11, 20, 4, 2); c.fill();
      c.fillStyle = "#fbbf24"; c.beginPath(); c.arc(0, 15, 3.2, 0, Math.PI * 2); c.fill();
      face(c, 0, 1, 13, "cat", t);
    },
    bunny(c, t) {
      glow(c, 0, 0, 26, "rgba(255,220,235,0.22)");
      const w = Math.sin(t * 3) * 0.1;
      c.fillStyle = "#fff1f5";
      c.save(); c.translate(-7, -12); c.rotate(-0.15 + w); c.beginPath(); c.ellipse(0, -8, 4.5, 11, 0, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#fda4af"; c.beginPath(); c.ellipse(0, -8, 2.2, 7.5, 0, 0, Math.PI * 2); c.fill(); c.restore();
      c.save(); c.translate(7, -12); c.rotate(0.15 - w); c.fillStyle = "#fff1f5"; c.beginPath(); c.ellipse(0, -8, 4.5, 11, 0, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#fda4af"; c.beginPath(); c.ellipse(0, -8, 2.2, 7.5, 0, 0, Math.PI * 2); c.fill(); c.restore();
      c.fillStyle = "#fff1f5"; c.beginPath(); c.ellipse(0, 2, 16, 13, 0, 0, Math.PI * 2); c.fill();
      face(c, 0, 3, 12, "happy", t);
    },
    bear(c, t) {
      glow(c, 0, 0, 26, "rgba(196,144,104,0.22)");
      c.fillStyle = "#c48b60";
      c.beginPath(); c.arc(-13, -11, 6, 0, Math.PI * 2); c.arc(13, -11, 6, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#e8c4a2";
      c.beginPath(); c.arc(-13, -11, 3, 0, Math.PI * 2); c.arc(13, -11, 3, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#c48b60"; c.beginPath(); c.ellipse(0, 1, 16, 14, 0, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#f2d6ba"; c.beginPath(); c.ellipse(0, 5, 6.5, 4.8, 0, 0, Math.PI * 2); c.fill();
      face(c, 0, 2, 13, "happy", t);
    },
    panda(c, t) {
      glow(c, 0, 0, 26, "rgba(220,235,255,0.2)");
      c.fillStyle = "#2b2f3e";
      c.beginPath(); c.arc(-13, -11, 6, 0, Math.PI * 2); c.arc(13, -11, 6, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#f8fafc"; c.beginPath(); c.ellipse(0, 1, 16, 14, 0, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#2b2f3e";
      c.beginPath(); c.ellipse(-5.5, 0, 4.2, 3.3, -0.3, 0, Math.PI * 2); c.fill();
      c.beginPath(); c.ellipse(5.5, 0, 4.2, 3.3, 0.3, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#fff";
      c.beginPath(); c.arc(-5, -0.5, 1.3, 0, Math.PI * 2); c.arc(5, -0.5, 1.3, 0, Math.PI * 2); c.fill();
      c.fillStyle = "rgba(255,130,165,0.55)";
      c.beginPath(); c.ellipse(-9, 5, 3, 1.8, 0, 0, Math.PI * 2); c.ellipse(9, 5, 3, 1.8, 0, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#2b2f3e"; c.beginPath(); c.ellipse(0, 3.5, 2.2, 1.4, 0, 0, Math.PI * 2); c.fill();
    },
    frog(c, t) {
      glow(c, 0, 0, 26, "rgba(110,231,183,0.22)");
      c.fillStyle = "#6ee7b7";
      c.beginPath(); c.arc(-9, -11, 6.5, 0, Math.PI * 2); c.arc(9, -11, 6.5, 0, Math.PI * 2); c.fill();
      c.beginPath(); c.ellipse(0, 2, 17, 13, 0, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#d1fae5"; c.beginPath(); c.ellipse(0, 7, 11, 6, 0, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#1f2436"; c.beginPath(); c.arc(-9, -11, 2.4, 0, Math.PI * 2); c.arc(9, -11, 2.4, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#fff"; c.beginPath(); c.arc(-9.8, -11.8, 0.9, 0, Math.PI * 2); c.arc(8.2, -11.8, 0.9, 0, Math.PI * 2); c.fill();
      c.fillStyle = "rgba(255,130,165,0.55)"; c.beginPath(); c.ellipse(-10, 2, 3.2, 1.8, 0, 0, Math.PI * 2); c.ellipse(10, 2, 3.2, 1.8, 0, 0, Math.PI * 2); c.fill();
      c.strokeStyle = "#1f2436"; c.lineWidth = 1.6; c.beginPath(); c.arc(0, 1, 4, 0.1 * Math.PI, 0.9 * Math.PI); c.stroke();
    },
    shiba(c, t) {
      glow(c, 0, 0, 26, "rgba(251,191,36,0.22)");
      c.fillStyle = "#f59e0b";
      c.beginPath(); c.moveTo(-14, -4); c.lineTo(-15, -19); c.lineTo(-4, -12); c.closePath(); c.fill();
      c.beginPath(); c.moveTo(14, -4); c.lineTo(15, -19); c.lineTo(4, -12); c.closePath(); c.fill();
      c.beginPath(); c.ellipse(0, 1, 17, 14, 0, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#fffbeb";
      c.beginPath(); c.ellipse(0, 6, 13, 8.5, 0, 0, Math.PI * 2); c.fill();
      c.beginPath(); c.arc(-5, -5, 2.2, 0, Math.PI * 2); c.arc(5, -5, 2.2, 0, Math.PI * 2); c.fill();
      face(c, 0, 2, 13, "cat", t);
    },
    duck(c, t) {
      glow(c, 0, 0, 24, "rgba(253,224,71,0.24)");
      c.fillStyle = "#fde047";
      c.beginPath(); c.ellipse(0, 3, 16, 13, 0, 0, Math.PI * 2); c.fill();
      c.beginPath(); c.arc(0, -11, 3.5, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#fb923c"; c.beginPath(); c.ellipse(0, 5, 5.5, 3, 0, 0, Math.PI * 2); c.fill();
      face(c, 0, 1, 12, "happy", t);
    },
    penguin(c, t) {
      glow(c, 0, 0, 26, "rgba(147,197,253,0.22)");
      c.fillStyle = "#475569"; c.beginPath(); c.ellipse(0, 2, 15, 16, 0, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#f8fafc"; c.beginPath(); c.ellipse(0, 5, 11, 11.5, 0, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#fbbf24"; c.beginPath(); c.moveTo(-4, 2); c.lineTo(4, 2); c.lineTo(0, 6); c.closePath(); c.fill();
      face(c, 0, 1, 12, "wink", t);
    },
    hamster(c, t) {
      glow(c, 0, 0, 26, "rgba(253,186,116,0.24)");
      c.fillStyle = "#fdba74";
      c.beginPath(); c.arc(-13, -10, 5, 0, Math.PI * 2); c.arc(13, -10, 5, 0, Math.PI * 2); c.fill();
      c.beginPath(); c.ellipse(0, 2, 18, 14, 0, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#fff7ed"; c.beginPath(); c.ellipse(0, 7, 13, 8, 0, 0, Math.PI * 2); c.fill();
      face(c, 0, 2, 14, "cat", t);
    },
    whale(c, t) {
      glow(c, 0, 0, 28, "rgba(96,165,250,0.24)");
      c.fillStyle = "#60a5fa";
      c.beginPath(); c.ellipse(-2, 3, 17, 12, 0, 0, Math.PI * 2); c.fill();
      c.beginPath(); c.moveTo(13, 2); c.quadraticCurveTo(22, -7, 20, -11); c.quadraticCurveTo(16, -4, 14, 6); c.fill();
      c.fillStyle = "#dbeafe"; c.beginPath(); c.ellipse(-4, 9, 11, 4.5, 0, 0, Math.PI * 2); c.fill();
      const sp = Math.abs(Math.sin(t * 2.5)) * 4;
      c.strokeStyle = "#93c5fd"; c.lineWidth = 1.8;
      c.beginPath(); c.moveTo(-4, -9); c.quadraticCurveTo(-8, -16 - sp, -12, -13); c.moveTo(-4, -9); c.quadraticCurveTo(0, -16 - sp, 4, -13); c.stroke();
      face(c, -6, 3, 10, "happy", t);
    },
    jellyfish(c, t) {
      glow(c, 0, 0, 28, "rgba(192,132,252,0.26)");
      c.strokeStyle = "rgba(216,180,254,0.85)"; c.lineWidth = 2; c.lineCap = "round";
      for (let i = -2; i <= 2; i++) {
        c.beginPath(); c.moveTo(i * 4.5, 3);
        c.quadraticCurveTo(i * 4.5 + Math.sin(t * 4 + i) * 4, 12, i * 4.5, 19); c.stroke();
      }
      c.fillStyle = "#c084fc";
      c.beginPath(); c.arc(0, 3, 14, Math.PI, 0); c.closePath(); c.fill();
      face(c, 0, -2, 10, "happy", t);
    },
    octopus(c, t) {
      glow(c, 0, 0, 26, "rgba(251,113,133,0.24)");
      c.fillStyle = "#fb7185";
      for (let i = -2; i <= 2; i++) {
        c.beginPath(); c.ellipse(i * 5.5, 10 + Math.sin(t * 4 + i) * 2, 3.5, 7, i * 0.15, 0, Math.PI * 2); c.fill();
      }
      c.beginPath(); c.arc(0, -1, 14, 0, Math.PI * 2); c.fill();
      face(c, 0, 0, 12, "o", t);
    },
    axolotl(c, t) {
      glow(c, 0, 0, 26, "rgba(249,168,212,0.25)");
      c.strokeStyle = "#f472b6"; c.lineWidth = 3; c.lineCap = "round";
      for (let s of [-1, 1]) {
        for (let a of [-0.4, 0, 0.4]) {
          c.beginPath(); c.moveTo(s * 14, 0); c.lineTo(s * 22, a * 16); c.stroke();
        }
      }
      c.fillStyle = "#fbcfe8"; c.beginPath(); c.ellipse(0, 1, 16, 12.5, 0, 0, Math.PI * 2); c.fill();
      face(c, 0, 2, 12, "happy", t);
    },
    butterfly(c, t) {
      glow(c, 0, 0, 24, "rgba(167,139,250,0.24)");
      const flap = 0.55 + Math.abs(Math.cos(t * 7)) * 0.45;
      c.save(); c.scale(flap, 1);
      c.fillStyle = "#a78bfa";
      c.beginPath(); c.ellipse(-10, -5, 11, 8, -0.35, 0, Math.PI * 2); c.ellipse(10, -5, 11, 8, 0.35, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#f472b6";
      c.beginPath(); c.ellipse(-8, 7, 8, 6.5, 0.3, 0, Math.PI * 2); c.ellipse(8, 7, 8, 6.5, -0.3, 0, Math.PI * 2); c.fill();
      c.restore();
      c.fillStyle = "#312e81"; rrect(c, -2, -10, 4, 20, 2); c.fill();
    },
    bee(c, t) {
      glow(c, 0, 0, 24, "rgba(250,204,21,0.24)");
      const w = Math.sin(t * 18) * 2;
      c.fillStyle = "rgba(224,242,254,0.85)";
      c.beginPath(); c.ellipse(-4, -12 + w, 6, 8, -0.3, 0, Math.PI * 2); c.ellipse(4, -12 - w, 6, 8, 0.3, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#facc15"; c.beginPath(); c.ellipse(0, 1, 15, 11, 0, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#1e293b"; rrect(c, -3, -9, 3.5, 20, 1.5); c.fill(); rrect(c, 4, -8, 3.5, 18, 1.5); c.fill();
      face(c, -7, 1, 8, "happy", t);
    },
    chick(c, t) {
      glow(c, 0, 0, 24, "rgba(254,240,138,0.24)");
      c.fillStyle = "#fef08a"; c.beginPath(); c.arc(0, 0, 14, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#f8fafc";
      c.beginPath(); c.moveTo(-14, 3); c.lineTo(-9, 8); c.lineTo(-4, 3); c.lineTo(0, 8); c.lineTo(5, 3); c.lineTo(10, 8); c.lineTo(14, 3);
      c.arc(0, 3, 14, 0, Math.PI); c.closePath(); c.fill();
      c.fillStyle = "#fb923c"; c.beginPath(); c.moveTo(-3, -1); c.lineTo(3, -1); c.lineTo(0, 3); c.closePath(); c.fill();
      face(c, 0, -3, 11, "happy", t);
    },
    owl(c, t) {
      glow(c, 0, 0, 26, "rgba(180,130,220,0.22)");
      c.fillStyle = "#a78bfa"; c.beginPath(); c.ellipse(0, 2, 15, 16, 0, 0, Math.PI * 2); c.fill();
      c.beginPath(); c.moveTo(-13, -8); c.lineTo(-14, -18); c.lineTo(-5, -12); c.closePath(); c.fill();
      c.beginPath(); c.moveTo(13, -8); c.lineTo(14, -18); c.lineTo(5, -12); c.closePath(); c.fill();
      c.fillStyle = "#ede9fe"; c.beginPath(); c.ellipse(0, 8, 10, 8, 0, 0, Math.PI * 2); c.fill();
      c.beginPath(); c.arc(-5.5, -2, 5.2, 0, Math.PI * 2); c.arc(5.5, -2, 5.2, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#1e1b4b"; c.beginPath(); c.arc(-5.5, -2, 2.2, 0, Math.PI * 2); c.arc(5.5, -2, 2.2, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#fbbf24"; c.beginPath(); c.moveTo(-2.5, 2); c.lineTo(2.5, 2); c.lineTo(0, 6); c.closePath(); c.fill();
    },
    fox(c, t) {
      glow(c, 0, 0, 26, "rgba(251,146,60,0.24)");
      c.fillStyle = "#f97316";
      c.beginPath(); c.moveTo(-14, -5); c.lineTo(-16, -21); c.lineTo(-3, -12); c.closePath(); c.fill();
      c.beginPath(); c.moveTo(14, -5); c.lineTo(16, -21); c.lineTo(3, -12); c.closePath(); c.fill();
      c.beginPath(); c.moveTo(-17, 1); c.quadraticCurveTo(0, -14, 17, 1); c.quadraticCurveTo(0, 18, -17, 1); c.fill();
      c.fillStyle = "#fff7ed";
      c.beginPath(); c.moveTo(-14, 3); c.quadraticCurveTo(-5, 1, 0, 12); c.quadraticCurveTo(5, 1, 14, 3); c.quadraticCurveTo(0, 17, -14, 3); c.fill();
      face(c, 0, 2, 12, "sleepy", t);
    },
    seal(c, t) {
      glow(c, 0, 0, 26, "rgba(226,232,240,0.22)");
      c.fillStyle = "#f1f5f9"; c.beginPath(); c.ellipse(0, 2, 18, 13, 0, 0, Math.PI * 2); c.fill();
      c.beginPath(); c.ellipse(-14, 10, 5, 3, -0.4, 0, Math.PI * 2); c.ellipse(14, 10, 5, 3, 0.4, 0, Math.PI * 2); c.fill();
      face(c, 0, 1, 13, "cat", t);
    },

    // 21–30: SWEET TREATS & CAFE
    boba(c, t) {
      glow(c, 0, 0, 26, "rgba(245,208,175,0.22)");
      c.fillStyle = "#f472b6"; rrect(c, -2.5, -24, 5, 14, 2); c.fill();
      c.fillStyle = "#f3d5b5";
      c.beginPath(); c.moveTo(-12, -10); c.lineTo(12, -10); c.lineTo(9, 16); c.lineTo(-9, 16); c.closePath(); c.fill();
      c.fillStyle = "#fff"; rrect(c, -13.5, -13, 27, 4, 2); c.fill();
      c.fillStyle = "#3b2314";
      for (let [px, py] of [[-5, 12], [0, 13], [5, 11], [-2.5, 8], [3, 8]]) {
        c.beginPath(); c.arc(px, py, 2.2, 0, Math.PI * 2); c.fill();
      }
      face(c, 0, -1, 10, "happy", t);
    },
    mochi(c, t) {
      glow(c, 0, 0, 26, "rgba(251,207,232,0.25)");
      const sq = 1 + Math.sin(t * 4) * 0.06;
      c.scale(sq, 1 / sq);
      c.fillStyle = "#fbcfe8"; c.beginPath(); c.ellipse(0, 6, 17, 11, 0, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#bbf7d0"; c.beginPath(); c.ellipse(0, -6, 11, 7.5, 0, 0, Math.PI * 2); c.fill();
      face(c, 0, 7, 11, "happy", t);
    },
    donut(c, t) {
      glow(c, 0, 0, 26, "rgba(244,114,182,0.24)");
      c.fillStyle = "#f3c18c"; c.beginPath(); c.arc(0, 0, 16, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#f472b6"; c.beginPath(); c.arc(0, -1, 14, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#0b111a"; c.beginPath(); c.arc(0, 0, 5.2, 0, Math.PI * 2); c.fill();
      const sp = [["#fef08a",-8,-6],["#93c5fd",8,-5],["#6ee7b7",-7,7],["#fff",7,7],["#c084fc",0,-10]];
      for (let [col, sx, sy] of sp) {
        c.fillStyle = col; rrect(c, sx - 2, sy - 1, 4, 2, 1); c.fill();
      }
    },
    cupcake(c, t) {
      glow(c, 0, 0, 26, "rgba(251,113,133,0.22)");
      c.fillStyle = "#fca5a5";
      c.beginPath(); c.moveTo(-12, 2); c.lineTo(12, 2); c.lineTo(9, 16); c.lineTo(-9, 16); c.closePath(); c.fill();
      c.fillStyle = "#fdf2f8";
      c.beginPath(); c.arc(-7, 0, 7, 0, Math.PI * 2); c.arc(7, 0, 7, 0, Math.PI * 2); c.arc(0, -6, 8.5, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#ef4444"; c.beginPath(); c.arc(0, -14, 4, 0, Math.PI * 2); c.fill();
      face(c, 0, 9, 9, "happy", t);
    },
    coffee(c, t) {
      glow(c, 0, 0, 26, "rgba(214,173,138,0.22)");
      c.strokeStyle = "#fde68a"; c.lineWidth = 3;
      c.beginPath(); c.arc(12, 2, 5.5, -Math.PI / 2, Math.PI / 2); c.stroke();
      c.fillStyle = "#fef3c7"; rrect(c, -13, -7, 25, 21, 7); c.fill();
      c.strokeStyle = "rgba(255,255,255,0.55)"; c.lineWidth = 1.6;
      for (let i of [-5, 2]) {
        const w = Math.sin(t * 3 + i) * 2.5;
        c.beginPath(); c.moveTo(i, -10); c.quadraticCurveTo(i + w, -16, i - w, -21); c.stroke();
      }
      face(c, -1, 4, 10, "sleepy", t);
    },
    ramen(c, t) {
      glow(c, 0, 0, 28, "rgba(248,113,113,0.22)");
      c.fillStyle = "#fde68a"; c.beginPath(); c.ellipse(0, -2, 15, 7, 0, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#ef4444"; c.beginPath(); c.arc(0, -2, 16, 0, Math.PI); c.closePath(); c.fill();
      c.fillStyle = "#fff"; c.beginPath(); c.arc(-5, -5, 4.5, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#fb923c"; c.beginPath(); c.arc(-5, -5, 2.2, 0, Math.PI * 2); c.fill();
      c.strokeStyle = "#d97706"; c.lineWidth = 2;
      c.beginPath(); c.moveTo(4, -5); c.lineTo(18, -17); c.moveTo(8, -3); c.lineTo(20, -13); c.stroke();
    },
    strawberry(c, t) {
      glow(c, 0, 0, 24, "rgba(251,113,133,0.25)");
      c.fillStyle = "#fb7185";
      c.beginPath(); c.moveTo(0, 16); c.bezierCurveTo(-17, 6, -15, -13, 0, -11); c.bezierCurveTo(15, -13, 17, 6, 0, 16); c.fill();
      c.fillStyle = "#4ade80";
      c.beginPath(); c.ellipse(-5, -11, 5, 2.5, -0.3, 0, Math.PI * 2); c.ellipse(5, -11, 5, 2.5, 0.3, 0, Math.PI * 2); c.fill();
      face(c, 0, 1, 10, "happy", t);
    },
    peach(c, t) {
      glow(c, 0, 0, 26, "rgba(253,164,175,0.25)");
      c.fillStyle = "#fda4af";
      c.beginPath(); c.arc(-6, 2, 11, 0, Math.PI * 2); c.arc(6, 2, 11, 0, Math.PI * 2); c.fill();
      c.beginPath(); c.moveTo(-14, 6); c.quadraticCurveTo(0, 19, 14, 6); c.fill();
      c.fillStyle = "#4ade80"; c.beginPath(); c.ellipse(6, -11, 6, 3, -0.5, 0, Math.PI * 2); c.fill();
      face(c, 0, 3, 11, "happy", t);
    },
    croissant(c, t) {
      glow(c, 0, 0, 24, "rgba(245,158,11,0.22)");
      c.fillStyle = "#f59e0b";
      c.beginPath(); c.ellipse(0, 0, 17, 10, 0, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#fbbf24";
      c.beginPath(); c.ellipse(0, -1, 11, 8, 0, 0, Math.PI * 2); c.fill();
      face(c, 0, 1, 9, "wink", t);
    },
    icecream(c, t) {
      glow(c, 0, 0, 26, "rgba(196,181,253,0.24)");
      c.fillStyle = "#f3c18c"; c.beginPath(); c.moveTo(-9, 1); c.lineTo(9, 1); c.lineTo(0, 19); c.closePath(); c.fill();
      c.fillStyle = "#c4b5fd"; c.beginPath(); c.arc(0, -4, 11, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#fbcfe8"; c.beginPath(); c.arc(0, -13, 8, 0, Math.PI * 2); c.fill();
      face(c, 0, -4, 9, "happy", t);
    },

    // 31–40: SKY, MAGIC & SPACE
    cloud(c, t) {
      glow(c, 0, 0, 30, "rgba(224,242,254,0.22)");
      c.fillStyle = "#e0f2fe";
      c.beginPath(); c.arc(-10, 3, 9, 0, Math.PI * 2); c.arc(10, 3, 9, 0, Math.PI * 2); c.arc(0, -3, 12, 0, Math.PI * 2); c.fill();
      rrect(c, -12, 2, 24, 10, 5); c.fill();
      face(c, 0, 2, 11, "sleepy", t);
    },
    moon(c, t) {
      glow(c, 0, 0, 28, "rgba(254,240,138,0.28)");
      c.fillStyle = "#fef08a";
      c.beginPath(); c.arc(0, 0, 15, 0.35, Math.PI * 1.65); c.quadraticCurveTo(-3, 0, 14, 5); c.fill();
      face(c, -5, 1, 8, "sleepy", t);
    },
    star(c, t) {
      glow(c, 0, 0, 26, "rgba(253,224,71,0.3)");
      const pulse = 1 + Math.sin(t * 4) * 0.08;
      c.scale(pulse, pulse);
      c.fillStyle = "#fde047";
      c.beginPath();
      for (let i = 0; i < 10; i++) {
        const r = i % 2 === 0 ? 16 : 8;
        const a = (i * Math.PI) / 5 - Math.PI / 2;
        if (i === 0) c.moveTo(Math.cos(a) * r, Math.sin(a) * r);
        else c.lineTo(Math.cos(a) * r, Math.sin(a) * r);
      }
      c.closePath(); c.fill();
      face(c, 0, 1, 9, "happy", t);
    },
    shootingStar(c, t) {
      const grad = c.createLinearGradient(-46, 0, 12, 0);
      grad.addColorStop(0, "rgba(254,240,138,0)");
      grad.addColorStop(1, "rgba(254,240,138,0.85)");
      c.strokeStyle = grad; c.lineWidth = 4; c.lineCap = "round";
      c.beginPath(); c.moveTo(-46, 0); c.lineTo(6, 0); c.stroke();
      c.fillStyle = "#fef08a";
      c.beginPath();
      for (let i = 0; i < 10; i++) {
        const r = i % 2 === 0 ? 10 : 4.5;
        const a = (i * Math.PI) / 5 + t * 2;
        if (i === 0) c.moveTo(6 + Math.cos(a) * r, Math.sin(a) * r);
        else c.lineTo(6 + Math.cos(a) * r, Math.sin(a) * r);
      }
      c.closePath(); c.fill();
    },
    planet(c, t) {
      glow(c, 0, 0, 28, "rgba(167,139,250,0.26)");
      c.fillStyle = "#a78bfa"; c.beginPath(); c.arc(0, 0, 13, 0, Math.PI * 2); c.fill();
      c.strokeStyle = "#fbcfe8"; c.lineWidth = 3.2;
      c.beginPath(); c.ellipse(0, 2, 22, 6, -0.3, 0, Math.PI * 2); c.stroke();
      face(c, 0, -1, 10, "happy", t);
    },
    ufo(c, t) {
      glow(c, 0, 0, 28, "rgba(52,211,153,0.25)");
      c.fillStyle = "rgba(110,231,183,0.22)";
      c.beginPath(); c.moveTo(-7, 6); c.lineTo(7, 6); c.lineTo(14, 22); c.lineTo(-14, 22); c.closePath(); c.fill();
      c.fillStyle = "#bae6fd"; c.beginPath(); c.arc(0, -2, 10, Math.PI, 0); c.fill();
      c.fillStyle = "#94a3b8"; c.beginPath(); c.ellipse(0, 1, 18, 6, 0, 0, Math.PI * 2); c.fill();
      for (let i of [-9, 0, 9]) {
        c.fillStyle = Math.sin(t * 6 + i) > 0 ? "#fde047" : "#f472b6";
        c.beginPath(); c.arc(i, 1, 2.1, 0, Math.PI * 2); c.fill();
      }
    },
    rocket(c, t) {
      glow(c, 0, 0, 26, "rgba(248,113,113,0.24)");
      const fl = 12 + Math.sin(t * 20) * 4;
      c.fillStyle = "#fb923c"; c.beginPath(); c.moveTo(-5, 11); c.lineTo(5, 11); c.lineTo(0, 11 + fl); c.closePath(); c.fill();
      c.fillStyle = "#f43f5e";
      c.beginPath(); c.moveTo(-10, 4); c.lineTo(-15, 13); c.lineTo(-6, 11); c.closePath(); c.fill();
      c.beginPath(); c.moveTo(10, 4); c.lineTo(15, 13); c.lineTo(6, 11); c.closePath(); c.fill();
      c.fillStyle = "#f8fafc"; c.beginPath(); c.ellipse(0, -1, 10, 15, 0, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#38bdf8"; c.beginPath(); c.arc(0, -4, 4.5, 0, Math.PI * 2); c.fill();
    },
    rainbow(c, t) {
      const cols = ["#fb7185", "#fbbf24", "#34d399", "#60a5fa", "#a78bfa"];
      cols.forEach((col, i) => {
        c.strokeStyle = col; c.lineWidth = 3;
        c.beginPath(); c.arc(0, 8, 18 - i * 2.8, Math.PI, 0); c.stroke();
      });
      c.fillStyle = "#f8fafc";
      c.beginPath(); c.arc(-14, 9, 5.5, 0, Math.PI * 2); c.arc(14, 9, 5.5, 0, Math.PI * 2); c.fill();
    },
    ghost(c, t) {
      glow(c, 0, 0, 28, "rgba(241,245,249,0.24)");
      c.fillStyle = "rgba(248,250,252,0.92)";
      c.beginPath(); c.arc(0, -3, 13, Math.PI, 0);
      c.lineTo(13, 13); c.quadraticCurveTo(8, 8, 4, 13); c.quadraticCurveTo(0, 8, -4, 13); c.quadraticCurveTo(-8, 8, -13, 13); c.closePath(); c.fill();
      face(c, 0, 0, 11, "o", t);
    },
    lantern(c, t) {
      const fl = 0.25 + Math.sin(t * 6) * 0.08;
      glow(c, 0, 0, 32, `rgba(251,146,60,${fl})`);
      c.fillStyle = "#fb923c"; rrect(c, -11, -14, 22, 26, 9); c.fill();
      c.fillStyle = "#fef08a"; rrect(c, -6, -9, 12, 16, 5); c.fill();
      c.fillStyle = "#78350f"; rrect(c, -7, -16, 14, 3, 1.5); c.fill(); rrect(c, -6, 12, 12, 3, 1.5); c.fill();
    },

    // 41–56: NATURE & WHIMSICAL TRINKETS
    sakura(c, t) {
      glow(c, 0, 0, 22, "rgba(249,168,212,0.24)");
      c.fillStyle = "#fbcfe8";
      for (let i = 0; i < 5; i++) {
        c.save(); c.rotate((i * Math.PI * 2) / 5);
        c.beginPath(); c.ellipse(0, -8, 5, 8, 0, 0, Math.PI * 2); c.fill(); c.restore();
      }
      c.fillStyle = "#f472b6"; c.beginPath(); c.arc(0, 0, 3.5, 0, Math.PI * 2); c.fill();
    },
    mushroom(c, t) {
      glow(c, 0, 0, 24, "rgba(248,113,113,0.22)");
      c.fillStyle = "#fef3c7"; rrect(c, -7, 1, 14, 14, 5); c.fill();
      c.fillStyle = "#f87171"; c.beginPath(); c.arc(0, 2, 15, Math.PI, 0); c.closePath(); c.fill();
      c.fillStyle = "#fff";
      c.beginPath(); c.arc(-6, -5, 2.8, 0, Math.PI * 2); c.arc(5, -6, 2.4, 0, Math.PI * 2); c.arc(0, -10, 2, 0, Math.PI * 2); c.fill();
      face(c, 0, 8, 8, "happy", t);
    },
    sprout(c, t) {
      glow(c, 0, 0, 22, "rgba(74,222,128,0.24)");
      c.strokeStyle = "#4ade80"; c.lineWidth = 3; c.lineCap = "round";
      c.beginPath(); c.moveTo(0, 14); c.quadraticCurveTo(0, 2, 0, -4); c.stroke();
      c.fillStyle = "#4ade80";
      c.beginPath(); c.ellipse(-8, -7, 8, 4.5, -0.45, 0, Math.PI * 2); c.ellipse(8, -7, 8, 4.5, 0.45, 0, Math.PI * 2); c.fill();
    },
    sunflower(c, t) {
      glow(c, 0, 0, 26, "rgba(250,204,21,0.26)");
      c.fillStyle = "#facc15";
      for (let i = 0; i < 10; i++) {
        c.save(); c.rotate((i * Math.PI * 2) / 10 + t * 0.2);
        c.beginPath(); c.ellipse(0, -11, 4, 7, 0, 0, Math.PI * 2); c.fill(); c.restore();
      }
      c.fillStyle = "#92400e"; c.beginPath(); c.arc(0, 0, 9.5, 0, Math.PI * 2); c.fill();
      face(c, 0, 0, 8, "happy", t);
    },
    cactus(c, t) {
      glow(c, 0, 0, 24, "rgba(52,211,153,0.22)");
      c.fillStyle = "#34d399";
      rrect(c, -8, -12, 16, 20, 8); c.fill();
      rrect(c, -15, -4, 8, 6, 3); c.fill(); rrect(c, 7, -6, 8, 6, 3); c.fill();
      c.fillStyle = "#f472b6"; c.beginPath(); c.arc(0, -13, 3.8, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#d97706"; c.beginPath(); c.moveTo(-10, 6); c.lineTo(10, 6); c.lineTo(8, 16); c.lineTo(-8, 16); c.closePath(); c.fill();
      face(c, 0, -2, 8, "happy", t);
    },
    clover(c, t) {
      glow(c, 0, 0, 22, "rgba(52,211,153,0.22)");
      c.fillStyle = "#34d399";
      for (let i = 0; i < 4; i++) {
        c.save(); c.rotate((i * Math.PI) / 2 + Math.PI / 4);
        c.beginPath(); c.arc(0, -7, 6.2, 0, Math.PI * 2); c.fill(); c.restore();
      }
      c.strokeStyle = "#10b981"; c.lineWidth = 2.4;
      c.beginPath(); c.moveTo(0, 4); c.quadraticCurveTo(3, 12, 7, 16); c.stroke();
    },
    snowflake(c, t) {
      c.strokeStyle = "#bae6fd"; c.lineWidth = 2; c.lineCap = "round";
      c.rotate(t * 0.4);
      for (let i = 0; i < 6; i++) {
        c.save(); c.rotate((i * Math.PI) / 3);
        c.beginPath(); c.moveTo(0, 0); c.lineTo(0, -14);
        c.moveTo(0, -8); c.lineTo(-4, -11); c.moveTo(0, -8); c.lineTo(4, -11); c.stroke(); c.restore();
      }
    },
    raindrop(c, t) {
      glow(c, 0, 0, 22, "rgba(56,189,248,0.24)");
      c.fillStyle = "#7dd3fc";
      c.beginPath(); c.moveTo(0, -15); c.bezierCurveTo(14, 0, 13, 14, 0, 14); c.bezierCurveTo(-13, 14, -14, 0, 0, -15); c.fill();
      face(c, 0, 4, 9, "happy", t);
    },
    umbrella(c, t) {
      c.strokeStyle = "#e2e8f0"; c.lineWidth = 2.2;
      c.beginPath(); c.moveTo(0, -2); c.lineTo(0, 13); c.arc(-3, 13, 3, 0, Math.PI); c.stroke();
      c.fillStyle = "#f472b6"; c.beginPath(); c.arc(0, 0, 15, Math.PI, 0); c.closePath(); c.fill();
      c.fillStyle = "#fbcfe8"; c.beginPath(); c.ellipse(0, -6, 6, 8, 0, Math.PI, 0); c.fill();
    },
    heart(c, t) {
      const s = 1 + Math.sin(t * 4.5) * 0.09;
      c.scale(s, s);
      glow(c, 0, 0, 24, "rgba(244,114,182,0.28)");
      c.fillStyle = "#f472b6";
      c.beginPath(); c.moveTo(0, 12);
      c.bezierCurveTo(-18, 1, -15, -15, 0, -5);
      c.bezierCurveTo(15, -15, 18, 1, 0, 12); c.fill();
    },
    paperPlane(c, t) {
      glow(c, 0, 0, 22, "rgba(186,230,253,0.22)");
      c.fillStyle = "#f1f5f9";
      c.beginPath(); c.moveTo(16, -2); c.lineTo(-14, -10); c.lineTo(-7, 2); c.closePath(); c.fill();
      c.fillStyle = "#cbd5e1";
      c.beginPath(); c.moveTo(16, -2); c.lineTo(-7, 2); c.lineTo(-4, 11); c.closePath(); c.fill();
    },
    crane(c, t) {
      const w = Math.sin(t * 5) * 5;
      c.fillStyle = "#fbcfe8";
      c.beginPath(); c.moveTo(-15, 2); c.lineTo(0, -4); c.lineTo(16, -6); c.lineTo(4, 6); c.closePath(); c.fill();
      c.fillStyle = "#f472b6";
      c.beginPath(); c.moveTo(-5, 0); c.lineTo(2, -16 + w); c.lineTo(8, 2); c.closePath(); c.fill();
    },
    paperBoat(c, t) {
      c.fillStyle = "#e0f2fe";
      c.beginPath(); c.moveTo(-16, 2); c.lineTo(16, 2); c.lineTo(10, 11); c.lineTo(-10, 11); c.closePath(); c.fill();
      c.fillStyle = "#bae6fd";
      c.beginPath(); c.moveTo(-9, 2); c.lineTo(0, -13); c.lineTo(9, 2); c.closePath(); c.fill();
    },
    balloon(c, t) {
      glow(c, 0, -4, 26, "rgba(251,146,60,0.22)");
      c.fillStyle = "#fb7185"; c.beginPath(); c.arc(0, -5, 12, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#fde047"; c.beginPath(); c.ellipse(0, -5, 5.5, 12, 0, 0, Math.PI * 2); c.fill();
      c.strokeStyle = "#cbd5e1"; c.lineWidth = 1.2;
      c.beginPath(); c.moveTo(-5, 6); c.lineTo(-3, 12); c.moveTo(5, 6); c.lineTo(3, 12); c.stroke();
      c.fillStyle = "#b45309"; rrect(c, -4.5, 11, 9, 6, 2); c.fill();
    },
    musicNote(c, t) {
      glow(c, 0, 0, 22, "rgba(167,139,250,0.26)");
      c.fillStyle = "#c084fc"; c.strokeStyle = "#c084fc"; c.lineWidth = 3;
      c.beginPath(); c.ellipse(-6, 9, 5.5, 4, -0.3, 0, Math.PI * 2); c.fill();
      c.beginPath(); c.ellipse(8, 6, 5.5, 4, -0.3, 0, Math.PI * 2); c.fill();
      c.beginPath(); c.moveTo(-1, 8); c.lineTo(-1, -11); c.lineTo(13, -14); c.lineTo(13, 5); c.stroke();
    },
    crown(c, t) {
      glow(c, 0, 0, 24, "rgba(251,191,36,0.28)");
      c.fillStyle = "#fbbf24";
      c.beginPath(); c.moveTo(-14, 9); c.lineTo(-15, -7); c.lineTo(-6, 1); c.lineTo(0, -11); c.lineTo(6, 1); c.lineTo(15, -7); c.lineTo(14, 9); c.closePath(); c.fill();
      c.fillStyle = "#f43f5e"; c.beginPath(); c.arc(0, 3, 2.5, 0, Math.PI * 2); c.fill();
      c.fillStyle = "#38bdf8"; c.beginPath(); c.arc(-8, 4, 1.8, 0, Math.PI * 2); c.arc(8, 4, 1.8, 0, Math.PI * 2); c.fill();
    }
  };

  const ALL_KEYS = Object.keys(SPRITES); // 56 sprites

  function getActivePool() {
    return PACKS[pack] || ALL_KEYS;
  }

  function resize() {
    DPR = Math.min(window.devicePixelRatio || 1, 2);
    W = window.innerWidth;
    H = window.innerHeight;
    canvas.width = Math.floor(W * DPR);
    canvas.height = Math.floor(H * DPR);
    ctx.setTransform(DPR, 0, 0, DPR, 0, 0);
    initStars();
  }

  function initStars() {
    const count = Math.min(55, Math.floor((W * H) / 22000));
    stars = Array.from({ length: count }, () => ({
      x: Math.random() * W,
      y: Math.random() * H,
      r: 0.7 + Math.random() * 1.5,
      phase: Math.random() * Math.PI * 2,
      speed: 0.8 + Math.random() * 1.8
    }));
  }

  function spawnEntity(randomY = false) {
    const pool = getActivePool();
    const type = pool[Math.floor(Math.random() * pool.length)];
    const isStreak = type === "shootingStar" || type === "paperPlane" || type === "rocket";
    const isRise = type === "lantern" || type === "balloon" || type === "ghost" || type === "jellyfish";

    // Prefer left/right edges on widescreen so cute sprites frame the dashboard cleanly
    let x = Math.random() * W;
    if (W >= 960 && Math.random() < 0.65 && !isStreak) {
      x = Math.random() < 0.5 ? Math.random() * (W * 0.22) : W - Math.random() * (W * 0.22);
    }

    return {
      type,
      x: isStreak ? -40 : x,
      y: randomY ? Math.random() * H : (isRise ? H + 35 : (isStreak ? Math.random() * H * 0.75 : -35)),
      vx: isStreak ? (75 + Math.random() * 55) : ((Math.random() - 0.5) * 18),
      vy: isRise ? -(16 + Math.random() * 18) : (isStreak ? (12 + Math.random() * 18) : (10 + Math.random() * 16)),
      scale: 0.68 + Math.random() * 0.45,
      phase: Math.random() * Math.PI * 2,
      swayAmp: isStreak ? 0 : (10 + Math.random() * 18),
      swayFreq: 0.6 + Math.random() * 0.9,
      rotAmp: isStreak ? 0 : (0.08 + Math.random() * 0.14),
      age: randomY ? Math.random() * 14 : 0,
      life: isStreak ? 9 : (24 + Math.random() * 18)
    };
  }

  function targetCount() {
    if (mode === "off") return 0;
    const base = W < 640 ? 11 : 18;
    return mode === "subtle" ? Math.ceil(base * 0.55) : base;
  }

  function populate(forceReset = false) {
    if (forceReset) entities = [];
    const target = targetCount();
    while (entities.length < target) entities.push(spawnEntity(true));
    if (entities.length > target) entities.length = target;
  }

  function burstAt(x, y) {
    if (mode === "off") return;
    const colors = ["#f472b6", "#fde047", "#a78bfa", "#34d399", "#7dd3fc", "#fb923c"];
    for (let i = 0; i < 16; i++) {
      const a = (Math.PI * 2 * i) / 16 + Math.random() * 0.3;
      const spd = 45 + Math.random() * 95;
      bursts.push({
        x, y,
        vx: Math.cos(a) * spd,
        vy: Math.sin(a) * spd - 25,
        color: colors[i % colors.length],
        size: 3 + Math.random() * 3.5,
        heart: i % 3 === 0,
        age: 0,
        life: 0.75 + Math.random() * 0.35
      });
    }
  }

  function tick(ts) {
    requestAnimationFrame(tick);
    if (document.hidden) { lastTs = ts; return; }
    const dt = Math.min(0.05, lastTs ? (ts - lastTs) / 1000 : 0.016);
    lastTs = ts;
    const t = ts / 1000;

    ctx.clearRect(0, 0, W, H);
    if (mode === "off") return;

    const baseAlpha = mode === "subtle" ? 0.34 : 0.68;

    // 1. Soft twinkling ambient stars
    for (const s of stars) {
      const a = (0.12 + 0.32 * (0.5 + 0.5 * Math.sin(t * s.speed + s.phase))) * (mode === "subtle" ? 0.6 : 1);
      ctx.fillStyle = `rgba(226, 238, 255, ${a.toFixed(3)})`;
      ctx.beginPath(); ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2); ctx.fill();
    }

    // 2. Cute floating sprites
    for (let i = 0; i < entities.length; i++) {
      const e = entities[i];
      e.age += dt;
      e.x += e.vx * dt;
      e.y += e.vy * dt;

      const fadeIn = Math.min(1, e.age / 1.8);
      const fadeOut = Math.min(1, Math.max(0, (e.life - e.age) / 2.0));
      const alpha = fadeIn * fadeOut * baseAlpha;

      const out = e.age >= e.life || e.x > W + 70 || e.x < -70 || e.y > H + 70 || e.y < -70;
      if (out) {
        entities[i] = spawnEntity(false);
        continue;
      }

      const drawX = e.x + Math.sin(t * e.swayFreq + e.phase) * e.swayAmp;
      const drawY = e.y + Math.cos(t * e.swayFreq * 0.8 + e.phase) * 5;
      const rot = e.type === "shootingStar" || e.type === "paperPlane"
        ? Math.atan2(e.vy, e.vx)
        : Math.sin(t * e.swayFreq + e.phase) * e.rotAmp;

      ctx.save();
      ctx.globalAlpha = alpha;
      ctx.translate(drawX, drawY);
      ctx.rotate(rot);
      ctx.scale(e.scale, e.scale);
      SPRITES[e.type](ctx, t + e.phase);
      ctx.restore();
    }

    // 3. Interactive celebration bursts
    for (let i = bursts.length - 1; i >= 0; i--) {
      const b = bursts[i];
      b.age += dt;
      if (b.age >= b.life) { bursts.splice(i, 1); continue; }
      b.vy += 120 * dt;
      b.x += b.vx * dt;
      b.y += b.vy * dt;
      const a = 1 - b.age / b.life;
      ctx.save();
      ctx.globalAlpha = a;
      ctx.fillStyle = b.color;
      ctx.translate(b.x, b.y);
      if (b.heart) {
        ctx.beginPath(); ctx.moveTo(0, b.size);
        ctx.bezierCurveTo(-b.size * 1.4, 0, -b.size, -b.size, 0, -b.size * 0.3);
        ctx.bezierCurveTo(b.size, -b.size, b.size * 1.4, 0, 0, b.size); ctx.fill();
      } else {
        ctx.beginPath(); ctx.arc(0, 0, b.size * 0.7, 0, Math.PI * 2); ctx.fill();
      }
      ctx.restore();
    }
  }

  // Public API for DayDial UI
  window.CuteBg = {
    count: ALL_KEYS.length,
    getState: () => ({ mode, pack }),
    cycleMode() {
      mode = mode === "on" ? "subtle" : mode === "subtle" ? "off" : "on";
      localStorage.setItem("dd_bg_mode", mode);
      populate(false);
      return mode;
    },
    cyclePack() {
      const order = ["all", "critters", "cafe", "space", "nature"];
      pack = order[(order.indexOf(pack) + 1) % order.length];
      localStorage.setItem("dd_bg_pack", pack);
      if (mode === "off") { mode = "on"; localStorage.setItem("dd_bg_mode", mode); }
      populate(true);
      return pack;
    },
    shuffle() {
      if (mode === "off") { mode = "on"; localStorage.setItem("dd_bg_mode", mode); }
      populate(true);
    },
    burst: burstAt
  };

  window.addEventListener("resize", () => { resize(); populate(false); });
  resize();
  populate(true);
  requestAnimationFrame(tick);
})();