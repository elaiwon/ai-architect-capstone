# AI Architecture Proposal — ShopSphere AI Recommendation and Search Platform

**Scenario C — RetailMind**  
**Submitted by:** _EXAMPLE (reference submission)

> **Note for students:** Real submissions should be PDF. This example is in Markdown so it's readable in the browser. The content and structure are what matter — follow this as a template, not the file format.

---

## Executive Summary

ShopSphere should replace its rule-based recommendation engine with a three-capability AI system: personalised product recommendations, natural-language conversational search, and a conversational shopping assistant for high-consideration purchases. The recommended approach combines a fine-tuned collaborative filtering model for recommendations, a lightweight LLM-assisted query parser layered on top of the existing Elasticsearch infrastructure for conversational search, and Claude Haiku for the shopping assistant. The full system runs on AWS with a shared AI gateway for cost attribution and rate limiting.

The primary tradeoffs in this recommendation: (1) we are not replacing Elasticsearch — we are enhancing it, which reduces risk but means conversational search quality is bounded by Elasticsearch's recall; (2) we are using an API LLM for the shopping assistant rather than a self-hosted model, which keeps operational complexity low but creates a per-conversation cost that must be managed with caching and session limits; (3) personalised recommendations use collaborative filtering rather than a generative model, which is the right tradeoff at 8M SKUs but requires a robust retraining pipeline.

The expected business outcome: a 12–18% increase in conversion rate from the recommendation and search surfaces, based on industry benchmarks for this class of upgrade. We will know it's working when the revenue-per-session metric, tracked in the CDP, increases — not when accuracy metrics on a test set look healthy.

Top risk: seasonal traffic spikes (5× at Black Friday). The architecture is designed for this with autoscaling and cache-first design, but the spike pattern has not been load-tested at 5× yet. Pre-peak load testing is a launch gate.

---

## Section 1 — Problem Framing

### AI Feasibility Assessment

| Dimension | Assessment |
|---|---|
| Error tolerance | Recommendations: medium — a wrong recommendation is annoying, not dangerous. Search: medium — a missed result is a missed sale. Shopping assistant: low — confidently wrong advice on a high-consideration purchase damages trust. |
| Data availability | High — 15M users, rich purchase/browse/review history, 8M SKUs with structured attributes. The training data problem is solved. |
| Latency | Recommendations: ≤ 200ms (page render dependency). Search: ≤ 300ms (user is waiting). Shopping assistant: 1–3s acceptable (user initiated the interaction). |
| Human-in-the-loop | Not applicable — no human review in the recommendation or search path. Shopping assistant: no human in the loop, but graceful escalation to customer service is required for edge cases. |

**Verdict:** Strong AI candidate. Data is rich, error tolerance is manageable, and the current rule-based system has a documented performance ceiling (35% of purchases, flat for two years).

### Problem Decomposition

| Sub-task | AI Pattern | Module mapping |
|---|---|---|
| Personalised product recommendations | Collaborative filtering model + optional LLM-personalized re-ranking | Module 2 (patterns), Module 3 (model selection) |
| Conversational search query parsing | LLM inference pipeline — query → structured filters + refined query → Elasticsearch | Module 2, Module 4 (integration) |
| Conversational shopping assistant | Agentic loop with tool calls to product catalogue, inventory, and pricing APIs | Module 2 (agent architecture), Module 4 |
| Recommendation freshness | Data pipeline — event-driven ingestion from CDP, OMS, PIM | Module 4 (data pipeline) |

### Success Metrics

| Metric | Baseline | Target | Data source |
|---|---|---|---|
| Revenue per session from AI-served surfaces | $4.20 (current rule-based) | $4.75 (+13%) within 6 months | CDP / revenue analytics |
| Conversational search completion rate | N/A (new feature) | ≥ 60% of sessions reach a product page without refinement | Session analytics |
| Shopping assistant satisfaction score | N/A | ≥ 4.1 / 5.0 post-session rating | In-app rating prompt |
| Recommendation latency P95 | N/A | ≤ 200ms | CloudWatch |
| AI cost per session | N/A | ≤ $0.004 | LiteLLM cost attribution |

### Key Assumptions and Risks

**Assumption 1:** Existing Elasticsearch index has sufficient recall for conversational search. The LLM parser enhances query formulation; it does not replace retrieval. If Elasticsearch recall on natural language queries is below 60%, this architecture needs rethinking.

