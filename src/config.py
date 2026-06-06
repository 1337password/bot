from pydantic import Field
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    discord_token: str

    intelx_free_key: str
    intelx_research_key: str
    intelx_channel_id: int

    log_channel_id: int

    class Config:
        env_file = '.env',

settings = Settings()