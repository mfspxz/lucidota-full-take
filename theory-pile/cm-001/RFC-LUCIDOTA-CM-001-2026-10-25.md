---
schema: lucidota.rfc.cognitive-multiplex.v1
id: RFC-LUCIDOTA-CM-001
revision: 1
as_of: 2026-10-25
status: proposed_not_implemented
audience: [Muse, LUCIDOTA-build-team, independent-auditors]
source_of_request: user-provided Muse update plus followup requesting deeper resend
artifact_intent: implementation-ready foundational amendment
parent_research_folder: LUCIDOTA-cloud-service-SOTA-2026-10-25-STAGING/chatgpt-independent-2026-10-25
non_overwrite_policy: true
claims:
  operational_code_implemented: unknown
  external_batch_agents_1_3_4_reported_partial: user_report_only
  external_batch_agents_2_5_6_reported_running: user_report_only
  cambridge_design_by_analogy_paper_exact_identity_and_contents: unknown
  published_external_sources_verified: see_references
mandatory_invariants:
  - no_inference_masquerades_as_observation
  - reasoning_projection_never_grants_execution_authority
  - analogy_mapping_never_proves_transferred_claim
  - evidence_conflict_preserved
  - counterexamples_are_first_class
  - no_cross_view_double_counting_of_same_evidence
  - all_proof_claims_are_scope_and_assumption_bounded
  - stale_temporal_evidence_cannot_retroactively_rewrite_history
  - all_side_effects_require_separate_verified_capability
---

# RFC-LUCIDOTA-CM-001 — Cognitive Multiplex, Formal Analogy Operator, and PROVE Shapes

**Delivery to Muse — independent research/build amendment, 25 October 2026.** This is a normative proposal, not an assertion of implementation. It extends, rather than replaces, the graph-first LUCIDOTA/Organelle architecture. It must not be mistaken for the six-agent reading batch's verified output. That batch was described in the user's quotation; its live state was not independently inspected.

## 0. Executive directive: make thought a nonexclusive set of projections

The system MUST distinguish **source evidence**, **candidate relational structure**, **reasoning projections**, **counterexamples**, **validated conclusions**, and **execution authority**. These are different types, with different permissible transitions. The reasoning process is not one permanent persona or one selected prompt. Many modes may operate in parallel, sequence, or conflict over a shared, append-only evidence substrate; none is automatically authoritative. The orchestrator can change its working mixture at each step, but identity and state are preserved.

This is the cognitive form of LUCIDOTA's multiplex rule: **views can proliferate; source facts do not mutate to fit the view**. Defer commitment where evidence conflicts; commit operational decisions only through explicit policies and an authorized executor. The intended high-payoff primitive is an exact, replayable **relational transfer** that converts an analogy into proof obligations and candidate system designs.

Terminology:
- **5D move:** the user's name for structurally traversing perspectives/domains. This RFC supplies a five-coordinate *operational index* (domain, reasoning mode, observation time, epistemic stance, role), not a claim that these are the user's canonical five dimensions. Coordinates are configurable and versioned.
- **Shape:** a typed, attributed, directed, possibly higher-order graph motif with a role grammar, constraints, temporal scope, provenance, and permitted counterexamples. A recurring shape is a hypothesis until its precise claim is tested.
- **PROVE:** Pattern Recurrence, Opposition, Verification, and Evidence, a proposed mnemonic here rather than a previously verified existing subsystem name expansion. It is a graded certification pipeline, not an incantation that turns agreement across views into truth.
- **Mode:** a pure or bounded transformation from the evidence/claim graph into candidate claims or tests, e.g., analogy, deduction, induction, abduction, causal, counterfactual, adversarial, empathetic, ethical, temporal, systems-dynamic.
- **View collapse:** selecting one projection as if it exhausted the evidence, or collapsing incompatible evidence into a single ground-truth value by convention.

## 1. Non-negotiable type system: world, belief, design and permission cannot be conflated

The graph must distinguish these node/edge families:

