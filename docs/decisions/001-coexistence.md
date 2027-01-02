# ADR 001 — One-way coexistence in PostgreSQL

**Accepted**

Two legacy applications must keep operating while owners are consolidated and transferred. The demo needs a distinct destination to verify migration independently of matching.

Use four schemas in one PostgreSQL instance. Rental and transaction own business writes. The hub owns consolidation and provenance. The target receives migrated owners only. Reconciliation reads both sides.

A hub-only demo would omit destination failures. Independent databases would improve isolation at greater setup cost. Bidirectional edits would require conflict resolution across writers and a cutover policy.

After convergence, reassess whether multiple consumers still need shared identity and governance. Retain the hub if those benefits justify its operating cost. Otherwise transfer ownership to the unified application and plan archival of lineage before retirement.
