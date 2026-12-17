"""Carga local automatica; nunca representar ni registrar secretos."""
import os
from urllib.parse import quote
from dataclasses import dataclass, field
from pathlib import Path

from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parents[1]


def load_local_env() -> None:
    # En Render se usan exclusivamente las variables privadas del servicio.
    if os.getenv("RENDER") != "true" and os.getenv("APP_ENV", "development") == "development":
        load_dotenv(BACKEND_DIR / ".env", override=False, verbose=False)
        load_dotenv(BACKEND_DIR / ".env.database", override=False, verbose=False)
        password = os.getenv("DATABASE_PASSWORD", "")
        if password and not os.getenv("DATABASE_URL"):
            os.environ["DATABASE_URL"] = "postgresql://postgres.vinkbebxufofjmgpwggr:" + quote(password, safe="") + "@aws-2-us-east-1.pooler.supabase.com:5432/postgres?sslmode=require"


def positive_limit(name: str, default: int, maximum: int) -> int:
    try:
        value = int(os.getenv(name, str(default)))
        if not 1 <= value <= maximum:
            raise ValueError
        return value
    except ValueError:
        raise ValueError(f"Configuracion invalida: {name}") from None


@dataclass(frozen=True)
class Settings:
    google_api_key: str = field(repr=False)
    llm_model: str = "gemini-3.5-flash-lite"
    embedding_model: str = "gemini-embedding-001"
    user_requests_per_day: int = 5
    global_requests_per_day: int = 20
    global_requests_per_minute: int = 2
    max_input_chars: int = 4000
    max_output_tokens: int = 512

    @property
    def key_present(self) -> bool:
        return bool(self.google_api_key.strip())


def get_settings() -> Settings:
    load_local_env()
    llm = os.getenv("GEMINI_LLM_MODEL", "gemini-3.5-flash-lite")
    embedding = os.getenv("GEMINI_EMBEDDING_MODEL", "gemini-embedding-001")
    if llm != "gemini-3.5-flash-lite" or embedding != "gemini-embedding-001":
        raise ValueError("Modelo fuera de la lista gratuita revisada; requiere nueva verificacion.")
    return Settings(
        google_api_key=os.getenv("GOOGLE_API_KEY", ""),
        llm_model=llm,
        embedding_model=embedding,
        user_requests_per_day=positive_limit("USER_REQUESTS_PER_DAY", 5, 5),
        global_requests_per_day=positive_limit("GLOBAL_REQUESTS_PER_DAY", 20, 20),
        global_requests_per_minute=positive_limit("GLOBAL_REQUESTS_PER_MINUTE", 2, 2),
        max_input_chars=positive_limit("MAX_INPUT_CHARS", 4000, 4000),
        max_output_tokens=positive_limit("MAX_OUTPUT_TOKENS", 512, 512),
    )

