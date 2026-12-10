# Enablement Framework — From Business Process to AI-Supported Workflow

**Source:** Enablement Guidance, supplied six-page PDF, Sections 1–6. This Markdown adaptation preserves the three stages, task-level qualification, eight Task Card fields and role boundaries. The final section adds proposed instructions for a Copilot-based development agent; those instructions are not part of the original guidance or evidence of independent non-technical implementation.

## 1. Purpose and scope

Help domain experts, with or without a technical background, apply the reference architecture and design principles to a selected information-intensive business process. The work moves from the current process to a to-be specification and finally to an instantiated, tested workflow. The guidance covers selected processes rather than complete end-to-end lifecycles.

| Stage | Input | Output | Responsibility |
|---|---|---|---|
| 1 · Understand | Current business process as described by domain experts | As-is process with an AI-fit decision for every step | Domain expert |
| 2 · Specify | Qualified (Go) steps with their analytical aspects | To-be specification (Task Cards) | Domain expert |
| 3 · Build | To-be specification | Instantiated workflow tested against acceptance cases | Technical builder; domain expert confirms |

## 2. Understand — Map the as-is process and check whether AI fits

### 2.1 Map the process

Record the actual steps in the order they occur. Each step is one task. Do not start by choosing an AI model or n8n node.

| Step ID | Step (task) | Who performs it | Rules and approvals | System |
|---|---|---|---|---|
| 1 | TBD | TBD | TBD | TBD |
| 2 | TBD | TBD | TBD | TBD |

### 2.2 Q0 — Qualify each step

Ask whether the task is worth delegating to AI. A qualifying step has recurring volume, unstructured input, a clear expected output, and errors that can be caught before they cause harm. Mark each step Go or No-Go with its rationale. Steps that do not qualify remain manual or use standard automation. Only Go steps continue to the analytical questions.

### 2.3 Q1–Q4 — Analyse qualified steps

A step may involve several aspects. These questions are analytical aspects, not additional pass criteria.

| ID | Question | Criteria and analytical aspect | Task Card field |
|---|---|---|---|
| Q1 | Does it require semantic interpretation? | Unstructured text, varying wording, classification, extraction or drafting where fixed keywords fail; AI-supported interpretation | Box 5 · AI Instructions & Prompt |
| Q2 | Does it require authoritative data? | Catalogues, IDs, dates, directories or routing tables from approved sources; authoritative business facts | Box 3 · Business Facts Needed |
| Q3 | Is the logic explicit and stable? | Thresholds, duplicate checks, calculations, fixed routing or compliance logic; deterministic rules | Box 4 · Fixed Rules |
| Q4 | What are the error consequences and control needs? | Permitted/prohibited actions and observable review conditions; permissions and human oversight | Boxes 6–7 · Allowed Actions; Human Check & Owner |

AI is needed only where Q1 applies. If a step involves only Q2 or Q3, standard automation suffices. Q4 is mandatory for each qualified step.

| Step ID | Q0 Go/No-Go and reason | Q1 Semantic interpretation | Q2 Authoritative facts | Q3 Fixed rules | Q4 Permissions and review |
|---|---|---|---|---|---|
| TBD | TBD | TBD | TBD | TBD | TBD |

**Deliverable:** As-is process with Go/No-Go decisions and aspects for each Go step.

## 3. Specify — Define facts, rules, AI instructions and controls

### 3.1 Group qualified steps into Task Cards

Complete one Task Card per workflow, not per step. Group qualified steps sharing one trigger and leading to one final output. A process usually needs one or two cards. List multiple AI steps separately in Box 5 so autonomy and review can be decided per step. Intermediate step inputs/outputs and technical wiring (APIs, schemas) are resolved in Build. Mark uncertain fields as open rather than inventing answers.

### 3.2 Task Card template

**Workflow / process:** TBD  
**Domain expert / owner:** TBD  
**Source as-is process / version:** TBD

| Box | Field | Guiding questions | Building block |
|---|---|---|---|
| 1 | Goal & Output | What final output should the workflow produce? What is explicitly out of scope? | Workflow block |
| 2 | Trigger & Input | What starts the workflow? What data or documents arrive? | Input block |
| 3 | Business Facts Needed | Which facts must be retrieved, from which approved source? What if missing or conflicting? Facts are looked up, e.g., who owns course X. | Data lookup block |
| 4 | Fixed Rules | Which explicit, stable rules always run deterministically, e.g., deduplication, thresholds, fixed routing? | Rule block |
| 5 | AI Instructions & Prompt | For each AI step, supply the structured prompt described below. | AI block |
| 6 | Allowed Actions | Which systems and operations are permitted or prohibited? Assess e-mails and notifications by recipient, content and consequence. | Action block |
| 7 | Human Check & Owner | Who reviews and owns the outcome? What observable condition triggers review? What if the reviewer is unavailable or the action fails? | Review block |
| 8 | Acceptance Cases | Define one normal and one borderline/exception case, with expected output and whether actions are blocked or escalated. | Test block |