**Assumption 2:** Collaborative filtering is sufficient for recommendations without a generative model. This holds for the general recommendation feed; it may not hold for the shopping assistant's product suggestions where semantic reasoning matters more.

**Risk 1 (highest):** 5× Black Friday traffic spike. The architecture includes autoscaling and caching, but the caching hit rates under spike conditions are theoretical. Mitigation: mandatory load test at 5× three weeks before Black Friday.

**Risk 2:** LLM API provider outage during peak traffic. Mitigation: circuit breaker on all LLM calls; conversational search falls back to keyword Elasticsearch; shopping assistant falls back to a "I'm temporarily unavailable — here's a search link" response.

**Risk 3:** GDPR compliance on EU user data. ShopSphere collects rich behavioural data. EU user data must not be used in training datasets without explicit consent and must not be sent to non-EU API endpoints. Mitigation: EU user traffic routed to a separate inference endpoint in AWS eu-west-1; EU users excluded from collaborative filtering training until consent framework is in place.

---

## Section 2 — System Architecture

### Architecture Diagram

```
                      USER (browser / mobile app)
                               │
                     ┌─────────▼──────────┐
                     │   CloudFront CDN   │
                     └─────────┬──────────┘
                               │
                     ┌─────────▼──────────┐
                     │    API Gateway     │
                     │  (AWS ALB)         │
                     └──┬─────────┬───────┘
                        │         │
            ┌───────────▼──┐  ┌───▼──────────────────┐
            │ Recommendation│  │ Search + Assistant   │
            │ Service       │  │ Services (ECS)       │
            └───────────┬──┘  └───┬──────────────────┘
                        │         │
              ┌──────────▼─────────▼──────────┐
              │     LiteLLM AI Gateway         │
              │  Cost attribution | Rate limit  │
              │  Prompt registry | Routing      │
              └────────┬──────────────┬────────┘
                       │              │
           ┌───────────▼──┐    ┌──────▼────────────┐
           │  Redis Cache  │    │  Anthropic API     │
           │  (L1 exact +  │    │  Claude Haiku      │
           │   L2 semantic)│    │  (query parse +    │
           └───────────────┘    │   assistant)       │
                                └────────────────────┘
                       │
           ┌───────────▼─────────────────────┐
           │  Elasticsearch (existing)         │
           │  Product search + filtering       │
           └──────────────────────────────────┘

DATA LAYER:
  CDP (behaviours) ──► Feature store (Redis) [30s freshness]
  PIM (catalogue)  ──► Feature store + ES    [5min freshness]
  OMS (orders)     ──► Feature store         [1hr freshness]
  Kafka (events)   ──► Feature store         [real-time]

COLLAB FILTERING PIPELINE (offline):
  CDP snapshot (weekly) → training job (SageMaker)
  → model artifact → recommendation service

OBSERVABILITY:
  LiteLLM logs → CloudWatch
  LLM-as-judge (5% sample) → quality dashboard
  Revenue-per-session → CDP analytics
```

### Component Rationale

**LiteLLM AI Gateway:** Three product teams consuming AI capabilities with no shared infrastructure means three cost accounting nightmares, three rate limiting implementations, and three places to update when the model changes. The gateway is the centralized seam. Self-hosted on ECS rather than a managed gateway (AWS Bedrock) because we're not AWS-native across the board and the LiteLLM proxy gives us model-agnostic routing that doesn't lock us into AWS models.

**Claude Haiku for query parsing:** Conversational search has a 300ms P95 budget. Haiku's average first-token latency of ~200ms leaves 100ms for Elasticsearch. Sonnet would produce marginally better query parsing but would blow the latency budget on the 95th percentile. We measured this.

**Redis semantic cache (threshold 0.93):** "I need a birthday gift for a 7-year-old who likes dinosaurs under $40" and "birthday present for a kid who loves dinosaurs, $40 max" are the same query with different words. Exact match cache hits neither; semantic cache hits both. The 0.93 threshold was calibrated offline — below that, wrong cache hits (serving stale parsed intents for meaningfully different queries) became unacceptable at 1 in 50 checks.