| Type | Meaning | Example | May authorize action? |
|---|---|---|---|
| `SourceArtifact` | Immutable or version-pinned raw source with exact bytes/locator | code file, chat export, signed log, paper | No |
| `Observation` | Extracted, explicitly scoped observation about source | line 155 calls `attempt()` before ledger reservation | No |
| `Assertion` | Claim and polarity with supporting/refuting evidence | 'spend authorization occurs after effect' | No |
| `Relation` | Typed predicate with argument roles and ontology version | `REGULATES(boundary,flow,policy)` | No |
| `Motif` | Reusable canonical role graph plus constraints | controlled-boundary pattern | No |
| `AnalogyMapping` | Partial role/relation mapping between domains | membrane to verifier | No |
| `ModeProjection` | Named method with inputs, outputs, implementation hash | abductive hypothesis generation | No |
| `Hypothesis` | Testable proposed fact or design effect | reservation-before-attempt prevents unapproved calls | No |
| `Falsifier` | Explicit constructed contrary case/test | spoofed bootstrap string, malicious dependency | No |
| `TestEvidence` | Independent reproducible result and environment | failing command trace, mutation kill | No, by itself |
| `FormalCertificate` | Mechanically checked theorem/model-check artifact bounded by assumptions | TLA+ invariant on a finite state model | No, by itself |
| `Decision` | Explicit policy evaluation of qualified claims | candidate A selected under budget/security constraints | No, by itself |
| `CapabilityGrant` | Cryptographically authenticated external authority | scope/action/tenant/TTL grant | Yes, within contract |
| `ExecutionReceipt` | Durable evidence of observed state transition and effect status | operation 42 committed; external provider response hash | Only a record; not permission |

Every nontrivial graph item MUST include stable ID, schema/ontology version, immutable source refs, byte-offset or line-span where available, authoring actor, creating time, valid time interval where applicable, recorded-at time, mode derivation IDs, status, and content digest. Claim polarity is evidence-dependent, not a single boolean.

**Four-valued evidence semantics (one viable representation):** `T` (supported, no recorded refutation), `F` (refuted, no support), `BOTH` (support and refutation), `NEITHER` (insufficient). The values concern available evidence *at a query time*; they are not the metaphysical truth of the universe. Retraction or later contradiction creates new assertions/revisions rather than deleting older state. Preserve independence groups to avoid ten derived projections masquerading as ten independent sources.

## 2. Formal design-by-analogy operator, A:B::C:D

The unambiguous mathematical core is relational, not lexical:

Let the source be an attributed typed multigraph `G_s=(V_s,E_s,R_s,C_s)` and the target be `G_t=(V_t,E_t,R_t,C_t)`. Relations are n-ary predicates with named argument roles. Higher-order predicates can themselves take relation instances as arguments. An analogy candidate is a *partial* mapping `phi_V: V_s ⇀ V_t`, plus a declared predicate/role correspondence `phi_R`, and explicit assumption mapping `phi_C`.

For each nominated source relation `r_s(v1,...,vn)` whose arguments are in the mapped set, an accepted **structural match** requires:

`type_ok(phi_V, roles) AND mapped_relation_exists_or_is_marked_hypothesis(phi_R(r_s), phi_V(v1),...,phi_V(vn)) AND constraints_consistent(phi_C) AND polarity_preserved AND temporal_order_consistent`.

Keep three separate results:
1. `observed_match`: relation is independently sourced on both sides.
2. `transfer_hypothesis`: relation holds in source; target correspondence is plausible but unobserved.
3. `invalid_mapping`: role/type constraints, negative edges, or critical assumptions fail.

A:B::C:D is **not** sufficient to infer `R(C,D)` is true: it generates the testable conjecture `H = R(C,D)` and a *witness graph* explaining why it was proposed. This separation prevents transference of accidental surface similarity and false scientific/engineering analogy. Prefer relational systematicity (coherent higher-order structures) to many shallow attribute matches, following Gentner (1983) and Falkenhainer/Forbus/Gentner (1989). No demand that every analogy be bijective: one-to-many and abstraction mappings can be useful but require explicit `mapping_kind`, loss budget, and collision assumptions.

### 2.1 Algorithm — lean, bounded structural matching

```text
analogy.transfer(source_motif, target_graph, policy):
  validate_ontology_versions(source_motif, target_graph)
  seed_pairs = retrieve_candidates_by_role_types_and_relation_signatures()
  # embedding ANN may rank seed pairs; embeddings NEVER certify structure
  for seed in deterministic_top_k(seed_pairs, policy.k):
    mapping = beam_match(seed, depth=policy.depth, beam=policy.beam)
    if exceeds_cpu_or_memory_budget(): emit EXHAUSTED; break
    for relation in source_motif.relations:
      classify: observed / hypothesized / violated / inapplicable
    verify_role_constraints(mapping)
    verify_signed_relation_polarity_and_negative_constraints(mapping)
    verify_temporal_and_authority_assumptions(mapping)
    emit candidate with preserved_edges, gaps, negative_cases, source_refs
  canonicalize_and_deduplicate_witnesses()
  produce_falsifiers_for_every_uncorroborated_critical_edge()
```

Graph/subgraph matching can be combinatorially hard. **Required controls:** maximum motif nodes/edges, beam width and depth, deterministic tie-breaking, cost accounting, early pruning using typed roles, precomputed structural fingerprints, cancellation and explicit `EXHAUSTED` status. A zero-result search under a resource cap is not proof of absence. New algorithms may improve recall but do not relax truth conditions.

