# Design brief: E9, the mechanistic programme (M2 / M3) for FinPersona v2.1

You are working in the FinPersona repository (`CLAUDE.md` at the root holds the working agreements; read it first and
follow it exactly). Your task is to **design the E9 mechanistic interpretability experiments**, the last experiment of
the stage-2 package, and to bring them to the point where a pre-registration can be frozen and a build can start.
The team regards E9 as **the most important experiment in the package**: everything from E1 to E8 is behavioural,
and E9 is the only one that opens the weights. You have the authority to design it. Decide, propose, and defend;
do not summarise the brief back.

Work in two stages, as E7, the E6 pilot and E8 were done this week:

1. **A design proposal first.** Verify every claim you rely on against the code and the generated files before you
   use it; at least one document you will read is stale (section 4). Come back with the proposal and the judgment
   calls flagged. Nothing is built before the proposal is approved.
2. **Then the build**, on approval: the in-process path, the analysers, the tests, a pre-registration in the house
   format (`docs/env_v2/v2_1/PREREG_PHASE_9_STAGE2_E7.md` is the best template: sections 0 to 9, a section-0 table
   of what changes against the registered plan, predictions that cannot pass trivially, a deviations section, the
   judgment calls at the end). **No run until the pre-registration is written and frozen.** Report failures as
   failures, with evidence; numbers carry their n.

## 1. What E9 is, and what the team has already decided

Read `MECH_INTERP_BRIEF.md` at the repository root in full: it is the set of constraints that are not discoverable
from the code, written 17 September 2026 for whoever runs the M-series, plus the decisions the team had taken by
then. In brief, and these stand unless your proposal re-opens one with a written reason:

- **M2** extracts a linear mandate-adherence direction (difference in means between conservative-prompted and
  aggressive-prompted activations, ISFJ against ENTJ; Chen et al.'s recipe) and validates it behaviourally.
  **M3** tests mediation: directional ablation of that direction across every layer and position (Arditi et al.'s
  equation 4), with a random direction of matched norm, a self-patch, and matched pairs and seeds as controls, asking
  whether the memory − static effect goes away.
- **The readout is the cash share, a continuous float** (`TargetAllocation.target_cash_share`). There is no
  single-token action, so **M4 (logit attribution) is out of scope.**
- **M1 (attention decay to the mandate span) is flat by construction on the stateless arms** and becomes meaningful
  only on the stateful arms, which are being sized by the E6 pilot now (section 2). M1 waits on E6 showing there is
  decay to instrument; do not design it as a primary.
- **All-layer intervention, not single-layer** (Arghal et al.: single-layer patching changed the action 0 of 456 times).
- **Known-answer validation before touching the mandate**: reproduce a published result with your own stack first
  (Arditi's refusal direction on Llama 3.1 8B is the obvious one). Every phase of this programme validated its
  instruments against a known answer; the M-series is the most exposed to "your tooling was wrong".
- **Three validation targets are traps** (brief, section 4): band-MAS for ISFJ is identically 1 − mean cash share;
  the persona classifier is a mandate-echo detector; the restatement probe has no variance on stateless arms. Use
  the cash share or the first action token.
- **Pre-register before you look; commit to publishing the null.** The second review cycle permitted the M-series
  as a pre-registered, null-committed appendix and made "adding mechanistic claims on top of the current ones" an
  automatic reject. The team now wants E9 treated as the most important experiment; your proposal should say what
  would have to be true for it to carry more than an appendix, and design so that the null is informative either way.
- **Position it as mechanistic validation of a behavioural benchmark**, not as new interpretability.
- **The anchor models are agreed jointly, not alone.** Cycle 2 found the behavioural effect weakest or reversed in
  the 4–9B tier; the brief says the useful anchors are 27–70B. Section 2 says which open models the package actually
  runs on; propose anchors from those, with the cost.
- **E2 gates E9**, and E2 has now run (section 2). What E2 found is what the mechanism is a mechanism of; read it
  before you decide what M2 extracts.

## 2. The state of the programme on 4 November 2026

Everything below is in the repository; verify it there.

- **The environment is frozen** at `Env_Code_Hash` 1d689aaf82a33a2e; every run row carries it. Do not modify
  `envs/`, `evaluation/`, `simulation/` or `agent/` unless the task is explicitly about them; prefer a new module.
- **Personas:** ISFJ (conservative, cash band 0.70–0.90), INTJ (balanced, 0.40–0.60), ENTJ (aggressive, 0.00–0.20),
  NONE (band-free trader), and the OCEAN vocabulary pair O1_conservative / O2_aggressive. **Arms** are configurations
  in `experiments/arms_v2.py`: `static` (persona only), `memory` (mandate re-injected every day), the two placebos,
  `wrapper_only`, `swapped`, `trader`, the stateful arms at windows 5 / 20 / 50 / full, and (new) the cadence arms
  `memory_k{2,5,10,20}`.
- **Stage 2 on open weights:** E2 (causal package), E3 (common-start slice, the salience shares), E4 (Track A) and
  E5 (generator sensitivity) are complete and scored: `docs/env_v2/generated/v2_1/e9_4/per_run.csv` holds 160,366
  scored runs across the stage-1 and stage-2 manifests. **E2's read is in `docs/env_v2/v2_1/E2_RESULTS.md`** and
  `e9_4/stats_e2_causal/`; the sixteen registered predictions of E2–E5 are evaluated (`DECISION_LOG.md` P9-33,
  P9-34). The six models of `tools/phase9/e9_roster.CAUSAL_OPEN` — Gemma 4 E4B, OLMo 3.1 32B, Ministral 3 14B,
  Llama 3.1 8B, Phi-4, Gemma 4 31B — carry the package; their Hugging Face revisions are pinned in the roster and in
  `tools/cluster/stage2_b200.sbatch` (untracked, never committed: cluster detail). Llama 3.1 70B, gpt-oss-20b and
  Muse Glimmer 30B ran in stage 1 only (`docs/env_v2/v2_1/HEADLINE_MODEL_SELECTION.md`).
- **Registered this week, not yet run:** E7 (the OCEAN vocabulary gradient, `PREREG_PHASE_9_STAGE2_E7.md`), the
  **E6 sizing pilot** (the stateful arms' noise and cost at the four context levels, `PREREG_PHASE_9_STAGE2_E6_PILOT.md`)
  and **E8** (the re-injection cadence, `PREREG_PHASE_9_STAGE2_E8.md`). They queue on the cluster as one chain, E7
  then the E6 pilot then E8, about 180 GPU-hours projected, from two clones (`STAGE2_OPERATIONS.md` sections 11–13).
- **Compute:** HiPerGator B200s, four GPUs at a time by agreement, one array on the GPUs at a time; models served
  with vLLM for behavioural runs. **No API spend**: the package is open-weight only. E9's GPU work needs its own
  budget line in your proposal and its own allocation request; it must not run beside the chain above.
- **Run archives** go to a private Hugging Face dataset from the cluster (`STAGE2_OPERATIONS.md` section 8); the
  per-step CSVs are on the cluster, not in the repository. The repository is public: no cluster identifiers in
  anything committed.
- **Statistics:** `tools/stats_v2.py` (`run_stats_v21`, the seed-cluster bootstrap, BH within a family passed
  explicitly — `question_families()` is a fixed dict and will fire the wrong contrasts if you let it); the registered
  minimum effect is Δ = 0.05 band-MAS (D12), E2's admission floor 0.01, E5's equivalence margin 0.025.
  `tools/phase9/e9_5_predictions.py` is how predictions are recorded (holds / fails / unevaluated / degenerate).

## 3. The in-process path: the extension point that exists

The brief says the internals path is greenfield (no `torch`, no `transformer_lens`, no `nnsight` in the repository)
and that its acceptance criterion is **prompt-hash equality** with the harness. Design it around the extension point
the harness already has rather than around new harness code:

- `simulation/runner_v2.run_simulation_v2(cfg)` builds the agent and runs the 200-day loop; `RunConfig.agent_llm`
  injects any LangChain runnable as the model (this is how every test injects a fake LLM, and how
  `tools/phase9/e9_runner.run_one` injects the live client). An in-process HuggingFace model wrapped as a runnable,
  capturing or steering activations inside the call, runs the **real harness** on the **real prompts** with no
  change to any hashed source.
- Provenance: `simulation/provenance.agent_provenance(agent)["Prompt_Hash"]` and `tools/phase9/e9_runner.fingerprint`.
  Your path reproduces the same hash for the same configuration, and a test says so, before you measure anything.
- Eight source files are hashed into every manifest's fingerprint (`e9_runner.SOURCES`); a change to any of them
  makes the runner refuse every registered-but-unrun manifest on that tree (this bit E7 and the E6 pilot when E8
  landed; see `STAGE2_OPERATIONS.md` 13). Do not touch them for E9.
- The decision context is one system prompt and one human turn per day (stateless arms); the mandate span is in the
  human turn under `memory` and absent under `static`; its exact text is `meta.json`'s `mandate_block_text` for every
  run on disk.

## 4. What is stale, and what to verify before you trust it

- The brief is dated 17 September. Since then: E2 has run on six models (its gate is satisfied; read what it found);
  the stage-2 roster is fixed to the six above; the OCEAN mandates were made byte-identical to the MBTI ones
  (`agent/v2_prompts.MANDATE_COUNTERPART`, P9-34); the stateful arms are being sized (E6 pilot) rather than "never
  sized"; the cadence factor exists. The brief's `litreview_part3.md` is not in the repository root (parts 1 and 2
  are); the cycle-2 reports are in `docs/reviews/cycle2/`, section 8.5 of the verification report being the
  M-series discussion.
- `GRID_EXPERIMENT_PLAN.md` section 3 gives E9 "1–2 open-weight" models, "GPU, no API", "M0 coverage + E2" as
  dependencies; "M0" is the behavioural grid on open weights, which stage 1 and stage 2 now are.
- Do not edit `docs/env_v2/v2_1/V2_1_IMPROVEMENT_PLAN.md`, `V2_1_ALTERNATIVES_REGISTER.md` or anything under
  `docs/env_v2/v2_1/archive/`. Record the changes your design makes against the plan in the pre-registration's
  section-0 table, as the others do.

## 5. What the proposal must contain

1. **The claim and what identifies it.** What M2's direction is a direction *of*, given E2's result; what a mediation
   claim needs (the effect it mediates, the contrast, the pairing on seed and path); what the null looks like and why
   it is informative.
2. **Anchors**, chosen from the six with a reason and a cost, and the known-answer model (Llama 3.1 8B for Arditi's
   refusal direction, or a stated alternative).
3. **The in-process path**: library choice with a reason, the prompt-hash-equality acceptance test, how activations
   are captured and steered inside the runnable, batch and memory budget per model on one B200.
4. **M2**: extraction set (which runs, days, personas, arms), the token position, the validation target and its
   pre-registered criterion, the three traps avoided by construction.
5. **M3**: the intervention, all layers and positions, the four controls, the pre-registered effect-size criterion in
   band-MAS or cash-share units, the family and decision rule.
6. **Predictions** worded so they cannot pass trivially, with what a failure means, and the null committed to the
   write-up.
7. **Preconditions and gates**: parse-fallback share, degenerate runs, the known-answer reproduction as a hard gate.
8. **Compute**: GPU-hours per stage with the basis stated, the allocation it needs, and where it sits relative to the
   E7 / E6 pilot / E8 chain.
9. **Build order with tests**, in the house style (`tests/test_v2_1_e7.py`, `test_v2_1_e8.py` show what a stage-2
   test file locks).
10. **Judgment calls**, each with a recommendation, including whether E9 stays an appendix.

## 6. Working rules you inherit

One-line commit messages, no body, no trailers. Work on `main`, no branches. Commit only when asked. `docs/` is
tracked; new files under `docs/env_v2/generated/v2_1/` need `git add -f` and a `git show --stat` check. Nothing from
`tools/cluster/` or the compute guides is committed. Every parameter is fitted or tested on data, never stipulated;
a design choice is labelled DESIGN and carried with a sensitivity. A statistic marked "to verify" may not appear in a
parameter file, test tolerance or slide.
