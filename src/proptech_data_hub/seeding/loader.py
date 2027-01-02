"""Read the versioned demo fixtures and load both legacy tables atomically."""

import csv
from pathlib import Path

import psycopg
from psycopg import sql

from .generator import extra_rows

ROOT = Path(__file__).resolve().parents[3]
RENTAL_COLUMNS = (
    "owner_id",
    "first_name",
    "last_name",
    "email",
    "phone",
    "address",
    "billing_city",
    "postal_code",
    "email_verified_at",
    "phone_verified_at",
    "updated_at",
)
TRANSACTION_COLUMNS = (
    "contact_id",
    "full_name",
    "email_address",
    "mobile_number",
    "address",
    "city",
    "zip_code",
    "contact_preference",
    "email_verified_at",
    "phone_verified_at",
    "modified_at",
)


def _read_csv(filename: str, columns: tuple[str, ...]):
    path = ROOT / "data" / "synthetic" / filename
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        if next(reader, None) != list(columns):
            raise ValueError(f"Unexpected header in {filename}")
        rows = []
        for row in reader:
            if len(row) != len(columns):
                raise ValueError(
                    f"Wrong column count in {filename} line {reader.line_num}"
                )
            rows.append(tuple(value or None for value in row))
        return rows


def _insert(schema: str, columns: tuple[str, ...]):
    return sql.SQL(
        "INSERT INTO {}.owners ({}) VALUES ({}) ON CONFLICT ({}) DO NOTHING"
    ).format(
        sql.Identifier(schema),
        sql.SQL(", ").join(map(sql.Identifier, columns)),
        sql.SQL(", ").join(sql.Placeholder() for _ in columns),
        sql.Identifier(columns[0]),
    )


def load(connection: psycopg.Connection, large: bool = False) -> None:
    """Insert missing keys atomically, retaining any subsequent source edits."""
    rentals = _read_csv("rental_owners.csv", RENTAL_COLUMNS)
    transactions = _read_csv("transaction_owners.csv", TRANSACTION_COLUMNS)
    if large:
        for rental, transaction in extra_rows():
            rentals.append(rental)
            transactions.append(transaction)

    ddl = (ROOT / "sql" / "002_legacy_tables.sql").read_text(encoding="utf-8")
    with connection.transaction(), connection.cursor() as cursor:
        cursor.execute(ddl)
        cursor.executemany(_insert("legacy_rental", RENTAL_COLUMNS), rentals)
        cursor.executemany(
            _insert("legacy_transaction", TRANSACTION_COLUMNS), transactions
        )
