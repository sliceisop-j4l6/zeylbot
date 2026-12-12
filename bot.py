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

import asyncio
import pkgutil
import time
import discord
from discord.ext import commands

from core.settings import Config
from core.database import Database
from core import emojis


class ZeylBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.all()
        super().__init__(
            command_prefix=self._get_prefix,
            intents=intents,
            help_command=None,
            owner_ids=set(Config.OWNER_IDS),
            case_insensitive=True,
            strip_after_prefix=True,
        )
        self.db = Database()
        self.start_time = time.time()
        self.dashboard_broadcast = None
        self.dashboard_task = None

    async def _get_prefix(self, bot, message):
        if not message.guild:
            return commands.when_mentioned_or(Config.DEFAULT_PREFIX)(bot, message)
        prefix = await self.db.get_prefix(message.guild.id)
        base = prefix or Config.DEFAULT_PREFIX
        return commands.when_mentioned_or(base)(bot, message)

    async def setup_hook(self):
        await self.db.init()
        await self._autoload_emojis()
        await self._autoload_modules()

        if Config.DASHBOARD_ENABLED:
            from web.server import run_dashboard
            self.dashboard_task = self.loop.create_task(run_dashboard(self), name="zeyl-dashboard")

            def _on_dashboard_done(task: asyncio.Task):
                if task.cancelled():
                    return
                exc = task.exception()
                if exc is not None:
                    print(f"  ⚠ Dashboard task ended with an error: {exc!r}")

            self.dashboard_task.add_done_callback(_on_dashboard_done)

    async def close(self):
        if self.dashboard_task and not self.dashboard_task.done():
            self.dashboard_task.cancel()
            try:
                await self.dashboard_task
            except asyncio.CancelledError:
                pass
        await super().close()

    async def _autoload_emojis(self):
        try:
            from tools.sync_emojis import run_sync
            summary = await asyncio.wait_for(
                run_sync(token=Config.TOKEN, quiet=True, timeout=15.0),
                timeout=20.0,
            )
            if summary.get("uploaded"):
                emojis.reload()
                print(f"  ✔ Emoji sync: uploaded {summary['uploaded']} new rose-pink emoji(s)")
            else:
                print(f"  ✔ Emoji sync: up to date ({summary.get('skipped_existing', 0)} cached)")
        except Exception as e:
            print(f"  ⚠ Emoji sync skipped ({e}) — using cached/fallback emojis")

    async def _autoload_modules(self):
        import modules as modules_pkg

        module_names = sorted(
            name for _, name, is_pkg in pkgutil.iter_modules(modules_pkg.__path__)
            if not is_pkg and not name.startswith("_")
        )

        for mod in module_names:
            try:
                await self.load_extension(f"modules.{mod}")
                print(f"  ✔ Loaded module: {mod}")
            except Exception as e:
                print(f"  ✖ Failed module: {mod} -> {e}")

    async def on_ready(self):
        print(f"\n{'='*52}")
        print(f"  🌸 {self.user.name} ({Config.BOT_NAME}) is online")
        print(f"  Powered by {Config.CREDITS}")
        print(f"  Servers: {len(self.guilds)}")
        print(f"  Users: {sum(g.member_count or 0 for g in self.guilds)}")
        print(f"{'='*52}\n")

        await self.change_presence(
            activity=discord.Activity(
                type=discord.ActivityType.listening,
                name=f"{Config.DEFAULT_PREFIX}help · {Config.BOT_NAME}",
            ),
            status=discord.Status.dnd,
        )


async def main():
    bot = ZeylBot()
    async with bot:
        await bot.start(Config.TOKEN)


if __name__ == "__main__":
    asyncio.run(main())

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