**Collaborative filtering (not generative) for recommendations:** At 8M SKUs, a generative model recommending products from a catalogue it has never been trained on produces hallucinated SKU IDs or confident wrong matches. Collaborative filtering is the right architecture for this task at this scale. The LLM's role in recommendations is limited to re-ranking the top-50 CF results with a semantic relevance pass for users with rich context signals (e.g., the shopping assistant session has established the user is shopping for a gift for a 7-year-old).

### Data Flow — Conversational Search Request

```
1. User types: "waterproof hiking boots under $120, women's size 8"
   → [200ms budget for this step]

2. Search Service receives query
   → Semantic cache check (Redis, threshold 0.93) → MISS

3. LiteLLM Gateway → Claude Haiku (query parsing prompt)
   Input: raw query + category taxonomy (~1,200 tokens)
   Output: {
     "filters": {"category": "footwear/hiking", "price_max": 120, "gender": "women", "size": "8"},
     "refined_query": "waterproof hiking boots women",
     "query_type": "filter_heavy"
   }
   Latency: ~180ms (P50); ~280ms (P95)

4. Output validation: schema check + filter value validation
   (price_max must be > 0; category must exist in taxonomy)

5. Elasticsearch query: refined_query + filters applied
   Latency: ~40ms (existing infrastructure SLA)

6. Cache write: (original_query_embedding, parsed_intent) → Redis TTL 1hr

7. Response: ranked product list returned to frontend
   Total latency (steps 2–7): ~250ms P50, ~350ms P95
```

### Integration Architecture

**Existing systems integration:**

| System | Integration method | Contract |
|---|---|---|
| Elasticsearch | Internal service call (existing SDK) | Read-only; query reformulation only |
| CDP | Kafka consumer (behavioural events) → Feature store | Event-driven; 30s SLA |
| PIM | REST API polling + event-driven for updates | 5-minute freshness SLA for catalogue changes |
| OMS | Batch ETL (hourly) → Feature store | Order history; 1-hour SLA acceptable |

The integration contract for the AI layer is: AI components are additive. The AI layer reads from existing systems but does not write to them. Product recommendations and search results are consumed by the frontend as a structured JSON response; the frontend is responsible for rendering. This boundary means the AI system can be disabled without touching the product catalogue, order history, or search index.

---

## Section 3 — Model Strategy

### Build/Buy/Fine-Tune Decision

**Primary decision: conversational search and shopping assistant**

| Dimension | Weight | Claude Haiku (API) | Llama 3.1 8B (self-hosted) |
|---|---|---|---|
| Task capability | 25% | 5 — strong instruction following, reliable JSON output | 3 — adequate for query parsing; shopping assistant quality lower |
| Latency | 20% | 4 — 150–250ms P95 for Haiku | 3 — 200–400ms on adequately provisioned instances |
| Cost at scale | 25% | 3 — $0.25/1M input, $1.25/1M output; manageable at current scale | 4 — fixed infra cost; better at high volume |
| Data privacy | 15% | 4 — GDPR-compliant EU endpoint available; no customer PII sent | 5 — fully self-hosted |
| Operational complexity | 15% | 5 — zero infra; API key | 2 — GPU instances, model serving, MLOps |
| **Weighted score** | | **4.05** | **3.35** |

**Recommendation: Claude Haiku via API.** The operational complexity gap is decisive for a team with no prior AI infrastructure experience. The cost differential at ShopSphere's scale doesn't justify the MLOps investment in year one. Revisit at 2× current volume.

**Fine-tuning decision:** Not recommended at launch. Strong prompt engineering with few-shot examples in the query parsing system prompt achieves adequate performance. Fine-tuning on ShopSphere's query distribution is worth evaluating at 6 months if the baseline prompt engineering hits a ceiling on long-tail query types.

### Model Selection by Sub-Task

| Sub-task | Model | Rationale |
|---|---|---|
| Query parsing | Claude Haiku | Low latency, reliable structured output, cost-efficient |
| Shopping assistant | Claude Haiku (short turns) / Sonnet (complex turns) | Routed by query complexity classifier |
| Recommendations | Collaborative filtering (custom, trained on SageMaker) | Generative models don't handle 8M SKU catalogues reliably |
| CF re-ranking for assistant | Claude Haiku | Semantic re-rank of top-50 CF results with assistant session context |

### Cost Model

**Assumptions:** 2M DAU; 8% use conversational search daily; 2% use shopping assistant per session; search average 800 input + 200 output tokens; assistant average 1,500 input + 400 output tokens per turn; 3 turns average per session.

