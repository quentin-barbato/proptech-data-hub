"""Generate only the extra rows for the large dataset."""

from datetime import UTC, datetime, timedelta


def extra_rows():
    """Yield one Rental and one Transaction row after the 30 demo owners."""
    for offset in range(5000 - 25):
        number = 31 + offset
        updated = datetime(2025, 1, 1, tzinfo=UTC) + timedelta(minutes=number)
        modified = updated + timedelta(days=1)
        contact = (
            f"owner{number}@example.com",
            f"06 39 98 {number // 100:02} {number % 100:02}",
            f"{number} rue des Nuages",
            "Paris",
            "75012",
        )
        rental = (
            f"R-{10000 + offset}",
            "Demo",
            f"Person{offset}",
            *contact,
            updated,
            updated,
            updated,
        )
        transaction = (
            f"T-{20000 + offset}",
            f"Demo Person{offset}",
            *contact,
            "Email",
            modified,
            modified,
            modified,
        )
        yield rental, transaction