Copy the following fields for each Task Card and fill with domain-expert answers:

```text
Task Card ID / workflow:
Box 1 — Goal & Output:
Box 2 — Trigger & Input:
Box 3 — Business Facts Needed (approved sources and missing/conflicting data):
Box 4 — Fixed Rules:
Box 5 — AI Instructions & Prompt (repeat for every AI step):
Box 6 — Allowed Actions (permitted and prohibited):
Box 7 — Human Check & Owner (condition, owner, fallback):
Box 8 — Acceptance Cases (normal and borderline/exception, expected result):
Open issues:
```

### 3.3 Structured prompt for Box 5

For each AI step, prepare a prompt with the following five sections. The domain expert reviews its business content before implementation.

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

Prompt-generation rules: use supplied business requirements only; flag missing or conflicting rules instead of inventing them. Omit examples by default; where needed, use synthetic examples with balanced category coverage. Validate the prompt against the Task Card and Box 8 cases before use.

### 3.4 Worked example — internal meeting action-item triage

Adapted from the supplied PDF, pp. 4–5. This is a generic illustrative example, not a real enterprise configuration or a universal policy.

| Box | Example answer |
|---|---|
| 1 | Extract action items from weekly meeting notes into a draft list for confirmation; no Jira ticket creation or project deadline changes. |
| 2 | Meeting notes uploaded to team folder, with date, attendees and unstructured text. |
| 3 | Approved active project-member directory for name/role/e-mail matching. If no owner or two matches, leave blank and flag Owner unclear. |
| 4 | Skip meeting IDs already logged. Default due date +7 days only if the item explicitly says “next week” without a date. |
| 5 | Identify concrete action commitments and mentioned owners; use meeting notes and approved directory only. General discussion is not an action. Quote exact evidence, flag vague scope/ownership, invent no deadlines, assignees or tasks. Output action, evidence, candidate owner and clarity flag. Do not create tasks or set deadlines. |
| 6 | Read notes and directory only; write only to Draft Action Items staging list. No live task creation or attendee e-mails. |
| 7 | Project lead reviews staging list before confirmation; mandatory review for flagged items. Example fallback: lead absent over 48 hours → deputy; parsing failure → log and notify lead. |
| 8 | Normal: clear commitment/known owner → staged with evidence pending confirmation. Borderline: two people named Alex → block task creation and escalate Owner unclear. |

**Deliverable:** Completed Task Cards forming the to-be specification; unresolved issues are explicit.

## 4. Build — Implement and validate the workflow

The technical builder takes the relevant reusable building blocks identified on the Task Card, configures them with its content, connects them in the order established in Understand, and runs the acceptance cases before use. The domain expert owns the business specification and confirms the acceptance cases are met. Whether several AI steps run in one block is a Build decision, not a Specify decision.

**Deliverable:** Instantiated workflow on the reference architecture with acceptance-case results and domain-expert confirmation. Until testing and confirmation occur, report it as proposed or implemented but not yet accepted.

## 5. Key terms

- **As-is process:** current process as practised today, step by step.
- **Step (task):** unit of work at which AI fit, autonomy and review are decided.
- **Go / No-Go:** Q0 outcome on AI suitability.
- **Task Card:** one-page specification of one workflow containing eight fields.
- **To-be specification:** completed Task Cards handed from Specify to Build.
- **Building block:** reusable, configurable component implementing a Task Card field.
- **Instantiated workflow:** workflow built from blocks and tested against acceptance cases.

## 6. Proposed adaptation for the n8n Development Agent

These are implementation instructions added for the development agent; they do not replace the original three-stage method or redistribute ownership.

- During Understand, help the domain expert elicit the actual process, qualify each step and record Q1–Q4. Never infer approval or business requirements from silence.
- During Specify, draft Task Cards from confirmed answers, show unresolved fields, keep facts, fixed rules, AI instructions and allowed actions distinct, and request confirmation from the owner.
- During Build, act as a technical assistant to the builder: map Task Cards to applicable ACs and DPs, inspect available approved components and n8n skills, propose an implementation and review it against [Architecture Checklist](architecture-checklist.md). Obtain explicit authorization before changing or executing remote workflows.
- Use synthetic or approved test data and preserve normal/exception test evidence. A successful static validation is not equivalent to passing acceptance cases. The domain expert confirms the outcome; the agent must not claim confirmation on their behalf.
