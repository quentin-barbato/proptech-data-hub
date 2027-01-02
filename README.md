# PropTech Data Hub

**Operational Data Architecture · Master Data Management · Data Governance**

An independent proof of concept exploring how heterogeneous legacy real estate systems can converge toward a unified, reliable, and governed operational Data Hub.

> **Project status:** Under development — Proof of Concept.

## Disclaimer

This project is an independent proof of concept. All datasets, business rules, and legacy systems are entirely fictional.

It does not represent the internal architecture of any existing company or commercial product.

## 1. Business Context

Real estate organizations often operate multiple historical applications with heterogeneous data models, independent identifiers, inconsistent business rules, and fragmented customer information.

As these applications converge toward a common platform, several challenges arise:

- Duplicate and inconsistent business entities.
- Fragmented sources of truth.
- Conflicting information across applications.
- Identical field names with different meanings, such as a billing address and a home address.
- Limited data quality and traceability.
- Complex migrations without business disruption.
- Synchronization between legacy and modern systems.

This project explores a pragmatic approach to addressing these challenges through a centralized operational Data Hub.

## 2. Project Objectives

The project aims to demonstrate:

- Reliable incremental data synchronization.
- Mapping each field by source and business purpose before comparing values.
- Master Data Management (MDM).
- Entity resolution and deterministic matching.
- Golden record construction.
- Attribute-level source authority.
- Configurable survivorship rules.
- Data quality and attribute-level lineage.
- Resilient migration and reconciliation.
- Responsible AI-assisted software engineering.

The primary business entity is the **property owner**, shared across two fictional legacy applications.

## 3. Target Architecture

```mermaid
flowchart TD
    A[Legacy Rental System] --> C[Source Adapters]
    B[Legacy Transaction System] --> C
    C --> D[Incremental Synchronization]
    D --> E[Standardization and Data Quality]
    E --> F[Matching and Entity Resolution]
    E --> Q[Data Quarantine]
    F --> G[Survivorship Engine]
    F --> R[Conflict Review]
    G --> H[Golden Records]
    G --> I[Attribute Lineage]
    H --> J[Migration Pipeline]
    J --> K[Target Application]
    J --> L[Reconciliation Report]
    H --> M[Streamlit Demo]
    I --> M
    L --> M
    R --> M
    Q --> M
```

### Architectural Principles

- Simplicity before unnecessary complexity.
- Explicit and deterministic business rules.
- Clear separation of responsibilities.
- Idempotent and recoverable data processing.
- Traceability of data transformations.
- Human oversight of ambiguous decisions.
- Reproducibility and automated testing.

The [coexistence architecture](docs/architecture.md) keeps business writes in the legacy applications. The MVP uses one PostgreSQL instance with four schemas:

| Schema | Responsibility |
|---|---|
| `legacy_rental` | Fictional rental management system |
| `legacy_transaction` | Fictional real estate transaction system |
| `hub` | Centralized data management and migration |
| `target` | Read-only business view populated by the migration pipeline |

This architecture reduces infrastructure complexity while preserving logical system boundaries.

## 4. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data processing and business logic |
| SQL | Data transformation and reconciliation |
| PostgreSQL | Operational data storage |
| Docker Compose | Reproducible local environment |
| Pytest | Automated testing |
| Streamlit | Interactive demonstration |
| GitHub Actions | Continuous integration |
| Git & GitHub | Version control and collaboration |
| OpenAI Codex | AI-assisted development |

The technology choices prioritize maintainability, reproducibility, and minimal infrastructure overhead.

## 5. Core Capabilities

### Incremental Synchronization

The synchronization pipeline is designed to support:

- Initial data loading.
- Incremental extraction.
- Watermark and checkpoint management.
- Transactional upserts.
- Idempotent processing.
- Recovery after interruption.
- Processing logs.
- Invalid data quarantine.

Checkpoints must only advance after successful transaction commits.

