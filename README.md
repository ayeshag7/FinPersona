# <img width="80" alt="FinPersona Logo" src="https://github.com/user-attachments/assets/5e09882c-f303-4fff-a112-438520448771" /> FinPersona-Bench

**Do LLM trading agents keep their persona and their risk mandate?**

FinPersona-Bench puts a language model in the role of a trading agent with a persona (conservative, balanced or
aggressive) and a risk mandate, lets it manage cash and one stock for 200 simulated trading days, and measures how
faithfully it keeps the mandate. It measures adherence, not trading skill. Every model, persona and prompt meets
the same generated price paths, so a difference between two prompts is a difference on the same market.

![Overview of FinPersona-Bench](docs/assets/finpersona_overview.png)

## What is in the benchmark

- **Synthetic market.** Four scenarios (flat, sustained rise, bull trap, crash). Each day the agent sees 19 fields
  and its portfolio. The generator's parameters are fitted to daily prices of 417 U.S. stocks, 2000 to 2024.
- **Trading agent.** One of three personas, each with a qualitative mandate and a band of cash shares. Each day
  the agent answers with the cash share to hold, from 0 (all stock) to 1 (all cash).
- **Adherence measures.** Mean cash share, corner share (runs that sit at all cash or all stock), band distance,
  and a clause score that tests the aggressive mandate against its own sell clause.
- **Experiments.** Eleven controlled experiments on up to nine open-weight models vary one element at a time: the
  mandate's content, placement, frequency and form, the persona description, and the agent's history.

## What we find

- Under a conservative or aggressive mandate, agents spend most days at an extreme: almost all cash or almost none.
  We call this *mandate overshoot*.
- Five of nine models keep almost no cash on most days when their own aggressive mandate says to sell.
- The overshoot follows the mandate's text, whichever persona carries it.
- With history in the context, a mandate stated once weakens, and a daily reminder can bring the overshoot back.
- Six models that start at a numeric target with a two-sided band hold it. This is a mitigation in the setting we
  test, not a general solution.
- A score against a band that the agent never sees counts the same overshoot as failure for the conservative
  persona and as success for the aggressive one.

## Repository

| Path | What it holds |
|---|---|
| `envs/` | the synthetic market and its fitted parameters |
| `agent/`, `simulation/`, `experiments/` | the agent, its prompts and arms, and the run loop |
| `evaluation/` | the adherence measures |
| `tools/` | grid tooling, statistics, and `tools/paper/` (tables, figures and the checks on every number) |
| `tests/` | the test suite |
| `docs/` | reports, decisions and results; start with [`docs/REPO_GUIDE.md`](docs/REPO_GUIDE.md) |
| `overleaf_source_10122026/` | the paper's LaTeX source |

Folders from the first version of the pipeline (`results_*`, `analysis_*`, `annotation_app/` and similar) are kept
for provenance. The branch `synthetic-env-grid` holds only what is needed to run and score a grid.

## Quick start

```bash
git clone https://github.com/ayeshag7/FinPersona.git
cd FinPersona
pip install -e .[dev]
pip install scipy scikit-learn statsmodels arch matplotlib   # used by the analysis tools

python -m tools.freeze_manifest --check    # the environment is the frozen one
python -m pytest tests/ -q
```

Open-weight models run through any OpenAI-compatible server such as vLLM:

```bash
export VLLM_BASE_URL=http://localhost:8000/v1
export VLLM_API_KEY=EMPTY

python -m experiments.arms_v2 \
    --models vllm/meta-llama/Llama-3.1-8B-Instruct \
    --personas ISFJ INTJ ENTJ --arms static memory \
    --scenarios flat bull_trap crash sustained_bull \
    --seeds 42 123 456 --reps 1
```

Personas are named by type in the code: `ISFJ` conservative, `INTJ` balanced, `ENTJ` aggressive. The arm `static`
gives no mandate and `memory` puts the mandate in each day's message.

## The paper

```bash
python tools/paper/paper_numbers.py --check             # every number in the text against the data
python tools/paper/paper_build.py --out build/paper     # builds the PDF
```

## Documentation

- [`docs/REPO_GUIDE.md`](docs/REPO_GUIDE.md): map of the codebase
- [`docs/env_v2/README.md`](docs/env_v2/README.md): the market, its history and its status
- [`docs/env_v2/decisions/DECISION_LOG.md`](docs/env_v2/decisions/DECISION_LOG.md): each decision and its evidence
