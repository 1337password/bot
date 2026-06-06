import nextcord
from nextcord.ext import commands

from src.config import settings

_WHITELISTED_CHANNELS: frozenset[int] = frozenset({settings.intelx_channel_id})

def in_whitelisted_channel(interaction: nextcord.Interaction) -> bool:
    if interaction.channel.id not in _WHITELISTED_CHANNELS:
        raise commands.CheckFailure(
            f":x: This command can only be used in <#{settings.intelx_channel_id}>."
        )
    return True