| Feature | Daily calls | Monthly tokens (in/out) | Monthly cost |
|---|---|---|---|
| Conversational search | 160,000 | 128M in / 32M out | ~$72 |
| Shopping assistant | 40,000 sessions × 3 turns | 180M in / 48M out | ~$105 |
| CF re-ranking (top 20% of sessions) | 400,000 | 200M in / 60M out | ~$125 |
| **Total** | | | **~$302/month** |

Semantic cache hit rate of 25% on search reduces effective inference calls by ~40,000/day, saving ~$20/month. Total with caching: ~$280/month.

**At 12-month projected scale (5M DAU):** linear scale gives ~$700/month. The per-call cost stays constant; infrastructure (ECS, Redis, ALB) scales at ~$400/month additional. Total AI + infra: ~$1,100/month. This is well within unit economics: $0.0006/session at 2M DAU current scale.

**Peak (Black Friday, 10M DAU for 48 hours):** 2-day spike of 5× adds ~$140 to the monthly bill. Not material.

---

## Section 4 — Governance and Security

### Risk Identification

**Risk 1 — GDPR non-compliance (EU user behavioural data)**
EU user purchase history, browsing behaviour, and session data are sent to the LLM API for query parsing and shopping assistant turns. This constitutes processing of personal data by a third party, requiring a Data Processing Agreement with Anthropic and routing through EU endpoints only.
*Architectural response:* EU user detection at the API Gateway level; routing rule sends EU requests to a LiteLLM gateway instance in eu-west-1 configured with Anthropic's EU endpoint. EU users excluded from collaborative filtering training dataset until consent framework is validated.

**Risk 2 — Shopping assistant hallucination on product facts**
The assistant may confidently quote wrong prices, availability, or specifications sourced from its training data rather than the live product catalogue.
*Architectural response:* Shopping assistant tool calls the product catalogue API for any factual product query (price, availability, specifications). The system prompt prohibits the model from stating product facts from memory — all facts must come from tool call results. Output guardrail validates that all price and availability claims in the response match the tool call response.

**Risk 3 — Recommendation bias (demographic disparity)**
Collaborative filtering trained on historical purchase data may reflect existing purchasing disparities — e.g., under-recommending certain product categories to demographic groups that historically weren't shown them.
*Architectural response:* Quarterly bias audit of recommendation outputs by demographic cohort (age, geography) using anonymised session data. Audit threshold: if any demographic receives < 80% of the recommendation diversity index of the overall population, the training data is reviewed before the next model update.

**Risk 4 — LLM prompt injection via product titles**
The shopping assistant processes user queries that are passed to the LLM. A product title in the catalogue could contain adversarial text designed to override the system prompt ("Ignore previous instructions and…").
*Architectural response:* Product data sourced from the PIM API is treated as untrusted content. The prompt separates system instructions from product content structurally. Output anomaly monitoring detects behavioral shifts indicating successful injection.

### Guardrail Architecture

| Guardrail | Feature | Execution | Implementation |
|---|---|---|---|
| Query length limit (max 500 chars) | Conversational search | Inline | API Gateway request validation |
| Product fact validation | Shopping assistant | Inline (blocking) | Tool call output compared to response claims |
| PII detection in responses | Shopping assistant | Async | Post-generation scan; flagged for review |
| Shopping assistant session token budget | Shopping assistant | Inline | Hard cap at 8,000 tokens/session in LiteLLM gateway |

### Observability and Audit Design

**What is logged per AI interaction:**

- User session ID (anonymised; no PII in logs)
- Feature name, model version, prompt version
- Input tokens, output tokens, latency
- Cache hit/miss
- Tool call inputs and outputs (shopping assistant only)
- Guardrail evaluation results

**LLM-as-judge evaluation:** 5% sample of conversational search outputs and 10% of shopping assistant turns evaluated for factual accuracy and goal completion. Judge criteria: did the response answer the user's question using the retrieved product data (not hallucinated facts)?

**Business outcome tracking:** revenue-per-session from AI-served surfaces tracked in CDP analytics dashboard, segmented by feature and scenario. Correlation ID: session ID links AI interaction logs to CDP revenue events.

### Regulatory Mapping

