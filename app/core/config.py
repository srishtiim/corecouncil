import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Corporate AI Council"
    API_V1_STR: str = "/api/v1"
    
    # Vector Srore
    VECTOR_STORE_PATH: str = "vector_store.index"
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2" # Lightweight model for local use

    # Phase A Config
    DEV_MODE: bool = False
    MODEL_PATH: str = "models/mistral-7b-instruct-v0.2.Q4_K_M.gguf"

    class Config:
        case_sensitive = True

settings = Settings()
