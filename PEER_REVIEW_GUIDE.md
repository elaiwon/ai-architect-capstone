# Peer Review Guide

Peer review is one of the highest-value activities in this course. Reviewing other architectures builds pattern recognition faster than any lecture — you see how other architects approached the same problem you just worked through, and you have to articulate why something does or doesn't work.

This guide explains how to leave a useful review and what the rubric is measuring.

---

## How to Submit a Review

1. Go to the [open PRs](../../pulls) and find a submission that hasn't been reviewed yet (or has only one review)
2. Open the PR and read the proposal (linked from the PR description) and watch at least 5 minutes of the presentation
3. Click **Files changed**, then click **Review changes**
4. Write your review in the **Review summary** box using the rubric structure below
5. Select **Comment** (not Approve or Request changes — you're a peer, not a gatekeeper)
6. Submit

Your review should be specific enough that the author knows what to improve, not just whether they passed or failed.

---

## Rubric

### Written Proposal (80 points)

**Section 1 — Problem Framing (15 points)**

| Score | What it looks like |
|---|---|
| 13–15 | Feasibility assessment applies the Module 1 framework with specific criteria. Problem is decomposed into 3+ discrete AI sub-tasks, each correctly mapped to a pattern. Metrics are specific and measurable (e.g., "increase checkout conversion from 2.3% to 3.1%" not "improve user experience"). Top risks are named and clearly tied to the architecture decisions. |
| 8–12 | Framework is applied but at a surface level. Sub-tasks identified but pattern mapping may miss one. Metrics are directional rather than specific. Risks are real but generic (not scenario-specific). |
| 0–7 | Problem framing is vague or technology-first. Metrics are not measurable. Risks are not identified or are entirely generic. |

*What to look for:* Is the business problem stated in business terms before the technology? Are the success metrics something the business would actually track, or are they model performance metrics dressed up as business metrics?

---

**Section 2 — System Architecture (20 points)**

| Score | What it looks like |
|---|---|
| 17–20 | Architecture diagram shows all major components (model serving, vector store if applicable, integration layer, guardrails, caching, human review, monitoring). Every major component decision is explicitly justified — not just listed. Data flow is traced with latency annotations. Integration contract with existing systems is specified. |
| 11–16 | Diagram present and mostly complete but missing some components (often guardrails or monitoring). Rationale is present but may be generic ("we chose OpenAI because it's the best model"). |
| 0–10 | Diagram is a box diagram with no component rationale. Data flow not described. Integration architecture not addressed. |

*What to look for:* Could an engineering team start implementation from this diagram? Is the rationale specific (naming actual products with actual tradeoffs) or generic? Are the latency-sensitive paths identified?

---

**Section 3 — Model Strategy (15 points)**

| Score | What it looks like |
|---|---|
| 13–15 | Build/buy/fine-tune decision applies the five-dimension scorecard with specific scores and justification. Sub-task model selection is specific (naming models, not just "an LLM"). Cost model shows arithmetic at launch and 12-month scale with named assumptions. |
| 8–12 | Decision framework applied but scoring may be generic. Cost model present but may not show the arithmetic. Model selection for sub-tasks may be vague. |
| 0–7 | Model selection is asserted without a framework. Cost model is absent or is a single number without assumptions. |

*What to look for:* Is the build/buy/fine-tune recommendation actually supported by the scorecard, or does the scorecard seem reverse-engineered to support a predetermined answer? Is the cost model arithmetic visible?

---

**Section 4 — Governance and Security (15 points)**

| Score | What it looks like |
|---|---|
| 13–15 | Risks are scenario-specific (not generic AI risks). Guardrails are named with specific implementations — inline vs. async distinction is addressed. Audit design specifies what is logged, retention, and tamper-evidence requirements where applicable. Regulatory mapping translates regulation into architectural constraints. |
| 8–12 | Risks are real but may not be scenario-specific. Guardrails mentioned but may not distinguish inline vs. async. Regulatory section identifies applicable regulations but doesn't translate them into architectural requirements. |
| 0–7 | Governance is generic. Regulatory section lists regulations without architectural implications. No guardrail design. |

*What to look for:* Are the risks specific to this system and scenario, or could they be copy-pasted into any AI system proposal? Does the author know the difference between a policy statement and an architectural decision?

---

**Section 5 — Operational Model (10 points)**

| Score | What it looks like |
|---|---|
| 8–10 | Scaling strategy addresses AI-specific dimensions (token throughput, context window, GPU memory if self-hosted). LLMOps model covers prompt versioning, evaluation gate, and rollback trigger. Production readiness assessment honestly identifies gaps rather than claiming all green. |
| 5–7 | Scaling strategy present but may treat AI workloads like standard web services. LLMOps model mentions prompt management but may not cover the evaluation gate. |
| 0–4 | Operational model is absent or superficial. No LLMOps design. |

*What to look for:* Does the author know what's different about scaling an AI system vs. a standard web service? Does the LLMOps section include an evaluation gate, or does it just say "we'll monitor in production"?

---

**Section 6 — Executive Summary (5 points)**

| Score | What it looks like |
|---|---|
| 5 | Readable by someone who did not read Sections 1–5. Recommendation is stated clearly in the first paragraph. Tradeoffs are explained in business terms. Business case is quantified where possible. |
| 3–4 | Executive summary exists and is mostly non-technical but may still use architectural terminology without explanation. Recommendation present but tradeoffs may be vague. |
| 0–2 | Executive summary is a technical summary rather than a non-technical one. Recommendation buried or missing. |

*What to look for:* Would a CPO who skipped Sections 1–5 leave the executive summary knowing what is being recommended and why? Test by reading only the executive summary — does it stand alone?

---

### Recorded Presentation (20 points)

**Structure and clarity (8 points):** Does the presentation open with the recommendation rather than background? Is the level of detail appropriate for a CTO/VP Engineering audience? Is it within the 10–15 minute window?

**Technical accuracy (7 points):** Are the architectural claims correct? Are tradeoffs accurately characterised — or does the presenter overclaim on one side? Does the presenter know what they're talking about when challenged?

**Objection handling (5 points):** Does the presenter anticipate and directly address 2–3 likely objections from the audience? Are the responses substantive (addressing the actual concern) or dismissive?

---

## What Makes a Review Useful

A useful review:
- References the rubric criteria by name when identifying gaps — "the guardrail design doesn't distinguish inline vs. async (Section 4 rubric)"
- Explains why a design decision is weak, not just that it is — "the cost model doesn't show the arithmetic at 12-month scale, so there's no way to verify the crossover point"
- Notes what's working as well as what's missing — pattern recognition includes recognising good decisions
- Suggests a specific improvement — "consider specifying whether the toxicity filter runs inline before the response reaches the user, or async after"

A review that says "good work, nice architecture, maybe add more detail to the governance section" is not useful feedback. It's also not the kind of review that earns the peer reviewer certificate.

---

## What You're Signing Up For

Peer review is a professional skill — the same skill used in technical design reviews, architecture review boards, and code review. This is practice at scale.

The expectation is: you read the proposal seriously, watch enough of the presentation to have a view on the technical claims, and write a review that the author could act on. That's roughly 1–2 hours per review.

Two reviews to unlock the incentives. More if you find value in it.
