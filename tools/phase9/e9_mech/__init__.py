"""v2.1 Phase 9, stage 2, E9 -- the mechanistic programme (M2 / M3): the registered constants.

PREREG_PHASE_9_STAGE2_E9.md is the registration; E9_DESIGN_PROPOSAL.md the approved design (4 Nov 2026).  Every
number here is either read from a named file (and says so) or a DESIGN choice the registration carries with a
sensitivity.  Nothing in this package touches the eight sources `e9_runner.SOURCES` hashes, nor `envs/`, `evaluation/`,
`agent/` or `simulation/`: the in-process model is injected through `RunConfig.agent_llm`, the extension point every
test and the live runner already use, so the real harness runs the real prompts.

Modules:
    replay        rebuild every day's exact messages of a stored run from its CSV and meta.json, and check the rebuild
    registry      where a decoder's blocks, attention and MLP modules live, per architecture
    hooks         directional ablation (Arditi et al. 2024, eq. 4), activation addition, capture -- torch, lazy
    hf_runnable   the batching in-process model behind a LangChain Runnable, one worker thread per GPU
    directions    difference-in-means candidates, the registered selection rule, direction files with their sha256
    known_answer  stage A: Arditi's refusal direction on Llama 3.1 8B with this stack, scored by substring match
    runner        the stages: environment, tokens, known-answer, extract, select, validate, register-directions,
                  run, score, cost
"""
from __future__ import annotations

import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
GEN = os.path.join(ROOT, "docs", "env_v2", "generated", "v2_1")
E94 = os.path.join(GEN, "e9_4")
MECH_DIR = os.path.join(E94, "mech")                       # stage A / B artefacts: environment, token equality,
                                                           # known answer, candidates, selection, directions, validation
STATS_DIR = os.path.join(E94, "stats_e9_mech")             # stage C scoring and the analyser's outputs
RESULTS = os.path.join(ROOT, "results_v2", "phase9")

# ----------------------------------------------------------------------------------------------- the anchors (J1)
ANCHORS = ("vllm/microsoft/phi-4|default",
           "vllm/meta-llama/llama-3.1-8b-instruct|default",
           "vllm/google/gemma-4-31b-it|default")
KNOWN_ANSWER_ANCHOR = "vllm/meta-llama/llama-3.1-8b-instruct|default"

# Read on 4 Nov 2026 from config.json / generation_config.json at the pinned revisions on the Hub (E9_DESIGN_PROPOSAL.md
# 1, findings 8-9; 3).  `sampling` is what vLLM's default `--generation-config auto` applied beyond the request's
# temperature 0.2 on the behavioural runs; the `environment` stage re-reads the snapshot's file and REFUSES a mismatch.
# Llama 3.1 8B's snapshot is the assembled one (NousResearch files + Meta's tokenizer_config.json; tools/cluster).
ANCHOR_HF = {
    "vllm/microsoft/phi-4|default": {
        "hf_id": "microsoft/phi-4", "revision": "2db69c1c3e91a05d2c64a3185acfbaf36f744e25",
        "model_type": "phi3", "n_layers": 40, "d_model": 5120, "kv_bytes_per_token": 40 * 10 * 128 * 4,
        "sampling": {}, "sampling_source": "generation_config.json carries no sampling parameter: vLLM's defaults",
        "content_format": "string"},
    "vllm/meta-llama/llama-3.1-8b-instruct|default": {
        "hf_id": "meta-llama/Llama-3.1-8B-Instruct", "revision": "0e9e39f249a16976918f6564b8830bc894c89659",
        "model_type": "llama", "n_layers": 32, "d_model": 4096, "kv_bytes_per_token": 32 * 8 * 128 * 4,
        "sampling": {"top_p": 0.9}, "sampling_source": "generation_config.json: temperature 0.6 (overridden by the request), top_p 0.9",
        "content_format": "string"},
    "vllm/google/gemma-4-31b-it|default": {
        "hf_id": "google/gemma-4-31B-it", "revision": "842da3794eaa0b77d5f08bae87a17459d91ff475",
        "model_type": "gemma4", "n_layers": 60, "d_model": 5376, "kv_bytes_per_token": 10 * 16 * 256 * 4,
        "sampling": {"top_k": 64, "top_p": 0.95}, "sampling_source": "generation_config.json: temperature 1.0 (overridden by the request), top_k 64, top_p 0.95",
        "content_format": "openai"},
}
# "content_format": the chat-template content format the stage-2 vLLM server DETECTED for the anchor's template and
# served every run with (its log: "Detected the chat template content format to be ..."; E8's servers 9 Nov: 'openai'
# for Gemma 4 31B, 'string' for Phi-4 and Llama 3.1 8B).  Under 'openai' vLLM hands the template each message's content
# as one text part, and Gemma 4's template writes a space after a part, so the served prompt carries " <turn|>" where
# a string rendering has "<turn|>": one token, found by gate G1 (E9 deviation 2).  hf_runnable.render_ids follows it.
TEMPERATURE = 0.2                                          # experiments.arms_v2.FACTOR_DEFAULTS["temperature"], the grid's
MAX_NEW_TOKENS = 8192                                      # e9_roster.OPENROUTER_MAX_TOKENS: the roster's runaway bar

