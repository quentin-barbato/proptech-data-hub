import os
from pathlib import Path

from dotenv import dotenv_values

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"


def postgres_config(env_file: Path = ENV_FILE) -> dict[str, str | int]:
    """Return psycopg connection arguments, preferring exported variables."""
    config = dotenv_values(env_file) | dict(os.environ)
    required = (
        "POSTGRES_HOST",
        "POSTGRES_PORT",
        "POSTGRES_DB",
        "POSTGRES_USER",
        "POSTGRES_PASSWORD",
    )
    missing = [key for key in required if not (config.get(key) or "").strip()]
    if missing:
        raise ValueError(f"Missing settings: {', '.join(missing)}")

    raw_port = config["POSTGRES_PORT"]
    port = (
        int(raw_port)
        if raw_port.isascii() and raw_port.isdecimal() and len(raw_port) <= 5
        else 0
    )
    if not 1 <= port <= 65535:
        raise ValueError("POSTGRES_PORT must be an integer from 1 to 65535")

    return {
        "host": config["POSTGRES_HOST"],
        "port": port,
        "dbname": config["POSTGRES_DB"],
        "user": config["POSTGRES_USER"],
        "password": config["POSTGRES_PASSWORD"],
    }
