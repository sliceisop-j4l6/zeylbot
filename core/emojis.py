"""
/**
 * Project: Zeyl
 * Author: holdsworld (v e x o)
 * Organization: FerenX Development
 * GitHub: https://github.com/sliceisop-j4l6
 * License: Custom
 *
 * © 2026 FerenX Development. All rights reserved.
 */
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UPLOADED_FILE = ROOT / "emojis.uploaded.json"

# ═══════════════════════════════════════════════════════════════════════
#  Zeyl Rose / Light Pink Emoji Registry
#  Automatically uses uploaded Rose/Light-Pink Discord Application Emojis
#  from emojis.uploaded.json when synced via tools/sync_emojis.py, and
#  falls back gracefully to rose/light-pink themed defaults.
# ═══════════════════════════════════════════════════════════════════════

_DEFAULTS = {
    # ── Status ──
    "SUCCESS": "🌸",
    "ERROR": "🥀",
    "INFO": "🩷",
    "LOADING": "✨",

    # ── Music ──
    "MUSIC": "🎵",
    "PLAYING": "🎶",
    "HEART": "🩷",

    # ── NowPlaying Controller Buttons ──
    "BTN_PAUSE": "⏸️",
    "BTN_RESUME": "▶️",
    "BTN_SKIP": "⏭️",
    "BTN_STOP": "⏹️",
    "BTN_LOOP": "🔁",
    "BTN_AUTOPLAY": "♾️",

    # ── Platform ──
    "SPOTIFY": "🎧",
    "YOUTUBE": "▶️",
    "APPLE_MUSIC": "🎵",
    "SOUNDCLOUD": "🔊",

    # ── UI ──
    "DOT": "🌷",
    "ARROW": "›",

    # ── Categories ──
    "CAT_MUSIC": "🎵",
    "CAT_CONFIG": "🎀",
    "CAT_INFO": "🩷",
    "CAT_UTILITY": "✨",

    # ── Branding ──
    "ZEYL": "🌸",

    # ── Stats ──
    "LATENCY": "✨",
    "UPTIME": "🌸",

    # ── Voice Channel Status ──
    "MYMUSIC": "🎶",
    "WAITING": "🩷",

    # ── NoPrefix / Developer ──
    "CROWN": "👑",
    "DEV": "🎀",
    "PLAN": "📋",
    "CLOCK": "🕒",
    "USER_ICO": "👤",
    "LIST_ICO": "📃",
    "ADD": "➕",
    "REMOVE": "➖",
    "CHECK_ICO": "🌸",
    "GIFT": "🎀",
    "LOCK": "🔒",
    "UNLOCK": "🔓",
    "RELOAD": "🔄",
    "SHUTDOWN": "🥀",
    "TERMINAL": "💻",
    "RAM": "🧠",
    "DB_ICO": "🗄️",
    "CAT_OWNER": "🛡️",
}


def reload() -> None:
    """Reload emoji attributes from emojis.uploaded.json with rose/light-pink fallbacks."""
    uploaded = {}
    if UPLOADED_FILE.exists():
        try:
            uploaded = json.loads(UPLOADED_FILE.read_text(encoding="utf-8"))
        except Exception:
            uploaded = {}

    ns = globals()
    for key, fallback in _DEFAULTS.items():
        entry = uploaded.get(key)
        if isinstance(entry, dict) and entry.get("id") and entry.get("name"):
            prefix = "a" if entry.get("animated") else ""
            ns[key] = f"<{prefix}:{entry['name']}:{entry['id']}>"
        else:
            ns[key] = fallback

    # Compatibility alias
    ns["ROSE"] = ns["ZEYL"]


reload()

"""
/**
 * Project: Zeyl
 * Author: holdsworld (v e x o)
 * Organization: FerenX Development
 * GitHub: https://github.com/sliceisop-j4l6
 * License: Custom
 *
 * © 2026 FerenX Development. All rights reserved.
 */
"""