### 2.2 Analogy example A — immune system / containment of untrusted code

Source: `DETECT(sensor, anomaly)`, `SIGNALS(sensor, coordinator)`, `LIMITS(containment, spread)`, `RETAINS(memory, incident_signature)`.

Target: anomaly telemetry, signed local warning, revocable scoped capability, incident record. The source gives a strong relational candidate: detection → evidence → bounded containment → memory. **Non-transferable:** a biological system's propensity for false positives is not permission for agent-controlled arbitrary quarantine. Require independent authorization and a containment TTL; never let a detection score directly sign revocation.

Candidate falsifier: inject bogus high-confidence warning from an unauthenticated peer; local system must not revoke another tenant's token or publish an incident as verified. A model that copies “danger response” while ignoring authority constraints has failed structural transfer despite appealing analogy.

### 2.3 Analogy example B — air-traffic control / paid model execution

Source: `RESERVES(clearance, corridor, time)`, `CHECKS(controller, conflict)`, `EXECUTES(aircraft, entry)`, `RECONCILES(controller, observed_occupancy)`.

Target: `RESERVES(operation, tenant_budget, deadline)`, `CHECKS(verifier, grants)`, `EXECUTES(organelle, provider_call)`, `SETTLES(ledger, provider_cost)`. The preserved shape is **permission before irreversible resource entry, with final reconciliation after**. A weak transfer that puts `RESERVES` after `EXECUTES` is rejected by role/temporal constraints.

This is directly useful for an archived `rs-router` implementation that called `attempt(lane)` before `ledger.spend`. However the live branch is not verified; proposed work order must confirm exact current source before patching. Model-check `AG(side_effect -> prior_durable_reservation && verified_authority)`, under explicitly stated external-provider assumptions.

### 2.4 Negative analogies, analogy-of-analogies and metamorphic transfer

Create *negative instances* adjacent to every positive candidate: similar vocabulary but wrong relational direction, correlation represented as causation, swapped authority roles, violation of time ordering, false temporal stability. Examples: firewall rule mistaken for biological cell wall because both are 'boundaries'; medical immune attack falsely legitimizing punitive platform behaviour.

If two different sources map to the same role graph, factor out their common motif as an abstract `RelationalTemplate`, without importing any source-specific side effects. Then test a third domain **not used to create the template**. Metamorphic checks: renaming entities should not change the structural verdict; swapping the direction of an asymmetric `AUTHORIZES` relation must change it; adding unrelated cosmetic attributes should not increase proof status; time reversal should fail for `BEFORE` edges.

## 3. Cognitive multiplex — all modes and none as permanent governor

The shared graph `G` is immutable at a revision; every mode reads a **consistent snapshot** `G@revision`, produces attributed derivative records, and cannot silently mutate raw evidence. `ModeProjection(mode, version, input_hashes, assumptions, output_hashes, cost, correlation_group)` is a pure conceptual contract even if an LLM generates candidates. Multiple projections are simultaneous logically; physical scheduling may be parallel, pipelined, or sequential based on budget. Do not promise literal simultaneous execution without sufficient resources.

Examples of mode interfaces:

| Mode | Input → Output | Specific falsifier and independence caveat |
|---|---|---|
| Deduction | rules + assumptions → entailed theorem/proof request | invalid premise; soundness depends on rule system |
| Induction | observations → generalizable statistical pattern | held-out samples; sampling bias and leakage |
| Abduction | anomaly → ranked explanations | alternative causal model; absent evidence not refutation |
| Analogy | source motif + target → mapped candidate relations | role swap, negative analogy, missing target observation |
| Causal | DAG + intervention/experiment → causal hypothesis | confounders, directionality, identification assumptions |
| Counterfactual | model + changed antecedent → possible outcome | impossible intervention, inconsistent background state |
| Adversarial | policy + attack surfaces → counterexample attempts | role spoof, prompt injection, cross-tenant, partial partition |
| Systems | local mechanism + topology → emergent failure predictions | delayed feedback, oscillatory coupling, conservation failures |
| Temporal | bitemporal claims → evolution and precedence relations | source backdating, later correction, stale snapshot |
| Empathetic / emotional | self-reports/context → stakeholder-impact hypotheses | avoid emotion mind-reading; request person-level validation |
| Ethical / normative | declared values, rights and hard constraints → concerns | do not vote away rights; specify accountable human authority |
| Economic | resource cost and risk → tradeoff candidates | unpriced opportunity cost, inaccurate cost estimates |

