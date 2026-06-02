import tempfile
import nextcord

from nextcord import Interaction, SlashOption, Member
from nextcord.ext import commands, application_checks

from intelxapi import intelx as IntelXAPI
from src.config import settings

INTELX_EMOJI = "<:intelx:1511445875296043179>"

LOADING_MESSAGE = "This is being processed and should be ready in ~2 minutes."

FILE_NOT_FOUND_MESSAGE = ":x: File not found"
WRONG_CHANNEL_MESSAGE = f":x: This command can only be used in <#{settings.intelx_channel_id}>."

HOW_TO_OBTAIN_DID_MESSAGE = "Perform a search for the target URL. Select any result from the list provided and copy the unique code that appears after the did= parameter in the URL."

WHITELISTED_CHANNELS = [settings.intelx_channel_id]

def in_whitelisted_channel(interaction: nextcord.Interaction):
    if interaction.channel.id not in WHITELISTED_CHANNELS:
        raise commands.CheckFailure(WRONG_CHANNEL_MESSAGE)
    return True

class ObtainDIDView(nextcord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @nextcord.ui.button(label="How to Obtain an Intelx ID (DID)", style=nextcord.ButtonStyle.secondary)
    async def obtain_did_help(self, button: nextcord.ui.Button, interaction: Interaction):
        await interaction.response.send_message(
            HOW_TO_OBTAIN_DID_MESSAGE,
            ephemeral=True,
        )

class Intelx(commands.Cog):
    def __init__(self, bot: commands.Bot) -> None:
        self.bot = bot
        self.free_key = IntelXAPI(
            api_key=settings.intelx_free_key,
            base_url="https://free.intelx.io"
        )
        self.research_key = IntelXAPI(settings.intelx_research_key)

    async def log_message(self, interaction: Interaction, uuid: str, filename: str, filepath: str):
        log_channel = self.bot.get_channel(settings.log_channel_id)

        embed = nextcord.Embed(
            title="File Downloaded",
            color=nextcord.Color.blurple(),
            timestamp=nextcord.utils.utcnow(),
        )
        embed.set_author(
            name=str(interaction.user),
            icon_url=interaction.user.display_avatar.url,
        )
        embed.add_field(name="User", value=interaction.user.mention, inline=True)
        embed.add_field(name="DID", value=f"`{uuid}`", inline=True)
        embed.add_field(name="Filename", value=filename, inline=True)

        log_file = nextcord.File(filepath, filename=filename)
        await log_channel.send(embed=embed, file=log_file)

    @nextcord.slash_command(name="balance", description="Check credits")
    @commands.is_owner()
    async def balance(self, interaction: Interaction):
        await interaction.response.defer(ephemeral=True)

    @nextcord.slash_command(
        name="how_to_obtain_did",
        description="How to Obtain an Intelx ID (DID)",
    )
    async def how_to_obtain_did(
        self,
        interaction: Interaction,
        mention: Member = SlashOption(
            name='mention',
            description='User to mention',
            required=False
        )
    ):
        notices = []

        if mention:
            notices.append(f"_suggestion for:_ {mention.mention}")

        notices.append(f"{INTELX_EMOJI} [**__Intelligence X__**](https://intelx.io/)")
        notices.append(HOW_TO_OBTAIN_DID_MESSAGE)

        await interaction.send(
            content="\n".join(notices),
            ephemeral=not mention,
            suppress_embeds=True
        )

    @nextcord.slash_command(
        name="download",
        description="Download a file by using Intelx ID (DID)"
    )
    @application_checks.check(in_whitelisted_channel)
    async def download(
        self,
        interaction: Interaction,
        uuid: str = SlashOption(
            name='did',
            description='DID of the file to download',
        ),
    ):
        await interaction.response.send_message(
            content=LOADING_MESSAGE, 
            ephemeral=True
        )

        search_id = self.free_key.INTEL_SEARCH(uuid)
        search_results = self.free_key.INTEL_SEARCH_RESULT(search_id, 1000)
        
        records = search_results.get("records", [])

        if not records:
            await interaction.edit_original_message(
                content=FILE_NOT_FOUND_MESSAGE,
                view=ObtainDIDView(),
            )
            return

        metadata = records[0]

        with tempfile.NamedTemporaryFile(mode="wb", delete_on_close=False) as temp:
            self.research_key.FILE_READ(
                id=uuid,
                type=metadata["type"],
                bucket=metadata["bucket"],
                filename=temp.name
            )

            temp.close()
            user_file = nextcord.File(temp.name, filename=metadata["name"])

            await interaction.edit_original_message(
                content="", 
                embed=None, 
                file=user_file
            )
            await self.log_message(interaction, uuid, metadata["name"], temp.name)
        
def setup(bot: commands.Bot):
    bot.add_cog(Intelx(bot))
