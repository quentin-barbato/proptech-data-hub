# Synthetic owner datasets

The small fixture represents 30 fictional people. Five appear only in Rental, five only in Transaction and 20 in both. Each source uses independent keys. The optional batch fixture targets 10,000 source rows in total.

## Source models

| Purpose | `legacy_rental.owners` | `legacy_transaction.owners` |
|---|---|---|
| Primary key | `owner_id` | `contact_id` |
| Required name | `first_name`, `last_name` | `full_name` |
| Contact details | `email`, `phone` | `email_address`, `mobile_number` |
| Verification times | `email_verified_at`, `phone_verified_at` | `email_verified_at`, `phone_verified_at` |
| Commercial preference | Unavailable | `contact_preference` |
| Required change timestamp | `updated_at` | `modified_at` |

Both tables accept incomplete and malformed contact details so later quality
checks can inspect the original data. Timestamps use PostgreSQL `timestamptz`.
The [loader](../src/proptech_data_hub/seeding/loader.py) applies the
[table definitions](../sql/002_legacy_tables.sql) inside the load transaction.

## Editing and replay

The [Rental CSV](../data/synthetic/rental_owners.csv) and
[Transaction CSV](../data/synthetic/transaction_owners.csv) contain 25 rows
each. Keep the headers, UTF-8 encoding and ISO 8601 timestamps with UTC offsets.
Empty fields represent SQL nulls. Treat postal codes and phone numbers as text.
Use a fresh test database to check changes to existing rows. A replay skips
existing keys to preserve edits made in the legacy applications.

The [generator](../src/proptech_data_hub/seeding/generator.py) supplies 4,975
extra rows per application on demand with `--large`. Both modes use the same
50 example rows. Only the small datasets are versioned.

## Small fixture

Each person counts once under a primary scenario. The comparison covers attributes with the same business meaning in both systems.

| Primary scenario | People | Rental rows | Transaction rows |
|---|---:|---:|---:|
| Rental only | 5 | 5 | 0 |
| Transaction only | 5 | 0 | 5 |
| Shared, matching values | 6 | 6 | 6 |
| Shared, formatting differences | 4 | 4 | 4 |
| Shared, conflicting values | 4 | 4 | 4 |
| Shared, missing or invalid values | 3 | 3 | 3 |
| Shared, ambiguous identity | 3 | 3 | 3 |
| **Total** | **30** | **25** | **25** |

The [test reference](../tests/fixtures/owner_reference.csv) links source keys for verification.
The matching process must never read that reference. Three people share the name
Camille Robin and lack contact details. All three require review.

## One column name, two address roles

Alex Martin has different phone numbers in the two applications. That places Alex in the conflicting values group. The two valid addresses illustrate a separate issue for the same person.

| Source and key | Source columns | Example values | Intended golden attribute |
|---|---|---|---|
| `legacy_rental.owners` · `R-1042` | `address`, `billing_city`, `postal_code` | 12 rue des Lilas, Paris, 75012 | `billing_address` |
| `legacy_transaction.owners` · `T-2087` | `address`, `city`, `zip_code` | 8 rue des Pins, Lyon, 69003 | `residence_address` |

Rental records where to send bills. Transaction records where the owner declares they live. These meanings follow the source and field together. The address difference alone neither creates a conflict nor rules out an identity match.

## Expected behavior in future consolidation

- **Different values.** After identity resolution, retain both addresses for Alex. A newer Transaction update to Lyon cannot move the billing address from Paris.
- **Identical values.** If Alex later receives bills at home, both addresses may read 8 rue des Pins, Lyon, 69003. Keep both roles and trace each to its own source key, fields, mapping rule and reason.
- **Missing values.** Rental row `R-1046` lacks a billing address. Keep the residence from `T-2091` and leave the billing address unknown. Copying the residence would invent billing instructions. Likewise, a billing address does not establish residence.

The source fixtures exercise these distinctions before the hub is built. Phone selection, matching thresholds and any future cross-role fallback require separate business decisions.
