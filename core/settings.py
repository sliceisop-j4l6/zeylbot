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

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

ROOT_DIR = Path(__file__).resolve().parent.parent


def _parse_owner_ids() -> list[int]:
    raw = os.getenv("OWNER_IDS", "").strip()
    if not raw:
        return [1492423585875099719]
    ids = []
    for part in raw.split(","):
        part = part.strip()
        if part.isdigit():
            ids.append(int(part))
    return ids or [1492423585875099719]


def _build_lavalink_nodes() -> list[dict]:
    nodes = []
    custom_host = os.getenv("LAVALINK_HOST", "").strip()
    if custom_host:
        nodes.append({
            "host": custom_host,
            "port": int(os.getenv("LAVALINK_PORT", "2333")),
            "password": os.getenv("LAVALINK_PASSWORD", "youshallnotpass"),
            "region": os.getenv("LAVALINK_REGION", "us"),
            "name": os.getenv("LAVALINK_NAME", "primary"),
            "ssl": os.getenv("LAVALINK_SSL", "false").lower() == "true",
        })

    nodes.extend([
        {
            "host": "lavalinkv4.serenetia.com",
            "port": 443,
            "password": "https://dsc.gg/ajidevserver",
            "region": "us",
            "name": "ajie",
            "ssl": True,
        },
        {
            "host": "lavalink.jirayu.net",
            "port": 13592,
            "password": "youshallnotpass",
            "region": "us",
            "name": "jirayu",
            "ssl": False,
        },
    ])
    return nodes


class Config:
    TOKEN = os.getenv("BOT_TOKEN")
    DEFAULT_PREFIX = os.getenv("DEFAULT_PREFIX", ">")
    OWNER_IDS = _parse_owner_ids()
    DATABASE_PATH = os.getenv("DATABASE_PATH", "zeyl.db")

    # ── Lavalink Nodes ──
    LAVALINK_NODES = _build_lavalink_nodes()

    # ── Rose / Light Pink Theme (Components V2) ──
    ACCENT_COLOR = 0xF48FB1       # Soft Rose / Light Pink (#F48FB1)
    THEME_PRIMARY = 0xF472B6      # Rose Pink (#F472B6)
    THEME_LIGHT = 0xFBCFE8        # Light Pink (#FBCFE8)
    THEME_BLUSH = 0xFDA4AF        # Blush Rose (#FDA4AF)

    # ── Bot Info & Branding ──
    BOT_NAME = "Zeyl"
    TAGLINE = "Your music, my vibe."
    CREDITS = "FerenX Development"
    AUTHOR = "holdsworld (v e x o)"
    GITHUB_URL = "https://github.com/sliceisop-j4l6"
    SUPPORT_SERVER = os.getenv("SUPPORT_SERVER", "https://dsc.gg/vestrlbot")
    WEBSITE = os.getenv("WEBSITE_URL") or None

    # ── Visual Assets ──
    LOGO_PATH = ROOT_DIR / "assets" / "logo.png"
    BANNER_PATH = ROOT_DIR / "assets" / "banner.png"
    HELP_PREVIEW_PATH = ROOT_DIR / "assets" / "help_preview.png"
    PREVIEW_HTML_PATH = ROOT_DIR / "preview.html"

    # ── Dashboard ──
    DASHBOARD_ENABLED = os.getenv("DASHBOARD_ENABLED", "true").lower() == "true"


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
