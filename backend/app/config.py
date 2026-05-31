from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import os

from dotenv import load_dotenv


load_dotenv()


@dataclass(frozen=True)
class Settings:
    backend_root: Path
    repo_root: Path
    data_dir: Path
    sqlite_path: Path
    vector_dir: Path
    groq_api_key: str
    groq_model: str
    allowed_origins: list[str]


def _split_csv(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


def _resolve_data_dir(backend_root: Path, repo_root: Path) -> Path:
    env_data_dir = os.getenv("DATA_DIR")
    if env_data_dir:
        return Path(env_data_dir).expanduser().resolve()

    candidates = [
        repo_root / "data",
        backend_root / "data",
    ]
    for candidate in candidates:
        if candidate.exists():
            return candidate

    fallback = backend_root / "data"
    fallback.mkdir(parents=True, exist_ok=True)
    return fallback


def get_settings() -> Settings:
    backend_root = Path(__file__).resolve().parents[1]
    repo_root = backend_root.parent

    data_dir = _resolve_data_dir(backend_root, repo_root)

    database_dir = Path(os.getenv("DATABASE_DIR", str(backend_root / "database"))).expanduser().resolve()
    vector_dir = Path(os.getenv("VECTOR_DIR", str(backend_root / "vector_store"))).expanduser().resolve()
    database_dir.mkdir(parents=True, exist_ok=True)
    vector_dir.mkdir(parents=True, exist_ok=True)

    allowed_origins = _split_csv(os.getenv("ALLOWED_ORIGINS", "http://localhost:3000"))

    return Settings(
        backend_root=backend_root,
        repo_root=repo_root,
        data_dir=data_dir,
        sqlite_path=database_dir / "tickets.db",
        vector_dir=vector_dir,
        groq_api_key=os.getenv("GROQ_API_KEY", ""),
        groq_model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
        allowed_origins=allowed_origins,
    )
