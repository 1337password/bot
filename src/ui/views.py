import nextcord

HOW_TO_OBTAIN_DID_MESSAGE = (
    "Perform a search for the target URL. Select any result from the list provided "
    "and copy the unique code that appears after the did= parameter in the URL."
)

class ObtainDIDView(nextcord.ui.View):
    def __init__(self) -> None:
        super().__init__(timeout=None)

    @nextcord.ui.button(
        label="How to Obtain an Intelx ID (DID)",
        style=nextcord.ButtonStyle.secondary,
    )
    async def obtain_did_help(
        self, 
        button: nextcord.ui.Button, 
        interaction: nextcord.Interaction
    ) -> None:
        await interaction.response.send_message(HOW_TO_OBTAIN_DID_MESSAGE, ephemeral=True)