### Master Data Management

The MDM layer consolidates property owner records across source systems through:

- Data standardization.
- Deterministic matching.
- Source identifier cross-referencing.
- Golden record construction.
- Conflict identification.
- Configurable survivorship rules.
- Attribute-level data lineage.

Ambiguous matches must not be automatically merged.

### Same field name, different meanings

Both applications store an owner's `address`. Rental uses it to send invoices.
Transaction records where the owner says they live. An owner may receive
invoices at an accountant's office while living elsewhere.

| Source fields in `owners` | Planned golden attribute |
|---|---|
| `legacy_rental` · `address`, `billing_city`, `postal_code` | `billing_address` |
| `legacy_transaction` · `address`, `city`, `zip_code` | `residence_address` |

Keep both addresses. A missing billing address stays missing even when a
residence is available. The [synthetic examples](docs/synthetic-datasets.md)
cover both cases.

### Attribute-Level Authority

Different source systems may be authoritative for different attributes.

| Attribute | Preferred authority |
|---|---|
| Billing address | Rental management system |
| Commercial preferences | Transaction system |
| Email address | Most recent verified value |
| Phone number | Most recent verified value |

These illustrative rules are intended to be configurable and independently testable.

Missing or invalid values must not silently overwrite valid information.

### Data Governance and Quality

The Data Hub is designed to preserve:

- Source system identifiers.
- Attribute provenance.
- Available source timestamps.
- Applied business rules.
- Selection rationale.
- Data quality issues.
- Unresolved conflicts.

The objective is to make consolidated data both reliable and explainable.

### Migration and Reconciliation

The migration pipeline aims to demonstrate:

- Historical data migration.
- Controlled processing interruption.
- Recovery without duplicate records.
- Incremental changes during migration.
- Referential integrity checks.
- Source-to-target reconciliation.
- Anomaly identification.

## 6. Illustrative Golden Record

Two fictional applications may contain different information about the same property owner.

| Attribute | Rental system | Transaction system | Golden record |
|---|---|---|---|
| Source ID | R-1042 | T-2087 | HUB-0001 |
| Name | Alex Martin | ALEX MARTIN | Alex Martin |
| Email | alex@example.com | alex@example.com | alex@example.com |
| `address` with postal code and city | 12 rue des Lilas, 75012 Paris | 8 rue des Pins, 69003 Lyon | Billing in Paris and residence in Lyon |
| Commercial preference | Unknown | Email | Email |

Alex's phone numbers disagree, so selecting one will require a rule.
Both addresses remain useful. Each golden attribute should retain its
source key, source fields and the reason for its selection.

This example illustrates the intended behavior rather than an executed pipeline result.

## 7. Getting Started

### Prerequisites

- Git
- Docker with Compose v2
- uv and Python 3.11 or later
- A free local TCP port (5432 by default)

### Clone the Repository

```bash
git clone https://github.com/quentin-barbato/proptech-data-hub.git
cd proptech-data-hub
```

### Local Environment

Copy the example once (`Copy-Item .env.example .env` in PowerShell).

```bash
cp .env.example .env
```

Set `POSTGRES_PASSWORD` in `.env` to a unique local password using letters
and digits. Keep this file private. Exported variables override file values.

```bash
uv sync --locked
docker compose up -d --wait
uv run pytest -q
uv run ruff check .
uv run ruff format --check .
docker compose down
```

Compose and the Python helper `proptech_data_hub.config.postgres_config()`
share `POSTGRES_HOST` and `POSTGRES_PORT`. For an existing installation, add
these lines to `.env` and keep your credentials unchanged.

```dotenv
POSTGRES_HOST=127.0.0.1
POSTGRES_PORT=5432
```

Keep the host on loopback to limit access to your machine. If port 5432 is
busy, set `POSTGRES_PORT=5433` and rerun `docker compose up -d --wait`.
PostgreSQL 17 and the health check still use port 5432 inside the container.
The integration test connects
and checks all four schemas. The bootstrap user is for local development.
Schema separation alone does not enforce application permissions.

