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
import random
import secrets
import asyncio
from pathlib import Path

from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.responses import RedirectResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from core.settings import Config
from web import discord_auth as oauth

BASE_DIR = Path(__file__).parent
DASHBOARD_PORT = int(os.getenv("DASHBOARD_PORT", "8080"))

templates = Jinja2Templates(directory=str(BASE_DIR / "views"))


def create_dashboard(bot) -> FastAPI:
    app = FastAPI(title="Zeyl Dashboard — FerenX Development", docs_url=None, redoc_url=None)
    app.mount("/static", StaticFiles(directory=str(BASE_DIR / "public")), name="static")

    app.state.ws_clients: dict[int, set[WebSocket]] = {}
    app.state.oauth_states: set[str] = set()
    app.state.guild_cache: dict[str, dict] = {}

    def get_session(request: Request) -> dict | None:
        token = request.cookies.get("zeyl_session")
        if not token:
            return None
        return oauth.read_session_token(token)

    def require_session(request: Request) -> dict:
        session = get_session(request)
        if not session:
            raise HTTPException(status_code=401, detail="Not logged in")
        return session

    async def member_permission_level(guild, user_id: int) -> str | None:
        member = guild.get_member(user_id)
        if member is None:
            try:
                member = await guild.fetch_member(user_id)
            except Exception:
                return None
        if guild.owner_id == user_id or user_id in bot.owner_ids:
            return "owner"
        if member.guild_permissions.manage_guild:
            return "manager"
        return "member"

    def _track_thumbnail(track) -> str | None:
        if not track:
            return None
        music_cog = bot.get_cog("Music")
        if music_cog and hasattr(music_cog, "_get_thumbnail"):
            try:
                thumb = music_cog._get_thumbnail(track)
                if thumb:
                    return thumb
            except Exception:
                pass
        artwork = getattr(track, "artwork_url", None)
        if artwork:
            return artwork
        try:
            source = (getattr(track, "source_name", "") or "").lower()
            uri = (track.uri or "").lower()
            if "youtube" in source or "youtube" in uri or "youtu.be" in uri:
                return f"https://img.youtube.com/vi/{track.identifier}/hqdefault.jpg"
        except Exception:
            pass
        return None

    def player_to_dict(guild_id: int) -> dict:
        lavalink = getattr(bot, "lavalink", None)
        if not lavalink:
            return {"connected": False}
        player = lavalink.player_manager.get(guild_id)
        if not player or not player.is_connected:
            return {"connected": False}

        music_cog = bot.get_cog("Music")
        current = player.current
        queue = []
        for i, track in enumerate(player.queue[:25]):
            queue.append({
                "index": i,
                "title": track.title,
                "author": track.author,
                "duration": track.duration,
                "uri": track.uri,
                "requester": track.requester,
                "thumbnail": _track_thumbnail(track),
            })

        return {
            "connected": True,
            "paused": player.paused,
            "volume": player.volume,
            "loop": bool(getattr(player, "loop", False)),
            "autoplay": bool(music_cog.autoplay_states.get(guild_id, False)) if music_cog else False,
            "position": player.position if current else 0,
            "current": {
                "title": current.title,
                "author": current.author,
                "duration": current.duration,
                "uri": current.uri,
                "requester": current.requester,
                "identifier": current.identifier,
                "thumbnail": _track_thumbnail(current),
            } if current else None,
            "queue": queue,
            "queue_length": len(player.queue),
        }

    async def broadcast_player_update(guild_id: int):
        clients = app.state.ws_clients.get(guild_id)
        if not clients:
            return
        payload = {"type": "player_update", "data": player_to_dict(guild_id)}
        dead = []
        for ws in clients:
            try:
                await ws.send_json(payload)
            except Exception:
                dead.append(ws)
        for ws in dead:
            clients.discard(ws)

    bot.dashboard_broadcast = broadcast_player_update

    # ── Auth routes ──────────────────────────────────────────────

    @app.get("/auth/login")
    async def auth_login():
        state = secrets.token_urlsafe(24)
        app.state.oauth_states.add(state)
        return RedirectResponse(oauth.build_authorize_url(state))

    @app.get("/auth/callback")
    async def auth_callback(request: Request, code: str = None, state: str = None, error: str = None):
        if error or not code:
            return RedirectResponse("/?error=login_failed")

        if state not in app.state.oauth_states:
            return RedirectResponse("/?error=invalid_state")
        app.state.oauth_states.discard(state)

        token_data = await oauth.exchange_code(code)
        if not token_data:
            return RedirectResponse("/?error=token_exchange_failed")

        user = await oauth.fetch_user(token_data["access_token"])
        if not user:
            return RedirectResponse("/?error=user_fetch_failed")

        session_token = oauth.create_session_token(user)
        guilds = await oauth.fetch_user_guilds(token_data["access_token"])
        app.state.guild_cache[user["id"]] = {
            "guild_ids": {g["id"] for g in guilds},
            "fetched_at": asyncio.get_event_loop().time(),
        }

        resp = RedirectResponse("/dashboard")
        resp.set_cookie(
            "zeyl_session", session_token,
            max_age=oauth.SESSION_MAX_AGE, httponly=True, samesite="lax"
        )
        return resp

    @app.get("/auth/logout")
    async def auth_logout():
        resp = RedirectResponse("/")
        resp.delete_cookie("zeyl_session")
        return resp

    # ── Page routes ──────────────────────────────────────────────

    @app.get("/", response_class=HTMLResponse)
    async def index(request: Request):
        session = get_session(request)
        invite_url = (
            f"https://discord.com/oauth2/authorize?client_id={bot.user.id}&permissions=8&scope=bot"
            if getattr(bot, "user", None)
            else Config.SUPPORT_SERVER
        )
        return templates.TemplateResponse("landing.html", {
            "request": request,
            "session": session,
            "bot_name": (getattr(bot, "user", None) and bot.user.name) or Config.BOT_NAME,
            "guild_count": len(bot.guilds),
            "support_url": Config.SUPPORT_SERVER,
            "invite_url": invite_url,
            "credits": Config.CREDITS,
        })

    @app.get("/dashboard", response_class=HTMLResponse)
    async def dashboard_home(request: Request):
        session = require_session(request)
        return templates.TemplateResponse("servers.html", {
            "request": request,
            "session": session,
            "avatar": oauth.avatar_url(session["id"], session.get("avatar")),
            "support_url": Config.SUPPORT_SERVER,
            "credits": Config.CREDITS,
        })

    @app.get("/dashboard/{guild_id}", response_class=HTMLResponse)
    async def dashboard_guild(request: Request, guild_id: int):
        session = require_session(request)
        guild = bot.get_guild(guild_id)
        if not guild:
            raise HTTPException(status_code=404, detail="Bot is not in that server")

        level = await member_permission_level(guild, int(session["id"]))
        if level is None:
            raise HTTPException(status_code=403, detail="You are not a member of that server")

        return templates.TemplateResponse("console.html", {
            "request": request,
            "session": session,
            "avatar": oauth.avatar_url(session["id"], session.get("avatar")),
            "guild": {
                "id": str(guild.id),
                "name": guild.name,
                "icon": guild.icon.url if guild.icon else None,
            },
            "permission_level": level,
            "support_url": Config.SUPPORT_SERVER,
            "credits": Config.CREDITS,
        })

    # ── JSON API ─────────────────────────────────────────────────

    @app.get("/api/me")
    async def api_me(request: Request):
        session = require_session(request)
        return {
            "id": session["id"],
            "username": session["username"],
            "avatar": oauth.avatar_url(session["id"], session.get("avatar")),
        }

    @app.get("/api/guilds")
    async def api_guilds(request: Request):
        session = require_session(request)
        user_id = int(session["id"])

        cache = app.state.guild_cache.get(session["id"])
        user_guild_ids = cache["guild_ids"] if cache else set()

        result = []
        for g in bot.guilds:
            if str(g.id) not in user_guild_ids:
                continue

            level = await member_permission_level(g, user_id)
            if level is None:
                continue

            lavalink = getattr(bot, "lavalink", None)
            player = lavalink.player_manager.get(g.id) if lavalink else None
            is_playing = bool(player and player.is_connected and player.current)
            result.append({
                "id": str(g.id),
                "name": g.name,
                "icon": g.icon.url if g.icon else None,
                "member_count": g.member_count,
                "permission_level": level,
                "is_playing": is_playing,
            })
        return {"guilds": result}

    @app.get("/api/guilds/{guild_id}/player")
    async def api_player_state(request: Request, guild_id: int):
        session = require_session(request)
        guild = bot.get_guild(guild_id)
        if not guild or await member_permission_level(guild, int(session["id"])) is None:
            raise HTTPException(status_code=403, detail="Forbidden")
        return player_to_dict(guild_id)

    @app.get("/api/guilds/{guild_id}/settings")
    async def api_get_settings(request: Request, guild_id: int):
        session = require_session(request)
        guild = bot.get_guild(guild_id)
        level = await member_permission_level(guild, int(session["id"])) if guild else None
        if level is None:
            raise HTTPException(status_code=403, detail="Forbidden")
        prefix = await bot.db.get_prefix(guild_id) or Config.DEFAULT_PREFIX
        twentyfourseven = await bot.db.get_247(guild_id)
        return {
            "prefix": prefix,
            "twentyfourseven": twentyfourseven,
            "can_edit": level in ("owner", "manager"),
        }

    @app.post("/api/guilds/{guild_id}/settings")
    async def api_set_settings(request: Request, guild_id: int):
        session = require_session(request)
        guild = bot.get_guild(guild_id)
        level = await member_permission_level(guild, int(session["id"])) if guild else None
        if level not in ("owner", "manager"):
            raise HTTPException(status_code=403, detail="Requires Manage Server permission")

        body = await request.json()
        if "prefix" in body:
            new_prefix = str(body["prefix"])[:5]
            if new_prefix:
                await bot.db.set_prefix(guild_id, new_prefix)
        if "twentyfourseven" in body:
            await bot.db.set_247(guild_id, bool(body["twentyfourseven"]))

        return {"ok": True}

    # ── Player control actions ──────────────────────────────────

    async def _require_player_control(request: Request, guild_id: int):
        session = require_session(request)
        guild = bot.get_guild(guild_id)
        if not guild:
            raise HTTPException(status_code=404, detail="Guild not found")
        level = await member_permission_level(guild, int(session["id"]))
        if level is None:
            raise HTTPException(status_code=403, detail="Forbidden")

        lavalink = getattr(bot, "lavalink", None)
        player = lavalink.player_manager.get(guild_id) if lavalink else None
        if not player or not player.is_connected:
            raise HTTPException(status_code=409, detail="Bot is not connected to a voice channel")

        if level == "member":
            member = guild.get_member(int(session["id"]))
            bot_vc = guild.voice_client
            in_same_vc = (
                member and member.voice and bot_vc
                and member.voice.channel and member.voice.channel.id == bot_vc.channel.id
            )
            if not in_same_vc:
                raise HTTPException(
                    status_code=403,
                    detail=f"Join the voice channel {Config.BOT_NAME} is in to control playback",
                )
        return player

    @app.post("/api/guilds/{guild_id}/pause")
    async def api_pause(request: Request, guild_id: int):
        player = await _require_player_control(request, guild_id)
        await player.set_pause(True)
        await broadcast_player_update(guild_id)
        return {"ok": True}

    @app.post("/api/guilds/{guild_id}/resume")
    async def api_resume(request: Request, guild_id: int):
        player = await _require_player_control(request, guild_id)
        await player.set_pause(False)
        await broadcast_player_update(guild_id)
        return {"ok": True}

    @app.post("/api/guilds/{guild_id}/skip")
    async def api_skip(request: Request, guild_id: int):
        player = await _require_player_control(request, guild_id)
        await player.skip()
        await broadcast_player_update(guild_id)
        return {"ok": True}

    @app.post("/api/guilds/{guild_id}/stop")
    async def api_stop(request: Request, guild_id: int):
        player = await _require_player_control(request, guild_id)
        player.queue.clear()
        await player.stop()
        await broadcast_player_update(guild_id)
        return {"ok": True}

    @app.post("/api/guilds/{guild_id}/volume")
    async def api_volume(request: Request, guild_id: int):
        player = await _require_player_control(request, guild_id)
        body = await request.json()
        vol = max(0, min(150, int(body.get("volume", 100))))
        await player.set_volume(vol)
        await broadcast_player_update(guild_id)
        return {"ok": True, "volume": vol}

    @app.post("/api/guilds/{guild_id}/loop")
    async def api_loop(request: Request, guild_id: int):
        player = await _require_player_control(request, guild_id)
        body = await request.json()
        player.loop = bool(body.get("loop", False))
        await broadcast_player_update(guild_id)
        return {"ok": True, "loop": player.loop}

    @app.post("/api/guilds/{guild_id}/shuffle")
    async def api_shuffle(request: Request, guild_id: int):
        player = await _require_player_control(request, guild_id)
        if player.queue:
            random.shuffle(player.queue)
        await broadcast_player_update(guild_id)
        return {"ok": True}

    @app.post("/api/guilds/{guild_id}/autoplay")
    async def api_autoplay(request: Request, guild_id: int):
        await _require_player_control(request, guild_id)
        music_cog = bot.get_cog("Music")
        if not music_cog:
            raise HTTPException(status_code=500, detail="Music system unavailable")
        body = await request.json()
        music_cog.autoplay_states[guild_id] = bool(body.get("autoplay", False))
        await broadcast_player_update(guild_id)
        return {"ok": True, "autoplay": music_cog.autoplay_states[guild_id]}

    @app.post("/api/guilds/{guild_id}/previous")
    async def api_previous(request: Request, guild_id: int):
        await _require_player_control(request, guild_id)
        music_cog = bot.get_cog("Music")
        if not music_cog:
            raise HTTPException(status_code=500, detail="Music system unavailable")
        ok = await music_cog.play_previous(guild_id)
        if not ok:
            raise HTTPException(status_code=409, detail="No previous track")
        await broadcast_player_update(guild_id)
        return {"ok": True}

    @app.post("/api/guilds/{guild_id}/replay")
    async def api_replay(request: Request, guild_id: int):
        player = await _require_player_control(request, guild_id)
        if not player.current:
            raise HTTPException(status_code=409, detail="Nothing is playing")
        await player.seek(0)
        await broadcast_player_update(guild_id)
        return {"ok": True}

    @app.post("/api/guilds/{guild_id}/queue/{index}/remove")
    async def api_queue_remove(request: Request, guild_id: int, index: int):
        player = await _require_player_control(request, guild_id)
        if 0 <= index < len(player.queue):
            player.queue.pop(index)
        await broadcast_player_update(guild_id)
        return {"ok": True}

    @app.post("/api/guilds/{guild_id}/play")
    async def api_play(request: Request, guild_id: int):
        session = require_session(request)
        guild = bot.get_guild(guild_id)
        if not guild:
            raise HTTPException(status_code=404, detail="Guild not found")
        if await member_permission_level(guild, int(session["id"])) is None:
            raise HTTPException(status_code=403, detail="Forbidden")

        member = guild.get_member(int(session["id"]))
        if not member or not member.voice or not member.voice.channel:
            raise HTTPException(status_code=400, detail="Join a voice channel in Discord first")

        body = await request.json()
        query = (body.get("query") or "").strip()
        if not query:
            raise HTTPException(status_code=400, detail="No search query given")

        music_cog = bot.get_cog("Music")
        if not music_cog:
            raise HTTPException(status_code=500, detail="Music system unavailable")

        ok, message = await music_cog.play_from_dashboard(guild, member, query)
        if not ok:
            raise HTTPException(status_code=400, detail=message)

        await broadcast_player_update(guild_id)
        return {"ok": True, "message": message}

    # ── WebSocket — live player sync ─────────────────────────────

    @app.websocket("/ws/{guild_id}")
    async def ws_player(websocket: WebSocket, guild_id: int):
        token = websocket.cookies.get("zeyl_session")
        session = oauth.read_session_token(token) if token else None
        if not session:
            await websocket.close(code=4001)
            return

        guild = bot.get_guild(guild_id)
        if not guild or await member_permission_level(guild, int(session["id"])) is None:
            await websocket.close(code=4003)
            return

        await websocket.accept()
        app.state.ws_clients.setdefault(guild_id, set()).add(websocket)

        try:
            await websocket.send_json({"type": "player_update", "data": player_to_dict(guild_id)})
            while True:
                await websocket.receive_text()
        except WebSocketDisconnect:
            pass
        finally:
            app.state.ws_clients.get(guild_id, set()).discard(websocket)

    return app


async def run_dashboard(bot):
    import uvicorn

    app = create_dashboard(bot)
    config = uvicorn.Config(app, host="0.0.0.0", port=DASHBOARD_PORT, log_level="warning")
    server = uvicorn.Server(config)
    bot.dashboard_server = server
    print(f"  🌸 Zeyl Dashboard starting on http://0.0.0.0:{DASHBOARD_PORT}")
    try:
        await server.startup()
        await server.main_loop()
    except asyncio.CancelledError:
        pass
    finally:
        await server.shutdown()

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
