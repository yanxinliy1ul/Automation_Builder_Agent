# Design Principles — Enterprise Agentic AI Workflows

**Status:** Explanatory and operational draft derived from the supplied principle titles, Reference Architecture v3, and Enablement Guidance. The titles and identifiers are preserved from the user's latest list. The explanations, implementation guidance and evidence examples below are reconstructed for review; they are not recovered verbatim thesis definitions, validated requirements, or literature justifications. Do not cite this draft as original research evidence.

The Gate precedes the design principles. Apply principles to the relevant scope and justify non-applicability. The examples describe possible implementations rather than mandatory n8n node types or fixed thresholds.

## Gate · Use-case qualification
**Intent:** Establish whether a selected task merits AI support before designing the workflow.

**Explanation:** Consider business value, technical feasibility and data readiness. The Enablement Guidance operationalizes task qualification (Q0) using recurring volume, unstructured input, clear expected output and errors that can be caught before harm. Steps that do not qualify remain manual or use standard automation. For qualified steps, Q1–Q4 identify the needed aspects; AI is used only where semantic interpretation is necessary.

**Implementation guidance:** Record the as-is step, expected outcome, available sources, error consequences and Go/No-Go decision. Do not force AI into deterministic tasks.

**Evidence:** Qualification record and rationale, confirmed with the domain expert.

## DP01 Fixed task-level orchestration
**Intent:** Preserve predictable process control while delegating only appropriate tasks to AI.

**Explanation:** The workflow defines task order, branches, mandatory checks and fallback routes. The model performs assigned semantic work within that structure rather than deciding the entire business process. Internal tool selection can be bounded under DP02 without giving up task-level control.

**Implementation guidance:** Implement explicit orchestration and stable rules in workflow control logic. Ensure mandatory checks cannot be skipped by model output. Use deterministic nodes or reusable rule components where appropriate.

**Evidence:** Workflow graph, rule definitions and branch/fallback tests (AC02, AC12).

## DP02 Minimum sufficient autonomy
**Intent:** Use no more autonomy than the task requires.

**Explanation:** Prefer deterministic automation for stable rules and a scoped LLM task for semantic interpretation. Introduce a tool-using agent only when the task benefits from dynamically selecting tools or intermediate steps. Bound its decisions, available tools and execution budget.

**Implementation guidance:** Document why autonomy is needed; define allowed tools, task boundary, stopping conditions, step limits and fallback where an agent is used. Do not grant unrelated capabilities.

**Evidence:** Autonomy rationale and tool/step restrictions, with boundary tests where applicable (AC05 optional).

## DP03 Structured prompt engineering
**Intent:** Translate business expectations into clear, testable AI instructions.

**Explanation:** Specify task and scope, input and context, interpretive criteria, uncertainty and constraints, and output format. Keep mandatory deterministic rules outside the prompt. The domain expert reviews business content.

**Implementation guidance:** Use the structured prompt in Enablement Guidance Box 5; do not invent missing criteria. Omit examples by default; use balanced synthetic examples if needed. Validate against acceptance cases.

**Evidence:** Versioned prompt, Task Card, expected output fields and test results (AC11, AC04).

## DP04 Grounding and traceability
**Intent:** Anchor model-supported outcomes in permitted, identifiable evidence and make them traceable.

**Explanation:** Authoritative business facts come from approved sources, not unsupported model assumptions. Preserve input identifiers and relevant source references so outputs can be checked against their origin. Missing or conflicting evidence must be handled explicitly.

**Implementation guidance:** Retrieve facts via approved look-ups or grounding components; require source references where relevant; record appropriate execution evidence without unnecessary sensitive content. Flag missing/ambiguous data instead of fabricating it.

**Evidence:** Source identifiers, approved-source mapping, example evidence-linked outputs and execution records (AC01, AC04, AC06, AC10).

## DP05 I/O guardrails with fallbacks
**Intent:** Prevent unsuitable inputs or outputs from propagating into uncontrolled actions.

**Explanation:** Validate inputs and outputs against the task's required schema, completeness, allowed values and applicable uncertainty criteria. Define explicit fallback paths for invalid data, ambiguous results and operational errors. Model confidence, if used, is not proof of correctness.

**Implementation guidance:** Apply schema/field checks, deterministic conditions, bounded retry for transient failures where justified, and escalation or safe termination. Block affected actions when mandatory checks fail. Specify the response to missing data and failed actions.

**Evidence:** Validation rules, error branches, failure/exception tests and logs (AC02, AC07, AC12).

