import os
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    GEMINI_API_KEY: str = ""
    OPENROUTER_API_KEY: str = ""
    OPENAI_BASE_URL: str = "https://openrouter.ai/api/v1"
    GROQ_API_KEY: str = ""
    FAST_MODEL: str = "llama-3.3-70b-versatile"
    SMART_MODEL: str = "llama-3.3-70b-versatile"
    
    OLOSTEP_API_KEY: str = ""
    TAVILY_API_KEY: str = ""
    SERPER_API_KEY: str = ""
    
    DATABASE_URL: str = "sqlite:///./research.db"
    ENVIRONMENT: str = "development"
    DEBUG: bool = False
    
    # Reflex App Settings
    APP_NAME: str = "AI Research Assistant"
    APP_PORT: int = 3000

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

# Initialize settings
settings = Settings()