The system may run all *available* modes, but outputs MUST not be aggregated by numerical majority. They often share data, weights, prompts, embeddings and correlated biases. A single text source projected through 12 modes is **one evidence lineage**, not 12 confirmations.

### 3.1 A mode controller with bounded anti-collapse

Maintain a dynamic portfolio `P(m | task, evidence, risk, cost)` with constrained selection:
- Seed high-risk tasks with adversarial, temporal, and deductive checks regardless of the cheapest proposal.
- Use novelty and *expected information gain* to decide which mode to activate next; scores are scheduling heuristics, not truth probabilities.
- Allocate minimum exploration effort to disconfirming methods, within the agreed budget.
- Repeatedly compare disagreement sets; an apparent consensus over descendants of the same source is one lineage.
- Pause/retire a mode if it repeats unsupported claims; record its failure, don't delete the viewpoint.
- Apply user-defined hard rights/safety/security policies outside mode voting; a fluid mind does not imply fluid authorization.

```text
snapshot = graph.read(revision=R)
candidates = schedule_modes(snapshot, cost_budget, risk_floor, diversity_floor)
results = map_deterministically_sorted(candidates)
lineages = cluster_by_provenance(results)
conflicts = compute_belief_paraconsistent_sets(lineages)
for claim in unresolved_high_risk(conflicts):
    tests += adversary.derive_counterexamples(claim)
    tests += formalizer.derive_local_invariants(claim)
submit_claims_and_tests_with_source_lineages_to_graph()
# Never execute an effect inside the mode loop; execution is separate.
```

### 3.2 View switching / teleportation semantics

A viewpoint change is a query projection over a stable namespace, not a duplicate knowledge store. A `PerspectiveCoordinate` holds `(domain_ontology_id, mode_id, valid_time_window, evidence_status_filter, actor_or_stakeholder_role)`. Switching perspectives returns the same claim IDs where applicable and different relevance rankings/derived views. It must never overwrite evidentiary polarity, coerce incomparable ontologies, or imply free translation between incompatible measures. Provenance and test status are always accessible regardless of view.

## 4. PROVE shapes — formal motif semantics and strict certification

A shape specification is `S=(Roles, Relations, Constraints, TemporalRules, InterpretationBoundary, TestFamily, Version)` with:
- role variable types and role multiplicity;
- directed signed predicates; n-ary/higher-order predicates;
- mandatory/optional edges and forbidden edges;
- relational quantifiers (exists/forall) with explicit finite or symbolic scope;
- invariants over time (`ALWAYS`, `UNTIL`, `BEFORE`, expiry) where warranted;
- contradictory-case and counterfactual generation templates;
- applicable reasoning-mode, source-domain and stakeholder projections;
- canonicalization/hash of structure independent of names;
- a declared **claim type**: mathematical safety, empirical recurrence, causal, normative, or speculative.

Example motif — **Authorized-Before-Effect**:

```yaml
shape_id: SH-AUTH-BEFORE-EFFECT-v1
roles:
  principal: VerifiedPrincipal
  authority: AuthenticatedCapability
  reservation: DurableBudgetReservation
  effect: ExternalEffect
relations:
  required:
    - HAS_SCOPE(authority, principal, effect.action)
    - RESERVED_FOR(reservation, effect.operation_id)
    - PRECEDES_DURABLY(reservation.commit, effect.invocation)
    - VERIFIED_BEFORE(authority, effect.invocation)
  forbidden:
    - SELF_ASSERTED(authority, principal)
    - OCCURRED_BEFORE(effect.invocation, reservation.commit)
assumptions:
  - "provider effect requires passing through our executor"
  - "reservation store preserves acknowledged writes under tested failure model"
claims:
  - "AG effect -> prior_reserved_and_authorized"
falsifiers:
  - "forged bootstrap actor"
  - "insufficient budget, still-call-provider"
  - "restart after reservation, before call"
  - "restart after call, before settlement"
```

### 4.1 Cross-view, cross-time, cross-mode recurrence is demanding evidence, not by itself a proof

PROVE's central question: **Does the same typed structure remain valid through changes of domain, temporal perspective, reasoning method, and adversarial context?** It must track where a shape applies and where it fails; universal language is forbidden when evaluation only sampled a subset.

A recurrence certificate is not just `count(matches)`. Require an `evidence_matrix` whose cells record actual independent witnesses or explicitly missing cells:

- domain side: problem, candidate solution, and at least one hold-out context;
- temporal side: historic `valid_at`, recorded-at, future/perturbed state tests;
- epistemic side: supporting, refuting, contradictory, unknown;
- reasoning side: at least two independent approaches when relevant;
- stakeholder/normative side: actual stakeholder expressions, declared constraints, rights and unresolved disagreement;
- adversarial side: specified negative controls and attack traces.

