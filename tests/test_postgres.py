import os
from pathlib import Path

import psycopg
from dotenv import dotenv_values


def test_local_postgres_has_application_schemas() -> None:
    env_file = Path(__file__).resolve().parents[1] / ".env"
    config = dotenv_values(env_file) | dict(os.environ)
    required = {"POSTGRES_DB", "POSTGRES_USER", "POSTGRES_PASSWORD"}
    missing = sorted(key for key in required if not config.get(key))
    assert not missing, f"Set these variables in .env or the environment: {missing}"

    expected = {"legacy_rental", "legacy_transaction", "hub", "target"}
    with psycopg.connect(
        host="127.0.0.1",
        port=5432,
        dbname=config["POSTGRES_DB"],
        user=config["POSTGRES_USER"],
        password=config["POSTGRES_PASSWORD"],
        connect_timeout=5,
        autocommit=True,
    ) as connection:
        with connection.transaction():
            rows = connection.execute(
                "SELECT schema_name FROM information_schema.schemata"
            ).fetchall()
    actual = {name for (name,) in rows}
    assert expected <= actual, f"Missing schemas: {sorted(expected - actual)}"
