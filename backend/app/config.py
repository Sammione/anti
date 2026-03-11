from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    OPENAI_API_KEY: str
    ANTHROPIC_API_KEY: Optional[str] = None
    GOOGLE_API_KEY: Optional[str] = None
    GITHUB_TOKEN: str
    GITHUB_REPOSITORY: str  # e.g., "username/repo"
    WORKDIR: str = "./sandbox"
    DOCKER_IMAGE: str = "ai-dev-sandbox"
    LLM_MODEL: str = "gpt-4o"
    
    class Config:
        env_file = ".env"

settings = Settings()
