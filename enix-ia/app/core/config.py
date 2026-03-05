import os
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

load_dotenv()

class Settings(BaseSettings):
    APP_TITLE: str = "API Support Client ENIX SARL"
    VERSION: str = "9.0.0"

    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", 8000))

    MODEL_NAME: str = os.getenv("MODEL_NAME", "mistral")
    TEMPERATURE: float = float(os.getenv("TEMPERATURE", 0.3))

    HISTORY_WINDOW_SIZE: int = int(os.getenv("HISTORY_WINDOW_SIZE", 3))
    SEARCH_K: int = int(os.getenv("SEARCH_K", 3))
    FETCH_K: int = int(os.getenv("FETCH_K", 10))

    # Paths
    APP_DIR: str = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    PROJECT_ROOT: str = os.path.dirname(APP_DIR)
    DB_PATH: str = os.path.join(PROJECT_ROOT, "db")
    PERSONA_INITIAL_FILE: str = os.path.join(PROJECT_ROOT, "chloe_persona_initial.txt")
    PERSONA_FOLLOWUP_FILE: str = os.path.join(PROJECT_ROOT, "chloe_persona_followup.txt")
    STATIC_DIR: str = os.path.join(PROJECT_ROOT, "static")
    LOG_FILE: str = os.path.join(PROJECT_ROOT, "conversation_logs.jsonl")

settings = Settings()
