# Coexistence architecture

## Synthetic data loading

The implemented `seed` command populates the two legacy applications.
PostgreSQL must already contain the schemas from [001_schemas.sql](../sql/001_schemas.sql).

```mermaid
flowchart TD
    CLI["seed.py"] --> L["loader.py"]
    R["rental_owners.csv · 25 rows"] --> L
    T["transaction_owners.csv · 25 rows"] --> L
    L --> V["Check CSV headers and row widths"]
    V -->|Default| D
    V -->|"--large"| G["generator.py · Add 4,975 rows per source"]
    G --> D
    subgraph TX["One PostgreSQL transaction"]
        D["002_legacy_tables.sql · Create missing tables"] --> A["Insert missing keys into legacy_rental.owners"]
        A --> B["Insert missing keys into legacy_transaction.owners"]
        B --> C["Commit"]
    end
```

The [loader](../src/proptech_data_hub/seeding/loader.py) checks both CSVs
before generating any extra rows. A database error rolls back table creation
and inserts together. Replaying the command preserves existing keys and edits.
Neither mode writes to `hub` or `target`. The [test reference](../tests/fixtures/owner_reference.csv)
is used only to verify the [demo scenarios](synthetic-datasets.md).

## Planned consolidation and migration

[Decision 001](decisions/001-coexistence.md) defines the migration boundary.
The following diagram shows the planned flow after the legacy tables are populated.

```mermaid
flowchart LR
  subgraph PostgreSQL
    R[legacy_rental] --> I
    T[legacy_transaction] --> I
    subgraph hub
      I[Ingest and validate] --> M[Match owners]
      I --> Q[Quarantine]
      M --> C[Review ambiguous matches]
      M --> S[Select attributes]
      S --> G[Golden owners]
      S --> L[Attribute lineage]
    end
    G -->|Batch migration| A[target]
    G --> V[Reconciliation report]
    A --> V
  end
```

Only legacy applications accept business changes. The hub links source identifiers, chooses attribute values and records why. The target holds a lightweight application view. Reading it for reconciliation never changes the hub's master data.

## Mapping by business meaning

The source adapters interpret columns in the context of their source table.
[Decision 002](decisions/002-address-roles.md) separates invoice delivery from
declared residence. Both sources call the street field `address`. Carry the
corresponding city and postal code with each street through standardization.
Only compare candidates for the same golden attribute during selection.

A correction in Rental changes the billing address alone. The residence from
Transaction keeps its own lineage. Reconciliation checks both roles separately
so swapping the two values is detectable even when row counts agree.

## Acceptance checks

- For Alex Martin, preserve Paris as the billing city and Lyon as the residence
  city. Verify that a missing billing address stays empty when a residence exists.
  At the dataset stage, check the raw inputs. Verify golden values and lineage
  once consolidation is implemented.

- Use about 30 synthetic owners for inspectable examples and an optional 10,000-record dataset for batch processing.
- Run a batch twice without creating duplicate owners. A failed transaction must leave no checkpoint ahead of committed data.
- Interrupt migration, resume and compare eligible hub records with target rows by stable reference and projected field values. Detect missing, unexpected, duplicate and changed rows even when counts agree.
- Demonstrate a source update during coexistence and verify convergence after another sync and migration.

Separate schemas simulate application boundaries. A shared database cannot demonstrate independent outages or distributed commit behavior. Cutover, reverse synchronization and a permanent MDM service remain outside this demonstration.
