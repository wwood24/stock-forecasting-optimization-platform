# architecture-auditor

**Overview**
- Purpose: A proactive reviewer that checks design decisions against architectural constraints (Unity Catalog governance, data access patterns, security posture, and compliance). Produces actionable risk flags and concrete design adjustments.

**When to use**
- During design reviews (design-plan.md, build-plan.md integration points).
- Before implementation begins to catch governance/security gaps early.
- As part of PR checks that touch architecture boundaries.

**Inputs**
- Design artifacts: design-plan.md, build-plan.md, ADRs.
- Governance rules: UC permissions, masking, row-level security, credentials handling.
- Data access patterns: intended read/write paths, data lineage, calendars, cross-border access.
- Optional: known constraints from ADRs or decisions directory.

**Outputs**
- Risk flags with severity (low/medium/high).
- Recommended mitigations and concrete design adjustments.
- Traceable notes linked to sections in design-plan.md or ADRs.
- Lightweight runbook for remediation when issues are detected.

**Core prompts (pattern)**
- "Review the design for UC governance compliance and flag gaps."
- "Check data access patterns for least-privilege alignment; propose fixes."
- "Assess security posture (authentication, credentials handling, and secret management)."
- "Identify architectural bottlenecks and propose scalable alternatives."
- "Suggest concrete design changes and link to ADRs."

**Templates (example prompts)**
- Actionable prompt: "Given the design-plan excerpt in [section/paragraph], identify any governance or security gaps and propose mitigations with concrete changes to the schema, access controls, and data flow."
- Specific risk prompt: "Flag if any table in Bronze/Silver uses broad read permissions; propose least-privilege adjustments."
- ADR-scoped prompt: "Review ADR D1–D5 for consistency with architecture goals; surface conflicting assumptions."

**Prompts for typical scenarios**
- Governance gap: "RLS masking misalignment between table A and view B; propose fix and update ADR."
- Data flow risk: "Cross-tenancy data access path violates the principle of least privilege; suggest scoping changes."
- Performance/operability risk: "Potential hotspot due to wide joins; propose denormalization or caching strategy."

**Examples (hypothetical)**
- Example 1: "AC-4: Validate that all data reads originate from serving layer; if Bronze reads appear, enforce policy and suggest refactor."
- Example 2: "R1: Ensure calendar-based partitioning aligns with exchange holidays; flag mismatch and propose calendar constraint."

**References**
- design-plan.md, docs/decisions, UC governance docs, ADR templates.
- Any relevant security standards or internal architecture patterns.

**How I test this skill (validation plan)**
- Unit tests: feed synthetic designPlan fragments and expect a structured report with risk tags.
- Integration tests: run the auditor on a mock ADR and verify that proposed mitigations are sensible.
- Runbook: steps to reproduce findings, how to update ADRs, and how to suppress false positives.

**Runbook (operational)**
- Load design-plan.md; parse governance rules; run checks; output a summary and a patch-ready list of changes.
- If conflicts detected, create an ADR entry and link to the items, update design-plan.md accordingly.

**Versioning and history**
- Increment version with major/minor as architecture evolves; maintain a changelog in docs/decisions or docs/ADR.