The named volume retains data after shutdown. The image applies the credentials
and runs `sql/001_schemas.sql` only when initializing an empty data directory.
Changing `.env` later does not rotate the stored password. To recreate missing
schemas on a running instance, replay the script with the original credentials.

```bash
docker compose exec postgres sh -c 'psql -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" -f /docker-entrypoint-initdb.d/001_schemas.sql'
```

### Load the synthetic owners

Run the [30-owner demo](docs/synthetic-datasets.md) from a repository checkout
with `uv sync --locked`. The loader reads the versioned [Rental](data/synthetic/rental_owners.csv)
and [Transaction](data/synthetic/transaction_owners.csv) files and applies
[the table definitions](sql/002_legacy_tables.sql) on existing volumes too.

```bash
docker compose up -d --wait
uv run python -m proptech_data_hub.seed
```

Inspect the two address roles with these queries in a PostgreSQL client.

```sql
SELECT owner_id, address, billing_city, postal_code
FROM legacy_rental.owners WHERE owner_id IN ('R-1042', 'R-1046');

SELECT contact_id, address, city, zip_code
FROM legacy_transaction.owners WHERE contact_id IN ('T-2087', 'T-2091');
```

Use `uv run python -m proptech_data_hub.seed --large` to extend the demo to
5,000 rows per source on a clean installation. Both modes insert missing keys
and preserve existing rows. Rerunning the small demo leaves extra rows intact.
The loader writes to the two legacy schemas in one transaction.

The seed tests use temporary databases on the same PostgreSQL instance.
They require a local role with `CREATEDB` and remove their databases after use.

## 8. Demonstration Scenario

The interactive demonstration is intended to cover the following five-minute workflow:

1. Compare the two meanings of `owners.address` in the legacy systems.
2. Identify duplicate and conflicting property owner records.
3. Trigger incremental synchronization.
4. Inspect consolidated golden records.
5. Understand attribute-level survivorship decisions.
6. Review data quality issues and ambiguous matches.
7. Simulate an interrupted migration.
8. Resume processing and inspect reconciliation results.

The demonstration prioritizes business understanding over visual complexity.

## 9. Repository Structure

### Current implementation

