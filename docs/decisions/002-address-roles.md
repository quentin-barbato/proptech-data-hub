# ADR 002 — Preserve the purpose of each owner address

**Accepted for the fictional source models in issue #5.**

## Context

Both applications expose `owners.address`. A generic mapping by column name
would make two valid addresses compete, and the most recent update could
silently redirect an invoice.

## Decision

| Mapping ID | Source table | Street, city and postal code | Golden attribute |
|---|---|---|---|
| ADDR-01 | `legacy_rental.owners` | `address`, `billing_city`, `postal_code` | `billing_address` |
| ADDR-02 | `legacy_transaction.owners` | `address`, `city`, `zip_code` | `residence_address` |

Preserve the two roles even when the strings coincide. Never fill a missing
component from the other role. A difference between roles alone creates
neither an identity decision nor a conflict for attribute selection.

## Consequences

The fixtures include distinct valid addresses for one owner and a missing
billing address for another. Future consolidation must retain the source key,
source fields, mapping ID and selection reason separately for each role.
These mappings do not establish which records belong to the same person.
