import cooldowns
import nextcord

from nextcord import Interaction, Member, SlashOption
from nextcord.ext import application_checks, commands

from pathlib import Path

from intelxapi import intelx as IntelXAPI

from src.config import settings
from src.exceptions import IntelXFileNotFound, IntelXInvalidDID
from src.guards.channel import in_whitelisted_channel
from src.services.intelx import IntelXService
from src.services.logger import DiscordLogger
from src.ui.views import HOW_TO_OBTAIN_DID_MESSAGE, ObtainDIDView

_INTELX_EMOJI = "<:intelx:1511445875296043179>"

_LOADING_MESSAGE = "File is being processed and should be ready in ~2 minutes."
_INVALID_DID_MESSAGE = ":x: Invalid DID format. A DID must be a valid UUID."
_FILE_NOT_FOUND_MESSAGE = ":x: File not found"

class Intelx(commands.Cog):
    def __init__(
        self,
        bot: commands.Bot,
        intelx_service: IntelXService,
        logger: DiscordLogger,
    ) -> None:
        self.bot = bot
        self._service = intelx_service
        self._logger = logger

    @nextcord.slash_command(name="balance", description="Check credits")
    @commands.is_owner()
    async def balance(self, interaction: Interaction) -> None:
        await interaction.response.defer(ephemeral=True)

    @nextcord.slash_command(
        name="how_to_obtain_did",
        description="How to Obtain an Intelx ID (DID)",
    )
    async def how_to_obtain_did(
        self,
        interaction: Interaction,
        mention: Member = SlashOption(
            name="mention",
            description="User to mention",
            required=False,
        ),
    ) -> None:
        notice = []
        
        if mention:
            notice.append(f"_suggestion for:_ {mention.mention}")
        
        notice.append(f"{_INTELX_EMOJI} [**__Intelligence X__**](https://intelx.io/)")
        notice.append(HOW_TO_OBTAIN_DID_MESSAGE)

        await interaction.send(
            content="\n".join(notice),
            ephemeral=not mention,
            suppress_embeds=True,
        )

    @nextcord.slash_command(
        name="download",
        description="Download a file by using Intelx ID (DID)",
    )
    @application_checks.check(in_whitelisted_channel)
    @cooldowns.cooldown(
        limit=1, 
        time_period=300, 
        bucket=cooldowns.SlashBucket.author,
    )
    async def download(
        self,
        interaction: Interaction,
        did: str = SlashOption(
            name="did",
            description="DID of the file to download",
        ),
    ) -> None:
        try:
            metadata = self._service.resolve_metadata(did)
        except IntelXInvalidDID:
            await interaction.response.send_message(
                content=_INVALID_DID_MESSAGE,
                ephemeral=True,
                view=ObtainDIDView(),
            )
            return
        except IntelXFileNotFound:
            await interaction.response.send_message(
                content=_FILE_NOT_FOUND_MESSAGE,
                ephemeral=True,
                view=ObtainDIDView(),
            )
            return

        await interaction.response.send_message(
            content=_LOADING_MESSAGE,
            ephemeral=True,
        )
        filename = self._service.ensure_downloaded(metadata)

        await interaction.edit_original_message(
            content="",
            embed=None,
            file=nextcord.File(filename, filename=metadata.name),
        )
        await self._logger.log_download(interaction, did)

def setup(bot: commands.Bot) -> None:
    free_client = IntelXAPI(
        api_key=settings.intelx_free_key,
        base_url="https://free.intelx.io",
    )
    research_client = IntelXAPI(
        api_key=settings.intelx_research_key,
        base_url="https://2.intelx.io"
    )
    intelx_service = IntelXService(
        free_client, 
        research_client, 
        cache_dir=Path(".cache")
    )
    logger = DiscordLogger(bot)

    bot.add_cog(Intelx(bot, intelx_service, logger))