**PROVE status lattice** (monotone *evidence history*, non-monotone current verdict):
- `HINT`: matching candidate, no independent target confirmation.
- `STRUCTURAL_MATCH`: typed relations observed in both domains with checkable witness mapping.
- `REPLICATED`: multiple genuinely independent contexts; predeclared sampling scope and absence of known disqualifying contradiction within tested scope.
- `ADVERSARIAL_TESTED`: specified negative/positive cases, metamorphic mutations, bounded failure models and actual recorded outcomes.
- `FORMALLY_VERIFIED`: machine-checked claim **only for stated assumptions, abstraction, scope and prover/tool version**, plus nonvacuity tests.
- `EMPIRICALLY_SUPPORTED`: independent held-out observations with quantified uncertainty, drift monitoring; NEVER synonymous with theorem.
- `CONTRADICTED`, `EXPIRED`, `UNRESOLVED`, `NOT_APPLICABLE`: overlay statuses that coexist with historical certifications.

A theorem under false assumptions is not proof about production. Two emotional interpretations do not establish a person's real feelings; emotional/normative views impose additional evidence and accountability requirements, not extra votes on structural truth.

### 4.2 Significance, dependence, selection bias

Repeated patterns in dense graphs occur by chance. For descriptive motifs, compare to null models preserving relevant degree/type/time structure. If `n_observed` exceeds randomized expectations, quantify effect size and uncertainty; choose the null model *before* inspecting the result. A high z-score is evidence of unusual frequency, not semantic truth or causal mechanism. Protect against multiple-hypothesis fishing and duplicate data exports. The classic network-motifs literature motivates this distinction; no generic significance threshold is claimed sufficient.

Treat every witness as dependent when it descends from the same source text, model response, repo snapshot, or self-generated simulation run. `lineage_hash` and `independence_group` make this explicit. A view count is not an evidence count.

### 4.3 Causal/normative/safety shapes require different verifiers

- A *static graph-isomorphism* witness only establishes representational structure.
- A *safety invariant* needs formal bounded or symbolic verification and implementation conformance testing.
- A *causal statement* needs identification assumptions and intervention/experimental support where feasible.
- A *forecast* needs out-of-sample calibration and drift monitoring.
- A *normative judgment* is tied to declared policies, stakeholder consent and accountable human decision rights.
- A *stakeholder-emotion hypothesis* is just that until supported by expressions or validated research; avoid inferring inner mental states from logs as verified facts.

Cross-domain recurrence cannot erase these distinctions. Store an explicit per-claim proof obligation, not a global magic `verified=true` field.

## 5. Lean architecture: the graph navigates; typed services execute

```mermaid
flowchart TB
 A[Immutable sources and provenance] --> B[Source-linked assertion graph]
 B --> C[Typed motif index]
 B --> D[Mode projection scheduler]
 C --> E[Formal analogy mapper]
 D --> E
 D --> F[Deduction / abduction / causal / adversarial views]
 E --> G[Candidate mapping witnesses]
 F --> G
 G --> H[PROVE evidence and counterexample gate]
 H --> I[Versioned knowledge and decision candidates]
 I --> J{Authorized execution policy?}
 J -->|No| K[Retain hypothesis only]
 J -->|Yes| L[Separate authenticated lean executor]
 L --> M[Durable effects and signed receipts]
 M --> A
```

The executor MUST NOT synchronously traverse the large graph to make each permission decision. It consumes small versioned, signed or authenticated policy/authority snapshots and typed contracts. Graph/materialized views compile those contracts offline; version/fence checks and revocation have bounded latency. Every operation's response includes graph references but is not allowed to infer missing authorization from a matching motif.

**Index strategy:** bounded relational signature trie + typed neighborhood hashes + optional vector ANN retrieval. Structural validation is deterministic and local; neural embeddings are *retrievers*, not judge/jury. Deduplicate by `canonical_shape_hash`, distinguish semantics/version in hashes, and cache only with dependency invalidation. Never cache an authorization grant through policy revocation.

**Storage strategy:** append-only raw evidence object store; transactional assertion/receipt metadata; bitemporal edge index; optional graph projection database (e.g., SurrealDB) as replaceable implementation, not a single point of truth. `valid_from`, `valid_to`, `recorded_at`, source timestamp confidence and line offsets must remain distinct. Complex temporal relations across unreliable clocks require an explicit partial order/uncertainty model.

## 6. Canonical interoperable data contracts

