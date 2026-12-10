# Task Card — <use case>

> Stage 2 · Specify. Derived from Enablement Guidance §3.1–3.3 (`references/enablement-framework.md` of the `enterprise-architecture` skill). One Task Card per workflow, not per step: group Go steps that share one trigger and lead to one final output. Fill boxes from confirmed answers only and mark uncertain fields OPEN. Intermediate inputs/outputs and technical wiring (APIs, schemas) are resolved in Build.

| Field | Value |
|---|---|
| Use case folder | `specifications/<use-case>/` |
| Document | Task Card(s) |
| Source qualification / version | qualification.md v0.1 |
| Document status | DRAFT |
| Version | 0.1 |
| Last updated | YYYY-MM-DD |
| Owner confirmation | Not confirmed |

Item status: **STATED** · **ASSUMPTION** · **OPEN** · **CONFIRMED** (see `specifications/README.md`).

Repeat the section below for each Task Card (TC-01, TC-02, …).

---

## Task Card TC-01

**Task Card ID / workflow:** TC-01 · TBD  
**Workflow / process:** TBD  
**Domain expert / owner:** TBD (role)  
**Source as-is process / version:** as-is-process.md v0.1  
**Go steps covered (Step IDs):** TBD

| Box | Field | Content | Status |
|---|---|---|---|
| 1 | Goal & Output | Final output: TBD. Explicitly out of scope: TBD. | OPEN |
| 2 | Trigger & Input | Trigger: TBD. Arriving data or documents: TBD. | OPEN |
| 3 | Business Facts Needed | See Box 3 detail. | OPEN |
| 4 | Fixed Rules | See Box 4 detail. | OPEN |
| 5 | AI Instructions & Prompt | See Box 5 per AI step. | OPEN |
| 6 | Allowed Actions | See Box 6 detail. | OPEN |
| 7 | Human Check & Owner | See Box 7 detail. | OPEN |
| 8 | Acceptance Cases | See Box 8 detail. | OPEN |

### Box 3 — Business Facts Needed

Which facts must be retrieved, from which approved source? What if missing or conflicting? Facts are looked up, not inferred.

| Fact | Approved source | If missing | If conflicting | Status |
|---|---|---|---|---|
| TBD | TBD | TBD | TBD | OPEN |

### Box 4 — Fixed Rules

Explicit, stable rules that always run deterministically, e.g., deduplication, thresholds, fixed routing.

| Rule ID | Rule | Source / owner | Status |
|---|---|---|---|
| R-01 | TBD | TBD | OPEN |

### Box 5 — AI Instructions & Prompt

Repeat for every AI step. The domain expert reviews the business content before implementation. Use supplied business requirements only; flag missing or conflicting rules instead of inventing them. Omit examples by default; where needed, use synthetic examples with balanced category coverage. Validate the prompt against the Task Card and Box 8 cases before use.

#### AI step 5.1 — TBD

**Go step (Step ID) / Q1 aspect:** TBD  
**Status:** OPEN

```text
Task and scope:
[Task, objective, decision/generation boundaries.]

Input and context:
[Input meaning; only sources specified in Box 3.]

Criteria:
[Category definitions and interpretive criteria. Mandatory fixed rules stay in Box 4.]

Uncertainty and constraints:
[Missing, ambiguous or conflicting information; review conditions; prohibited assumptions/actions; source references where relevant.]

Output format:
[Required fields, allowed values and format for the next step or reviewer.]
```

**Business content reviewed by (role, date):** —

### Box 6 — Allowed Actions

Which systems and operations are permitted or prohibited? Assess e-mails and notifications by recipient, content and consequence.

| System | Operation | Permitted / Prohibited | Recipient, content and consequence (for e-mails and notifications) | Status |
|---|---|---|---|---|
| TBD | TBD | TBD | TBD | OPEN |

### Box 7 — Human Check & Owner

Who reviews and owns the outcome? What observable condition triggers review? What if the reviewer is unavailable or the action fails?

| AI step or action | Observable review condition | Reviewer / owner (role) | If reviewer unavailable | If action fails | Status |
|---|---|---|---|---|---|
| TBD | TBD | TBD | TBD | TBD | OPEN |

### Box 8 — Acceptance Cases

One normal and one borderline/exception case, with expected output and whether actions are blocked or escalated. Use synthetic inputs only.

| Case | Input (synthetic description) | Expected output | Actions blocked or escalated | Status |
|---|---|---|---|---|
| Normal | TBD | TBD | TBD | OPEN |
| Borderline / exception | TBD | TBD | TBD | OPEN |

### Open issues

See `open-questions.md` (IDs): TBD

### Confirmation (checklist G-05)

| Item | Value |
|---|---|
| Business requirements confirmed by (role) | — |
| Permitted actions confirmed | — |
| Acceptance expectations confirmed | — |
| Date / confirmed version | — |
