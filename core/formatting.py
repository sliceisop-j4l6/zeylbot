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

import discord
from discord import ui
from core.settings import Config
from core import emojis


def theme_colour() -> discord.Colour:
    """Return Zeyl's Rose / Light Pink accent colour."""
    return discord.Colour(Config.ACCENT_COLOR)


def make_text_container(text: str) -> ui.LayoutView:
    """Build a Rose / Light Pink Components V2 text container."""
    view = ui.LayoutView()
    container = ui.Container(accent_colour=theme_colour())
    container.add_item(ui.TextDisplay(text))
    view.add_item(container)
    return view


def format_time(ms: int) -> str:
    if not ms or ms <= 0:
        return "00:00"
    seconds = int(ms // 1000)
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60
    if hours > 0:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


def progress_bar(position: int, duration: int, length: int = 18) -> str:
    if duration <= 0:
        return "─" * length
    filled = int((position / duration) * length)
    filled = max(0, min(length, filled))
    return "─" * filled + "🌸" + "─" * max(0, length - filled - 1)


def get_source_emoji(uri: str) -> str:
    if not uri:
        return emojis.MUSIC
    u = uri.lower()
    if "spotify" in u:
        return emojis.SPOTIFY
    if "apple" in u:
        return emojis.APPLE_MUSIC
    if "soundcloud" in u:
        return emojis.SOUNDCLOUD
    if "youtube" in u or "youtu.be" in u:
        return emojis.YOUTUBE
    return emojis.MUSIC


def truncate(text: str, max_len: int = 40) -> str:
    if len(text) > max_len:
        return text[:max_len - 3] + "..."
    return text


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
