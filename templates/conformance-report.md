# Conformance report — <use case>

> Stage 3 · Build (review). Derived from `references/architecture-checklist.md` of the `enterprise-architecture` skill. The checklist is a proposed operational review instrument, not a validated research instrument, and does not replace acceptance tests, enterprise authorization or formal evaluation. DP11 checks (11a–11c) use a draft mapping, pending owner confirmation.

## 1. Review context

```text
Workflow name / ID:
Environment:
Task Card ID / version:
Architecture version: v3 + proposed DP11 mapping
Workflow version / revision:
Review phase: proposed design / implemented workflow / tested workflow
Domain owner:
Technical builder / reviewer:
Review date:
```

Status per check: **PASS** (verified evidence) · **FAIL** (evidence of non-conformance) · **OPEN** (missing evidence or unresolved decision) · **N/A** (justified non-applicability). At design time, a planned control is OPEN. Never mark security or approval controls N/A to get around them.

Keep these separate:

| Evidence type | Result | Reference |
|---|---|---|
| Static validation | Not run | — |
| Executed tests | Not run | — |
| Domain-expert confirmation | Not given | — |

## 2. Qualification and specification

| check_id | Review question | status | evidence | rationale | required_change | owner |
|---|---|---|---|---|---|---|
| G-01 | Is the selected process scoped and described as it is practised? | OPEN | | | | |
| G-02 | Does every step have a justified Q0 Go/No-Go decision using the guidance criteria? | OPEN | | | | |
| G-03 | Are Go steps analysed across Q1–Q4, with Q4 answered for each? | OPEN | | | | |
| G-04 | Is each workflow specified by one Task Card grouped by trigger and final output, with all eight boxes addressed? | OPEN | | | | |
| G-05 | Has the domain expert confirmed business requirements, permitted actions and acceptance expectations? | OPEN | | | | |

## 3. Design principle checks

| check_id | dp | Check | status | evidence | rationale | required_change | owner |
|---|---|---|---|---|---|---|---|
| 01a | DP01 | Explicit task sequence, branches and fallback routes are defined. | OPEN | | | | |
| 01b | DP01 | Mandatory stable logic is deterministic, not delegated to an LLM. | OPEN | | | | |
| 02a | DP02 | AI is limited to justified semantic work; autonomy choice is explained. | OPEN | | | | |
| 02b | DP02 | If an agent is used, tools, task boundary, step limits and stopping/fallback behaviour are specified and enforced as supported. | OPEN | | | | |
| 03a | DP03 | Each AI step has all five structured prompt sections and no invented business criteria. | OPEN | | | | |
| 03b | DP03 | Prompt output fields and allowed values are specified and tested; fixed rules remain in Box 4. | OPEN | | | | |
| 04a | DP04 | Input/source identifiers and approved authoritative sources are preserved. | OPEN | | | | |
| 04b | DP04 | Evidence links and missing/conflicting data handling are implemented where relevant. | OPEN | | | | |
| 05a | DP05 | Relevant input/output schema, completeness and allowed-value checks exist. | OPEN | | | | |
| 05b | DP05 | Invalid, ambiguous and failed operations take explicit safe fallback paths; retry is bounded if used. | OPEN | | | | |
| 06a | DP06 | Action consequences and risk-dependent review requirements are specified. | OPEN | | | | |
| 06b | DP06 | Required approval cannot be bypassed and unavailable reviewers/action failures have fallback paths. | OPEN | | | | |
| 07a | DP07 | Reviewer receives evidence, proposed result and relevant uncertainty, with meaningful ability to challenge/correct/reject. | OPEN | | | | |
| 07b | DP07 | Responsibility and appropriate reasoned feedback/review decisions are traceable. | OPEN | | | | |
| 08a | DP08 | Business-owned configuration is identified with owner and approved source. | OPEN | | | | |
| 08b | DP08 | Changeable business settings are separated from model instructions or duplicated implementation logic where applicable. | OPEN | | | | |
| 09a | DP09 | Approved reusable blocks have been considered; selected components have clear responsibilities and interfaces. | OPEN | | | | |
| 09b | DP09 | Relevant component and prompt versions and changes are identifiable. | OPEN | | | | |
| 10a | DP10 | Normal and borderline/exception acceptance cases have expected results and actual results when run. | OPEN | | | | |
| 10b | DP10 | Relevant monitoring captures operational outcomes, reliability and quality evidence. | OPEN | | | | |
| 10c | DP10 | Appropriate value metrics and baseline/measurement plan are defined; measured values are distinguished from estimates. | OPEN | | | | |
| 11a | DP11 | Read/retrieval capabilities and write/action capabilities are distinguished, with explicit allowed/prohibited operations. | OPEN | | | | |
| 11b | DP11 | Task-scoped least privilege is enforced via credentials, scopes or target-system permissions; any separation limitation is identified. | OPEN | | | | |
| 11c | DP11 | Required authorization and approval are enforced before writes; prohibited/unauthorized operations are blocked. | OPEN | | | | |

## 4. Architectural component coverage

| Component | Role | Implementation / evidence | Status / N/A rationale |
|---|---|---|---|
| AC01 | Input Connector & Intake | TBD | OPEN |
| AC02 | Workflow Orchestrator | TBD | OPEN |
| AC03 | Business Configuration | TBD | OPEN |
| AC04 | LLM Task | TBD | OPEN |
| AC05 | Bounded Agent with Tools (optional) | TBD | OPEN |
| AC06 | Knowledge Retrieval / Grounding | TBD | OPEN |
| AC07 | I/O Guardrails & Fallback | TBD | OPEN |
| AC08 | Action Connector | TBD | OPEN |
| AC09 | Human-in-the-Loop Review | TBD | OPEN |
| AC10 | Logging, Monitoring & Evaluation | TBD | OPEN |
| AC11 | Prompt Specification | TBD | OPEN |
| AC12 | Deterministic Rules & Look-ups | TBD | OPEN |
| Enablers | Platform, IAM, data stores, licences/cost | TBD | OPEN |
| Registry | Versioned components and prompts | TBD | OPEN |

## 5. Acceptance case record

| Case ID | Task Card / DP | Test input (safe) | Expected output/action/block/escalation | Actual outcome | Evidence | Status |
|---|---|---|---|---|---|---|
| Normal | TBD | TBD | TBD | Not run | TBD | OPEN |
| Borderline / exception | TBD | TBD | TBD | Not run | TBD | OPEN |

Add relevant failure, permission-denial and retry cases. Record tests not executed as OPEN. Record owner confirmation separately from test execution.

## 6. Summary and decision

| Item | Value |
|---|---|
| Applicable AC mapping | TBD |
| Open risks | TBD |
| Required human decisions | TBD |
| Decision | READY FOR HUMAN REVIEW / BLOCKED |

The agent does not grant ACCEPTED. Acceptance requires satisfied checks and acceptance cases, confirmation by authorized reviewers, and the applicable enterprise release process.

## 7. Review history

| Date | Review phase | Workflow version | Decision | Reviewer |
|---|---|---|---|---|
| — | — | — | — | — |
