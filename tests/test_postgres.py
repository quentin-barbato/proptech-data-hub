import psycopg

from proptech_data_hub.config import postgres_config


def test_local_postgres_has_application_schemas() -> None:
    expected = {"legacy_rental", "legacy_transaction", "hub", "target"}
    with psycopg.connect(
        **postgres_config(),
        connect_timeout=5,
        autocommit=True,
    ) as connection:
        with connection.transaction():
            rows = connection.execute(
                "SELECT schema_name FROM information_schema.schemata"
            ).fetchall()
    actual = {name for (name,) in rows}
    assert expected <= actual, f"Missing schemas: {sorted(expected - actual)}"
