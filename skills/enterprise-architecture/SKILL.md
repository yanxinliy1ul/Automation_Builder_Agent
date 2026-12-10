---
name: enterprise-architecture
description: Apply the enterprise agentic AI reference architecture, DP01–DP11 and Understand–Specify–Build guidance when qualifying, specifying, designing, modifying or reviewing n8n business workflows.
---

# Enterprise Architecture Skill

This entrypoint is a proposed engineering adaptation of the research artifacts. The source artifacts and their draft interpretations remain separate in `references/`.

## Required workflow

1. Read [reference architecture](references/reference-architecture.md) and [design principles](references/design-principles.md). Treat the DP explanations as draft operational interpretations pending owner confirmation; flag conflicts or unknowns.
2. For a new use case or changed business requirements, use [enablement framework](references/enablement-framework.md) to guide Understand and Specify. Confirm Q0, Q1–Q4 and the Task Card with the domain owner. For an existing approved specification, inspect it and identify changes or gaps rather than redoing it unnecessarily.
3. For Build, map the specification to applicable ACs and DPs, inspect approved reusable components where available, and load relevant official n8n skills for implementation. Do not assume a component registry or a credential exists when it has not been supplied.
4. Propose the workflow design, including data flow, fixed rules, model task/autonomy, integrations, guardrails, review, logging and acceptance tests as applicable. Use [architecture checklist](references/architecture-checklist.md) and report evidence and OPEN items before requesting approval.
5. Do not change remote workflows without explicit authorization. Do not execute, publish, activate or deploy without separate authorization and applicable enterprise controls. Use approved test environments/data; do not disclose secrets or confidential data to unauthorized systems.
6. After approved implementation, inspect the actual workflow and review it against the checklist. Distinguish static validation from executed tests and domain-expert confirmation. Report deviations, blocked checks and unverified assumptions; do not claim compliance or acceptance without evidence.

Enterprise policies and enforced permissions take precedence over this skill. Do not treat Markdown instructions as a security boundary. Do not silently override approved business requirements or modify the research artifacts. If official n8n skills and enterprise requirements conflict, flag the conflict and seek resolution rather than bypassing controls.

## Specification management

This section is an engineering adaptation for persistence. It does not change the three stages, Q0–Q4, the eight Task Card fields or the checklist.

Persist each business use case in `specifications/<use-case>/` as described in `specifications/README.md`. Create each document from the template of the same name in `templates/`, only when its stage is reached:

| Stage | Documents | Source reference |
|---|---|---|
| Understand | `open-questions.md`, `as-is-process.md`, `qualification.md` | [enablement framework](references/enablement-framework.md) §2 |
| Specify | `task-card.md` | [enablement framework](references/enablement-framework.md) §3 |
| Build (design) | `workflow-design.md` | [reference architecture](references/reference-architecture.md), [design principles](references/design-principles.md) |
| Build (review) | `conformance-report.md` | [architecture checklist](references/architecture-checklist.md) |

- Before starting, check `specifications/` for an existing folder and resume it instead of creating a duplicate.
- When resuming, read `open-questions.md` first, then the other documents. Continue from the recorded stage and next step. Do not ask again for recorded information.
- Mark each requirement `STATED`, `ASSUMPTION`, `OPEN` or `CONFIRMED`. Only the domain expert's explicit confirmation sets `CONFIRMED`.
- Enter Specify after the domain expert confirms the Understand deliverable, or explicitly decides to proceed with recorded OPEN items. Enter Build after Task Card confirmation (G-05). Implement only after the design review and explicit build approval.
- Specification files stay local and excluded from Git. Do not store credentials, personal data or confidential content. Use roles, data categories and synthetic examples.
