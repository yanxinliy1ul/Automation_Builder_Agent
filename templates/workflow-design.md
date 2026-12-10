# Workflow design — <use case>

> Stage 3 · Build (design). Derived from `references/reference-architecture.md` (§2–5) and `references/design-principles.md` of the `enterprise-architecture` skill. The architecture is logical, not a one-to-one mapping to n8n nodes. An AC can map to several nodes or share a node with other ACs. Do not add nodes only to fill a row. Create this file only after the Task Card is confirmed (G-05).

| Field | Value |
|---|---|
| Use case folder | `specifications/<use-case>/` |
| Document | Workflow design |
| Source Task Card / version | task-card.md TC-01 v0.1 |
| Architecture version | v3 + proposed DP11 mapping (draft, pending owner confirmation) |
| Document status | DRAFT |
| Version | 0.1 |
| Last updated | YYYY-MM-DD |
| Design approval for build | Not approved |

Item status: **STATED** · **ASSUMPTION** · **OPEN** · **CONFIRMED** (see `specifications/README.md`).

## 1. Design summary

| Item | Value | Status |
|---|---|---|
| Artifact (workflow / n8n Agent / AI Agent node) and rationale (DP01, DP02) | TBD | OPEN |
| Target n8n project / folder | TBD | OPEN |
| Trigger and input (Box 2) | TBD | OPEN |
| Final output (Box 1) | TBD | OPEN |

## 2. Data and control flow

Order and branching come from the Task Card and as-is process.

```mermaid
flowchart LR
    In[AC01 Intake] --> Orc[AC02 Orchestrator]
    Orc --> Out[TBD]
```

| # | Step | Step ID / Box | AC | Notes |
|---|---|---|---|---|
| 1 | TBD | TBD | TBD | TBD |

## 3. Architectural component mapping

| Component | Role | Task Card source | Planned n8n implementation | Applicable / N/A rationale | Status |
|---|---|---|---|---|---|
| AC01 | Input Connector & Intake | Box 2 | TBD | TBD | OPEN |
| AC02 | Workflow Orchestrator | As-is order, Box 4 | TBD | TBD | OPEN |
| AC03 | Business Configuration | Box 3, Box 4 | TBD | TBD | OPEN |
| AC04 | LLM Task | Box 5 | TBD | TBD | OPEN |
| AC05 | Bounded Agent with Tools (optional) | Box 5, Box 6 | TBD | TBD | OPEN |
| AC06 | Knowledge Retrieval / Grounding | Box 3 | TBD | TBD | OPEN |
| AC07 | I/O Guardrails & Fallback | Box 5, Box 7 | TBD | TBD | OPEN |
| AC08 | Action Connector | Box 6 | TBD | TBD | OPEN |
| AC09 | Human-in-the-Loop Review | Box 7 | TBD | TBD | OPEN |
| AC10 | Logging, Monitoring & Evaluation | Box 8 | TBD | TBD | OPEN |
| AC11 | Prompt Specification | Box 5 | TBD | TBD | OPEN |
| AC12 | Deterministic Rules & Look-ups | Box 3, Box 4 | TBD | TBD | OPEN |
| Enablers | Platform, IAM, data stores, licences/cost | — | TBD | TBD | OPEN |
| Registry | Versioned components and prompts | — | TBD | TBD | OPEN |

## 4. Design principle mapping

DP explanations are drafts, pending owner confirmation.

| ID | Principle | How the design addresses it | Status / N/A rationale |
|---|---|---|---|
| Gate | Use-case qualification | qualification.md | OPEN |
| DP01 | Fixed task-level orchestration | TBD | OPEN |
| DP02 | Minimum sufficient autonomy | TBD | OPEN |
| DP03 | Structured prompt engineering | TBD | OPEN |
| DP04 | Grounding and traceability | TBD | OPEN |
| DP05 | I/O guardrails with fallbacks | TBD | OPEN |
| DP06 | Risk-tiered human-in-the-loop | TBD | OPEN |
| DP07 | Meaningful human oversight | TBD | OPEN |
| DP08 | Business-owned configuration | TBD | OPEN |
| DP09 | Modular, versioned blocks | TBD | OPEN |
| DP10 | Evaluation and value measurement | TBD | OPEN |
| DP11 | Separated, access-bounded integration | TBD (draft mapping) | OPEN |

## 5. Fixed rules and business configuration (DP01, DP08; AC03, AC12)

| Rule ID (Box 4) | Implementation | Configuration source and owner | Status |
|---|---|---|---|
| R-01 | TBD | TBD | OPEN |

## 6. AI steps and autonomy (DP02, DP03; AC04, AC05, AC11)

| AI step (Box 5) | Model task | Fixed LLM task or bounded agent, with rationale | Allowed tools | Limits and stop conditions | Output contract | Status |
|---|---|---|---|---|---|---|
| 5.1 | TBD | TBD | TBD | TBD | TBD | OPEN |

## 7. Grounding and traceability (DP04; AC01, AC06, AC10)

| Fact or source (Box 3) | Look-up method | Identifier preserved | Missing / conflicting handling | Status |
|---|---|---|---|---|
| TBD | TBD | TBD | TBD | OPEN |

## 8. Integrations and permissions (DP11, draft pending owner confirmation; AC01, AC06, AC08, AC05)

| System | Operation | Read / Write | Credential type (no secrets) | Scope / least privilege | Approval before action | Separation limitation | Status |
|---|---|---|---|---|---|---|---|
| TBD | TBD | TBD | TBD | TBD | TBD | TBD | OPEN |

## 9. Guardrails and fallbacks (DP05; AC07)

| Check (schema, completeness, allowed values, uncertainty) | Location | Failure / fallback path | Retry (bounded, if used) | Status |
|---|---|---|---|---|
| TBD | TBD | TBD | TBD | OPEN |

## 10. Human review (DP06, DP07; AC09)

| Review point | Observable condition (Box 7) | Reviewer (role) | Evidence and uncertainty shown | Options (approve, correct, reject, escalate) | Unavailable / timeout fallback | Status |
|---|---|---|---|---|---|---|
| TBD | TBD | TBD | TBD | TBD | TBD | OPEN |

## 11. Logging, monitoring and evaluation (DP10; AC10)

| What is captured | Where | Sensitive data handling | Metric / baseline | Status |
|---|---|---|---|---|
| TBD | TBD | TBD | TBD | OPEN |

## 12. Reusable components (DP09)

| Component | Registry reference / version | Reused or new | Inputs / outputs | Status |
|---|---|---|---|---|
| TBD | No registry supplied | TBD | TBD | OPEN |

## 13. Acceptance cases (Box 8)

| Case | Test input (synthetic) | Expected output / action / block / escalation | Test method (e.g., pinned data) | Status |
|---|---|---|---|---|
| Normal | TBD | TBD | TBD | OPEN |
| Borderline / exception | TBD | TBD | TBD | OPEN |

## 14. Credentials and prerequisites

| Need | Credential type | Exists on instance | Status |
|---|---|---|---|
| TBD | TBD | TBD | OPEN |

## 15. Implementation record

| Item | Value |
|---|---|
| Build approval (by, date) | — |
| Workflow / Agent ID | — |
| URL | — |
| Version ID | — |
| Static validation result | — |
| Deviations from this design | — |