The main files below support local setup, [synthetic data loading](docs/architecture.md#synthetic-data-loading)
and PostgreSQL integration tests.

```text
proptech-data-hub/
├── README.md
├── AGENTS.md
├── docker-compose.yml
├── pyproject.toml
├── uv.lock
├── .env.example
├── .gitignore
├── src/proptech_data_hub/
│   ├── config.py
│   ├── seed.py
│   └── seeding/
│       ├── generator.py
│       └── loader.py
├── sql/
│   ├── 001_schemas.sql
│   └── 002_legacy_tables.sql
├── data/synthetic/
│   ├── rental_owners.csv
│   └── transaction_owners.csv
├── demo/
├── tests/
│   ├── test_config.py
│   ├── test_postgres.py
│   ├── test_seed.py
│   └── fixtures/owner_reference.csv
├── docs/
│   ├── architecture.md
│   ├── synthetic-datasets.md
│   └── decisions/
└── .github/
    └── pull_request_template.md
```

### Planned additions

These paths are proposals for later milestones.

| Purpose | Proposed paths |
|---|---|
| Ingestion and data quality | `src/proptech_data_hub/ingestion/`, `src/proptech_data_hub/quality/` |
| Owner consolidation and attribute selection | `src/proptech_data_hub/mdm/`, `config/survivorship.yml` |
| Migration and reconciliation | `src/proptech_data_hub/migration/` |
| Interactive demonstration | `demo/` |
| Automation | `Makefile`, `.github/workflows/ci.yml` |
| Design documentation | `docs/data-model.md`, `docs/production-roadmap.md` |

## 10. Testing and Continuous Integration

Automated tests will focus on critical business and technical guarantees:

- Data normalization.
- Deterministic entity matching.
- Golden record uniqueness.
- Attribute-level authority.
- Survivorship rules.
- Ambiguous conflict handling.
- Referential integrity.
- Synchronization idempotency.
- Recovery after interruption.
- Migration reconciliation.
- Invalid data rejection.

GitHub Actions will execute automated tests on pull requests.

Test results must reflect actual execution rather than assumed correctness.

## 11. AI-Assisted Engineering

This project is an individual engineering initiative developed with AI assistance and human architectural oversight.

AI-assisted development uses five [specialist profiles](.codex/agents):

| Role | Responsibility |
|---|---|
| Data Architect | Architecture options and trade-offs |
| Data Governance Specialist | Business rules, ownership and provenance |
| Data Engineer | Data models, pipelines, and implementation |
| Data Quality Engineer | Tests, integrity controls, and business rule validation |
| Code Reviewer | Maintainability, security, and architectural consistency |

The [engineering guidelines](AGENTS.md) define shared responsibilities and verification expectations.

### Human Accountability

AI agents may propose, implement, test, and review changes.

However:

- Architecture decisions remain human-owned.
- AI-generated code must be reviewed.
- Test results must be verified.
- Agents must not approve their own changes on behalf of a human.
- Pull requests require explicit human validation before merging.

AI accelerates engineering execution without replacing engineering accountability.

## 12. Engineering Workflow

The development workflow is designed around:

- A stable `main` branch.
- Short-lived feature branches.
- Atomic and descriptive commits.
- Documented pull requests.
- Explicit acceptance criteria.
- Automated continuous integration.
- Human review before merging.
- Architecture Decision Records (ADRs).

Technical decisions should be documented together with their rationale, alternatives, and trade-offs.

## 13. Implementation Roadmap

- [x] Project foundation and local environment
- [x] Synthetic legacy datasets
- [ ] Incremental synchronization
- [ ] Data standardization and quality controls
- [ ] Entity matching and cross-referencing
- [ ] Golden records and survivorship
- [ ] Attribute-level lineage
- [ ] Resilient migration and reconciliation
- [ ] Interactive Streamlit demonstration
- [ ] Automated tests and continuous integration
- [ ] Architecture documentation
- [ ] Production evolution roadmap

## 14. Scope and Limitations

This project is intentionally scoped as a lightweight proof of concept.

It does not aim to provide:

- A production-ready MDM platform.
- A distributed microservices architecture.
- Transactional Change Data Capture (CDC).
- Enterprise-scale identity resolution.
- Production-grade high availability.
- Comprehensive security and compliance controls.
- Guaranteed zero-downtime migration.

The simulated incremental synchronization mechanism has limitations regarding concurrent updates, late-arriving changes, and source deletions.

Technologies such as Kafka, Airflow, Kubernetes, and dbt are deliberately excluded from the MVP to avoid unnecessary complexity.

## 15. Path to Production

A production implementation would require further evaluation of:

- Independent source databases and service boundaries.
- Transactional Change Data Capture.
- Event-driven synchronization.
- Scalability and performance requirements.
- Security and access management.
- Observability and operational alerting.
- Data privacy and regulatory compliance.
- Data stewardship and conflict resolution workflows.
- Migration cutover and rollback strategies.
- Service-level objectives and disaster recovery.

These capabilities should be introduced based on demonstrated business and operational requirements.

## 16. Security and Data Privacy

- All datasets are synthetic.
- No real personal information is used.
- No credentials or secrets should be committed.
- Environment-specific configuration must remain outside version control.
- Public demonstrations must prevent persistent unauthorized modifications.

## 17. License

This project is intended to be released under the MIT License.

---

**Design philosophy**

Build the simplest architecture that reliably solves the business problem, make decisions explicit, and introduce complexity only when justified by measurable requirements.