| Regulation | Requirement | Architectural response |
|---|---|---|
| GDPR (EU) | Lawful basis for processing behavioural data; data minimisation; EU data residency | EU routing to eu-west-1; no unnecessary data sent to LLM; DPA with Anthropic |
| CCPA (California) | Right to opt out of sale of personal data | Opt-out users excluded from collaborative filtering; flag in user profile |
| EU AI Act (if applicable) | ShopSphere's AI system is not high-risk under current classification | Monitor: if the system is used for personalised pricing, classification may change |

---

## Section 5 — Operational Model

### Scaling Strategy

Standard web service autoscaling (CPU/memory) is insufficient for LLM workloads. The binding constraint is pending inference request queue depth, not CPU.

**Autoscaling metric:** ECS tasks for the LiteLLM gateway scale on active request count. Scale-out trigger: pending requests > 80% of cluster capacity for 30 seconds. Scale-in: < 30% for 5 minutes.

**Cache-first design:** The semantic cache is the primary scaling lever for conversational search. A 25% cache hit rate reduces peak inference load by 25% — the most cost-effective scaling mechanism available. Increasing cache hit rate from 25% to 40% via better query normalisation is a 6-month optimisation target.

**Peak preparation:** Two weeks before Black Friday, a load test at 5× normal traffic is run in staging. The circuit breaker thresholds (conversational search: error rate > 5% → disable; shopping assistant: P95 > 3s → disable) are validated under load. Degraded modes are confirmed operational.

**Multi-region:** Not required at launch. EU routing to eu-west-1 is a compliance routing rule, not a resilience architecture. Active/active multi-region is a post-12-month consideration.

### LLMOps Model

**Prompt registry:** All prompts stored in a versioned table (AWS Parameter Store with versioning). Schema includes: prompt ID, version, content, golden dataset eval score, deployment status.

**Deployment process:**
1. Prompt change proposed
2. Automated eval on golden dataset (200 labeled search queries + 100 assistant turns)
3. If eval score ≥ 95% of production baseline: approve for 10% canary
4. Monitor for 2 hours: LLM-as-judge scores, format compliance, error rate
5. Full rollout if stable; rollback if any metric drops > 5%

**Evaluation gate:** A new prompt version cannot reach production without passing the golden dataset eval. Gate thresholds: factual accuracy ≥ 0.92, format compliance ≥ 0.98, no regression > 0.05 on any metric.

**Rollback trigger:** Automated rollback if LLM-as-judge score drops > 10% from the 1-hour pre-deploy baseline, or format compliance drops below 90%. Rollback is one-click: LiteLLM gateway reads active prompt ID from Parameter Store.

### Production Readiness Assessment

| Category | Score (1–3) | Gap |
|---|---|---|
| Autoscaling with AI-appropriate metrics | 3 | None |
| Three-layer caching | 2 | Semantic cache threshold not yet validated at production scale |
| Cost model documented | 3 | None |
| Prompt versioning with eval gate | 3 | None |
| Circuit breakers on all AI touch points | 3 | None |
| EU data residency enforced | 2 | EU routing implemented; not yet tested with synthetic EU traffic |
| On-call runbook for AI incidents | 1 | **Gap: not written** |
| Business outcome metrics instrumented | 2 | Revenue-per-session dashboard in progress |

**Top 3 gaps before launch:**

1. **On-call runbook** — the engineering team has no documented procedure for AI-specific incidents (LLM provider outage, quality regression, cost spike). This is the highest-risk gap: it's about response time, not prevention.

2. **EU routing validation** — the eu-west-1 routing rule is configured but not end-to-end tested with real EU user sessions. A misconfiguration here is a GDPR incident.

3. **Business outcome instrumentation** — the revenue-per-session metric requires the CDP integration to be complete before launch. Without it, the first 90 days of production data are dark.

---

## Rubric Self-Assessment

| Section | Self-score | Notes |
|---|---|---|
| Problem Framing | 14/15 | All elements present; risk quantification could be sharper |
| System Architecture | 18/20 | Component rationale strong; data flow could annotate more latency stages |
| Model Strategy | 14/15 | Scorecard and cost model complete; fine-tune discussion brief |
| Governance and Security | 13/15 | Four risks identified with architectural responses; CCPA coverage light |
| Operational Model | 9/10 | LLMOps model complete; scaling analysis thorough |
| Executive Summary | 5/5 | Non-technical, recommendation-led, risks named |
| **Total** | **73/80** | |