```yaml
record_type: AnalogyMapping
id: am-01
source_motif_ref: shape:controlled-boundary:v2
target_scope_ref: graph:luci:rev:874
ontology_versions: {biology: bio-v1, security: security-v4}
role_map:
  membrane: capability_boundary
  molecule: invocation
  selective_transport: admission_control
relation_map:
  REGULATES: REGULATES
  REQUIRES_CONDITION: REQUIRES_VERIFIED_SCOPE
witnesses:
  - {source_edge: src-edge-19, target_edge: tgt-edge-52, status: observed_match}
  - {source_edge: src-edge-20, target_edge: null, status: transfer_hypothesis}
violations: []
missing_assumptions: [verified_request_identity]
negative_control_ids: [nc-role-reversal, nc-boundary-spoof]
independence_group: original-source-artifact-3
source_evidence_refs: [artifact:bio-text:v1, artifact:auth-code:v7]
confidence_kind: heuristic_ranking_not_probability
status: HINT
```

```yaml
record_type: ShapeCertificate
shape_id: SH-AUTH-BEFORE-EFFECT-v1
claim: "In the abstract executor model, every external effect has prior valid authority and durable reservation"
claim_kind: formal_safety
scope: "3-node finite-state bound, <=2 operations, 1 crash per op"
assumptions:
  - "all effects pass through controlled adapter"
  - "reservation commit survives declared crash model"
proof_engine: TLC
proof_engine_version: record_exact_version_when_run
source_model_hash: required_when_run
proof_log_digest: required_when_run
counterexample_log_refs: []
implementation_trace_equivalence: not_tested
cross_view_evidence: []
independent_lineage_count: 0
status: UNRESOLVED
```

All examples are **schema proposals, not existing generated receipts**. A `FormalCertificate` with `status: FORMALLY_VERIFIED` is invalid unless a checked trace or proof artifact, full assumptions, model digest, and verifier identity exist. Preserve all previous candidate and result IDs even if superseded.

## 7. Practical algorithm for PROVE verification

```text
prove.check(shape S, candidates C, policy Q, snapshot G@R):
  assert invariants: stable types, source digests, origin references, non-empty claim
  W = exact_typed_matches(S, C, bound=Q.match_budget)
  if W empty: return HINT/UNRESOLVED with exact reason (not "false")
  partitions = by_domain_time_mode_stakeholder(W)
  lineages = independent_source_groups(W)
  if assumption_violation(W): return CONTRADICTED with witness
  controls = generate_negative_cases(S, W, Q)
  if Q.high_risk:
      controls += [role reversal, authority spoof, invalid time, evidence rewrite]
  execute controls ONLY through test sandbox, record machine-output digests
  formal = attempt_proof(S, Q.model_scope) if claim_type == formal_safety
  empirical = holdout_test(S, Q.holdout_split) if claim_type == empirical
  causal = intervention_check(S, Q.identification) if claim_type == causal
  normative = declared_policy_check(S, Q.accountability) if claim_type == normative
  verdict = typed_graded_verdict(formal, empirical, causal, normative, W, controls)
  emit certificate including untested cells, failure reasons and restrictions
```

Competing interpretations remain attached to the same motif; there is no destructive 'consensus merge.' A proof engine can falsify a particular claim within its model, and may be unable to decide the general case. Missing input, rate limit, exhausted search and timeout must produce distinct `UNKNOWN_REASON` values. Do not convert a timeout into a negative verdict or an unexamined paper into cited evidence.

## 8. Grounded research and bleeding edge, as of 2026-10-25

