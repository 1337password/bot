import nextcord
from nextcord.ext import commands

from src.config import settings

class DiscordLogger:
    def __init__(self, bot: commands.Bot) -> None:
        self._bot = bot

    async def log_download(
        self, 
        interaction: nextcord.Interaction, 
        did: str, 
    ) -> None:
        channel = self._bot.get_channel(settings.log_channel_id)

        if channel is None:
            return

        embed = nextcord.Embed(
            description=did,
            color=nextcord.Color.green(),
            timestamp=nextcord.utils.utcnow(),
        )
        embed.set_footer(
            text=str(interaction.user),
            icon_url=interaction.user.display_avatar.url,
        )
        await channel.send(embed=embed)
