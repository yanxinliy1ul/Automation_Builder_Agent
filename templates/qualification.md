# Qualification — <use case>

> Stage 1 · Understand. Derived from Enablement Guidance §2.2–2.3 (`references/enablement-framework.md`) and the Gate in `references/reference-architecture.md` §2 of the `enterprise-architecture` skill. Step IDs refer to [as-is-process.md](as-is-process.md).

| Field | Value |
|---|---|
| Use case folder | `specifications/<use-case>/` |
| Document | Qualification (Gate, Q0, Q1–Q4) |
| Source as-is process / version | as-is-process.md v0.1 |
| Document status | DRAFT |
| Version | 0.1 |
| Last updated | YYYY-MM-DD |
| Owner confirmation | Not confirmed |

Item status: **STATED** · **ASSUMPTION** · **OPEN** · **CONFIRMED** (see `specifications/README.md`).

## 1. Gate · Use-case qualification

Reference architecture: "assess value, feasibility and data readiness before delegating work to AI."

| Aspect | Assessment | Status |
|---|---|---|
| Business value | TBD | OPEN |
| Technical feasibility | TBD | OPEN |
| Data readiness | TBD | OPEN |

## 2. Q0 — Qualify each step

A qualifying step has recurring volume, unstructured input, a clear expected output, and errors that can be caught before they cause harm. Mark each step Go or No-Go with its rationale. Steps that do not qualify remain manual or use standard automation. Only Go steps continue to Q1–Q4.

| Step ID | Step | Recurring volume | Unstructured input | Clear expected output | Errors caught before harm | Q0 Go/No-Go | Rationale | Status |
|---|---|---|---|---|---|---|---|---|
| 1 | TBD | TBD | TBD | TBD | TBD | TBD | TBD | OPEN |

## 3. Q1–Q4 — Analyse Go steps

These questions are analytical aspects, not additional pass criteria. AI is needed only where Q1 applies. If a step involves only Q2 or Q3, standard automation suffices. Q4 is mandatory for each Go step.

| ID | Question | Task Card field |
|---|---|---|
| Q1 | Does it require semantic interpretation? | Box 5 · AI Instructions & Prompt |
| Q2 | Does it require authoritative data? | Box 3 · Business Facts Needed |
| Q3 | Is the logic explicit and stable? | Box 4 · Fixed Rules |
| Q4 | What are the error consequences and control needs? | Boxes 6–7 · Allowed Actions; Human Check & Owner |

| Step ID | Q0 Go/No-Go and reason | Q1 Semantic interpretation | Q2 Authoritative facts | Q3 Fixed rules | Q4 Permissions and review | Status |
|---|---|---|---|---|---|---|
| TBD | TBD | TBD | TBD | TBD | TBD | OPEN |

## 4. Resulting treatment per step

| Step ID | Treatment | Basis | Task Card field(s) |
|---|---|---|---|
| TBD | AI-supported / standard automation / manual | No-Go → manual or standard automation; Go with Q1 → AI-supported; Go with only Q2/Q3 → standard automation | TBD |

## 5. Confirmation

Deliverable of Understand: as-is process with Go/No-Go decisions and aspects for each Go step.

| Item | Value |
|---|---|
| Confirmed by (role) | — |
| Date | — |
| Confirmed version | — |
| Remarks | — |