1. **Gentner, 1983, Structure-Mapping**: prioritize relations and relational systems over surface attributes; this gives the core typed relation operator. [DOI 10.1016/S0364-0213(83)80009-3](https://doi.org/10.1016/S0364-0213(83)80009-3); author's [paper PDF](https://groups.psych.northwestern.edu/gentner/papers/Gentner83.2b.pdf).
2. **Falkenhainer, Forbus, Gentner, 1989, Structure-Mapping Engine**: computational analogy matcher; use as a conceptual design benchmark, not as evidence that an unbounded graph matcher is always efficient. [DOI 10.1016/0004-3702(89)90077-5](https://doi.org/10.1016/0004-3702(89)90077-5).
3. **Combs et al., 23 May 2026, Analogy2KG**: automatic derivation of knowledge graphs from long-text analogies; practical lead for extraction-to-graph, but published benchmark is not proof of LUCIDOTA corpus performance. [DOI 10.1016/j.knosys.2026.115772](https://doi.org/10.1016/j.knosys.2026.115772).
4. **Lippolis, Nuzzolese, Gangemi, September 2026, Logic Augmented Generation**: logic/knowledge-graph scaffolding improved multimodal analogy evaluation and flagged cross-modal interference/shortcuts; supports requiring symbolic verification after generative retrieval. [DOI 10.1016/j.inffus.2026.104250](https://doi.org/10.1016/j.inffus.2026.104250).
5. **Minegishi et al., ICML 2026, Emergent Analogical Reasoning in Transformers**: functor-inspired task formulation and analysis of embedding geometry plus structural correspondence; experimental model mechanics, not a verified universal analogy engine. [PMLR 306](https://proceedings.mlr.press/v306/minegishi26a.html).
6. **Berdoz et al., ICML 2026, Reasoning Structure of LLMs**: verification-linked claim dependency graphs can distinguish different reasoning structures; supports tracing modes as graph-shaped claims, not solely answer accuracy. [PMLR 306](https://proceedings.mlr.press/v306/berdoz26b.html).
7. **Milo et al., Science, 2002, Network Motifs**: recurring motifs are structural patterns often evaluated against random-network null models; motif frequency alone is not a truth certificate. [PMID 12399590](https://pubmed.ncbi.nlm.nih.gov/12399590/).
8. **Segura et al., 2016, Metamorphic Testing**: transformations can expose faults when an oracle for a single output is unavailable; relevant to negative relation/role tests. [Survey](https://eprints.whiterose.ac.uk/id/eprint/110335/).
9. **TLA+/TLC official docs**: model-checking state machines can falsify safety/liveness properties within declared constraints; TLAPS has feature limits and does not automatically prove the running system. [TLA+ wiki](https://www.docs.tlapl.us/) and [TLAPS](https://proofs.tlapl.us/).
10. **Larraz and Corma, Nature Communications, 3 April 2026**: controlled case study on human analogical guidance activating cross-domain reasoning; do not infer broad practical superiority without domain-specific replication. [DOI 10.1038/s41467-026-70873-7](https://doi.org/10.1038/s41467-026-70873-7).

**Cambridge design-by-analogy paper:** The user's provided note says its full text was unread in the separate batch. The exact work was not identified in this turn; no content from it is asserted or attributed here. Do not silently substitute another paper.

## 9. Exact implementation work orders (dependency order)

### CM-WO-001 — Typed evidence/claim substrate (P0)
**Build:** source refs, content digests, assertion lineage, four-valued evidence flags, recorded-vs-valid time. Stable IDs and schema migrations. **Acceptance:** ingest two contradictory claims sharing one source and one independent rebuttal; query returns BOTH with exact derivations, rather than averaging; raw source checksum intact after re-index. **Blocker:** canonical ontology IDs and storage transaction boundary not verified. **Artifact:** schema + fixtures + migration receipts.

### CM-WO-002 — Atomic analogy signature and matcher (P0)
**Build:** named n-ary relations; role type checks; partial `phi`; higher-order relation support or explicitly deferred status; deterministic beam bounded search. **Acceptance:** four known structural analogies, four negative role-shift cases, two unrelated lexical decoys; correct witness/violation lists. Repeated same input hashes give same ranked results. **Blocker:** supported ontology versions. **Artifact:** unit tests and mapping witness JSON.

### CM-WO-003 — ModeProjection organelle API (P0)
**Build:** pure read-only mode interface, input snapshot, output provenance and `independence_group`. Scheduler returns candidate IDs, never executes effects. **Acceptance:** identical source through eight modes remains one evidence lineage; disabled mode does not alter raw graph; user can request mode switch and inspect identical source ref. **Artifact:** API contracts, fixtures, concurrency test.

### CM-WO-004 — PROVE certificate verifier (P0)
**Build:** typed certificate with distinct formal/empirical/causal/normative claims; actual checker/verifier artifacts; explicit UNKNOWN reasons; scope and assumptions. **Acceptance:** forging signature or omitting proof digest fails; unexecuted proposed test is not marked passed; a small bounded model passes only with actual trace. **Artifact:** verifier CLI + test log + negative receipts.

### CM-WO-005 — Adversarial/mutation generator (P0)
**Build:** role reversal, dependency inversion, false parallel independence, clock rollback, source alias, attacker-controlled identity. **Acceptance:** each deliberately defective toy architecture is rejected; no golden self-certification. **Artifact:** 50+ seeded negative controls with pinning and evidence.

### CM-WO-006 — Cross-view/time query semantics (P1)
**Build:** configurable coordinate schema, bitemporal queries, view switching preserving IDs; conflicting interpretations shown side by side. **Acceptance:** record an initial mistaken belief and later refutation; historical as-of queries reproduce past beliefs without changing original source; future-valid but not-yet-recorded information cannot leak into past answer. **Artifact:** query fixtures.

### CM-WO-007 — Pattern uniqueness and null models (P1)
**Build:** canonical shape hash, graph motif sample test, type-preserving/degree-aware shuffled baselines where appropriate, significance and effect size uncertainty. **Acceptance:** random graph with frequent trivial motifs does not receive high-confidence meaningful pattern label. **Artifact:** null model inputs/output receipts.

### CM-WO-008 — External code/effect boundary test (P0, separate hot-path work)
**Build:** reserve-before-effect adapter with verified capability and idempotency, outside reasoning loop. **Acceptance:** unauthorized or overbudget operation invokes mock external provider zero times under crash/retry/race tests. **Reason:** archived router's documented spend-after-`attempt` pattern; production unverified. **Artifact:** boundary tests signed by independent test actor.

### CM-WO-009 — Multi-modal/emotional/normative guard (P1)
**Build:** annotations for user statements versus inferred affect; policy-grounded normative review; privacy minimization and consent. **Acceptance:** system does not assert subjective emotion as measured fact based solely on chat wording; stakeholder correction supersedes the inference; sensitive inputs are not propagated into public motif examples. **Artifact:** privacy and epistemic tests.

### CM-WO-010 — Empirical analogy benchmark and ablations (P1)
**Build:** baseline lexical retrieval; vector retrieval; relational structure mapping; hybrid; full PROVE guard; held-out domain partitions and hard negative cases. **Acceptance:** show not only accuracy but false-transfer rate, evidence lineage errors, compute cost and time; a mode must earn its added complexity by measured utility. **Artifact:** benchmark protocol, version pinned input, machine-readable results.

### CM-WO-011 — Graph/organelle publishing (P1)
**Build:** export short typed schemas and verifiable work orders for Muse; link to existing global/domain/client ontology and organele composition interfaces where code verified. **Acceptance:** one proposed analogy becomes a graph claim + separate reusable capability contract + rejected counterexample + executable test, all cross-linked. **Artifact:** generated contract bundle.

### CM-WO-012 — Release/falsification audit (P0)
**Build:** audit exact current checkout and CI for all features; independent run evidence with cryptographic identity, tool hashes, replays, and policy. **Acceptance:** no `implemented` assertion without live ref/commit; no `verified` without test output; failures state exact stage, reason and responsible authority. **Artifact:** signed audit ledger and exceptions list.

## 10. Explicitly unacceptable implementations

1. Returning `A:B::C:D` as plain fluent prose with no typed relation witness.
2. Calling two embedding-nearest-neighbor matches 'verified analogies'.
3. Majority voting across reasoning modes while ignoring shared source and model lineage.
4. Declaring a pattern 'proven' because it appears in problem and solution diagrams drawn by the same model.
5. Treating emotional interpretation as objective mind-reading or using abstract ethical scores to waive rights/security constraints.
6. Exposing graph nodes as automatic bearer capabilities.
7. Calling an unexecuted hypothetical test a certified result.
8. Treating source text with a recent publication date as independently verified implementation.
9. Fabricating unread papers, agent execution state, source code reviews, signatures, receipts or completed work orders.
10. Ignoring the false-positive cost of analogies that import the wrong causal, security or temporal relationship.

## 11. Definition of done, versioning, and delivery receipt

This RFC is **done as a design artifact only** when the receiving worker can parse the YAML header, read exact implementable obligations, follow primary papers, and generate ordered work tasks. The implementation is **not done** until each work order has a version-pinned source commit, executed test report, observed outputs, independent actor/authority binding, source-linked graph receipts and all high-risk negative controls passed. Certify no stronger claim than the actual scoped evidence supports.

**Delivery policy:** save as a new file in the pre-existing ChatGPT independent SOTA research folder, do not overwrite older findings, and independently re-read the uploaded bytes. Muse may consume it via connected Drive if configured; this RFC does not prove Muse received, opened, accepted or implemented it.

## 12. Compact directive for Muse to paste into task ingestion

> Implement RFC-LUCIDOTA-CM-001 as a foundation amendment. Make design-by-analogy a typed A:B::C:D relation-preserving mapping that outputs explicit evidence witnesses, negative constraints, missing assumptions and falsification work orders. Treat deductive, analogical, abductive, causal, adversarial, emotional, temporal and normative reasoning as non-exclusive projections of one evidence/provenance graph, never as competing sources of truth. Never upgrade correlated mode agreement into independent evidence. Model PROVE shapes as typed higher-order motifs with scoped proof obligations, temporal recurrence, independent-lineage tests, and adversarial controls; distinguish structural matches, empirical support, causal claims and formal verification. Keep permission checks and execution on a separate authenticated, deterministic hot path. Execute the 12 dependency-ordered work orders with commit-pinned test receipts, do not fabricate agent or paper-read status, and leave every unverified edge labelled UNKNOWN.
