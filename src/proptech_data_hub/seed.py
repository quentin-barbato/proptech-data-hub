"""Reproducible fictional owners for the two legacy applications."""

import argparse
from datetime import UTC, datetime, timedelta

import psycopg

from proptech_data_hub.config import postgres_config

RENTAL_TABLE = """
CREATE TABLE IF NOT EXISTS legacy_rental.owners (
    owner_id text PRIMARY KEY CHECK (owner_id <> ''),
    first_name text NOT NULL,
    last_name text NOT NULL,
    email text,
    phone text,
    address text,
    billing_city text,
    postal_code text,
    email_verified_at timestamptz,
    phone_verified_at timestamptz,
    updated_at timestamptz NOT NULL
)
"""
TRANSACTION_TABLE = """
CREATE TABLE IF NOT EXISTS legacy_transaction.owners (
    contact_id text PRIMARY KEY CHECK (contact_id <> ''),
    full_name text NOT NULL,
    email_address text,
    mobile_number text,
    address text,
    city text,
    zip_code text,
    contact_preference text,
    email_verified_at timestamptz,
    phone_verified_at timestamptz,
    modified_at timestamptz NOT NULL
)
"""
INSERT_RENTAL = """
INSERT INTO legacy_rental.owners
    (owner_id, first_name, last_name, email, phone, address, billing_city,
     postal_code, email_verified_at, phone_verified_at, updated_at)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
ON CONFLICT (owner_id) DO NOTHING
"""
INSERT_TRANSACTION = """
INSERT INTO legacy_transaction.owners
    (contact_id, full_name, email_address, mobile_number, address, city,
     zip_code, contact_preference, email_verified_at, phone_verified_at, modified_at)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
ON CONFLICT (contact_id) DO NOTHING
"""

RENTAL_ONLY = ("Anna Rey", "Luc Colin", "Jade Simon", "Noa Petit", "Yves Blanc")
TRANSACTION_ONLY = ("Lina Vidal", "Lola Roy", "Paul Perrin", "Tom Durand", "Lea Caron")
SHARED = (
    "Hugo Brun",
    "Sara Rolland",
    "Iris Duval",
    "Eli Millet",
    "Jean Morel",
    "Lise Roux",
    "Alix Noel",
    "Rita Leroy",
    "Marc Lucas",
    "Anne Simon",
    "Alex Martin",
    "Oscar Guy",
    "Eva Robin",
    "Elise Renaud",
    "Jules Morin",
    "Leon Vincent",
    "Rose Marchand",
    "Camille Robin",
    "Camille Robin",
    "Camille Robin",
)


def _people(large: bool):
    for i, name in enumerate(RENTAL_ONLY, 1):
        yield 1000 + i, None, name
    for i, name in enumerate(TRANSACTION_ONLY, 1):
        yield None, 2000 + i, name
    for i, name in enumerate(SHARED):
        yield 1032 + i, 2077 + i, name
    if large:
        for i in range(4975):
            yield 10000 + i, 20000 + i, f"Demo Person{i}"


def _rows(large: bool):
    rentals, transactions = [], []
    for i, (rental, transaction, name) in enumerate(_people(large), 1):
        first, last = name.split()
        updated = datetime(2025, 1, 1, tzinfo=UTC) + timedelta(minutes=i)
        email = f"owner{i}@example.com"
        phone = f"06 39 98 {i // 100:02} {i % 100:02}"
        billing = residence = (f"{i} rue des Nuages", "Paris", "75012")
        if name == "Camille Robin":
            email = phone = None
            billing = residence = (None, None, None)
        if rental == 1042:
            email = "alex@example.com"
            billing = ("12 rue des Lilas", "Paris", "75012")
            residence = ("8 rue des Pins", "Lyon", "69003")
        if rental == 1046:
            billing = (None, None, None)
        if rental:
            rentals.append(
                (
                    f"R-{rental}",
                    first,
                    last,
                    "invalid" if rental == 1047 else email,
                    phone,
                    *billing,
                    updated if email and rental != 1047 else None,
                    updated if phone else None,
                    updated,
                )
            )
        if transaction:
            modified = updated + timedelta(days=1)
            if 2083 <= transaction <= 2086:
                name = name.upper()
                phone = "+33" + phone.replace(" ", "")[1:]
            if 2087 <= transaction <= 2090:
                phone = f"06 39 98 99 {i:02}"
            if transaction == 2087:
                name = name.upper()
            transactions.append(
                (
                    f"T-{transaction}",
                    name,
                    email,
                    "invalid" if transaction == 2093 else phone,
                    *residence,
                    "Email" if email else None,
                    modified if email else None,
                    modified if phone and transaction != 2093 else None,
                    modified,
                )
            )
    return rentals, transactions


def load(connection: psycopg.Connection, large: bool = False) -> None:
    """Insert missing keys atomically, retaining any subsequent source edits."""
    rentals, transactions = _rows(large)
    with connection.transaction(), connection.cursor() as cursor:
        cursor.execute(RENTAL_TABLE)
        cursor.execute(TRANSACTION_TABLE)
        cursor.executemany(INSERT_RENTAL, rentals)
        cursor.executemany(INSERT_TRANSACTION, transactions)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--large", action="store_true", help="Seed 5,000 rows per source"
    )
    args = parser.parse_args()
    with psycopg.connect(**postgres_config(), autocommit=True) as connection:
        load(connection, large=args.large)


if __name__ == "__main__":
    main()
