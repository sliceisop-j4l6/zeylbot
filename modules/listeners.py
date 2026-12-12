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

from discord.ext import commands
from core.settings import Config
from core import emojis
from core.formatting import make_text_container


class Events(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_message(self, message):
        if message.author.bot or not message.guild:
            return
        if self.bot.user.mentioned_in(message) and not message.mention_everyone:
            if message.content.strip() in (f"<@{self.bot.user.id}>", f"<@!{self.bot.user.id}>"):
                prefix = await self.bot.db.get_prefix(message.guild.id) or Config.DEFAULT_PREFIX
                text = (
                    f"### {emojis.ZEYL} Hey {message.author.mention}!\n"
                    f"{emojis.DOT} My prefix is `{prefix}`\n"
                    f"{emojis.DOT} Type `{prefix}help` for commands.\n"
                    f"-# Powered by {Config.CREDITS}"
                )
                view = make_text_container(text)
                await message.reply(view=view)

    @commands.Cog.listener()
    async def on_command_error(self, ctx, error):
        if isinstance(error, commands.CommandNotFound):
            return
        if isinstance(error, commands.MissingPermissions):
            perms = ", ".join(f"`{p}`" for p in error.missing_permissions)
            view = make_text_container(f"{emojis.ERROR} You need {perms} permission(s).")
            return await ctx.reply(view=view)
        if isinstance(error, commands.BotMissingPermissions):
            perms = ", ".join(f"`{p}`" for p in error.missing_permissions)
            view = make_text_container(f"{emojis.ERROR} I need {perms} permission(s).")
            return await ctx.reply(view=view)
        if isinstance(error, commands.MissingRequiredArgument):
            text = (
                f"{emojis.ERROR} Missing argument: `{error.param.name}`\n"
                f"Usage: `{ctx.prefix}{ctx.command.qualified_name} {ctx.command.signature}`"
            )
            view = make_text_container(text)
            return await ctx.reply(view=view)
        if isinstance(error, commands.CommandOnCooldown):
            view = make_text_container(f"{emojis.INFO} Slow down! Try again in `{error.retry_after:.1f}s`.")
            return await ctx.reply(view=view)
        if isinstance(error, commands.NotOwner):
            view = make_text_container(f"{emojis.ERROR} Owner-only command.")
            return await ctx.reply(view=view)

        view = make_text_container(f"{emojis.ERROR} An error occurred:\n```py\n{str(error)[:500]}\n```")
        await ctx.reply(view=view)


async def setup(bot):
    await bot.add_cog(Events(bot))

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
