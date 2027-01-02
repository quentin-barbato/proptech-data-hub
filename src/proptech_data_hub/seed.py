"""Reproducible fictional owners for the two legacy applications."""

import argparse

import psycopg

from proptech_data_hub.config import postgres_config
from proptech_data_hub.seeding.loader import load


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
