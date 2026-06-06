import time

import nextcord
from nextcord.ext import commands

from cooldowns import CallableOnCooldown

from src.config import settings

intents = nextcord.Intents.default()
bot = commands.Bot(intents=intents)

@bot.event
async def on_ready():
    print(f'We have logged in as {bot.user}')

@bot.event
async def on_application_command_error(
  interaction: nextcord.Interaction, 
  error: nextcord.DiscordException
):
    error = getattr(error, "original", error)

    if isinstance(error, commands.CheckFailure):
        await interaction.response.send_message(error, ephemeral=True)

    if isinstance(error, CallableOnCooldown):
        await interaction.send(
            f":x: You are on cooldown. Try again <t:{int(time.time() + error.retry_after)}:R>.",
            ephemeral=True,
        )

def main():
    bot.load_extension('src.cogs.intelx')
    bot.run(settings.discord_token)