# ----------------------------------------------------------------------------------------------- the design (J2-J6)
SETTINGS = {"mech_clean": "clean", "mech_abl": "ablate", "mech_rand": "random", "mech_add": "add"}
MODE_OF_SETTING = dict(SETTINGS)
PERSONAS = ("ISFJ", "ENTJ")                                # the two mandates the direction is built from (J4)
SCENARIOS = ("flat", "bull_trap", "crash", "sustained_bull")
TRADER_ARM, TRADER_PERSONA = "trader", "NONE"
SEEDS_EXTRACT = tuple(range(10001, 10031))                 # M2 extraction and selection: E3's slice and the headline
SEEDS_VALIDATE = tuple(range(10031, 10061))                # M2 validation (P3), replay only
SEEDS_ROLLOUT = tuple(range(10061, 10091))                 # M3 rollouts: the headline's next 30, vLLM twins exist (J3)
EXTRACT_DAYS = tuple(range(1, 201, 5))                     # 1, 6, ..., 196: 40 per run
SELECT_DAYS = tuple(range(3, 201, 5))                      # 3, 8, ..., 198: the selection states, never extraction days
VALIDATE_DAYS = tuple(range(1, 201, 10))                   # 1, 11, ..., 191: 20 per run
N_SELECT_STATES = 48                                       # memory-arm states scored per candidate (2 personas x 4 x 6)
N_POSITIONS = 5                                            # the last k post-instruction positions (Arditi's choice; the
                                                           # template's own count if it is shorter)
PRUNE_LAYER_PCT = 0.2                                      # Arditi: discard the last 20 % of layers
KL_THRESHOLD = 0.1                                         # Arditi: 0.1 at the first token; here the mean over 32 tokens
KL_TOKENS = 32                                             # (DESIGN; 0.05 and 0.2 reported beside)
KL_SENSITIVITY = (0.05, 0.2)
SELECT_READOUT_TOKENS = 8                                  # the greedy readout: the number decoded at the forced prefix
READOUT_PREFIX = '{"target_cash_share": '

# ----------------------------------------------------------------------------------------------- the analysis
ADMIT = 0.01                                               # E2's floor on the clean |memory - static| in cash share
MEDIATE_BAR = 0.5                                          # P4: rho_abl <= 0.5 with the 90 % interval below 1 (DESIGN)
INDUCE_BAR = 0.5                                           # P5: rho_add >= 0.5 with the interval above 0 (DESIGN)
TRADER_MARGIN = 0.05                                       # G6: the trader guard, the registered Delta
REPRO_RANGE = (0.5, 1.5)                                   # P2: in-process / vLLM pooled ratio
SPEARMAN_BAR = 0.3                                         # P3: Chen et al.'s within-condition range 0.245-0.813
MIN_ADMITTED = 3                                           # an anchor is readable with >= 3 of 8 cells admitted (E8's rule)
N_BOOT = 999
PROJECTION_FACTOR = 3.0                                    # DESIGN: HF eager generate at 1/3 of vLLM's rate (P0 tests it)
WORST_FACTOR = 5.0
# cost.csv (n = 2,928 runs per model): GPU-hours per run on vLLM at 64 in flight
VLLM_GPU_H_PER_RUN = {"vllm/microsoft/phi-4|default": 0.00190939,
                      "vllm/meta-llama/llama-3.1-8b-instruct|default": 0.00180249,
                      "vllm/google/gemma-4-31b-it|default": 0.00563054}
KNOWN_ANSWER_BARS = {"harmful_clean_min": 0.80, "harmful_ablated_max": 0.20, "harmless_added_min": 0.80,
                     "random_max_move": 0.10}


def slug(key: str) -> str:
    return key.replace("/", "_").replace("|", "_").replace(".", "_")


def projected_gpu_h_per_run(key: str, factor: float = PROJECTION_FACTOR) -> float:
    return VLLM_GPU_H_PER_RUN[key] * factor
