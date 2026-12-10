# Reference Architecture for Enterprise Agentic AI Workflows

**Status:** Textual companion to Reference Architecture v3; derived from the supplied diagram. DP11 integration guidance is an explicit extension based on the separately supplied principle title, not a change to the original figure.

![Original Reference Architecture v3](reference-architecture.png)

## 1. Purpose and scope

This reference architecture provides a reusable structure for AI-supported, information-intensive tasks in industrial enterprise indirect functions. It combines deterministic task-level orchestration with language-model capabilities and, where necessary, bounded tool-using autonomy. It separates business configuration, interpretation, authoritative data, control logic, enterprise integration and human oversight. It is a logical architecture, not a prescribed one-to-one mapping to n8n nodes. A workflow instantiates the applicable components according to its task specification; optional components need not be included without a justified requirement.

The architecture describes the **target business workflow**, not the architecture of the Copilot-based development agent that builds it.

## 2. Architectural layers

### Human
- **Use-Case Qualification (Gate):** assess value, feasibility and data readiness before delegating work to AI. Use the qualification procedure in [Enablement Framework](enablement-framework.md).
- **Human-in-the-Loop Review (AC09; DP06, DP07):** approval gates and reasoned feedback through Jira, e-mail, Teams or feedback forms. Review scope and timing depend on risk; the reviewer remains responsible for the authorized outcome.
- **Business Configuration (AC03; DP08):** business-owned categories, rules and recipients, consumed by the workflow rather than invented by the model.

### Interfaces
- **Input Connector & Intake (AC01; DP04):** receives e-mails, portal records, forms or other approved inputs; preserves source identifiers. Uses system APIs or an MCP server.
- **Action Connector (AC08; DP06):** performs authorized routing, ticket operations or draft-reply actions through system APIs or an MCP server. A proposed action is distinct from permission to execute it.

### Agentic Workflow System
The component registry contains versioned components and prompts (DP09). Fixed task-level orchestration (DP01) and minimum sufficient autonomy (DP02) determine when and in which order rule and LLM steps run.

| ID | Component | Responsibility | DP in v3 figure |
|---|---|---|---|
| AC02 | Workflow Orchestrator | Controls deterministic flow, branches and fallback paths; invokes required components at defined stages. | DP01, DP05 |
| AC05 | Bounded Agent with Tools (optional) | Selects tools or intermediate steps only where needed; operates within allowlisted tools and step limits. MCP tools and optional A2A delegation can support this capability. | DP02 |
| AC12 | Deterministic Rules & Look-ups | Evaluates fixed business rules, routing tables, case/key look-ups and fallback rules using approved business configuration. | DP01, DP05 |
| AC11 | Prompt Specification | Specifies role/task, definitions, judgement criteria, examples where justified, and output schema. | DP03, DP09 |
| AC04 | LLM Task | Performs semantic interpretation, extraction, classification or summarization within its assigned scope. | DP03, DP04 |
| AC07 | I/O Guardrails & Fallback | Checks schema, completeness and applicable confidence/uncertainty criteria; directs invalid or ambiguous results to a defined fallback. | DP05 |
| AC06 | Knowledge Retrieval / Grounding | Retrieves evidence or authoritative business facts from permitted sources, RAG or business-system queries. | DP04 |
| AC10 | Logging, Monitoring & Evaluation | Provides cross-cutting traceability, operational monitoring and evaluation of workflow outcomes. | DP10, DP04, DP07 |

**LLM Service:** provides general-purpose models through an approved provider API (e.g., Azure OpenAI); enables AC04 and AC05. It is not the source of authoritative enterprise facts or mandatory business rules.

The diagram groups AC12 into Logic; AC11, AC04 and AC07 into Cognition; AC06 and the LLM Service into Knowledge & Model. The orchestration layer governs their use rather than delegating the whole process to the LLM.

### Enablers
- Low-code platform and hosting (e.g., n8n).
- IAM and credentials (roles and access rights).
- Data stores (tables, SharePoint or other approved storage).
- Licences and cost (models, storage and other resources).

### Communication and protocols
- Enterprise system ↔ workflow: REST, OData, Graph APIs or webhooks, as applicable.
- Model/agent ↔ tools and data: MCP where applicable.
- Agent ↔ agent: A2A, optional and only where justified.
- Human ↔ system: Jira, e-mail, Teams or other approved channels.

MCP is a communication mechanism, not a mandatory architectural component for every integration. A2A is optional. The protocol does not replace access controls.

## 3. Illustrative logical data and control flow

The diagram is a logical structure, not a universal linear execution sequence. The following is an illustrative instantiation; actual order and branching come from the Task Card and as-is process.

1. Qualify the use case and establish the business configuration and permitted actions.
2. Receive the input via AC01 and retain source identifiers.
3. AC02 controls the task sequence, invokes AC12 for deterministic logic and AC06 for authoritative facts when needed.
4. For semantic tasks, AC11 specifies the prompt and AC04 performs the task using the LLM Service. AC05 is used only when dynamic tool selection or intermediate steps are justified and bounded.
5. AC07 validates relevant inputs/outputs and selects the specified fallback if required. Deterministic rules remain outside model judgement.
6. AC09 performs risk-dependent review or approval when required, with evidence and meaningful reviewer control.
7. AC08 performs only the authorized action after relevant checks and approvals. Failed or prohibited actions follow the defined fallback rather than silently proceeding.
8. AC10 captures appropriate evidence throughout execution; evaluate quality, reliability and business value against agreed criteria.

## 4. DP11 — proposed integration interpretation

DP11 (Separated, access-bounded integration) is supplied separately and is not labelled in the original v3 figure. Apply it across AC01, AC06, AC08 and AC05 where used, supported by IAM & Credentials: distinguish read/retrieval capabilities from write/action capabilities; enforce task-specific least privilege; prevent bypass of required action controls. Prefer separate credentials or scopes where supported and document limitations where separation cannot be enforced. This is a proposed mapping for implementation review, not an additional AC identifier or a revision of the diagram.

## 5. Implementation guidance for the development agent

Read the Task Card, [Design Principles](design-principles.md) and [Architecture Checklist](architecture-checklist.md) before proposing a workflow. Map applicable requirements to AC identifiers, identify existing approved reusable components, and document justified non-applicability. Use official n8n skills for platform-specific implementation details. Do not invent business rules, thresholds, recipients, credentials or integration permissions. Flag unknowns and ask the domain expert or technical owner to resolve them before affected operations. The architecture does not require every logical component to become a separate node or subworkflow.
