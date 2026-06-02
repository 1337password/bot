from pydantic import Field
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    discord_token: str = Field(..., alias="DISCORD_TOKEN")

    intelx_free_key: str = Field(..., alias="INTELX_FREE_KEY")
    intelx_research_key: str = Field(..., alias="INTELX_RESEARCH_KEY")

    log_channel_id: int = Field(..., alias="LOG_CHANNEL_ID")
    intelx_channel_id: int = Field(..., alias="INTELX_CHANNEL_ID")

    class Config:
        env_file = '.env',

settings = Settings()