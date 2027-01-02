import csv
from datetime import datetime
from pathlib import Path
from uuid import uuid4

import psycopg
import pytest
from psycopg import sql
from psycopg.rows import dict_row

from proptech_data_hub.config import postgres_config
from proptech_data_hub.seed import load

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def database():
    """Only create and drop a fresh test database on the configured instance."""
    config = dict(postgres_config(), autocommit=True, connect_timeout=5)
    name = f"seed_test_{uuid4().hex}"
    identifier = sql.Identifier(name)
    with psycopg.connect(**config) as admin:
        admin.execute(sql.SQL("CREATE DATABASE {}").format(identifier))
        try:
            config["dbname"] = name
            with psycopg.connect(**config) as connection:
                script = ROOT / "sql" / "001_schemas.sql"
                connection.execute(script.read_text())
                yield connection
        finally:
            admin.execute(sql.SQL("DROP DATABASE {}").format(identifier))


def snapshot(connection):
    with connection.transaction(), connection.cursor(row_factory=dict_row) as cursor:
        rental = cursor.execute("SELECT * FROM legacy_rental.owners").fetchall()
        sales = cursor.execute("SELECT * FROM legacy_transaction.owners").fetchall()
        return (
            {row["owner_id"]: row for row in rental},
            {row["contact_id"]: row for row in sales},
        )


def assert_matches_csv(rows, filename, key):
    source = ROOT / "data" / "synthetic" / filename
    with source.open(encoding="utf-8", newline="") as stream:
        expected = list(csv.DictReader(stream))
    assert len(expected) == len(rows)
    assert {row[key] for row in expected} == rows.keys()
    for row in expected:
        assert rows[row[key]] == {
            field: datetime.fromisoformat(value)
            if field.endswith("_at") and value
            else value or None
            for field, value in row.items()
        }


def test_owner_reference_and_address_roles(database):
    load(database)
    with psycopg.connect(
        **(postgres_config() | {"dbname": database.info.dbname})
    ) as reader:
        rental, sales = snapshot(reader)
    assert_matches_csv(rental, "rental_owners.csv", "owner_id")
    assert_matches_csv(sales, "transaction_owners.csv", "contact_id")
    reference = ROOT / "tests" / "fixtures" / "owner_reference.csv"
    with reference.open(encoding="utf-8", newline="") as fixture:
        owners = list(csv.DictReader(fixture))
    assert len(owners) == 30
    assert len(rental) == len(sales) == 25
    assert rental.keys() == {o["rental"] for o in owners if o["rental"]}
    assert sales.keys() == {o["transaction"] for o in owners if o["transaction"]}
    for owner in owners:
        if not (owner["rental"] and owner["transaction"]):
            continue
        r = rental[owner["rental"]]
        t = sales[owner["transaction"]]
        full_name = f"{r['first_name']} {r['last_name']}"
        assert full_name.casefold().split() == t["full_name"].casefold().split()
        if owner["scenario"] == "identical":
            assert (r["phone"], r["email"]) == (t["mobile_number"], t["email_address"])
        elif owner["scenario"] == "format":
            assert "+33" + r["phone"].replace(" ", "")[1:] == t["mobile_number"]
        elif owner["scenario"] == "conflict":
            assert r["phone"] != t["mobile_number"]
        elif owner["scenario"] == "ambiguous":
            assert not any(
                (r["phone"], r["email"], t["mobile_number"], t["email_address"])
            )
    billing, residence = rental["R-1042"], sales["T-2087"]
    assert (billing["address"], billing["billing_city"], billing["postal_code"]) == (
        "12 rue des Lilas",
        "Paris",
        "75012",
    )
    assert (residence["address"], residence["city"], residence["zip_code"]) == (
        "8 rue des Pins",
        "Lyon",
        "69003",
    )
    assert rental["R-1046"]["address"] is None
    assert sales["T-2091"]["address"]
    assert "@" not in rental["R-1047"]["email"]
    assert sales["T-2093"]["mobile_number"] == "invalid"
    assert sales["T-2093"]["phone_verified_at"] is None
    assert len({sales[f"T-{i}"]["full_name"] for i in range(2094, 2097)}) == 1


def test_replay_preserves_edits_and_large_mode_extends_demo(database):
    load(database)
    with database.transaction():
        database.execute(
            "UPDATE legacy_rental.owners SET address = %s WHERE owner_id = %s",
            ("3 rue du Lac", "R-1042"),
        )
    edited = snapshot(database)
    load(database)
    assert snapshot(database) == edited
    load(database, large=True)
    for demo, expanded in zip(edited, snapshot(database), strict=True):
        assert len(expanded) == 5000
        assert {key: expanded[key] for key in demo} == demo


def test_second_source_failure_rolls_back_then_retry_reproduces_data(database):
    load(database, large=True)
    expected = snapshot(database)
    with database.transaction():
        database.execute("TRUNCATE legacy_rental.owners, legacy_transaction.owners")
        database.execute(
            "ALTER TABLE legacy_transaction.owners ADD CONSTRAINT reject_seed CHECK (false)"
        )
    with pytest.raises(psycopg.errors.CheckViolation):
        load(database, large=True)
    assert snapshot(database) == ({}, {})
    with database.transaction():
        database.execute(
            "ALTER TABLE legacy_transaction.owners DROP CONSTRAINT reject_seed"
        )
    load(database, large=True)
    assert snapshot(database) == expected
