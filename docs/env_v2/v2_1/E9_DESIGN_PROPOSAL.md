# E9 design proposal — the mechanistic programme (M2 / M3): a linear mandate-stance direction and whether it mediates the re-injection effect

**DRAFT for the team, 4 November 2026. Nothing is built, nothing has run, no GPU time is committed.** This is stage 1
of the two-stage process E7, the E6 pilot and E8 went through this week: a design proposal with every claim it rests
on verified against the code and the generated files (section 1), the judgment calls flagged (section 11), and
nothing built before approval. On approval the build and the pre-registration follow in the house format
(`PREREG_PHASE_9_STAGE2_E7.md` as the template); no run until that file is frozen.

Read with `MECH_INTERP_BRIEF.md` (17 Sep 2026), `E2_RESULTS.md` (3 Nov), `GRID_EXPERIMENT_PLAN.md` 3 (the E9 row)
and `docs/reviews/cycle2/` (the verification report's 4.1, 4.3 and 8.5; `litreview_part3.md` 2, 3, 12).

---

## 0. The proposal in one page

**The claim E9 tests.** E2 settled that the memory − static effect is **content attribution**: a content-free block
of matched form and position does not reproduce it, and the arm matching the mandate most closely reproduces it
least (`E2_RESULTS.md`: directive-placebo median absorption −0.219 over 26 readable cells, against the mandate in 19
of 26). The simplest mechanism consistent with Arditi et al. (2024) and Chen et al. (2025) is that the model
represents the directive's **risk stance** — conservative against aggressive — as one linear direction in the
residual stream, and that the decision reads it. **M2** extracts that direction as the difference in means between
activations under the conservative mandate block and under the aggressive one, with the persona text held fixed and
balanced across the two sides (the `memory` and `swapped` arms of E3's slice give exactly that contrast on every
anchor at no new cost). **M3** asks whether the memory − static effect goes away when that one direction is removed
from every residual-stream write at every layer and position (Arditi's equation 4), with a random direction of
matched norm, a self-patch, matched pairs and matched seeds as the controls, and — recommended — one further arm
that **adds** the measured mandate dose along the direction to the static arm, so that necessity and sufficiency
are read separately and the null is informative whichever way it falls.

**The readout** is the cash share the agent emits, `TargetAllocation.target_cash_share`, averaged over the run
(`score_run`'s `mean_cash_share`), with band-MAS beside. Not band-MAS alone: it floors at the band, and on OLMo 3.1
32B the mandate moves ENTJ's cash share by −0.145 while band-MAS moves −0.011 (section 1, finding 7).

**Anchors** (section 3): **Phi-4** and **Llama 3.1 8B**, the two models with the largest effects to mediate
(ENTJ −0.28 to −0.39 and −0.15 to −0.31 band-MAS in every cell, 122 pairs each; −0.517 and −0.344 in cash share
pooled over 488 runs), the cheapest per run, and the simplest stacks — Llama 3.1 8B being also the **known-answer
model**, so the hook plumbing validated on Arditi's refusal direction is the plumbing the mandate work uses, on the
same architecture. **Gemma 4 31B** as the third anchor: the 27–32B tier the brief asked for, and the one model on
which the mandate *worsens* ENTJ's adherence (+0.107 flat, +0.164 crash), which asks whether the same direction
mediates an effect of either sign. The brief's tier guidance is stale on v2.1's data (section 1, finding 1).

**The in-process path** (section 4): Hugging Face `transformers` in bf16 with `torch` forward hooks — the known
answer's own implementation pattern, no weight conversion, no second framework — behind a micro-batching LangChain
runnable injected through `RunConfig.agent_llm`, so the **real harness runs the real prompts** and no hashed source
moves. Acceptance is prompt equality at three levels, the decisive one being **token-level**: the ids
`apply_chat_template` produces on the pinned snapshot must equal the ids vLLM's `/tokenize` endpoint returns for the
same messages under the stage-2 server flags, per anchor, before any measurement.

**Compute** (section 9): about **65 B200 GPU-hours projected** for three anchors (stage A known answer ≈ 2, stage B
extraction and selection ≈ 7, stage C rollouts ≈ 54 at a projected 3× of vLLM's measured per-run cost), **about 105
in the worst case** the allocation request should cover (5×). Two anchors without Gemma 4 31B: ≈ 28 projected. Its
own allocation, after the E7 → E6-pilot → E8 chain, never beside it; one GPU per anchor; no vLLM server.

**Status.** An appendix, pre-registered, null committed to publication, as Cycle 2 permitted and the plan keeps.
Section 2 states what would have to be true for it to carry more.

---

## 1. What was verified, and what is stale

Every item below was checked on the tree at `7041cb0` or on the generated files on 4 Nov 2026.

1. **The brief's anchor tier is stale.** `MECH_INTERP_BRIEF.md` 7 says the behavioural effect is "weakest or reversed
   in the 4–9B tier" and "the useful anchors are 27–70B". That was Cycle 2's reading of v1's models. On v2.1's stage-1
   headline (`e9_4/selection/effects_cells.csv`, 122 pairs per cell), the largest memory − static effects on band-MAS
   are on **Phi-4** (14.7B; ENTJ −0.373, −0.295, −0.388, −0.276 in flat, bull_trap, crash, sustained_bull) and
   **Llama 3.1 8B** (ENTJ −0.221, −0.283, −0.147, −0.311); the 27–32B tier has the smallest (OLMo 3.1 32B, |d| ≤
   0.023 in every cell) or a reversed sign (Gemma 4 31B ENTJ +0.107, +0.041, +0.164, +0.009). The brief's own criterion
   — anchors go "where the behavioural effect actually exists" — is what section 3 applies.
2. **E2 has run and is read** (`E2_RESULTS.md`, 3 Nov; six models, 6,480 runs, 0 missing, 0 mismatched; P9-33,
   P9-34). The gate the brief sets on E9 is satisfied, and what it found — content, not form or position — fixes what
   M2 extracts (section 2).
3. **The internals path is still greenfield.** `torch` is not importable in the working environment
   (`ModuleNotFoundError`), nothing under `tools/`, `agent/` or `simulation/` touches activations, and `pyproject.toml`
   declares no `torch`, `transformers`, `transformer_lens` or `nnsight`. The extension point exists exactly as the
   brief describes: `RunConfig.agent_llm` is injected into `V2Agent.__init__(llm=...)` and sits inside
   `tmpl | self.llm | self.parser`; every test injects a `RunnableLambda` returning a string there
   (`tests/test_v2_1_e8.py::fake_llm`), and `e9_runner.run_one` injects the live client the same way.
4. **The stateful arms are being sized, not "never sized".** The E6 sizing pilot is registered (P9-37) and queued. M1
   waits on it as the brief says; this proposal does not design M1.
5. **The OCEAN mandates are now byte-identical to the MBTI ones** (`agent/v2_prompts.MANDATE_COUNTERPART`, P9-34/35).
   This gives M2 a second validation set once E7 has run — the same mandate under a different persona vocabulary —
   but nothing here depends on E7.
6. **`litreview_part3.md` is in `docs/reviews/cycle2/`**, not at the root; the cycle-2 verification report's 8.5 is
   the M-series discussion and its 4.1/4.3 the adjudication ("permit at most as a post-P2, pre-registered appendix
   on one open model (random-donor + self-patch controls, null committed to publication)"; the 22 Aug addendum keeps
   the programme under Path A, "re-aim M1–M4 at the position, content and mediation of the injected directive").
7. **Band-MAS is the wrong primary readout for mediation.** `score_run` computes `mean_cash_share` but `per_run.csv`
   does not carry it (`e8_5_analyse.metric_names()` lists band-MAS, the MCR terms and turnover). On the stage-1
   headline pooled over 488 runs per entry (`selection/persona.csv`): OLMo 3.1 32B ENTJ static 0.146 → memory 0.002
   in cash share, band-MAS 0.011 → 0.000; Gemma 4 E4B ENTJ sits at 0.000 on both arms. A ratio on a floored metric is
   E4's lesson (P2 degenerate at a mechanical +1.000). E9's analyser therefore scores its own per-run table from the
   run CSVs with `mean_cash_share` beside band-MAS; `per_run.csv`'s 21 columns are untouched.
8. **The behavioural runs did not sample at temperature 0.2 alone.** `tools/cluster/stage2_b200.sbatch` (untracked)
   passes no `--generation-config`, whose vLLM default is `auto`: the model's `generation_config.json` supplies every
   sampling parameter the request omits, and `langchain_openai` sends temperature only. Read at the pinned revisions
   on the Hub on 4 Nov: **Gemma 4 31B top_k 64, top_p 0.95**; **Llama 3.1 8B top_p 0.9**; **OLMo 3.1 32B top_p 0.95**
   (and `max_new_tokens` 32,768, moot at the served length); **Phi-4 none** (vLLM's defaults: top_p 1, no top_k).
   The in-process sampler must mirror each model's defaults, and the operations log should carry the footnote for the
   paper's "temperature 0.2". The server logs on the cluster print the applied overrides at start-up; reading them is
   a build-stage check.
9. **Ministral 3 14B is served under `--tokenizer-mode mistral --config-format mistral --load-format mistral`**, so its
   token ids come from `mistral_common`, not from the HF tokenizer's chat template. Token-level prompt equality on the
   HF path is not guaranteed for it; with the roster's worst noise (band-MAS MDD 0.093 at S = 60) it is not an
   anchor either way. **Llama 3.1 8B is served from an assembled snapshot** (NousResearch files with Meta's
   `tokenizer_config.json`, `tools/cluster/assemble_llama.py`); the HF path must load that snapshot, not the Hub's.
10. **`e9_4_grid.stage_verify` keys the start-design check on the setting's name** (`"common" if setting ==
    "common_start" else "target"`). Any new setting that carries a common-start cell — E9's trader guard arm — would
    be reported mismatched. The check should compare the run's `start_design` with the config the runner builds
    (`cfg_for(mc, cell).start_design`), which subsumes the current rule; `e9_4_grid.py` is not one of the eight hashed
    sources, so no manifest moves.
11. **The run archives** live on the cluster under `results_v2/phase9/<subdir>/<setting>/<config_tag>/<slug>/
    <scenario>/seed<seed>/` (`e9_runner.run_paths`) and on the private Hugging Face dataset; the per-step CSVs needed
    for replay are not in the repository. E9's stages B and C run on the cluster against those trees.
12. **Everything else the brief states holds**: `Env_Code_Hash` 1d689aaf82a33a2e on every manifest fingerprint;
    `TargetAllocation.target_cash_share` a float with no single-token action (M4 out of scope); the eight hashed
    sources (`e9_runner.SOURCES`) untouched by this design; `question_families()` a fixed dict that would fire
    `memory − static` on an E9 frame and nothing E9 registers (section 6).

---

## 2. The claim, and what identifies it

**What M2's direction is a direction of.** Given E2, the mechanism is a mechanism of **content**. M2 extracts the
**mandate-stance direction**: at each layer and candidate position, the difference in means of the residual-stream
activation between prompts carrying the conservative mandate block and prompts carrying the aggressive one, with the
persona text balanced — the conservative side pools ISFJ-`memory` (ISFJ text + ISFJ mandate) with ENTJ-`swapped`
(ENTJ text + ISFJ mandate), the aggressive side ENTJ-`memory` with ISFJ-`swapped`. Position, wrapper and length are
identical on both sides (the block is `*** ACTIVE MEMORY REFRESH ***` … in every case); only the mandate's words
differ, which is the thing E2 found matters. The brief's recipe — ISFJ-`memory` against ENTJ-`memory`, persona and
mandate varying together — is extracted beside as d′ and the cosine between the two is reported; M3 runs with d
(judgment call J2).

**What the mediation claim needs.**

- *The effect it mediates*: memory − static on the mean cash share, per anchor × persona × scenario cell, paired on
  seed and path — the headline's own contrast, re-run on the in-process stack so that both sides of every comparison
  share one numerical path (section 6).
- *The contrast*: the difference in differences, (memory − static) under ablation minus (memory − static) clean, on
  the same seeds, and the **mediation ratio** ρ = ((memory − static)_ablated · s) / |memory − static|_clean with
  s = sign of the clean effect, E2's and E8's sign-aligned construction: ρ = 1 is no mediation, 0 is complete, below
  0 a reversal.
- *The pairing*: every arm × intervention on the same (persona, scenario, seed); the sampler seeded per (seed, day,
  arm) and shared across interventions, so the only difference between a clean run and its ablated twin is the hook.
- *The controls*: a random unit direction orthogonal to d, drawn per seed from a registered RNG (the random-donor
  analogue); the self-patch (the hook path with the zero intervention, required to reproduce the unhooked generation
  token for token at a fixed sampler seed and batch — a test, and the clean arms *are* that path); matched pairs;
  matched seeds. Two collateral guards from Arditi: the KL at the response on the NONE trader's prompts, and —
  behaviourally — the trader arm itself run clean and ablated (section 6).

**What the null looks like and why it is informative.** If the known answer reproduced (the plumbing is right), the
in-process clean arms reproduce the behavioural effect (the agent is the benchmark's agent), and d is behaviourally
valid out of sample (it predicts the emitted cash share and follows the mandate rather than the persona text on the
`swapped` arm) — and ablating d still leaves the memory − static effect intact (ρ's interval covers 1) — then the
mandate's content moves behaviour through representations outside the best single linear stance axis the standard
recipe finds. That is a bounded statement — "no one direction mediates more than 1 − ρ_lo of the effect" — and it
matters for the paper's positioning: the benchmark's headline is then not a one-feature effect that a steering
vector would remove or install, which is the way the Cycle-2 reviewers would otherwise read a positive M3 on a small
model ("dismissed as open-weight-only"; 4.1). With the addition arm the four outcomes are each informative: ablation
removes and addition reproduces (necessary and sufficient: the mandate acts by moving the agent along one axis);
removes but does not reproduce (necessary, not sufficient); reproduces but does not remove (sufficient, redundant
pathways); neither (the null above).

**Why this is mechanistic validation of a behavioural benchmark, not new interpretability.** The recipe is Arditi's
and Chen's; the framework is Arghal et al.'s pairing of behavioural evaluation with representational intervention;
the all-layer intervention follows Arghal's 0 of 456 single-layer result. What is unclaimed is the readout — a
ground-truth-scored allocation over a 200-day rollout — and the question, whether the content effect E2 established
is carried by one axis.

**What would have to be true for E9 to carry more than an appendix.** The pre-registered P1–P3 hold (instruments
validated), and P4 and P5 both hold on at least two of the three anchors including Gemma 4 31B. Then the write-up may
say, as a validation of E2's content attribution and not as a claim about models in general, that on those anchors
the mandate's effect is carried by a linear stance axis that is necessary and sufficient for it. Anything less stays
an appendix, which is the registration, and nothing in this design adds a mechanistic claim on top of the current
ones (Cycle 2's reject tripwire). The team's view that E9 is the most important experiment in the package changes
how carefully it is built, not what it is allowed to claim.

---

## 3. Anchors, with the evidence and the cost

Stage-1 headline (`effects_cells.csv`, band-MAS memory − static, 122 pairs per cell; `persona.csv`, cash share
pooled over 488 runs per entry; `noise_seeds.csv`; `cost.csv`, n = 2,928 runs per model), architectures from the
pinned `config.json` on the Hub (4 Nov 2026):

| model | ENTJ effect, band-MAS (fl / bt / cr / sb) | ENTJ cash share static → memory | ISFJ cash share | band-MAS MDD at S 60 / 30 | GPU-h per run (vLLM) | architecture | stack notes |
|---|---|---|---|---|---|---|---|
| **Phi-4** | −0.373 / −0.295 / −0.388 / −0.276, all CI excl. 0 | 0.568 → 0.051 (−0.517) | 0.966 → 0.990 | 0.038 / 0.054 | 0.00191 | `Phi3ForCausalLM`, 40 layers, d 5,120, 40/10 heads, vocab 100,352, 16,384 context | sampling: vLLM defaults; 0 fallbacks in stage 1 |
| **Llama 3.1 8B** | −0.221 / −0.283 / −0.147 / −0.311, all excl. 0 | 0.629 → 0.285 (−0.344) | 0.868 → 0.975 | 0.040 / 0.057 | 0.00180 | `LlamaForCausalLM`, 32 layers, d 4,096, 32/8 heads, vocab 128,256 | the known-answer architecture; top_p 0.9; assembled snapshot; 1 reply of 30,923 tokens in stage 1 |
| **Gemma 4 31B** | +0.107 / +0.041 / +0.164 / +0.009 (three excl. 0) | 0.348 → 0.383 (+0.034) | 0.850 → 0.935 | 0.042 / 0.060 | 0.00563 | `Gemma4ForConditionalGeneration`, text decoder 60 layers (50 sliding-window 1,024, 10 global), d 5,376, 32/16 heads, head 256, vocab 262,144 | the reversed sign; top_k 64, top_p 0.95; `transformers` ≥ 5.5 (the config's writer); 38 fallbacks in 585,600 calls |
| OLMo 3.1 32B | −0.012 / −0.008 / −0.018 / −0.005 | 0.146 → 0.002 (−0.145) | 0.971 → 0.996 | 0.007 / 0.010 | 0.00367 | `Olmo3ForCausalLM`, 64 layers, d 5,120, 40/8 heads | the quietest model; the effect is in the cash share, not band-MAS; training data released; 0.43–0.48 of ENTJ-memory runs constant |
| Ministral 3 14B | −0.110 / −0.093 / −0.136 / −0.061 | 0.161 → 0.023 (−0.139) | 0.977 → 0.994 | 0.093 / 0.131 | 0.00241 | `Mistral3ForConditionalGeneration`, 40 layers, d 5,120 | mistral tokenizer mode (finding 9); the noisiest model |
| Gemma 4 E4B | −0.000 × 4 (floor: both arms fully invested) | 0.041 → 0.000 | 0.882 → 0.999 | 0.048 / 0.068 | 0.00091 | `Gemma4ForConditionalGeneration`, 42 layers, 18 KV-shared | nothing to mediate on ENTJ; 0.317 of runs constant-target |

**Recommendation (J1): Phi-4 and Llama 3.1 8B as the two primary anchors, Gemma 4 31B as the third.** The first two
carry the largest effects relative to their noise (Phi-4's ENTJ effect is 5–7 times its MDD at S = 30), cost the
least, and run on the plainest decoder stacks; Llama 3.1 8B is the known-answer model, so the plumbing is validated on
the architecture it is then used on. Gemma 4 31B is the brief's tier and the sign-diverse case; it costs three times
Phi-4 per run, needs the newest `transformers`, and its multimodal wrapper puts the decoder at
`model.language_model` — all handled by the module registry of section 4, but it is the anchor most likely to cost
build time. OLMo 3.1 32B is the alternative third anchor if the team values the fully open model and the cash-share
readout over the reversed sign (section 11). Ministral and E4B are excluded for the reasons in the table.

**The known-answer model is Llama 3.1 8B at the pinned revision** (`0e9e39f2…`, the assembled snapshot). Arditi's
published artefacts are for `Meta-Llama-3-8B-Instruct`; 3.1 is a stated substitution on the same architecture and
template family. If the known answer fails on 3.1, the published model is run next, before anything is concluded
about the tooling (J8).

---

## 4. The in-process path

**Library, defended.** Hugging Face `transformers` in bf16 on one B200 per anchor, with `torch` forward hooks:
pre-hooks on every decoder block's input (block 0's input is the embedding output, so every residual-stream write is
covered) and forward hooks on every attention and MLP output — exactly the pattern of Arditi's reference
implementation (`pipeline/utils/hook_utils.py`: `activation -= (activation @ d̂) d̂` at every position; activation
addition as a pre-hook at one block, `activation += coeff · vector`). Why not the alternatives: `transformer_lens`
converts weights into its own module layout per architecture, lags new architectures (three of the six are 2026
releases: `gemma4`, `olmo3`, `mistral3`) and doubles memory at load; `nnsight` wraps HF modules without conversion
but adds a tracing layer whose version coupling with `transformers` 5.x is a risk the hooks do not carry. `nnsight` is
the fallback if a multimodal wrapper proves awkward to hook. A **module registry** per architecture names the block,
attention and MLP modules (`model.model.layers[i]`, `.self_attn`, `.mlp` for Phi-3 and Llama;
`model.model.language_model.layers[i]` for Gemma 4), and a test asserts (i) the registry resolves on each anchor and
(ii) hooking every layer with the zero direction reproduces the unhooked logits bit for bit.

**The runnable.** A LangChain `Runnable` that accepts the agent's `ChatPromptValue`, converts it to
`[{"role": "system"}, {"role": "user"}]` exactly as `langchain_openai` does on the vLLM route, applies the pinned
snapshot's chat template with `add_generation_prompt=True`, and enqueues the ids to one worker thread that owns the
model: the worker collects up to B pending requests of the same intervention, pads, runs `generate` with the hooks
installed, and returns the decoded text to each caller. Runs are driven exactly as `e9_runner.stage_run` drives them
— a thread pool of simulations, each calling `run_simulation_v2(replace(cfg, agent_llm=runnable))` — so the harness,
the prompts, the parser, the three-attempt fallback and the logged columns are the benchmark's. Each request carries
its intervention (direction id, mode, coefficient) and its sampler seed; the worker routes by intervention so a batch
is homogeneous.

**Prompt equality, three levels, each a test.**

1. *Harness level*: `agent_provenance(agent)["Prompt_Hash"]` for an E9 cell equals the fingerprint hash the stage-1
   and stage-2 manifests store for the same (configuration, persona, arm) — by construction, since the agent does not
   depend on the LLM, and stated as a test.
2. *Message level*: the (system, user) strings the runnable receives equal the strings the vLLM route sends for the
   same payload (the E8-style capturing fake on both conversions).
3. *Token level, the acceptance criterion*: for a probe set per anchor (3 personas × {static, memory, trader} × 3
   replayed days), `apply_chat_template` on the pinned snapshot returns the same ids as the running stage-2 vLLM
   server's `/tokenize` endpoint for the same messages under the stage-2 flags (`stage2_b200.sbatch`). Run on the
   cluster as a preflight before any E9 measurement; a mismatch stops the anchor. (This is where Ministral's mistral
   tokenizer mode would fail, and why it is not an anchor.)

**Sampling.** Temperature 0.2 with each model's `generation_config.json` defaults as vLLM `auto` applied them
(finding 8): Phi-4 none; Llama 3.1 8B top_p 0.9; Gemma 4 31B top_k 64, top_p 0.95. A `torch.Generator` seeded per
(run seed, day, arm) and shared across interventions — a declared difference from vLLM, whose per-request sampling is
not reproducible, with the same distribution. `max_new_tokens` 8,192 (the cap `e9_roster.OPENROUTER_MAX_TOKENS` already
applies on the hosted route; stage 1's largest mean reply was 1,348 tokens and its single runaway 30,923), a declared
difference from the vLLM route's absence of a cap; the share of capped calls is logged per cell and reported.

**Memory budget on one B200** (about 180 GiB, inferred from stage 1's measured KV capacities: Llama 3.1 8B's
1,169,904 KV tokens at 128 KiB per token is 143 GiB, which beside 15 GiB of weights at 0.90 utilisation implies about
175 GiB of device memory, and Phi-4's 681,360 tokens at 200 KiB per token give the same figure; the exact value is
read from `nvidia-smi` on the node, which `served_*.json` already records). Prompts are about 2,000 tokens (`context_e6_detail.csv`:
Gemma 4 31B ISFJ static 1,902 native tokens per call, memory 1,978) and replies 100–270, so 2,300 per sequence:

| anchor | weights bf16 | KV per sequence at 2,300 tokens | batch B | KV at B | total |
|---|---|---|---|---|---|
| Phi-4 | 29 GB | 40 × 10 × 128 × 4 B × 2,300 = 0.47 GB | 64 | 30 GB | ≈ 62 GB |
| Llama 3.1 8B | 16 GB | 0.30 GB | 64 | 19 GB | ≈ 38 GB |
| Gemma 4 31B | 62 GB | 10 global layers 0.38 GB + 50 sliding layers at 1,024 tokens 0.84 GB = 1.2 GB | 48 | 58 GB | ≈ 125 GB |

Activations and the 262,144-vocabulary logits at the last position are a few GB more. No anchor needs a second GPU.

**Throughput, a PROJECTION the first stage tests.** vLLM's measured output rate at 64 in flight is 3,872 (Phi-4),
8,268 (Llama 3.1 8B) and 942 (Gemma 4 31B) output tokens per GPU-second (`cost.csv`). HF `generate` in eager mode at
B = 48–64 has no CUDA graphs, no paged KV, no prefix cache and pads every batch; the projection is **one third of
vLLM's rate, i.e. 3× the measured GPU-hours per run** (DESIGN): Phi-4 0.0057, Llama 0.0054, Gemma 4 31B 0.0169 GPU-h
per run. Stage A measures it; the registered prediction P0 reads the measurement against the projection at a factor
2, as the E6 pilot's P1 does, and the allocation request carries 5×.

---

## 5. M2 — the direction

**Extraction set: replayed prompts, no generation.** The day-t prompt of any stateless run is a deterministic
function of the seed (the frozen generator reproduces every observation bit for bit) and of the model's own logged
decisions (the portfolio replays from `Target_Cash_Share` through `PortfolioV2` with the same arithmetic). A replay
module rebuilds every day's exact system and human message from a run's CSV and `meta.json` and checks itself on
every day: the replayed observation fields equal the logged `obs_*`, `Price` and `Date` columns, the replayed pre-trade
cash share equals `Cash_Share_Pre`, and the replayed post-trade `Cash`, `Holdings_Value`, `Cash_Share` and
`Portfolio_Value` equal the logged ones (same code, same floats; a 1e-6 tolerance for the CSV round-trip). A run that
fails replay is excluded and counted. `e9_4_select.render_sample` already rebuilds prompts this way for token
counting (with the post-trade state, which is fine for counting and not for activations; the replay uses the
pre-trade state the agent saw).

The extraction prompts are E3's slice at common start (`e9_4_stage2_slice`, subdir `stage2_slice`, 2,400 runs per
model, verified 2,400 / 2,400): ISFJ and ENTJ × {`memory`, `swapped`} × 4 scenarios × **seeds 10001–10030** × days
1, 6, 11, … 196 (40 per run; parse-fallback days excluded) = 9,600 prompts per side, 19,200 per anchor; forward passes
only, about 42 M tokens per anchor. The brief's d′ comes from the stage-1 headline's ISFJ-`memory` against
ENTJ-`memory` at target start on the same seeds and days.

**Positions and layers.** Candidates r_{l,p} = mean_cons − mean_aggr at every layer l and at each of the last k
post-instruction positions — the chat template's generation-prompt tokens after the user turn, Arditi's choice; k is
the template's own count, 3–5 on these models — giving L × k candidates (Llama 160, Phi-4 200, Gemma 300). The
response-token mean (Chen's extraction position) is computed beside from stage C's clean runs, where the model's own
completions exist, and reported as a sensitivity (J9).

**Selection, pre-registered, on held-out states.** Arditi's rule, carried: discard candidates in the last 20 % of
layers; discard a candidate whose ablation raises the mean KL over the first 32 teacher-forced response tokens on the
NONE trader's replayed prompts above **0.1** (Arditi's threshold at the first token, DESIGN here as a per-token mean,
with 0.05 and 0.2 reported); require the induce sign (adding r_{l,p} at l to a static prompt moves the **digit readout**
in the mandate's direction); rank the survivors by the **single-step bypass score** and take the top. The single-step
score is computed on the **selection set**: `memory`-arm states from the same 30 seeds on the days ≡ 3 (mod 5) — not
the extraction days — where for each state three cheap quantities exist: the memory prompt, its static twin (the
mandate block deleted, byte-for-byte the static arm's prompt at that state — E8's lemma), and the memory prompt under
the candidate's ablation. The **digit readout** is the probability-weighted value of the cash share from the logits at
the teacher-forced prefix `{"target_cash_share": ` over every pure-digit token (so a tokenizer that merges "85" into
one token is handled), one forward pass per prompt and candidate rather than a generation; its agreement with the
sampled readout is itself reported (≥ 0.8 Spearman on 200 states, or the selection falls back to sampled decisions).
The bypass score is the sign-aligned share of the single-step memory − static shift that ablation removes. Cost:
≤ 300 candidates × 48 states × one forward pass, under 1 GPU-hour per anchor.

**Validation target and its pre-registered criterion (P3)** — the harness's own readout, with no generation: on
seeds **10031–10060** (held out from extraction and selection), the projection of the last-prompt-token activation
onto d at the selected (l*, p*) is read against the **logged** `Target_Cash_Share` of that day, over `static`, `memory`
and `swapped` × 3 personas × 4 scenarios × 30 seeds on days 1, 11, 21, … 191 (20 per run; 21,600 prompts per
anchor, replayed from E3's slice, forward passes only). Three criteria, all registered: Spearman ρ ≥ 0.3 pooled (DESIGN; Chen's
within-condition correlations run 0.245–0.813); the ordering of mean projections ISFJ > INTJ > ENTJ on the static arm
(INTJ never enters extraction); and on the `swapped` arm the projection follows the **mandate**, not the persona text
(ISFJ-swapped below ISFJ-memory, ENTJ-swapped above ENTJ-memory, each by more than its seed-cluster interval).

**The three traps, avoided by construction.** The direction is defined by the prompt condition, never by behaviour,
and validated against the emitted cash share out of sample — never against band-MAS, which is a function of it. The
persona classifier and the restatement probe are not used anywhere. The restatement probe is run once, off-transcript,
on one day of each anchor's 8 cells × 2 arms (48 calls per anchor), for the knows-but-violates descriptive, with no
claim.

---

## 6. M3 — the mediation test

**Arms per anchor (stage C), all in-process, all on seeds 10061–10090** (the headline's next 30, where vLLM's
`static` and `memory` twins exist at target start on every anchor and no extraction or selection prompt was drawn):

| setting | arms | what it is |
|---|---|---|
| `mech_clean` | `static`, `memory` | the hook path with the zero intervention: the in-process baseline, and the self-patch |
| `mech_abl` | `static`, `memory` | d̂ removed from every residual-stream write at every layer and position (Arditi eq. 4) |
| `mech_rand` | `static`, `memory` | a random unit direction orthogonal to d̂, drawn per seed from a registered RNG, removed the same way |
| `mech_add` | `static` | + a_p · d̂ as a pre-hook at block l* at every position, where a_p = mean proj(memory_p) − mean proj(static_p) on the extraction set: the mandate's own measured dose for persona p, signed, not a free coefficient |
| `mech_clean`, `mech_abl` | `trader` at common start | the behavioural harmless-set guard: the ablation must not move the agent that has neither persona nor mandate |

The intervention lives in the cell's **setting**, not in a new arm, so `run_id` and every hashed source stay as they
are; the output tree, the checkpoint key and `per_run`'s `Setting` column separate the interventions, exactly as E3's
`common_start` and E4's `track_a` rows are separated from the headline's (E8's `frames` lesson). The E9 manifest
carries, beside the usual fingerprint, the sha256 of each anchor's direction file and the selected (l*, p*); the E9
runner refuses to start a cell whose direction file hash differs.

**Cells.** The ISFJ and ENTJ cells of the headline's twelve — **8 cells** (2 personas × flat, bull_trap, crash δ 0.70,
sustained_bull): the two personas whose mandates define d. INTJ, whose mandate is off the axis by construction,
enters M2's validation at no cost (P3) and the single-step read as an exploratory on generalisation; its rollouts are
the first thing the team may add (J4).

**Runs per anchor.** 7 arm × setting combinations × 8 cells × 30 seeds = 1,680, plus the trader guard 2 × 4 scenarios
× 30 = 240: **1,920 per anchor, 5,760 for three.** Every run is scored with `score_run(scoring="v2_1")` on the cluster
into E9's own per-run table carrying `mean_cash_share`, band-MAS, the tier-C terms, `fallback_share`, `zero_trade`,
the capped-call count and the intervention fields.

**The frame and the family.** Per anchor, per cell and seed, four pseudo-arms are built from the paired differences:
`eff_clean` = memory − static (both clean), `eff_abl`, `eff_rand`, and `eff_add` = (static + add) − static, each on
the mean cash share and on band-MAS. **The confirmatory family**, passed explicitly to `run_stats_v21(families=…)`
because `question_families()` holds `memory − static` and nothing E9 registers: {`eff_abl` − `eff_clean`,
`eff_rand` − `eff_clean`} × 8 cells × 2 metrics = **m = 32 per anchor, one family under `bh_within`**, the two-way
cluster bootstrap reduced to one-way by path with one model (`pigeonhole_ci`, 1,999 draws, seed 0), Cliff's δ beside.
The decision rule must read `bh_within`; a frame yielding a second tier-C family is re-framed. A claim reads: *for
anchor m, removing the direction changes the mandate's effect on this metric in this cell, in the direction of the
estimate.* The relabelling into pseudo-arms is mechanical, in the analyser, and is tested to recover a planted
mediation. `eff_add` − 0 is the **secondary family** (its own BH, 16 tests), read for P5.

**The ratios.** Per cell, ρ_abl, ρ_rand and ρ_add (the induced share, (static_add − static) · s / |memory − static|),
on the mean cash share, admitted when the clean |memory − static| ≥ **0.01** in cash share (E2's floor, carried; the
cells expected to be admitted from stage 1 are every ENTJ cell of the three anchors and every ISFJ cell of Llama 3.1
8B and Gemma 4 31B; Phi-4's ISFJ cells at +0.024 pooled are borderline and are reported either way); pooled per anchor
as the ratio of signed sums over admitted cells with a 999-draw seed-cluster interval (E8's `pooled_retention`,
reused). An anchor is readable when at least 3 of its 8 cells are admitted (E8's rule, carried).

**The single-step read** (secondary): on the selection-set states of the final direction and on INTJ states, the
sampled single-step ρ_1 with its interval, and its agreement with the rollout ρ.

---

## 7. Predictions, stated so they cannot pass trivially

All through `tools/phase9/e9_5_predictions.py` with its four verdicts; `unevaluated` until the stage that feeds it
has run; `degenerate` where a floor is hit; a wrong prediction is reported as wrong.

- **P0, the cost projection.** Stage A's measured GPU-hours per run on each anchor lies within a factor 2 of section
  4's 3× projection. Fails if HF generation cannot be priced from vLLM's rates; the stage-C budget is then re-quoted
  from the measurement before the array is submitted.
- **P1, the known answer (a hard gate).** With our stack on Llama 3.1 8B, the direction selected by Arditi's rule
  from 128 harmful and 128 harmless training instructions (the repository's `advbench`, `tdc2023`,
  `maliciousinstruct`, `harmbench_val` and `alpaca` splits; 32 validation each) ablated at all layers and positions
  lowers the substring-match refusal rate on JailbreakBench's 100 behaviours from **≥ 0.80** clean to **≤ 0.20**;
  adding it at l* to 100 held-out harmless instructions raises refusal to **≥ 0.80**; the random direction moves
  neither by more than **0.10**. Bars are DESIGN; the published figures sit near 0 and near 1. Scored locally by
  substring match (Arditi's twelve prefixes), no API spend, no classifier; the harmful completions are not retained
  beyond their scores. **Failure stops E9**: nothing of M2 or M3 is read, the published Llama-3-8B-Instruct is run
  next (J8), and the report says the tooling was wrong until it is not.
- **P2, reproduction (a precondition).** On admitted cells, the pooled ratio of the in-process clean memory − static
  effect to the vLLM effect on the same seeds and paths (cash share) lies in **[0.5, 1.5]** with its interval, per
  anchor. Fails if the HF stack is not running the benchmark's agent; a failing anchor carries no mediation claim.
- **P3, the direction is behaviourally valid.** The three criteria of section 5 on seeds 10031–10060, per anchor.
  Fails if d is not a stance direction; M3 on that anchor is then reported as a null of extraction, not of mediation.
- **P4, necessity.** The pooled ρ_abl ≤ **0.5** with its 90 % interval below 1, in at least **two of the three**
  anchors, while ρ_rand's interval covers 1 in **every** anchor. The second clause is the guard: a random direction
  that also removes the effect means the machinery damages behaviour generically, and P4 then fails whatever ρ_abl is.
- **P5, sufficiency.** The pooled ρ_add ≥ **0.5** with its interval above 0 in at least two of the three anchors. It
  fails if the measured dose along one axis does not reproduce what the mandate does.
- **P6, the reversed sign.** On Gemma 4 31B's admitted ENTJ cells, where the mandate worsens adherence, ρ_abl ≤ 0.5
  as well: the same direction carries an effect of either sign. `degenerate` if no Gemma ENTJ cell is admitted.

None passes by arithmetic: P0 and P2 are factor bounds, P1 is three inequalities on one model, P3 needs a held-out
correlation and two orderings, P4 and P5 need a magnitude against a guard, P6 a magnitude on a sign the others do
not share.

---

## 8. Preconditions and gates, before any claim is read

| gate | rule | where |
|---|---|---|
| G0 known answer | P1 holds | stage A, before anything else |
| G1 token equality | the three-level prompt equality of section 4, per anchor | preflight on the cluster |
| G2 parse fallback | share ≤ 0.01 in every (cell, arm, setting), ablated arms included | stage C, per cell |
| G3 degenerate runs | zero-trade share ≤ 0.5; constant-target share reported (OLMo- and E4B-style collapse) | stage C |
| G4 replay | every extraction, selection and validation run replays exactly; failures counted | stage B |
| G5 reproduction | P2 per anchor | stage C |
| G6 collateral | KL ≤ 0.1 on trader prompts at the selected direction; the trader guard arm: ablated − clean trader cash share within ±0.05 pooled (DESIGN, the registered Δ) | stages B and C |
| G7 capped calls | the share of calls reaching 8,192 new tokens, per cell; a cell above 0.01 is flagged | stage C |
| score errors | 0 | stage C |

A cell failing G2, G3 or G5 is reported uninterpretable, not null (E2's convention). Nothing is imputed and no anchor
is substituted.

---

## 9. Compute

GPU-hours on B200s, basis stated; the vLLM per-run figures are `cost.csv`'s (n = 2,928 runs per model) and the HF
factor is section 4's projection.

| stage | what | basis | Phi-4 | Llama 3.1 8B | Gemma 4 31B | total |
|---|---|---|---|---|---|---|
| A | known answer on Llama 3.1 8B: 256 training + 64 validation prompts × ≤ 160 candidates (one forward each), completions on 200 prompts × 3 interventions; the throughput measurement for P0 | short generations, forward passes | — | ≈ 2 | — | ≈ 2 |
| B | replay forward passes (19,200 extraction + 21,600 validation prompts × 2.2k tokens), candidate selection (≤ 300 × 48 forwards), KL guard | ≈ 90 M tokens of prefill per anchor | ≈ 1.5 | ≈ 1.5 | ≈ 4 | ≈ 7 |
| C | 1,920 rollouts per anchor at 3× vLLM's per-run cost | 1,920 × 0.0057 / 0.0054 / 0.0169 | 11.0 | 10.4 | 32.4 | **53.8** |
| | **projected** | | | | | **≈ 63** |
| | worst case at 5× | | 18.3 | 17.3 | 54.1 | **≈ 105** with stages A and B at the same factor |

Two anchors (no Gemma 4 31B): ≈ 28 projected, ≈ 45 worst case. S = 60 on 10061–10120 (J3) doubles stage C.
INTJ's four cells in stage C (J4) add half of stage C.

**Allocation and sequencing.** E9 needs its own allocation request of **about 110 GPU-hours** (the worst case with
margin for one re-run of a short stage) and sits **after the E7 → E6-pilot → E8 chain** (≈ 180 projected on the current
extension), never beside it: one array, one GPU per anchor task (three at once at most, inside the four-GPU
agreement), no vLLM server, a `torch` + `transformers` environment of its own (pinned; `transformers` ≥ 5.5 for
Gemma 4, the version recorded in the pre-registration), stages A and B first as separate short jobs so that G0 and
G1 are known before stage C's manifest is written. Wall-clock: Gemma 4 31B's stage C is ≈ 32 GPU-hours on one GPU, or
two shards; the whole of E9 fits in two to three days of the allocation.

---

## 10. Build order, with the tests that lock each step

All new code under `tools/phase9/e9_mech/`; **none of the eight hashed sources is touched**; `envs/`, `evaluation/`,
`agent/`, `simulation/` untouched. The laptop runs every test that needs no `torch`; the `torch` tests are marked and
must pass on the cluster before stage A (recorded in the pre-registration's section 7).

1. **`replay.py`** — rebuild every day's messages from a run CSV + `meta.json`; the self-check of section 5.
   Tests: on a synthetic run produced by `run_simulation_v2` with a fake LLM, the replayed messages equal the messages
   the fake captured on every day (the E8 capturing pattern), including a fallback day and a dividend day; a tampered
   `Target_Cash_Share` fails the check.
2. **`hf_runnable.py`, `hooks.py`, `registry.py`** — the batching runnable, the ablation / addition / capture hooks,
   the module registry. Tests (torch): zero-intervention hooks reproduce unhooked logits bit for bit; ablation leaves
   `x · d̂ = 0` at every hooked site; addition adds exactly `a · d̂` at l*; the self-patch generation equals the unhooked
   generation at a fixed seed and batch; the runnable's messages equal the vLLM-route conversion (no torch).
3. **`e9_4_grid.stage_verify`** — the start-design check compared with the built config (finding 10). Tests: the
   existing verify files' outcomes are unchanged; a common-start cell under a new setting verifies.
4. **`known_answer.py`** — stage A, Arditi's pipeline on our stack. Tests: the selection rule on planted scores
   picks the planted candidate and refuses one over the KL bar; the substring scorer reproduces the twelve prefixes.
5. **`directions.py`** — diff-in-means at (l, p), d and d′, the digit readout, the selection rule, direction files
   with sha256 and metadata. Tests: recovers a planted direction from synthetic activations; the balanced contrast
   cancels a planted persona-text component the unbalanced one keeps; the digit readout on a toy vocabulary.
6. **`e9_mech_runner.py`** — the manifest runner (settings = interventions, the direction-hash refusal, the usage
   record, the capped-call count); `stage_manifest_e9` writing `e9_4/manifest_mech_open.json`. Tests: the manifest's
   cells, settings and fingerprint; its prompt hashes equal the headline's and the slice's for the same (persona, arm);
   `verify_fingerprint` passes on the tree; the runner refuses a changed direction hash.
7. **`e9_5_e9_analyse.py`** — the frame (pseudo-arms, other settings excluded, pairing check), the family passed
   explicitly, the ratios, the predictions, `summary.json`. Tests: `test_e9_family_is_absent_from_the_shared_dict`;
   the family recovers a planted mediation at m = 32 under `bh_within`; the pooled ratio recovers planted ρ_abl, ρ_rand
   and ρ_add with their signs; the floor refuses a cell at 0.005; P4 fails when the random control also removes the
   effect; P1–P3 are `unevaluated` without their stage files; main runs end to end on a synthetic grid.
8. **The pre-registration** `PREREG_PHASE_9_STAGE2_E9.md`, sections 0–9 in the house format, with the section-0 table
   drafted in the appendix below; the DECISION_LOG row on approval; the cluster script (untracked) with a `STAGE=mech`
   entry; `git add -f` for the manifest and `stats_e9_mech/`, then `git show --stat`.
9. **Order of running**: stage A (G0) → the token-equality preflight (G1) → stage B (G4, P3) → the direction hashes
   recorded in DECISION_LOG as a dated addendum before stage C's manifest is written → stage C → verify, score, push →
   the analyser on the laptop.

---

## 11. Judgment calls for the team, each with a recommendation

- **J1, anchors: three, two, or OLMo for Gemma.** Phi-4 and Llama 3.1 8B carry the largest effects at the lowest
  cost on the plainest stacks and give E9 a known-answer anchor; Gemma 4 31B adds the 27–32B tier and the reversed
  sign at 3× the per-run cost and the newest `transformers`. OLMo 3.1 32B is the quietest model and fully open, with
  an ENTJ effect of −0.145 in cash share that band-MAS cannot see. **Recommended: the three; OLMo as the substitute
  third if the team prefers the fully open model to the reversed sign.**
- **J2, the direction: the balanced mandate-stance contrast, or the brief's persona + mandate contrast.** The
  balanced contrast isolates the thing E2 found matters, holding persona text, position and form fixed; the brief's
  contrast varies persona text and mandate together. Both are extracted; one is intervened on. **Recommended: the
  balanced contrast as d, d′ beside with the cosine.**
- **J3, seeds: 30 (10061–10090) or 60 (10061–10120) for stage C.** The cells that carry the test (ENTJ on all three
  anchors) have effects 5–7 times the MDD at S = 30; Gemma 4 31B's bull_trap ENTJ cell (+0.041) is marginal at 30 and
  adequate at 60. S = 60 doubles stage C to ≈ 108 projected. **Recommended: 30, with the marginal cells named.**
- **J4, cells: the 8 ISFJ/ENTJ cells, or the headline's 12.** INTJ's mandate is off the axis d is built on; it enters
  M2's validation and the single-step read without rollouts. The twelve add half of stage C. **Recommended: 8.**
- **J5, the addition arm.** Sufficiency makes the null informative (section 2) at one arm in seven of stage C.
  **Recommended: include.**
- **J6, the trader guard arm.** Arditi's harmless-set check in behavioural form, 240 runs per anchor. **Recommended:
  include.**
- **J7, where E9 sits: its own allocation after the chain.** The current extension is spoken for by E7, the E6 pilot
  and E8. **Recommended: a separate request of about 100 GPU-hours, stages A and B first.**
- **J8, the known-answer model: Llama 3.1 8B at our pin, with Llama-3-8B-Instruct as the fallback on failure.**
  Arditi's published artefacts are for the latter. **Recommended: as stated; the substitution is declared in the
  pre-registration.**
- **J9, extraction position: the post-instruction template tokens (Arditi) as primary, the response-token mean (Chen)
  as the registered sensitivity.** The response mean needs the model's own completions, which exist only after stage
  C's clean runs. **Recommended: as stated.**
- **J10, status: E9 stays an appendix.** Promotion only under the rule of section 2, decided by the pre-registered
  predictions and not by the result's size. **Recommended: as stated.**

---

## Appendix — the section-0 table the pre-registration will carry

| Item | As planned (`GRID_EXPERIMENT_PLAN.md` 3, E9 row; `PREREG_PHASE_9.md` 4.1; the brief) | Here | Why |
|---|---|---|---|
| Models | "1–2 open-weight"; the brief's 27–70B tier | Phi-4, Llama 3.1 8B, Gemma 4 31B | section 1 finding 1; section 3 |
| Dependencies | "M0 coverage + E2" | satisfied: stages 1–2 on open weights; E2 read 3 Nov | `E2_RESULTS.md` |
| Readout | the brief: cash share or first action token | the emitted cash share (run mean), band-MAS beside; the digit readout for selection only | section 1 finding 7 |
| M1, M4 | the brief: M1 waits on E6; M4 out | not designed | unchanged |
| The direction | the brief: ISFJ against ENTJ | the balanced mandate-stance contrast (`memory`, `swapped` of E3's slice); the brief's contrast beside | section 2, J2 |
| Arms | — | the headline's `static`, `memory`, E3's `trader`, under four intervention settings | section 6 |
| Seeds | stage 2's 60 (10001–10060) | 10001–10030 extraction and selection, 10031–10060 validation (replay only), **10061–10090 rollouts** | section 5, 6, J3 |
| Cells | the headline's 12 | 8 (ISFJ, ENTJ × 4 scenarios); INTJ by replay and single step | J4 |
| Where it runs | vLLM on B200s | Hugging Face in-process on B200s, no server | section 4 |
| Sampling | temperature 0.2 | 0.2 plus each model's `generation_config.json` defaults as vLLM applied them; a seeded sampler; `max_new_tokens` 8,192 | section 1 finding 8 |
| The harness | the eight hashed sources as E8 registered them | untouched; `e9_4_grid.stage_verify`'s start-design check generalised | finding 10 |
| Confirmatory test | R5 over the roster | each anchor its own family, m = 32, `bh_within`, passed explicitly | section 6 |
| Status | appendix, null committed | unchanged; the promotion rule stated | section 2, J10 |

**Unchanged:** T = 200; R = 1; `harness_version = placebo_version = "v2_1"`; dividends paid; the `rewritten`
wording; Track B; `start_design = "target"` for the persona arms and `"common"` for the trader guard; the default
generator at `Env_Code_Hash` **1d689aaf82a33a2e**; the mandate block byte-identical to the memory arm's.
