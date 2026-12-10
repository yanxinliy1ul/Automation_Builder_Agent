# Architecture Conformance Checklist

**Status:** Proposed operational review instrument derived from Reference Architecture v3, the supplied DP01–DP11 titles and Enablement Guidance. It is not a validated research evaluation instrument and does not replace acceptance tests, enterprise authorization or formal evaluation. DP11 mapping is provisional.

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

Use one status per check: **PASS** (verified evidence), **FAIL** (evidence of non-conformance), **OPEN** (missing evidence or unresolved decision), **N/A** (justified non-applicability). At design time, a planned control is OPEN until implemented or otherwise verified at the relevant review phase. Record evidence and rationale; never assume conformance merely because a node or prompt exists. For N/A, explain why the principle/check does not apply. This checklist is for design and implementation review, not a numerical score or substitute for risk assessment.

## 2. Qualification and specification

| Check | Review question | Expected evidence |
|---|---|---|
| G-01 | Is the selected process scoped and described as it is practised? | As-is process, tasks, performers, rules/approvals and systems |
| G-02 | Does every step have a justified Q0 Go/No-Go decision using the guidance criteria? | Qualification record, volume/input/output/error considerations |
| G-03 | Are Go steps analysed across Q1–Q4, with Q4 answered for each? | Aspect mapping; no unnecessary AI for only Q2/Q3 |
| G-04 | Is each workflow specified by one Task Card grouped by trigger and final output, with all eight boxes addressed? | Task Card; explicitly open fields; separate AI steps in Box 5 |
| G-05 | Has the domain expert confirmed business requirements, permitted actions and acceptance expectations? | Owner confirmation or OPEN issues |

## 3. Design principle checks

| ID | Principle | Check | AC / source | Evidence to inspect |
|---|---|---|---|---|
| 01a | DP01 | Explicit task sequence, branches and fallback routes are defined. | AC02 | Workflow graph, Task Card, branch definitions |
| 01b | DP01 | Mandatory stable logic is deterministic, not delegated to an LLM. | AC12 | Rules, IF/Switch or equivalent implementation, tests |
| 02a | DP02 | AI is limited to justified semantic work; autonomy choice is explained. | AC04, AC05 | Q1 mapping, rationale for fixed LLM task or bounded agent |
| 02b | DP02 | If an agent is used, tools, task boundary, step limits and stopping/fallback behaviour are specified and enforced as supported. | AC05 | Tool allowlist, limits and boundary test evidence |
| 03a | DP03 | Each AI step has all five structured prompt sections and no invented business criteria. | AC11, AC04 | Prompt, Task Card Box 5, owner review |
| 03b | DP03 | Prompt output fields and allowed values are specified and tested; fixed rules remain in Box 4. | AC11, AC07 | Output contract and acceptance tests |
| 04a | DP04 | Input/source identifiers and approved authoritative sources are preserved. | AC01, AC06 | Input mapping, source list, data provenance |
| 04b | DP04 | Evidence links and missing/conflicting data handling are implemented where relevant. | AC04, AC06, AC10 | Example outputs, trace records, exception tests |
| 05a | DP05 | Relevant input/output schema, completeness and allowed-value checks exist. | AC07 | Guardrail definitions, invalid-data tests |
| 05b | DP05 | Invalid, ambiguous and failed operations take explicit safe fallback paths; retry is bounded if used. | AC02, AC07, AC12 | Fallback logic, error tests and logs |
| 06a | DP06 | Action consequences and risk-dependent review requirements are specified. | AC08, AC09 | Box 6–7, review policy, owner |
| 06b | DP06 | Required approval cannot be bypassed and unavailable reviewers/action failures have fallback paths. | AC08, AC09 | Approval gate, rejection/timeout tests |
| 07a | DP07 | Reviewer receives evidence, proposed result and relevant uncertainty, with meaningful ability to challenge/correct/reject. | AC09 | Review screen/message and reviewer scenario |
| 07b | DP07 | Responsibility and appropriate reasoned feedback/review decisions are traceable. | AC09, AC10 | Owner, review records, feedback capture |
| 08a | DP08 | Business-owned configuration is identified with owner and approved source. | AC03 | Categories, rules, recipients, ownership |
| 08b | DP08 | Changeable business settings are separated from model instructions or duplicated implementation logic where applicable. | AC03, AC12 | Configuration references, change procedure |
| 09a | DP09 | Approved reusable blocks have been considered; selected components have clear responsibilities and interfaces. | Component registry | Reuse mapping, inputs/outputs, dependency list |
| 09b | DP09 | Relevant component and prompt versions and changes are identifiable. | Component registry, AC11 | Version references, repository/change records |
| 10a | DP10 | Normal and borderline/exception acceptance cases have expected results and actual results when run. | AC10, Box 8 | Acceptance test record, owner confirmation |
| 10b | DP10 | Relevant monitoring captures operational outcomes, reliability and quality evidence. | AC10 | Logging/monitoring design and representative logs |
| 10c | DP10 | Appropriate value metrics and baseline/measurement plan are defined; measured values are distinguished from estimates. | AC10 | Evaluation plan, time/cost/volume data where applicable |
| 11a | DP11 | Read/retrieval capabilities and write/action capabilities are distinguished, with explicit allowed/prohibited operations. | AC01, AC06, AC08, AC05* | Permission matrix, Box 6, tool boundaries |
| 11b | DP11 | Task-scoped least privilege is enforced via credentials, scopes or target-system permissions; any separation limitation is identified. | IAM & Credentials, AC08* | Sanitized permission configuration, security review |
| 11c | DP11 | Required authorization and approval are enforced before writes; prohibited/unauthorized operations are blocked. | AC08, AC09* | Permitted/denied operation tests, approval evidence |

* DP11 mappings are proposed extensions, not labels in the original v3 figure. AC05 is optional. Do not expose credentials or run real unauthorized actions to obtain test evidence; use approved safe test methods.

## 4. Architectural component coverage

For each applicable component, document its implementation or planned implementation, evidence and status. An AC may map to multiple nodes or share a block with other ACs. Do not create unnecessary nodes just to populate the table.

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

Add relevant failure, permission-denial and retry cases according to the task. Record tests not executed as OPEN. Use static validation separately from runtime and business acceptance. Record owner confirmation separately from test execution.

## 6. Proposed agent review output and decision rules

For each applicable check return `check_id`, `dp`, `status`, `evidence`, `rationale`, `required_change`, and `owner` where known. Evidence may include node names, configuration paths, sanitized tool/permission descriptions, test IDs, or source sections. Do not invent evidence or report PASS based solely on a proposal. Record a summary of applicable AC mappings, open risks, and required human decisions.

Suggested review decision (engineering adaptation, not part of the original research):

- **READY FOR HUMAN REVIEW:** design and evidence are documented; remaining issues are disclosed. This does not authorize implementation or execution.
- **BLOCKED:** unresolved required permissions, business requirements or safety/approval controls prevent affected work or deployment; propose a resolution and do not perform the affected operation.
- **ACCEPTED:** only after required checks and acceptance cases are satisfied, authorized reviewers have confirmed the outcome and the applicable enterprise release process is followed. The agent cannot grant acceptance on their behalf.

Required security or approval controls must not be bypassed by marking them N/A. A missing capability is an implementation gap, not automatic compliance. The development agent must obtain explicit permission for remote changes and separate authorization for execution, activation, publishing or deployment. These development-time safeguards are distinct from the target business workflow's runtime HITL controls.
