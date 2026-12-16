
import os
import logging
import asyncpg
import discord
from discord.ext import commands

import config


# =====================================
# LOGGING
# =====================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s: %(message)s"
)

log = logging.getLogger("fruity-bot")


# =====================================
# BOT CLASS
# =====================================

class FruityBot(commands.Bot):

    def __init__(self):
        intents = discord.Intents.default()
        intents.members = True

        super().__init__(
            command_prefix="!",
            intents=intents
        )

        self.db_pool = None

    async def setup_hook(self):

        database_url = os.getenv("DATABASE_URL")

        if not database_url:
            raise RuntimeError("DATABASE_URL is missing!")

        self.db_pool = await asyncpg.create_pool(
            database_url,
            ssl="require"
        )

        async with self.db_pool.acquire() as conn:
            await conn.execute("""
                CREATE TABLE IF NOT EXISTS member_joins (
                    id BIGSERIAL PRIMARY KEY,
                    guild_id BIGINT NOT NULL,
                    member_id BIGINT NOT NULL,
                    username TEXT NOT NULL,
                    joined_at TIMESTAMPTZ DEFAULT NOW()
                )
            """)

        log.info("PostgreSQL connected!")

    async def close(self):
        if self.db_pool:
            await self.db_pool.close()

        await super().close()


# =====================================
# INITIALIZE BOT
# =====================================

bot = FruityBot()


# =====================================
# BOT READY
# =====================================

@bot.event
async def on_ready():

    log.info(f"Logged in as {bot.user}")
    log.info("Fruity LLC Bot is online!")


# =====================================
# MEMBER JOIN EVENT
# =====================================

@bot.event
async def on_member_join(member: discord.Member):

    log.info(f"New member joined: {member}")

    # =================================
    # AUTOMATIC HUMAN ROLE
    # =================================

    if not member.bot:

        role = member.guild.get_role(
            config.HUMAN_ROLE_ID
        )

        if role:

            try:
                await member.add_roles(
                    role,
                    reason="Automatic human member role"
                )

                log.info(f"Human role assigned to {member}")

            except discord.Forbidden:
                log.error("Cannot assign human role. Check role hierarchy and permissions.")

            except discord.HTTPException:
                log.exception("Role assignment failed.")

        else:
            log.error("Human role ID was not found.")

    # =================================
    # POSTGRESQL JOIN LOGGING
    # =================================

    if bot.db_pool:

        try:
            async with bot.db_pool.acquire() as conn:

                await conn.execute(
                    """
                    INSERT INTO member_joins
                    (guild_id, member_id, username)
                    VALUES ($1, $2, $3)
                    """,
                    member.guild.id,
                    member.id,
                    str(member)
                )

        except Exception:
            log.exception("Could not save member join to PostgreSQL.")

    # =================================
    # FIND WELCOME CHANNEL
    # =================================

    channel = member.guild.get_channel(
        config.WELCOME_CHANNEL_ID
    )

    if channel is None:
        log.error("Welcome channel was not found!")
        return

    # =================================
    # CREATE DISCORD EMBED
    # =================================

    embed = discord.Embed(
        description=(
            f"{config.WAVE_EMOJI} **Welcome to Fruity LLC!**\n\n"

            f"We're so excited to have you join us, "
            f"make sure to check out all the essential "
            f"channels to get the full experience!\n\n"

            + "\n".join(
                f"{config.CHANNEL_EMOJI} <#{channel_id}>"
                for channel_id in config.WELCOME_CHANNEL_LINKS
            )

            + f"\n\nHope you enjoy your stay here "
            f"{config.HEART_EMOJI}"
        ),
        color=config.WELCOME_EMBED_COLOR
    )

    # MEMBER AVATAR
    embed.set_thumbnail(
        url=member.display_avatar.url
    )

    # WELCOME BANNER
    if config.WELCOME_BANNER_URL:

        embed.set_image(
            url=config.WELCOME_BANNER_URL
        )

    # EMBED FOOTER
    embed.set_footer(
        text="Fruity LLC • Enjoy your stay!"
    )

    # TIMESTAMP
    embed.timestamp = discord.utils.utcnow()

    # =================================
    # SEND PING + EMBED
    # =================================

    try:

        await channel.send(
            content=member.mention,
            embed=embed,
            allowed_mentions=discord.AllowedMentions(
                users=True,
                roles=False,
                everyone=False
            )
        )

        log.info(
            f"Welcome ping and embed successfully sent for {member}"
        )

    except discord.Forbidden:
        log.exception(
            "Missing permissions to send welcome message or embed."
        )

    except discord.HTTPException:
        log.exception(
            "Discord rejected the welcome message."
        )


# =====================================
# START BOT
# =====================================

if __name__ == "__main__":

    TOKEN = os.getenv("DISCORD_TOKEN")

    if not TOKEN:
        raise RuntimeError("DISCORD_TOKEN is missing!")

    bot.run(TOKEN)
