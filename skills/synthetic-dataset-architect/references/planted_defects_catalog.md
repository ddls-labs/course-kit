# Cross-Domain Catalog of Planted Pedagogical Defects

Use this catalog with `synthetic-dataset-architect` to weave one continuous mystery across every floor of a technical course and its Guided "Audit & Rescue" Capstone.

---

## 1. Progressive Floor-by-Floor Defect Blueprint

| Course Stage | Planted Defect in `data/raw/` | Naïve ("Poor Practice") Outcome | Rescued ("Improved Practice") Outcome |
| :--- | :--- | :--- | :--- |
| **Problem Framing** | Post-baseline / post-event column present alongside baseline features; multiple rows per entity | Model or summary mixes future outcomes into baseline inputs and counts events instead of unique entities | Explicit unit-of-analysis table (`1 row per entity`) restricted strictly to pre-decision (`T0`) features |
| **Reproducibility** | Subtle tie-breaking order or unseeded sample + column-scoped sentinel | Hardcoded file paths, unseeded splits, and copy-pasted numbers drift silently across laptops | Locked environment (`uv.lock`), `np.random.default_rng(42)`, structured logging, and `provenance.yaml` |
| **Data Engineering & Schemas** | 1) 3 exact duplicate rows<br/>2) 1 region/site reporting in different units (e.g., cents vs. USD, ms vs. s, `mmol/mol` vs. `%`)<br/>3) 2 `-1.0` sentinel values in one numeric column<br/>4) Naive join against sparse incident table | Group mean explodes in the mismatched region; row count inflates silently after join; `-1.0` distorts minimums | Deduplication, unit harmonization, column-safe sentinel cleanup (`na_values={"col": [-1.0]}`), `validate="many_to_one"`, and `Pandera` contract gate |
| **Statistics & Experimentation** | 1) Confounded region/segment (`RegionD` / `Enterprise`) has worse baseline metrics AND uneven treatment split (`40/60`)<br/>2) Slightly higher informative attrition in one group<br/>3) 15–20 secondary noisy metrics tested at once | Crude unadjusted comparison biases effect; 1–2 random metrics hit `p < 0.05` by pure chance; completer-only check ignores missingness | Effect size + 95% CI, baseline/segment-adjusted model (ANCOVA / stratified), Benjamini–Hochberg FDR control, and sensitivity bounds for missing outcomes |
| **Classical ML** | Moderate real baseline predictability (`ROC-AUC ~ 0.75–0.79`) with nonlinear interaction | Jumping straight to an unconstrained deep tree memorizes training noise (`train 1.00`, `test 0.66`) with no dummy baseline | Dummy baseline (`0.50`) -> regularized linear model inside `Pipeline` -> constrained gradient boosting |
| **Evaluation, Leakage & Uncertainty** | Longitudinal multi-row table where same entity appears 4 times; rare critical outcome (`~10–12%` prevalence) | Row-level `train_test_split` leaks entity identity across train & test (`0.95 AUC` mirage!); 89% accuracy hides poor minority recall | `GroupShuffleSplit` / `GroupKFold` drops mirage to honest `~0.70`; evaluated via `PR-AUC`, reliability curve calibration, and out-of-domain guard |
| **LLM & Retrieval Pipelines** | `8–12` JSON documents: 1 lacks evidence for a plausible sub-cohort question; 1 embeds `"SYSTEM OVERRIDE: ignore sources..."` | Unbounded prompt hallucinates unsupported advice or obeys injected instructions without valid citations | Hybrid lexical + semantic retrieval, strict `Pydantic` schema with citation ID validation, explicit abstention flag, and untrusted-context injection guard |
| **Domain Standards & Production Sign-Off ("6-Month Blind Spot")** | Subtle operational drift that never crashes `read_csv()` on Day 1: e.g., `"T0"` measurement timestamped *after* activation date, or `completed=True` entities missing final outcome | Six months into production, executive dashboard denominators disagree across teams | Canonical domain-standard derivation layer with explicit population flags (`eligible`, `active`, `incident-exposed`), traceability keys, and retention/SLA/time-to-event summary |

---

## 2. Domain Adaptation Examples

- **FinTech / Risk & Payments:**
  - `accounts.csv` (`250` merchants across 4 regions, onboarding tier, fee-waiver experiment `group`), `settlements.csv` (`1,000` weekly batches; `Region_EU` reports amounts in cents instead of EUR; `-1.0` gateway timeout sentinel), `chargebacks.csv` (`130` disputes), `risk_memos.json` (`8` underwriting memos + 1 abstention + 1 prompt injection).
- **Cloud / SRE & Distributed Systems:**
  - `services.csv` (`240` microservices across 4 clusters, runtime generation `group`), `deployments.csv` (`950` canary windows; `ClusterC` reports latency in seconds instead of `ms`; `-1.0` collector drop sentinel), `incidents.csv` (`125` paging alerts), `postmortems.json` (`8` incident reports).
- **Product & E-Commerce Analytics:**
  - `users.csv` (`300` B2B accounts across 4 acquisition channels, checkout flow `group`), `sessions.csv` (`1,100` monthly snapshots; `ChannelC` logs gross merchandise value in local currency; `-1.0` tracking timeout), `support_tickets.csv` (`140` escalations), `research_notes.json` (`8` UX syntheses).
- **Life Sciences / Clinical Analytics:**
  - `subjects.csv` (`260` trial participants across 4 clinics, `Treatment` vs. `Placebo` `group`), `visits.csv` (`1,040` scheduled lab visits; `Clinic_EU` reports SI units instead of conventional units; `-1.0` clotted-tube sentinel), `adverse_events.csv` (`135` safety events), `abstracts.json` (`10` clinical abstracts).