## DP06 Risk-tiered human-in-the-loop
**Intent:** Match human involvement to the consequences of error and the nature of the action.

**Explanation:** Not all tasks require the same review. Define which decisions or actions may proceed automatically and which need prior approval, escalation or other review based on assessed risk. A draft, internal notification and consequential write need not have identical controls.

**Implementation guidance:** Use observable review conditions and authorized reviewers; enforce approval before consequential actions where required. Define a fallback when reviewers are unavailable. Do not invent risk thresholds or approval policy.

**Evidence:** Risk and action assessment, approval conditions, review paths and tests showing required actions are blocked pending approval (AC08, AC09).

## DP07 Meaningful human oversight
**Intent:** Make human review effective rather than a nominal approval step.

**Explanation:** The reviewer needs sufficient evidence and context to understand the output and uncertainty, challenge or correct it, and reject or escalate where appropriate. Human responsibility and reasoned feedback must remain clear.

**Implementation guidance:** Present input evidence, proposed result/action, relevant uncertainty and review options. Identify the owner; capture appropriate review decisions and feedback. Do not treat silence or a superficial acknowledgement as approval unless explicitly authorized by policy.

**Evidence:** Review interface or message, reviewer responsibilities, decision records and feedback samples (AC09, AC10).

## DP08 Business-owned configuration
**Intent:** Keep business decisions under the ownership of domain experts.

**Explanation:** Categories, routing recipients, thresholds and other changeable business rules should be maintained through an approved configuration mechanism rather than hidden in model behaviour or duplicated across workflow code. Technical owners retain responsibility for safe integration and changes.

**Implementation guidance:** Identify owners and configuration sources; separate business settings from technical implementation; validate and version changes as appropriate. Do not substitute invented defaults for unconfirmed rules.

**Evidence:** Business configuration inventory, ownership and approved source/version, with a configuration change test where applicable (AC03; consumed by AC12).

## DP09 Modular, versioned blocks
**Intent:** Support reuse, maintainability and controlled evolution.

**Explanation:** Encapsulate reusable workflow functions and prompts as configurable components with explicit responsibilities and interfaces. Track versions so changes can be reviewed and reproduced. Modularity is logical; unnecessary fragmentation is not required.

**Implementation guidance:** Check the approved component registry before creating a new component. Reuse existing connectors, rule/AI blocks or error handlers when suitable. Define inputs/outputs, dependencies and versions. Keep prompts and configuration traceable.

**Evidence:** Component mapping, interface definitions, version references and change records (component registry, AC11).

## DP10 Evaluation and value measurement
**Intent:** Assess whether the workflow works reliably and creates business value.

**Explanation:** Evaluation extends beyond successful execution. Define acceptance cases and collect suitable evidence of task quality, operational reliability and business value over time, including human effort and relevant AI/platform costs where applicable. Compare against agreed baselines when available.

**Implementation guidance:** Establish metrics and data collection appropriate to the workflow; include normal and exception cases; capture execution outcomes and relevant resource use. Distinguish observed results from estimates and planned measurements. Do not claim ROI or quality without evidence.

**Evidence:** Acceptance results, monitoring/logging design, evaluation protocol, baseline and cost/time measurements where available (AC10).

## DP11 Separated, access-bounded integration
**Intent:** Separate retrieval from actions and restrict integration permissions to the intended task.

**Explanation:** Reading enterprise information does not imply authorization to modify enterprise state. Separate read and write capabilities and apply least privilege to tools, credentials and target-system operations. Prompt restrictions alone do not enforce security.

**Implementation guidance:** Enumerate permitted and prohibited systems/operations; separate retrieval and action interfaces or credentials/scopes where supported; enforce required authorization and approval at the action boundary. If the platform cannot enforce the required separation, document the gap and do not proceed with the affected action until resolved.

**Evidence:** Read/write permission matrix, sanitized credential/scope configuration, authorization design and permitted/denied operation tests. Proposed mapping: AC01, AC06, AC08, AC05 where applicable, plus IAM & Credentials.

## Source consistency notes

- The original v3 figure lists DP01–DP10. DP11 is included here from the separately supplied list; its component mapping and detailed wording require confirmation.
- The figure calls DP09 “Modular, versioned building blocks” and DP10 “Continuous evaluation and value measurement”. This file uses the latest supplied titles, preserving the substantive continuity rather than changing identifiers.
- No numerical retry limit, confidence threshold, mandatory risk taxonomy, metric target or specific credential permission has been inferred as a universal requirement.
