# Coexistence architecture

[Decision 001](decisions/001-coexistence.md) defines the migration boundary. This is the intended design. No pipeline has been implemented yet.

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
