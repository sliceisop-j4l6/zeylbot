# Zeyl

> A rose & light-pink themed Discord music bot with an integrated real-time FastAPI web dashboard, built by **FerenX Development**.

![Zeyl Banner](assets/banner.png)

## Features

- Discord music bot built with Python and `discord.py` (Components V2 Rose / Light Pink theme)
- Integrated FastAPI web dashboard with real-time WebSocket playback sync
- Discord OAuth2 login and role-aware server controls
- Lavalink audio engine supporting YouTube, Spotify, Apple Music, and SoundCloud
- 24/7 voice channel persistence, autoplay, queue controls, and live VC status
- Auto-synced Rose / Light Pink Discord Application Emojis (`assets/emojis/` + `emojis.json`)
- Persistent Help Menu banner preview (`preview.html` → `assets/help_preview.png`) on every category switch
- Async SQLite storage (`zeyl.db`) and NoPrefix access management

## Project Structure

```text
Zeyl-main/
├── bot.py                     # Main bot entry point
├── .env.example               # Environment variable template
├── preview.html               # Rose / Light Pink Help Menu preview layout
├── emojis.json                # Rose / Light Pink application emoji manifest
├── requirements.txt           # Python dependencies
├── core/
│   ├── settings.py            # Centralized configuration & Rose/Light Pink theme tokens
│   ├── database.py            # Async SQLite layer (zeyl.db)
│   ├── emojis.py              # Rose / Light Pink emoji registry with reload()
│   └── formatting.py          # Shared Components V2 containers & formatters
├── modules/
│   ├── audio.py               # Lavalink music engine & NowPlaying controller
│   ├── general.py             # Help menu (with persistent preview image), stats, invite, support
│   ├── settings_mod.py        # 24/7 mode and server prefix management
│   ├── listeners.py           # Global mention & error listeners
│   ├── access.py              # Owner NoPrefix access management
│   ├── developer.py           # Owner diagnostics and hot-reload tools
│   └── tools.py               # Avatar, banner, userinfo, serverinfo commands
├── web/
│   ├── server.py              # FastAPI dashboard & WebSocket broadcaster
│   ├── discord_auth.py        # Discord OAuth2 authentication flow
│   ├── public/                # theme.css, logo.png, banner.png
│   └── views/                 # landing.html, servers.html, console.html
├── assets/
│   ├── logo.png               # Zeyl Rose / Light Pink logo
│   ├── banner.png             # Zeyl Rose / Light Pink banner
│   ├── help_preview.png       # Rendered preview.html image for Help Menu
│   └── emojis/                # Custom Rose / Light Pink PNG emoji pack
└── tools/
    └── sync_emojis.py         # Discord Application Emoji sync script
```

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Environment

Copy `.env.example` to `.env` and fill in your credentials:

```bash
cp .env.example .env
```

### 3. Run Zeyl

```bash
python bot.py
```

On startup, Zeyl initializes `zeyl.db`, syncs its Rose / Light Pink application emojis from `emojis.json`, loads all extensions in `modules/`, connects to Lavalink, and boots the web dashboard (when `DASHBOARD_ENABLED=true`).

## Support

Need help or want to join the community?

- Support Server: **https://dsc.gg/vestrlbot**
- Orignal bot source credits to their respective owners
## Credits

- **Project:** Zeyl
- **Author:** `holdsworld (v e x o)`
- **Organization:** **FerenX Development**
- **GitHub:** https://github.com/sliceisop-j4l6

© 2026 FerenX Development. All rights reserved.
