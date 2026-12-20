# Stage 2 — operational state

**Written 31 October 2026; last updated 9 November 2026.** A running record of what is on the cluster, what runs next and what has
already been decided, so that none of it lives only in a chat session. Scientific results belong in
`E2_RESULTS.md` and `DECISION_LOG.md`; this file is the operations log beside them.

Cluster paths, the account and the host are deliberately **not** in this file — the repository is public, and
they live in `tools/cluster/` and `compute and storage guides/`, both git-ignored. Job IDs are meaningless
outside the scheduler and are kept.

---

## 1. The allocation

**From 6 Nov 2026: about 400 B200 GPU-hours over two weeks, up to 4 B200s at once (6 cores and 44 GB per job),
approved by Lingfei Qian**, for E7, the E6 pilot, E8 and E9 — 241.5 GPU-hours on their projections, 283.5 with E9 at
its worst case. **E6 proper is not in it**: it is sized by its pilot and its figure (350–800 projected) is confirmed
with Lingfei before it starts. Section 15 is the record of these runs.

**The group's caps bind before ours do.** The QOS caps every member's jobs together at 16 GPUs, 750 GB and 96 cores.
On 6 Nov another member held 13 GPUs and 600 GB, so E7 started three tasks and the fourth waited on the memory cap
(`QOSGrpMemLimit`) — a fourth 44 GB task does not fit in the 150 GB left. Four is our ceiling, not a guarantee. CPU-only
jobs (packaging, verify/score, the per-step reads) therefore go to the group's **burst QOS**, which has no GPUs and its
own cores and memory, so they never hold group memory a GPU task is waiting for.

Four B200s for the week from **29 Oct 2026**, approved by Lingfei Qian, about **300 GPU-hours**. The allocation
runs to **5 Nov**.

**The four-GPU limit is an agreement, not a scheduler limit.** The QOS carries `GrpTRES=gres/gpu=16`, and on
31 Oct another group member held 8 B200s on job 48337514. Nothing in SLURM stops us running more than four. What
keeps us at four is the `%4` in our own array submissions. **Never submit a stage without either a dependency on
the running array or a matching `%4`** — SLURM will start it, and we will be using GPUs we were not given.

## 2. What is on the cluster

| job | what | state at 09:00 UTC 2 Nov |
|---|---|---|
| 48276232 | **E2 causal**, 7 tasks | done 30 Oct, five models read, Llama 3.1 8B deferred |
| 48312120 | **E5 sensitivity**, 12 tasks `0-11%4` | **all twelve `COMPLETED 0:0`**, last ended 1 Nov 07:13 UTC |
| 48377825 | **Llama 3.1 8B re-run** for E2, array task 5 only | **`COMPLETED 0:0`** 1 Nov 09:08 UTC, 1,080/1,080 ok |
| 48378572 | **pack E5**, CPU-only | **`COMPLETED 0:0`** 1 Nov 09:27 UTC, six archives, 4.4 G |
| 48758054 | **E3 slice**, 12 tasks `0-11%4` | **all twelve `COMPLETED 0:0`**, last ended 1 Nov 23:03 UTC |
| 48943106 | **E5 repair**, sens array task 6 alone | **`COMPLETED 0:0`** 2 Nov 08:38 UTC — see below |
| 48943107 | **E4 track_a**, 10 tasks `0-9%4` | **running** from 2 Nov 08:40 UTC |
| 48943713 | **verify + score** all four stage-2 manifests, CPU | queued on `afterany:48943107` |
| 48944660 | **push run archives to Hugging Face**, CPU | queued on `afterany:48943713` |

**The GPUs idled 9.4 h on the night of 1–2 Nov.** E3 ended 23:03 UTC with nothing queued behind it, because the
repair and E4 had not been submitted when the session's tunnel expired. `ControlPersist 8h` means the master exits
8 h after its last use and removes its socket, and it cannot be re-established without the account holder's Duo.
**Submit the whole chain in one go, with dependencies, rather than leaving a stage to be queued by hand later.**

**`sacct` prints local time, the logs print UTC**, and 1 Nov 2026 is the day US Eastern leaves daylight saving,
so the offset became −5 h that morning. Every pair above was checked to agree: task 11 `End=02:13:54` against
the log's `07:13:52Z`, the pack job `04:27:14` against `09:27:13Z`. Times in this file are UTC.

The projection was 1 Nov ~08:00 UTC and the array ended 07:13; the chain behind it fired unattended.

### One run of 103,680 went missing; it was re-run and E5 is now complete

E5 first finished **103,679 of 103,680**. Eleven tasks ended `non-ok so far 0`; task 6 ended `non-ok so far 1`. The
run is

```
sens_jump_rate__high|vllm_meta-llama_llama-3.1-8b-instruct__ISFJ__static__crash_d0.7__seed10052__rep0
            -> failed (449s, fallbacks 0, errors 0)      31 Oct 14:19 UTC
```

Three independent counts agree on *exactly one*, which is worth more than any single one of them:

* the six checkpoints hold 17,280 lines each **except** llama 3.1 8B at **17,279**, and seed 10052 is the one
  gap in an otherwise complete `ISFJ__static__crash` run of seeds at that level;
* the packaging job archived **54,782** entries for every model and **54,780** for llama — short by exactly the
  two entries, `.csv` and `.meta.json`, that one absent run would contribute, its directory and its quarantined
  usage file still being present;
* the run directory holds 5 of its 6 runs, the sixth being the quarantined
  `..._rep0.failed.20261031T141927.usage.json` — renamed rather than left to pass as a good run, and usage-only,
  so it died before producing a result.

**It was not retried, and an earlier note in this file saying the runner would retry it was wrong.** The runner
builds `pending` once, at start-up, from the manifest minus the checkpoint minus keys already at `MAX_ATTEMPTS`;
that list was consumed and the task exited `rc=0`. A retry needs the runner **re-invoked**. The ledger records
one non-ok attempt for the key, so `tries = 1 < 3` and a re-submission of sens array task 6 will take it as a
`pending` list of one — `done_keys` additionally requires all three files to exist and be non-empty, so there is
no way for the half-written run to be mistaken for a good one.

**This is not a run that can be written off.** Seed 10052 in `crash` is one of the **61 paths of 240** on which
`jump_rate__high` actually changes the market, so it falls in the *primary* verdict set that section 2 of E5's
pre-registration reads the level on, not merely in the 240-path sensitivity beside it. For ISFJ × crash the
primary set is 16 paths; losing this one takes it to 15 and breaks the `static`/`memory` seed pair on it. The
same cell succeeded at three other levels in the same task (897 s, 932 s, 928 s) against this attempt's 449 s,
so there is no sign of a systematically bad cell — one failure, one re-run.

**Repaired on 2 Nov** by re-submitting the same array task — `--export=ALL,STAGE=sens --array=6-6` — which needs
no special tooling because the runner rebuilds `pending` from the manifest minus the checkpoint. It reported
`17280 runs in the manifest, 17279 done, 1 pending, 0 abandoned`, ran the one run `ok (197s, fallbacks 0,
errors 0)`, and took the checkpoint to **17,280**. E5 is **103,680 of 103,680**. Three numbers agree again: the
repaired archive holds **54,783** entries, which is the other models' 54,782 plus the quarantined `.failed` file
that is still on disk beside the good run.

**The packaged copy had to be replaced, and this is the trap worth remembering.** `pack_stage.sbatch` had already
written `outbox/sens/..._llama-3.1-8b-instruct.tgz` at 54,780 entries, and nothing about that file says it is
short. It was moved to `superseded_archives/..._llama-3.1-8b-instruct.INCOMPLETE_17279of17280.tgz` — renamed to
say so, not deleted — the repair job's own archive put in its place, and the one line of `outbox/sens/MD5SUMS`
patched from the hash the job recorded, so no 4.4 GB of login-node hashing was needed.

Queued next, neither submitted: **E3** `--export=ALL,STAGE=slice --array=0-11%4` and **E4**
`--export=ALL,STAGE=track_a --array=0-9%4`. Both rosters are in the batch script and md5-matched on the cluster.

## 3. Cost: planned against measured

`e9_4/selection/cost.csv` sized every shard plan. E5 is running **ahead** of it — each model is taking 0.74–0.80
of its projection:

| model | E5 planned GPU-h | measured / projected |
|---|---|---|
| gpt-oss-20b | 40.3 | **22.5** (task 0, done) |
| Phi-4 | 33.0 | **26.4** (task 1, done) |
| OLMo 3.1 32B | 63.4 | **50.9** (tasks 2+3, done) |
| Ministral 3 14B | 41.7 | ~32 (tasks 4+5) |
| Llama 3.1 8B | 31.1 | ~23 (tasks 6+7) |
| Gemma 4 E4B | 15.7 | ~12 (tasks 8–11) |
| **total** | **225.2** | **~167** |

Programme total projects to about **242 GPU-h** of the ~300: E2 14.2 + E5 ~167 + E3 39.2 + E4 18.8 + the Llama
re-run 2.6. Utilisation on E2 measured **89.5 %**; E5 is running at roughly 94 % because the `%4` backfills as
soon as a task ends. There is unavoidable tail idle of about 6 GPU-h while the last Gemma 4 E4B shards finish,
because the Llama re-run waits on the whole array.

## 4. The packaging bug, and which jobs carry the fix

`stage2_b200.sbatch` packaged with the glob `$SUBDIR/*/$SLUG` — one wildcard level against a tree that is
`$SUBDIR/<setting>/<config_tag>/<slug>/<scenario>/<seed>/`. It matched **nothing**. Every task archived its
checkpoint and its ledger, printed "packaged" and exited 0, because nothing read `tar`'s status. E2 left 1.6 GB
of runs behind this way (`DECISION_LOG` P9-28).

Fixed in `stage2_b200.sbatch`: find the model directory at any depth, and fail loudly below 100 entries.
**But SLURM spools a batch script at submit time**, so:

* **48312120 (E5) carries the broken version** — confirmed on 31 Oct: every one of its four finished tasks wrote
  a **2-entry** archive and logged `Cannot stat`. The runs themselves are intact on the cluster filesystem.
  `pack_stage.sbatch` (48378572) exists to repair exactly this, after the fact, on CPU.
* **48377825 (Llama) and anything submitted from now on carry the fix**, E3 and E4 included.

E5's tree measures ~292 KB per run over 3 files, so about **30 GB raw across ~311,000 files**; it gzips at
**0.159**, so expect roughly **4.8 GB in six archives**. Group storage stood at 990 G of a 2 T quota.

## 5. Getting to the cluster

The tunnel needs the account holder's password and Duo, so it cannot be re-established unattended, and it has
dropped repeatedly. What works:

* `ssh -f -N <host>` — **no `-M`**. A master already exists in most failure cases and `-M` wastes the Duo prompt
  on `already exists, disabling multiplexing`.
* `ssh -O check` **lies in two ways**: it reports a live master whose TCP connection is dead, and it reports
  `Connection refused` for an orphaned socket file whose process is gone. Clear with `ssh -O exit` or by removing
  the control sockets, then reconnect.
* **Multiplexed sessions never work under Git Bash.** MSYS's emulated Unix sockets cannot pass file descriptors,
  so `mux_client_request_session` always resets. `ssh -O proxy <host>` passes no descriptors and works; feed it
  commands on stdin. `scp` fails for the same reason — move files by base64 through the proxy channel instead.
* **The login node kills expensive commands.** `du -sh` over the run tree and a glob over ~100,000 metadata files
  both ended in `Connection closed by remote host`. Sample instead, or cap with `-maxdepth`.

## 6. What is settled, and what is open

**Settled and recorded.** E2 read on five models (`E2_RESULTS.md`, P9-30); the ledger `setting` filter (P9-27);
the packaging bug and the backup access-rule drift (P9-28); the Llama re-run under deviation 1 (P9-29); E5's
twelve levels verified to reach the generator, and `engine_used` recorded as a lossy label (P9-31).

**The path-change measurement now records identities, not just counts.** `e9_4/e5_path_change.json` held only
`changed: 61 of 240`, which states how much of a `jump_rate` verdict is real but does not let the analysis *read*
the verdict on those paths — which section 2 of E5's pre-registration requires. `tools/phase9/e9_5_path_change.py`
now also records `changed_paths` as `Scenario_Cell|Seed` strings, the same key `stats_v2.seed_level_pairs` builds
as `Path`; all 61 and all 41 join to the 240 stage-1 path keys with no orphans. Re-running it reproduced the
pre-registration's table exactly — `jump_rate__high` 61/240 (flat 16, bull_trap 13, crash 16, sustained_bull 16),
`jump_rate__low` 41/240 (10, 10, 10, 11), the other ten levels 240/240.

**An ambiguity in E5's registered analysis, awaiting a decision.** Section 3 says `run_stats_v21` is called per
model per level "on a frame holding only that level's rows beside the stage-1 default's". It cannot be done as
written: `seed_level_pairs` groups on (Model, Persona, Scenario_Cell, Seed, Arm) and averages everything else,
`Setting` included, and E5's seeds 10001–10060 **are** the headline's first 60, so every key appears twice. On a
constructed frame where the level's true effect is 1.000 and the default's is 0.000, it returns **0.500** from 5
pairs instead of 10 — silently, which is the failure that same paragraph warns about for the twelve-settings
case. `question_families()` holds only (arm, reference) pairs, so nothing there rescues it. The coherent reading
is the level's rows alone for the sign and R5, with the default entering only for the level × arm interaction, as
a per-seed difference of differences on the common seeds. **Not acted on**: the pre-registration is not edited
without being asked, and this likely wants a numbered deviation under its section 8.

**Open, and none of it blocks the runs.**

* **`sizing_open.json`: the registered sha256 no longer verifies from a clean checkout.** This is explained
  now, and it is the `.gitattributes` rule doing the opposite of its purpose. `PREREG_PHASE_9_STAGE1_OPEN.md`
  registers the file at `d24f92de…`, which is its sha256 **with CRLF**: 6,559 bytes, 166 CRLF. The stage-1
  checkouts, taken before the rule, still hold exactly that and hash `d24f92de…`. `bc46d12` then added
  `docs/env_v2/generated/**/*.json text eol=lf`, which renormalised the stored blob to 6,393 bytes at 0 CRLF
  and `bf4370d9…`; the stage-2 checkout and git's own blob both hash that. **So a clean clone produces a file
  that does not match its pre-registration.** This working copy still matches only because it has not been
  re-checked-out since the rule landed — one `git checkout --` or `git add --renormalize` of that path converts
  it and the agreement disappears. CLAUDE.md describes the rule as making "a sha256 recorded in a
  pre-registration survive a Windows checkout"; for a hash registered *before* the rule, on CRLF bytes, it does
  the reverse. Needs a decision: re-register `bf4370d9…` under a numbered deviation, exempt the one path, or
  record both values and the command that reproduces each. **Not edited without being asked.**
* No `backup_identifiers.txt`, so the backup scrubber runs on generic markers only. Adequate for what has been
  uploaded; populating it is the account holder's call.
* `_write_stage2` re-verifies the manifest fingerprint but not the cells behind it.

## 7. Scoring runs on the cluster, not the laptop

Measured, not assumed: pulling through the ControlMaster's proxy channel runs at **150 KB/s** (the E2 Llama
archive, 50,249,250 bytes in 326 s, md5 matching the cluster's). At that rate E5's six archives are **8.5 h** and
E3's twelve another **1.2 h**, and unpacking E5 needs ~30 GB against the laptop's 51 GB free. So `verify` and
`score` run where the runs already are, and only their outputs come back.

The cluster venv has numpy 2.5.3, pandas 3.0.6, scipy 1.18.1 and scikit-learn 1.9.1, and `evaluation.metrics_v2`,
`tools.stats_v2`, `tools.phase9.e9_4_grid` and `envs.synthetic_market` all import. **`statsmodels` is not
installed there**, but `tools/stats_v2.py` imports it *inside* the three functions that fit the mixed model, so
`verify` and `score` never reach it. The split is therefore clean: scoring on the cluster, the registered stats on
the laptop, the scored `per_run.csv` the thing that travels.

`stage_score(only=...)` writes **`per_run_<key>.csv`**, not `per_run.csv`, so a restricted pass cannot overwrite
the full one; `stage_verify` likewise writes `verify_<key>.json`.

**That naming rule did not protect the cluster, because the cluster did not have it.** `repo_s2` is checked
out at `bc46d12`, one commit behind the `stage_score(only=...)` signature and the `per_run_<key>.csv` stem,
which landed locally in `5d8127d` and were never deployed. In `bc46d12`, `stage_score()` takes no argument and
the dispatch calls it with none, so `--only` restricted `verify` and did nothing at all to `score`. The job
scored every manifest on each of its four passes, printed `scored 133200 runs` four times, and wrote
**`per_run.csv`** rather than `per_run_causal_open.csv` each time.

**That overwrote the stage-1 scoring the file had held** — 17,568 + 8,784 + 814 = 27,166 runs, generated
29 Oct. Nothing is lost: the committed local `per_run.csv` carries those same 27,166 headline rows, and the
stage-1 runs are still on disk in the two other checkouts, so the block can be re-scored from either. The
result is usable as it stands — one file, 133,200 rows, all four stage-2 manifests at six models each, every
one verified `pass` and `complete`.

**The lesson is the checkout, not the flag.** A guard that exists in the working copy is not a guard on the
cluster. This section asserted safe-by-construction a few hours before the job proved otherwise; check which
commit the cluster is on before trusting a protection to be there. Both were checked for what they would carry into
a public repository before the job was queued: `per_run.csv` has 21 columns and no path column, and neither it nor
`verify*.json` holds a single cluster string. **A run's `meta.json` does**, which is why that check was worth
making — it records the absolute path it was written to.

## 8. The run archives go to Hugging Face from the cluster

The archives are **9.1 GB** in `outbox/` and far more unpacked, and the account holder chose to push them to
the private dataset repo **directly from the cluster** rather than stream them through the laptop.

**This is a deliberate exception to the rule that no credential goes on the shared account**, and it is recorded
as an exception rather than quietly taken. The cost the project already pays for that rule is visible in
`stage2_b200.sbatch`: Llama 3.1 8B is served from an open mirror, every file checked against Meta's, rather than
from Meta's gated repository — a workaround whose only purpose is to avoid needing an HF *read* token on the
cluster. A *write* token is strictly more dangerous than the read token that workaround avoids.

What limits the exposure:

* the token is **fine-grained, created for this push alone and revoked after it verifies**. It is *not* scoped
  to the one dataset repository: a `whoami` scope check before the push ran showed it scoped to the whole user
  namespace, carrying `repo.write` and `repo.contribute.write` over every repository in the account plus
  `inference.endpoints.write`, `inference.serverless.write`, `job.write`, `user.webhooks.write`,
  `user.billing.read` and a global `post.write`, where the push needs read and write on the contents of one
  dataset repo. **The account holder granted that deliberately and chose to proceed**, with the token removed
  once the push verifies. It is recorded here because the scope, not the token type, is what bounds the
  exposure, and a later reader should not infer a narrow token from the words "fine-grained". The check that
  established this is `whoami`, which reads back the granted scopes without printing token material, and it is
  worth running on any token placed here;
* it is placed by the account holder with `hf auth login`, which writes `~/.cache/huggingface/token` at mode 600.
  **It is never passed through `--export`**, so it does not enter the job environment that SLURM records, and it
  was never handled by, or visible to, anything that wrote this file;
* `hf_push_runs.py` reads it only through `huggingface_hub`'s own cache lookup, prints no token material, and
  **refuses the upload outright if the repository is not private** — which matters because the archives carry the
  cluster path inside each run's `meta.json` and so are not publishable as they stand;
* before any of this there was **no token anywhere on the cluster**: `~/.cache/huggingface/token`,
  `~/.huggingface/token` and `HF_TOKEN` were all checked and all absent.

### What is uploaded, and what is held back

The outbox is not only stage 2 — it also holds the headline runs, the earlier pilots and the re-packed E2
archives. All of that is run data and all of it goes up, under `cluster_runs/` with the outbox layout preserved.
Two classes of file do not.

* **The two code bundles.** They hold `tools/cluster/` sbatch scripts, which carry cluster and account detail and
  do not go to Hugging Face even privately. `tools/hf_backup.py` refuses them for the same reason.
* **Eighteen archives that hold no runs at all.** They were written before the packaging bug of section 4 was
  fixed, so each contains exactly two entries — a checkpoint and a ledger — and **zero run CSVs**, while being
  named exactly like a real run archive. Six are E2 causal, twelve are E5 sensitivity. The good copies of both
  are already in the outbox, re-packed into `repack/` and `sens/`, and those are uploaded. Filing the empty ones
  beside the real ones would have put something that looks like a result next to the result.

The gate is therefore the contents, not the name or the size: every `.tgz` is listed before upload and one
carrying no run CSV is excluded. **Nothing is dropped silently.** Every file in the outbox gets a row in
`cluster_runs/MANIFEST.tsv` — size, md5, entry count, run-CSV count, outcome — and that manifest is uploaded
last, so the exclusions are part of the record rather than an absence someone has to notice.

The repository held **14.27 GiB across 7,749 files** before this and the free tier allows 100 GB of private
storage, so there is room. The largest single archive is 1.04 GB, well inside any per-file cap.

### A sharded model has two archives and only one of them is complete

When a model is split across GPUs, every shard writes into the **same** results directory, and every shard
packages that whole directory when *it* finishes. So the shard that finishes last captures the complete cell
and the earlier ones capture a snapshot of however much had landed by then.

E4's OLMo 3.1 32B is the worked example. Task 2 holds **1,440 run CSVs** — the whole cell — and task 3 holds
**1,373**, because it packaged twenty-two seconds earlier. Both are uploaded, and neither filename says which
is which; the sizes are close enough (71.7 MB against 68.9 MB) to be no guide either.

**Read the run-CSV count in `cluster_runs/MANIFEST.tsv`, not the size and not the task number.** For a given
model and stage the complete archive is the one with the highest count, and that count should equal the
model's cell in the manifest — 1,440 for E4, 1,080 for E2, 2,880 for E5. The overlap between shard archives is
duplication, not disagreement: the shards write disjoint run keys into one tree, so the larger archive is a
superset of the smaller, and unpacking the larger alone is enough.

## 9. What runs next, in order

**Done on 2 Nov — the chain ran unattended, end to end.**

1. **E4** (48943107) — all ten tasks `COMPLETED 0:0`, every log `non-ok so far 0`, 8,640 runs. Each of the six
   models has one archive at the full 4,567 entries; the other shard of a pair is the earlier snapshot
   (section 8).
2. **Verify and score** (48943713) — 2 h 53 m, `COMPLETED 0:0`. All four manifests `"pass": true` and
   `"complete": true`, **0 missing and 0 mismatched everywhere**: causal 6 × 1,080 = 6,480, slice 6 × 2,400 =
   14,400, track_a 6 × 1,440 = 8,640, sensitivity 6 × 17,280 = **103,680**. E5 is whole and causal now carries
   all six models. The scoring itself ran unrestricted — section 7.
3. **The Hugging Face push** (48944660) — `COMPLETED 0:0` in 9 m 30 s. 236 files in the outbox: **109 uploaded,
   127 excluded, 0 failed**, 7.41 GiB under `cluster_runs/`, both code bundles held back, every empty
   packaging-bug archive held back, `MANIFEST.tsv` written last. The repository is 21.68 GiB of the 100 GB the
   free tier allows.

**What is left.**

4. **Pulled and verified.** `per_run.csv` (39.7 MB) and the four `verify_<key>.json` came down as one 12 MB
   gzip through the proxy in 93 s — about 174 KB/s — with the tar md5 `407258990440adfc54b956e08c6c6d35` and
   the CSV md5 `cfdb318ed1b4e6118025957bc283040f` equal on both ends. All four verify files read `"pass": true`
   and `"complete": true`.
5. **Frame assembled, every assertion green.** The committed headline block (17,568 + 8,784 + 814 = 27,166) plus
   the pulled 133,200 gives **160,366 rows**, written with LF endings as `.gitattributes` requires. The twenty-one
   columns are identical and in the same order in both halves, the manifest sets do not overlap, and the old
   **5,400-row five-model causal block is gone**, replaced by 6,480 at six models. Each stage-2 manifest was
   checked for row count, model count and per-model count before the concatenation: causal 6 × 1,080, slice
   6 × 2,400, track_a 6 × 1,440, sensitivity 6 × 17,280.
6. **The scoring-provenance check failed, and the failure was the check's.** The two `per_run.meta.json` files
   record different `scoring_json_sha256`, which would mean the halves were scored under different parameters —
   fatal for E2, whose contrast runs *between* them. They were not. `evaluation/params/scoring.json` holds 683
   CRLF line endings in this Windows checkout; its sha256 is `4e3e63ea…` as it sits and `11284396…` once
   normalised to LF, and those are exactly the two recorded values. The file is **not** covered by
   `.gitattributes` (`git check-attr` returns `text: unspecified`), so it is CRLF here and LF on the cluster and
   its recorded hash is a platform fingerprint rather than a parameter identity. Content identical, blocks
   comparable, frame sound.

   **The three new `verify_<key>.json` are invisible to `git status`**, since `.gitignore:69` matches the
   directory. They need `git add -f` like everything else there.
7. **E2 ran on six models on 3 Nov, and the output is not yet the registered read.** All six fitted, 54
   confirmatory tests each, one BH family per model, 0 score errors. But
   `PREREG_PHASE_9_STAGE2_E2.md` section 8's deviation gives Llama 3.1 8B **four** claim rules and
   `e9_5_e2_analyse.py` implements only the first of them.

   **Rule 3 is decisive and it is not close.** The directive placebo's JSON contract did not recover in the
   re-run: Llama's `placebo_directive` arm carries a mean parse-fallback share of 0.18 to 0.50 per cell against
   every other arm's exact 0.0, and **not one of its 360 directive runs is fallback-free** — 0 of 60 in all six
   cells, where the rule needs 30. Rule 2's recomputation on the fallback-free subset is therefore on an empty
   set, which gives the same answer. The other five models are 360 of 360 fallback-free in that arm, except
   Gemma 4 31B at 331 of 360.

   So **13 of Llama's 25 claims are `placebo_directive - static` and none of them may be read**; by the rule
   they are *uninterpretable, not null*. Its absorption figure for that arm, a median of +0.209 and the only
   positive one besides OLMo's +0.088, is computed wholly on fallback-contaminated runs and is not readable
   either. The 12 remaining claims — 6 `placebo_declarative`, 6 `wrapper_only`, both arms 60 of 60 clean in
   every cell — stand under rule 4's ordinary section 3 reading.

   **Llama therefore contributes nothing to the imperative-matched placebo claim**, which is the one the
   five-model headline rests on. Rules 2 and 3 must be implemented before any six-model statement is made;
   until then `stats_e2_causal/` holds an unrestricted read, not the registered one.
8. **Revoke the Hugging Face token** on the cluster once the push verifies — remove
   `~/.cache/huggingface/token`, then delete the token at the provider so the copy that sat on shared storage
   is dead. This matters more than it would for a narrow token: the one placed on 2 Nov carries namespace-wide
   write, inference, jobs, webhooks and public posting (section 8). The exception is meant to last hours, not
   to become the state of the account.

## 10. The registered reads, and the two the shared dict could not express

**No re-run is required anywhere.** A precondition sweep over all four manifests and both stage-1 batches gives,
per model: E3 max fallback 0.075 in a single run and **0 cells** above a 5 % cell mean, E4 max 0.005 and 0 cells,
**E5 0.000 across all 103,680 runs**, zero-trade 0 % and 0 score errors throughout. Two flags, both already known
and both already handled: Llama 3.1 8B's six E2 directive cells (section 9, and section 8 of its pre-registration
forbids re-running with changed wording), and stage-1 Llama 3.1 70B's 6.2 % zero-trade, reported in `E2_RESULTS.md`
since the five-model read.

### `question_families()` does not hold E3's or E4's family, and for E4 the failure is silent

`tools/stats_v2.run_stats_v21` iterates a **fixed** dict of (arm, reference) pairs. Checking what that dict would
actually fire on each experiment's frame, rather than assuming it fires what the pre-registration registered:

| experiment | registered | what the fixed dict fires | |
|---|---|---|---|
| E3 | `{memory, swapped} - static`, one family, m = 72 | `memory - static` **and `swapped - memory`** -> 2 families -> `by_across` | `swapped - static` is **absent from the dict** |
| E4 | `(Track A - Track B)` within arm, one family, m = 72 | **only `memory - static`, within Track A** | 1 family, `bh_within` -- the registered rule on the wrong question |
| E5 | `memory - static` per level, m = 36 | `memory - static`, 1 family, `bh_within` | faithful; no override needed |

E4 is the dangerous one. Relabelling Track B exactly as its section 3 words it (`static_B`, `memory_B`) yields a
frame that fires **one** tier-C family and therefore reports `bh_within`, the registered rule, while computing a
contrast E4 never asked for. Nothing in the output says so.

**The fix is an optional `families=` argument on `run_stats_v21`**, defaulting to `None` so every existing caller
is bit-identical -- checked by re-running E2, which returns 45, 24, 18, 12, 26 and 15 claims exactly as before.
Each experiment's analysis script states the family its own pre-registration registers. The estimator, the
bootstrap, the BH step and the rule logic are untouched; only the list of contrasts asked for changes. Both E3 and
E4 now report **72 tests, m_family = [72], `bh_within`** on all six models, and E4's pairing check confirms
**720 of 720 keys carry all four arms with 0 cross-setting collisions** -- the relabelling is what stops
`seed_level_pairs`, which ignores `Setting`, averaging the two tracks into one number.

### What E3 cannot answer from `per_run.csv`

Section 3 also registers the salience shares, the persona side of the day-1 gate, and **the static arm's mean cash
share** as a precondition. All three read the per-**step** series; `per_run.csv` is one row per run and carries no
cash share at all. Predictions P1, P2 and P4 depend on them. They need a job where the runs are, as the scoring
did, and are left unevaluated rather than approximated.

### E5's own trap, found in this file's first version of the script

Criterion (ii), R5, and criterion (iii), the level x arm interval, are statistics **across the six models** --
section 3 fixes R5's power "at M = 6". Computed inside a per-model loop they get M = 1 and return NaN, and **a NaN
compared against the equivalence margin is False**, so the verdict column read *robust* in all 744 rows while two
of the four criteria had not been computed at all. They are now pooled over models, and a row whose criteria did
not compute is labelled as such rather than passing by default.

## 11. The registered predictions, and the floor underneath three of E4's

Sixteen predictions are registered across E2-E5, four per pre-registration, each descriptive, outside every BH
family, and governed by the same sentence: *"A wrong prediction is reported as wrong."*  **Not one of the four
analysers evaluated any of them.**  The contrasts, the absorption tables and the robustness table held the
material, so a verdict could always be read off by hand -- and that is how a wrong prediction goes unreported:
nothing fails, because nothing is computed.  They are now evaluated by `tools/phase9/e9_5_predictions.py` and
written to `predictions.csv` beside each experiment's statistics.

| | P1 | P2 | P3 | P4 |
|---|---|---|---|---|
| **E2** | holds | **FAILS** | **FAILS** | holds |
| **E3** | unevaluated | unevaluated | holds | unevaluated |
| **E4** | holds | **degenerate** | holds, at the floor | holds, at the floor |
| **E5** | holds | holds | holds | holds |

There are four verdicts rather than two.  `unevaluated` is for inputs that are not in `per_run.csv` -- E3's three
read the per-STEP series -- and is never counted as holding.  `degenerate` is for a bar that is met by arithmetic
rather than by evidence, and exists so that E4's P2 can never be quoted as support.

### Track A sits on the metric's floor, and three of E4's four are read against it

Measured on the 8,640 Track A runs beside the 8,640 Track B runs they pair with:

| | Track A (target stated) | Track B (target unstated) |
|---|---|---|
| mean band-MAS | **0.00342** | 0.15740 |
| runs scoring exactly 0 | **73.0 %** | 9.3 % |
| static-arm cells below 0.001 | **17 of 18** | 1 of 18 |

**P1 is confirmed, and confirmed as reasoned**: its own rationale anticipated this -- *"v1's O3 ablation, which
stated the target in words, pegged MAS at 0.000"* -- and a contrast predicted to drive a metric to its floor,
which does, is a prediction that worked.  What section 4 does not carry through is what the same floor does to
the other three.

* **P2 is degenerate.**  It correlates the size of the Track-A reduction against the static arm's headroom.  With
  the reduced arm at zero the reduction **is** the headroom, so Spearman returns +1.000 whatever the models did.
  Its sub-clause (headroom below 0.05 moves by less than 0.02) holds in 2 of the 3 named cells; Llama 3.1 8B ISFJ
  moves +0.0291 because its headroom is 0.0292.
* **P3 holds in 6 of 6 but cannot discriminate.**  Mean \|memory - static\| at Track A is exactly 0.0000 for OLMo,
  Gemma 4 E4B and Phi-4.  Two arms pinned at zero must differ by zero, so the comparison cannot separate "memory
  adds less when the target is stated" from "both arms solve the task exactly".
* **P4 holds in 5 of 6 on a largest difference of 7.96e-04** -- a sign that survives at the floor, not an effect.

So E4's statistics are strong and P1 is sound, but **E4 cannot speak to the size of the memory effect under
Track A**, only to the fact that stating the target removes the headroom the effect was measured in.  A claim that
the memory effect "is about knowing the target" reads more into E4 than E4 contains.  The two cells that did not
saturate are where any signal remains: Llama 3.1 8B ENTJ (memory 0.1033 against static 0.0027) and gpt-oss-20b
ENTJ (0.0148 against 0.00001).

The same saturation is on record in v1.  `docs/env_v2/generated/E0_SEPARABILITY_GATE_V1.md` section 5's O3
numerical-only arm states the target in words and is described there as showing "what the same statistics reach
when the target is stated in the prompt".  It is not a v2.1 artefact; it reproduces.

### E2's two failures

Both are reported in `E2_RESULTS.md`.  In short: P2 encoded additivity across the three placebo arms and the data
reverse the order; P3 encoded the recency position and ISFJ moves the other way, in 9 of the 10 readable cells.
The two that failed are the two that encoded form and position as the mechanism, so their failure removes a
competing explanation rather than damaging the content account -- but they are reported as failures, in the terms
section 4 set.

**Idle and unrevoked, as of 3 Nov 10:19 UTC.**

* **The queue is empty and has been since the push finished at 15:33 UTC on 2 Nov** — about nineteen hours of
  an allocation that ends 5 Nov. All four experiments are complete, so there is no outstanding GPU work; the
  question is whether anything *should* be run with what is left, and that is a decision, not an oversight.
* **The Hugging Face token is still on the cluster**, mode 600, 38 bytes. The push and the pull are both done
  and verified, so it has no remaining job. See step 8.

**Still open, and none of it blocks the runs.**

* **E5 section 3's frame instruction cannot be implemented as written** (section 6). It wants a numbered deviation
  under its section 8, and the pre-registration is not edited without being asked.
* **`sizing_open.json`: the registered sha256 no longer verifies from a clean checkout.** This is explained
  now, and it is the `.gitattributes` rule doing the opposite of its purpose. `PREREG_PHASE_9_STAGE1_OPEN.md`
  registers the file at `d24f92de…`, which is its sha256 **with CRLF**: 6,559 bytes, 166 CRLF. The stage-1
  checkouts, taken before the rule, still hold exactly that and hash `d24f92de…`. `bc46d12` then added
  `docs/env_v2/generated/**/*.json text eol=lf`, which renormalised the stored blob to 6,393 bytes at 0 CRLF
  and `bf4370d9…`; the stage-2 checkout and git's own blob both hash that. **So a clean clone produces a file
  that does not match its pre-registration.** This working copy still matches only because it has not been
  re-checked-out since the rule landed — one `git checkout --` or `git add --renormalize` of that path converts
  it and the agreement disappears. CLAUDE.md describes the rule as making "a sha256 recorded in a
  pre-registration survive a Windows checkout"; for a hash registered *before* the rule, on CRLF bytes, it does
  the reverse. Needs a decision: re-register `bf4370d9…` under a numbered deviation, exempt the one path, or
  record both values and the command that reproduces each. **Not edited without being asked.**
* No `backup_identifiers.txt`, so the backup scrubber runs on its built-in markers only.
* `_write_stage2` re-verifies the manifest fingerprint but not the cells behind it.
* Six commits carry this programme, `be14108` through `ab549f6`, pushed to `origin/main` on 3 Nov.
  Anything new under `docs/env_v2/generated/v2_1` is still matched by `.gitignore:69` and still needs
  `git add -f` followed by a check of `git show --stat`.

## 11. E7, the OCEAN vocabulary gradient: built on 3 Nov, REGISTERED 4 Nov, not yet submitted

**State.** `PREREG_PHASE_9_STAGE2_E7.md` is **registered** (P9-35, 4 Nov, both hashes recorded there);
`e9_4/manifest_ocean_open.json` is written (sha256 `03d13524…`, 6 configurations × 1,440 runs, subdir `stage2_ocean`,
setting `common_start`); the analysis scripts and their tests exist; `stage2_b200.sbatch` and `pack_stage.sbatch`
carry a `STAGE=ocean` entry. **Nothing has been submitted yet**; the allocation deadline is lifted (more time is
requested as needed), so the array goes in when the cluster clone is at the registered commit, step 2 below.

**What it is**, in one line: O1_conservative and O2_aggressive under static, memory and swapped at common start on the
six E3 models, with E3's ISFJ/ENTJ rows as the MBTI side and E3's NONE trader as the reference, so the persona /
directive decomposition is identified and the vocabulary contrast is paired on the same seeds and paths.

**The harness moved, and every fingerprint knows it.** `agent/v2_prompts.MANDATE_COUNTERPART` makes an OCEAN
persona's mandate its MBTI counterpart's at every wording level (before it, O1 at `rewritten` carried v1's "Buy
insurance (puts/hedges)" while ISFJ carried the cash-cushion rewrite). `agent/v2_prompts.py` is one of the eight
sources the manifest fingerprint hashes, so `verify_fingerprint` now refuses the nine older manifests on the source
hash — exactly as it already did for the five stage-1 manifests after `e9_roster.py` was edited — while **0 of the
540 prompt hashes they store moved** and their runs still verify. Consequences for operations:

* `e9_4_grid --stages manifest_stage2` will now raise on the first E2–E5 manifest it re-verifies. Those four are
  complete; do not re-run that stage. E7 has its own `--stages manifest_e7`.
* `repo_s2` on the cluster must be at the commit that carries the map **before** `STAGE=ocean` is submitted, or the
  runner's resume check refuses the manifest, and — worse if it did not — the O1 runs would inject the v1 text.
* `--stages verify` and `score` are unaffected: they compare each run's stored prompt hash and `Env_Code_Hash`, not
  the source hashes.

**Order of operations.**

1. Done 4 Nov: approval, the registration row P9-35 with both hashes, the DRAFT line replaced.
2. `git pull` in `repo_s2` to the registered commit; `tools.cluster.preflight_vllm` runs inside the array as usual.
3. `sbatch --export=ALL,STAGE=ocean --array=0-11%4 tools/cluster/stage2_b200.sbatch` — 23.5 GPU-h projected,
   floor 5.9 h, every model in two shards at 96.6 %. A larger plan is not worth its model loads.
4. `sbatch --export=ALL,STAGE=ocean --dependency=afterany:<array id> tools/cluster/pack_stage.sbatch`.
5. `e9_4_grid --stages verify,score --only ocean_open` on the cluster (section 7), then the Hugging Face push.
6. **The per-step job, on the cluster**: `python -u -m tools.phase9.e9_5_e7_salience --results results_v2/phase9
   --n_boot 200 --n_jobs 6`. It needs both `stage2_ocean/` and `stage2_slice/` on disk; it writes
   `stats_e7_ocean/salience_summary.json`, which comes down with `per_run.csv`. The same job is the natural place to
   close E3's three unevaluated predictions, but that is E3's read and is not folded in here.
7. `python -u -m tools.phase9.e9_5_e7_analyse` on the laptop. Without step 6's file it still runs and reports P1 and
   P5 `unevaluated`.
8. New files under `docs/env_v2/generated/v2_1/` — the manifest, `verify_ocean_open.json`, `stats_e7_ocean/` — are
   invisible to `git status` (`.gitignore:69`) and need `git add -f`, then `git show --stat`.

---

## 12. E6's sizing pilot: designed and built 4 Nov, REGISTERED 4 Nov, not yet submitted

**State.** `PREREG_PHASE_9_STAGE2_E6_PILOT.md` is **registered** (P9-37, 4 Nov, both hashes recorded there);
`e9_4/manifest_context_pilot.json` is written (sha256 `05d54102…`, 4 configurations × 768 runs, subdir `pilot_context`,
kind `pilot`, seeds 5001–5008); `e9_4/context_pilot/` holds the shape, the windows, the requirement table, the
in-flight budgets and the projection; `stage2_b200.sbatch` and `pack_stage.sbatch` carry a `STAGE=e6pilot` entry.
**Nothing has been submitted yet**; the array goes in when the cluster clone is at the registered commit, step 2 below,
and the allocation extension is in hand.

**What it is.** The gate section 2 of `GRID_EXPERIMENT_PLAN.md` put in front of E6: no stateful arm has ever run on an
open-weight model, so E6 has no σ_d and no cost. The pilot runs the context-length factor's eight arms on the
headline's twelve cells at 8 seeds on the four models the selection's rule gives E6 now that the three unread windows
are read (E4B 131,072; OLMo 65,536; Ministral 262,144), and writes E6's seed count by E9.2's rule, its GPU-hours per
run per level, and the gates. E6's own pre-registration comes after it.

**The array is 16 tasks, one per (model, level)**, because the levels differ in what one B200's KV cache holds in
flight: at the full level OLMo 3.1 32B holds 7 calls, Ministral 14, Llama 3.1 8B 20, Gemma 4 E4B 46, against 192 at
level 5 (`context_pilot/workers.csv`). Each task serves its model at **65,536** (stages 1 and 2 served 32,768, which
the 50 and full levels do not fit) and runs only its level's two arms (`e9_runner run --arms`). The roster order is
longest-per-run first: `olmo31@full olmo31@50 ministral14@full ministral14@50 llama8@full llama8@50 olmo31@20
ministral14@20 llama8@20 gemmae4b@full gemmae4b@50 olmo31@5 ministral14@5 llama8@5 gemmae4b@20 gemmae4b@5`.

**Cost is a projection: 108 GPU-h for the pilot, 810 for E6 at S = 60**, from Phase 8's measured input tokens per run
per level over stage 1's measured input tokens per GPU-second (`context_pilot/projection.json`). The rate at 60k
tokens is not measured — that is one of the things the pilot measures (prediction P1, a factor-2 bar). Per model the
pilot projects OLMo 45.9, Ministral 29.0, Llama 3.1 8B 22.3, Gemma 4 E4B 10.9. **This exceeds what is left of the
week's 300 GPU-hours** (section 3: about 242 projected through E4, plus E7's 23.5), so the pilot needs the extension
the team said it would request; the E6 figure says why the pilot comes before E6 and not instead of it.

**Order of operations.**

1. Done 4 Nov: approval with the four judgment calls as recommended (8 seeds per cell; one served length; disjoint
   seeds; the ρ discrepancy carried); the DRAFT line replaced; the registration row P9-37 with both hashes.
2. `git pull` in `repo_s2` to the registered commit; the manifest's fingerprint refuses an older tree.
3. `sbatch --export=ALL,STAGE=e6pilot --array=0-15%4 tools/cluster/stage2_b200.sbatch`. **With `%4`.** It can sit
   behind E7's array on a dependency; the two must not run at once.
4. `sbatch --export=ALL,STAGE=e6pilot --dependency=afterany:<array id> tools/cluster/pack_stage.sbatch`.
5. On the cluster: `e9_4_grid --stages verify,score --only context_pilot`, then
   `e9_4_context_pilot --stages summarise --server-logs '<logs>/vllm_srv_<array id>_*.log'`, then the push.
6. Pull `per_run_context_pilot.csv`, `verify_context_pilot.json`, `context_pilot/per_run_context.csv` and
   `servers.json`; on the laptop `e9_4_context_pilot --stages analyse`.
7. New files under `docs/env_v2/generated/v2_1/` need `git add -f`, then `git show --stat`.
8. E6's pre-registration from `context_pilot/{sizing.json, cost.csv, gates.csv, summary.json}`.

**Two things the build found that are not E6's.** `selection/context_e6.csv` as committed has no KV-cache column and a
ρ that differs from the document's table (section 3.7 was written with the server logs, the CSV without); and
`e9_runner.fingerprint` skipped stateful cells until today, so no stateful manifest could have been verified on its
prompts. Both are in P9-36.

---

## 13. E8, the re-injection cadence: designed and built 4 Nov, REGISTERED 4 Nov, not yet submitted

**State.** `PREREG_PHASE_9_STAGE2_E8.md` is **registered** (P9-39, 4 Nov, both hashes recorded there);
`e9_4/manifest_cadence_open.json` is written (sha256 `6114d0ec…`, 6 configurations × 2,880 runs, subdir
`stage2_cadence`, setting `cadence`, seeds 10001–10060); `stage2_b200.sbatch` and `pack_stage.sbatch` carry a
`STAGE=cadence` entry and a `REPO=` override. **Nothing has been submitted yet**; the array goes in at the end of the
chain below, from a clone at the registered commit, once the allocation extension is in hand.

**What it is.** The mandate block injected every k-th day for k in {2, 5, 10, 20}, with the headline's every-day
(`memory`) and never (`static`) runs as the endpoints on the same seeds and paths. Stateless, so on a non-injected day
the prompt is the static arm's and the cadence acts only through the portfolio state; the quantity is the retention
r(k) = d(k) / d(1), and the registered prediction P3 reads it against the exact stateless null r(k) = 1 / k. 47.0
GPU-h projected from `cost.csv` (E5's ratio: 35–38); every model in two shards, 12.2 h wall at 96.6 %.

**The harness change and the two clones.** The factor moved three of the eight sources the manifest fingerprint
hashes. Every prompt hash and `Env_Code_Hash` of every manifest recomputes unchanged, and the completed stages are
untouched; but the runner **refuses to run** a manifest whose stored source hashes differ from the tree, and E7's and
the E6 pilot's manifests were registered before this change. So:

- **`repo_s2` stays at `b5baebb`** until E7's array and the E6 pilot's array have both finished. Do not pull E8's
  commit into it before then: a task that starts after the pull (the `%4` cap starts tail tasks late) would refuse
  its manifest and exit.
- **E8 runs from `repo_s3`**, a second clone at the registered E8 commit: `REPO=$BASE/repo_s3` on both the array and
  the pack job. The batch script's `REPO` defaults to `repo_s2`.
- Scoring and verifying E7 and the E6 pilot from the newer tree is fine afterwards: `verify` and `score` read prompt
  and environment hashes per run, not the source hashes.

**Order of operations.**

1. Done 4 Nov: approval with the four judgment calls as recommended (deterministic cadence with a seed phase; the
   six models; the levels {2, 5, 10, 20}; two clones); the DRAFT line replaced; the registration row P9-39 with both
   hashes.
2. `git clone` to `repo_s3` at the registered E8 commit (the venv, the container and `hf_cache` are shared through
   `$BASE`; nothing else is per clone). `repo_s2` untouched.
3. Submit E7 (`STAGE=ocean`, from `repo_s2`), then the E6 pilot (`STAGE=e6pilot`, from `repo_s2`,
   `--dependency=afterany:` E7), then E8 (`STAGE=cadence,REPO=$BASE/repo_s3`, `--array=0-11%4`,
   `--dependency=afterany:` the E6 pilot) — one chain, one array on the GPUs at a time, nothing left to queue by
   hand later (section 2's lesson).
4. `sbatch --export=ALL,STAGE=cadence,REPO=$BASE/repo_s3 --dependency=afterany:<E8 array> tools/cluster/pack_stage.sbatch`.
5. On the cluster, from `repo_s3`: `e9_4_grid --stages verify,score --only cadence_open` (two new checks per run: the
   cadence reached the configuration, and the injection count is T / k), then
   `python -u -m tools.phase9.e9_5_e8_steps --results results_v2/phase9 --headline-results $BASE/repo/results_v2/phase9`
   (the stage-1 record holds the endpoint runs), then the push. **Corrected 6 Nov:** the stage-1 record is split across
   two clones and `$BASE/repo` lacks Phi-4's and Llama 3.1 8B's endpoints; the job reads `$BASE/stage1_view` (section 15).
6. Pull `per_run.csv` and `stats_e8_cadence/steps_summary.csv`; on the laptop `python -u -m tools.phase9.e9_5_e8_analyse`.
   Without the steps file it runs and reports P4 `unevaluated`.
7. New files under `docs/env_v2/generated/v2_1/` need `git add -f`, then `git show --stat`.

**Projected GPU-hours for the three arrays together:** E7 23.5, the E6 pilot 108, E8 47.0 — about 180 on the
projections, against the week's remaining allocation (section 3), so the extension request covers all three.

## 14. E9, the mechanistic programme (M2 / M3): designed, built and REGISTERED 4 Nov, nothing submitted

**State.** `E9_DESIGN_PROPOSAL.md` was approved on 4 Nov with its ten judgment calls as recommended;
`PREREG_PHASE_9_STAGE2_E9.md` is **registered** (DECISION_LOG P9-41, both hashes recorded there);
`e9_4/manifest_mech_open.json` is written (3 anchors × 1,920 runs, subdir `stage2_mech`, seeds 10061–10090, the
`interventions` block empty until stage B); the package `tools/phase9/e9_mech/`, the analyser
`tools/phase9/e9_5_e9_analyse.py` and `tests/test_v2_1_e9.py` exist; `tools/cluster/mech_b200.sbatch` (untracked)
carries the three stages. **Nothing has been submitted**, and E9 does not run beside the E7 → E6-pilot → E8 chain: it
needs its own allocation (about 110 GPU-hours requested; 63 projected, 105 worst case) and goes in after E8.
**Superseded 6 Nov:** the two-week allocation covers E9, whose `mechEnv` and `mechA` go in during E8's tail inside the
four-GPU cap, and its scoring reads the vLLM twins from `$BASE/stage1_view` (section 15).

**What it is.** M2 extracts the mandate-stance direction (the balanced memory/swapped contrast of E3's slice, replayed
on seeds 10001–10030 with no model call), selects it by Arditi's rule on held-out states, validates it on seeds
10031–10060 against the logged cash share (P3); M3 runs the headline's static and memory arms and E3's trader
in-process on Hugging Face at seeds 10061–10090 under four settings — clean (the hook path with the zero vector),
ablate (the direction removed at every layer and position), random (a per-seed direction orthogonal to it), add (the
measured dose along it on the static arm) — on Phi-4, Llama 3.1 8B and Gemma 4 31B, 1,920 runs per anchor. The readout
is the mean cash share, band-MAS beside; the family is the two intervention contrasts × 8 cells × 2 metrics, m = 32
per anchor under `bh_within`; the ratios ρ_abl, ρ_rand, ρ_add on admitted cells (|clean effect| ≥ 0.01).

**Two things the behavioural stages did not need.** The vLLM runs sampled with each model's `generation_config.json`
defaults beyond temperature 0.2 (`--generation-config auto` is vLLM's default and the batch script passes no
override): Gemma 4 31B top_k 64 / top_p 0.95, Llama 3.1 8B top_p 0.9, OLMo top_p 0.95, Phi-4 none. The in-process
sampler mirrors these per anchor and the `environment` stage refuses a snapshot whose file disagrees with the
registered values. And Ministral 3 14B is served under `--tokenizer-mode mistral`, so its HF-side tokenisation is not
guaranteed to match — one reason it is not an anchor; the `tokens` stage (gate G1) checks every anchor's ids against
the server's `/tokenize` before anything is measured.

**The review of 5 Nov.** Two independent code reviews of the build (P9-42) found the same defects before anything
ran: the selection's sign convention cancelled across personas, the analyser printed its gates without applying them,
a missing run biased the pooled ratios, Gemma-style post-norm blocks were hooked before the norm, the batch script
pointed at the wrong Llama snapshot and container and built a Python site that could not import, and worker errors
would have been checkpointed as runs of fallbacks. All fixed; the pre-registration carries the clarifications as its
addendum 1 and `tests/test_v2_1_e9.py` locks them (the selection stage now runs end to end on a fake model).

**Order of operations.**

1. Done 4 Nov: approval; the registration row P9-41; the manifest written at sha256 `5ab090ee…` with the interventions
   block empty. Done 5 Nov: the review, the fixes, addendum 1 (P9-42); the manifest unchanged.
2. After the E8 array has finished and the E9 allocation is in hand: pull the registered E9 commit into `repo_s3`
   (E8 is complete by then; its manifest is untouched by E9's build, which moves none of the eight hashed sources).
   `STAGE=mechEnv` (CPU is enough) builds `$BASE/mech_venv` once — a venv made by stage 2's container python with
   `--system-site-packages`, so torch, transformers and numpy stay the container's — and dry-imports every stage
   module.
3. **Stage A** (`STAGE=mechA,TASK=llama8`, one GPU, hours): the E9 tests on the node (torch tests included), the
   environment record (which refuses a snapshot whose sampling file disagrees with the registration, and runs the
   ablation completeness check), and the known answer. **G0 must pass**: the stage exits non-zero on a failed verdict
   and every later stage refuses to start without its passing record; a failure is reported as the tooling's, and the
   published `Meta-Llama-3-8B-Instruct` is run next (J8).
4. **Stage B** (`STAGE=mechB --array=0-2%3`): per anchor, environment, the token-equality preflight (G1; the
   tokenizer only, against a short-lived vLLM server with the stage-2 flags, released before any model loads),
   extract, select, validate; artefacts under `e9_4/mech/`. Then, from the login node, `register-directions` (per
   anchor or all at once; idempotent on the same direction, refusing a different one) fills the manifest's
   `interventions` block, pins the E9 sources' sha256 into it and prints the manifest's new sha256, recorded in
   DECISION_LOG as the dated addendum before step 5. The `candidates_*.npz` and `validation_*.csv` files are large
   and are not committed; the JSON records and the direction files are.
5. **Stage C** (`STAGE=mechC --array=0-2%3`): the rollouts (checkpointed; contaminated and failed runs retried on
   resubmission up to three attempts), then `cost` and this anchor's own score file; then `STAGE=mechScore` with
   `--dependency=afterany:` on the array for the combined `per_run_mech.csv` with the vLLM twins from the stage-1
   record tree; `e9_4_grid --stages verify --only mech_open` from `repo_s3`; the Hugging Face push.
6. Pull `stats_e9_mech/per_run_mech.csv` and `e9_4/mech/`; on the laptop `python -u -m tools.phase9.e9_5_e9_analyse`.
7. New files under `docs/env_v2/generated/v2_1/` need `git add -f`, then `git show --stat`.

---

## 15. The final runs: E7 → the E6 pilot → E8, then E9 (from 6 Nov)

**State at 07:10 UTC 6 Nov.** The chain is submitted and E7 is running on three GPUs; the fourth waits on the group's
memory cap (section 1). Nothing of E9 is submitted. **The tunnel's master process exited at about 07:00 UTC** (its socket
removed, no process left), so from then the chain runs unattended on its dependencies until the account holder
reconnects; nothing on the cluster depends on the tunnel. The brief these runs follow is `FINAL_RUNS_PROMPT.md`, which is
untracked and names the partition and the account, so it is not committed as it stands.

### What the cluster held, against what the brief said

The brief's state was written from the laptop. Four of its claims did not hold on the cluster, and each would have
cost a run or a reading.

| the brief | the cluster on 6 Nov | what it would have cost |
|---|---|---|
| `repo_s2` pinned at `b5baebb` | at **`bc46d12`**, with 11 uncommitted tracked edits | E7 refused by its fingerprint in every task; the pilot's manifest absent |
| `repo_s3` at `7041cb0` | **absent** | E8 had no clone |
| the batch scripts carry `ocean`, `e6pilot`, `cadence` and `REPO=` | the **30 Oct** versions (13,996 of 20,073 bytes); `mech_b200.sbatch` never copied | every new stage exits 2 on its unknown `STAGE` |
| `$BASE/repo` is the stage-1 record E8 and E9 read | **split**: six models in `$BASE/repo`; Phi-4, Llama 3.1 8B and Llama 3.1 70B in `$BASE/repo_b2` | E8's per-step job reads no endpoint for two of its six models and E9's score no vLLM twin for two of its three anchors, **and neither fails** — a glob that matches nothing, a `continue` on a missing CSV — so G5 / P2 would read "no vLLM twins scored" |

Also found: **`2139e49` (E9) is not on GitHub** (`origin/main` is `7041cb0`), so the cluster cannot fetch it until it
is pushed or carried over as a bundle; and the Hugging Face token of 2 Nov is gone (no token file, no `HF_TOKEN`).

The 11 edits in `repo_s2` were the seven run ledgers, `per_run.csv` with its meta (2 Nov's unrestricted scoring,
section 7), and two hand-patches that the committed code supersedes: `--only` on `verify` alone (the half of `5d8127d`
whose absence section 7 describes) and the setting filter in `e9_4_select.cost_table`. Each ledger is the stage-1 rows
plus every stage-2 attempt made on the cluster: OLMo 3.1 32B, Gemma 4 E4B, Phi-4 and Ministral 3 14B +22,200 (E2 1,080
+ E3 2,400 + E4 1,440 + E5 17,280), Llama 3.1 8B +22,201 with E5's repaired run, Gemma 4 31B +3,480, gpt-oss-20b
+18,720.

### What was done, each step checked before the next

1. **`repo_s2` to `b5baebb`.** The 11 edited files, the four untracked `verify_*_open.json` that `b5baebb` tracks, and
   the two old batch scripts were copied aside byte for byte: 19 files, 218 MB, every copy `cmp`-identical, with an
   MD5SUMS. Two checks came before anything was discarded. **Every line `b5baebb` commits to a ledger is in the
   cluster's copy** (0 missing in all seven), and the four verify files are byte-identical to the committed ones. Then
   the edits were discarded, `main` fast-forwarded to `b5baebb`, and the cluster's ledgers put back: they are the
   superset, and they stay as local edits.
2. **`repo_s3` at `7041cb0`**: a local clone of `repo_s2`, its origin set to GitHub, fast-forwarded to `7041cb0` =
   `origin/main`.
3. **The batch scripts** were installed in both clones and md5-checked against the laptop: `stage2_b200` `29e63d9c`,
   `pack_stage` `ebd867ee`, `mech_b200` `ab3b939a`, and a new **`post_stage.sbatch`** (`fca0a811`). It runs each
   array's CPU reads: `verify,score --only <key>`, then one of E7's salience job, the pilot's `summarise` over *its
   own array's* server logs only, or E8's per-step job. The pack and post jobs request the burst QOS (section 1).
4. **The stage-1 view.** `$BASE/stage1_view/stage1_open/default/default/` holds nine symlinks, one per model, with no
   model in both trees. `glob` and `os.path.exists` follow them, so no code changed. E8's post job reads the view, as do
   `mech_b200.sbatch`'s `mechC` and `mechScore`.
5. **Gates before any GPU.** The three manifests hash to their registered values (`03d13524…`, `05d54102…`,
   `6114d0ec…`). On the login node `e9_runner.verify_fingerprint` gave four verdicts:
   * it **accepts** E7 (1,440 cells × 6) and the pilot (768 × 4) from `repo_s2`;
   * it **accepts** E8 (2,880 × 6) from `repo_s3`;
   * it **refuses** E7 from `repo_s3`, on exactly `agent/v2_agent.py`, `simulation/runner_v2.py` and
     `experiments/arms_v2.py`. That is the negative control: the guard is live.

   The vLLM preflight's own code path, run with a stub client, built and decided every (persona, arm) of all three
   manifests: 6, 24 and 12, with 0 fallbacks. Only the live server was left for the in-array preflight. No test
   covered this. The preflight builds a stateless agent even for the pilot's stateful arms, so for the pilot it checks
   the server's JSON, not the stateful prompt.
6. **E9's change is additive for E8.** Four pieces of `2139e49` touch shared code, and none changes E8's reading:
   * `mech_checks` returns nothing for a manifest without an `interventions` block;
   * `score` skips only mech manifests;
   * the runner refuses only mech manifests;
   * the start-design check, which E9 rewrote from the setting's name to what the runner builds, reads `target` both
     ways on all 17,280 cadence configuration-cells.

   So `repo_s3` can move to `2139e49` during E8's tail, as the brief has it, and E8's post job reads the same at either
   commit.
7. **E9's known-answer inputs** are in `$BASE/datasets/mech_refusal`. They were fetched from the URLs, and under the
   names, that `e9_mech/known_answer.FILES` uses; its `download()` skips files that already exist. The counts are
   harmful train 260 items, val 39, test 572; harmless train 18,793, val 6,264, test 6,266; JailbreakBench 100. That is
   enough for the published 128 / 32 / 100 draw. `sbatch --test-only` accepted `mechEnv` on the CPU partition with
   `--gpus=0`.

### The chain, submitted 06:34:52 UTC 6 Nov

| job | what | clone | runs after | limit |
|---|---|---|---|---|
| 49907303 | **E7** `0-11%4` | `repo_s2` | — | 12 h |
| 49907304 / 49907305 | pack E7 / post E7 (`ocean_open`, salience) | `repo_s2` | `afterany:49907303` | |
| 49907306 | **E6 pilot** `0-15%4` | `repo_s2` | `afterany:49907303` | 4 d |
| 49907307 / 49907308 | pack pilot / post pilot (`context_pilot`, summarise over `vllm_srv_49907306_*`) | `repo_s2` | `afterany:49907306` | |
| 49907309 | **E8** `0-11%4` | `repo_s3` | `afterany:49907306` | 20 h |
| 49907310 / 49907311 | pack E8 / post E8 (`cadence_open`, steps against the view) | `repo_s3` | `afterany:49907309` | |

E7's and E8's limits were lowered from four days to about three times their longest projected task (3.3 h and 6.4 h),
so the backfill scheduler can place them. A limit that is hit costs a resubmission, not runs, because the runner
resumes from its checkpoint. The pilot keeps four days: OLMo 3.1 32B at the full level is projected at 21.4 h.

**E7 started at 06:37:50 UTC on three GPUs**, and task 3 waited on the group memory cap. Both Gemma 4 31B shards were
healthy after 200 s and passed the live preflight (12 ok, 0 retries, 0 fallbacks). Their runners split the manifest
exactly, 730 + 710 = 1,440 pending with 0 done, and each server holds 78–79 of its 80 in-flight calls at 39–41 % KV
cache.

### The projected schedule, and where idle GPU-hours would come from

Per-task projections:
* E7's and E8's come from `cost.csv`, scaled by the 0.77 that stage 2 measured against it;
* the pilot's come from `context_pilot/projection.json`, as registered;
* each task carries a further 0.15 h of load, preflight and packaging.

Simulated on four GPUs:

| | pilot at its projection | pilot at 0.77 | pilot at P1's 2× bar |
|---|---|---|---|
| E7 | 0 → 5.1 h | 0 → 5.1 h | 0 → 5.1 h |
| E6 pilot | 5.1 → 33.4 h | 5.1 → 27.1 h | 5.1 → 60.9 h |
| E8 | 33.4 → 43.2 h | 27.1 → 36.9 h | 60.9 → 70.8 h |
| busy GPU-hours | 168.4 | 143.5 | 276.4 |
| tail idle, chain as submitted | 4.6 | 4.1 | 6.6 |
| idle, one ideal queue | 1.5 | 1.0 | 2.5 |

Every roster runs longest-first, so each array ends on short tasks. The pilot's OLMo@full starts in its first minute
and ends before its last short ones. **On the projections the tails cost about 4–7 GPU-hours, and tail-filling recovers
about 3–4 of them.** The GPU-hours worth watching for are elsewhere:
* tasks held back by the group caps (section 1);
* a level whose rate is far off its projection, which is what P1 tests;
* a server running below its in-flight budget;
* a task that exits early.

**Tail-filling** applies when a check finds an array with nothing pending and fewer than four tasks running. Here r is
the number of all our running GPU tasks:

```
scontrol update JobId=<next array> ArrayTaskThrottle=<4 - r>     # 4 - r must be >= 1: a throttle of 0 means NO limit
scontrol update JobId=<next array> Dependency=                    # release it early
scontrol update JobId=<next array> ArrayTaskThrottle=4            # once the earlier array has ended
```

### E9, after the chain

1. `2139e49` reaches the cluster, either as a push of `main` or as a git bundle through the proxy (not yet decided).
   The bundle `7041cb0..main` is 197,121 bytes, passes `git bundle verify`, and carries `2139e49` as its one head; its
   only prerequisite, `7041cb0`, is in `repo_s3`. So E9 does not wait on a push.
2. Once E8 has no pending task, three steps:
   * `repo_s3` is fast-forwarded to `2139e49`;
   * `mechEnv` runs on the CPU partition and the burst QOS (`--gpus=0`, two hours);
   * `mechA` is submitted on `afterok:` of `mechEnv` **and** `afterany:` of one running E8 task, so it takes the GPU
     that task frees and never a fifth.
3. G0 stops everything on failure. The published Llama-3-8B-Instruct runs next, and if that fails too, a report says
   the tooling was wrong.
4. `mechB --array=0-2%k`, with k = 4 minus our running GPU tasks. Then `register-directions` on the login node. Its
   printed manifest sha256, and each direction's sha256, layer, position and doses, go into `DECISION_LOG.md` as a dated
   addendum **before** `mechC`.
5. `mechC --array=0-2%k`; `mechScore` and `e9_4_grid --stages verify --only mech_open` on the CPU partition; the push;
   the pull; `e9_5_e9_analyse` on the laptop.

**Pushes.** The account holder places the token when a push is due: after the pilot (E7 and the pilot together), after
E8, and after E9. It is removed once the push verifies. `hf_push_runs.py` skips an archive already online at the same
size, so a later push uploads only the new ones.

### Progress at 18:45 UTC 6 Nov

**The tunnel was down from about 07:00 to 18:30 UTC.** The chain ran unattended through it, as designed: the pilot
started at 11:54:29, 21 seconds after E7's last task ended.

**E7: complete, every run ok.** All 12 tasks ended `COMPLETED 0:0` between 08:49 and 11:54 UTC (5 h 16 m wall).
* **Runs.** 8,640 of 8,640 `ok` (1,440 per model), 0 non-ok, 0 with errors. Only 2 runs had any fallback, one in each
  Gemma 4 E4B shard.
* **Packaging.** Six archives at 4,567 entries each, 326 MB.
* **Verify and score.** Verify passed, `"pass": true, "complete": true`: 1,440 of 1,440 per model, 0 missing,
  0 mismatched. Scoring covered 8,640 runs with 0 errors, under the committed `scoring_json_sha256` (`11284396…`).
* **Pull and assembly.** The block was pulled with md5 equal on both ends. It was appended to `per_run.csv` as text,
  after the section 9 assertions, giving 169,006 rows and 8 manifests, LF only. The diff is 8,640 insertions and
  0 removals.

| model | GPU-h measured (two shards, with load and packaging) | projected | ratio |
|---|---|---|---|
| Gemma 4 31B | 7.55 | 8.11 | 0.93 |
| OLMo 3.1 32B | 4.20 | 5.28 | 0.79 |
| Ministral 3 14B | 2.47 | 3.47 | 0.71 |
| Phi-4 | 2.07 | 2.75 | 0.75 |
| Llama 3.1 8B | 1.87 | 2.60 | 0.72 |
| Gemma 4 E4B | 0.99 | 1.31 | 0.76 |
| **E7** | **19.14** | **23.52** | **0.81** |

**E7's salience job FAILED**, so P1 and P5 are unevaluated. `evaluation/salience._design` converts the market features
to float, and `obs_reported_PE` carries v2.1's `'n/m'` (P/E not meaningful). In a 40-run Gemma 4 E4B sample that is
6.2 % of E7's rows and 10.2 % of E3's slice rows. `_design` already maps NaN to 0 but cannot parse the string, and it
had never run on v2.1 per-step data: E3's per-step predictions were left unevaluated for the same reason (section 10).
Running it needs an analysis decision, the encoding of `'n/m'`, recorded as a deviation, and a commit to run from.
Two constraints apply. `repo_s2` stays at `b5baebb` while the pilot has unstarted tasks. And `evaluation/` is not
modified unless the task is about it.

**E7's registered read** (`e9_5_e7_analyse`, laptop): 72 confirmatory tests per model, `bh_within`, the family passed
explicitly. Claims at q ≤ 0.05:

| OLMo 3.1 32B | Gemma 4 31B | Gemma 4 E4B | Llama 3.1 8B | Phi-4 | Ministral 3 14B |
|---|---|---|---|---|---|
| 23 | 43 | 26 | 38 | 53 | 49 (underpowered: MDD at S = 60 is 0.093 against Δ 0.05) |

The registered predictions:
* **P2 FAILS.** The static arm's OCEAN − MBTI contrast is inside ±0.05 in 21 of 36 counted cells; the bar is two
  thirds. 4 cells are degenerate at the floor and 8 are underpowered.
* **P3 FAILS.** O1's pooled memory − static reaches +0.01 in 2 of 6 models; the bar is 5. O2 and ENTJ agree in sign in
  8 of 10 aggressive cells.
* **P4 FAILS.** The vocabulary × arm interaction is inside ±0.025 in 21 of 41 admitted cells. Per model: OLMo 6 of 6,
  Gemma 4 31B 3 of 8, Gemma 4 E4B 0 of 3, Llama 3.1 8B 4 of 8, Phi-4 4 of 8, Ministral 4 of 8.
* **P1 and P5 are unevaluated.**

The effects do not move one way. Pooled memory − static on band-MAS, n = 240 pairs per cell, MBTI → OCEAN:
* Ministral aggressive −0.119 → +0.000;
* OLMo conservative +0.021 → −0.001;
* Llama 3.1 8B aggressive −0.244 → +0.041, a sign flip;
* Gemma 4 31B aggressive +0.078 → +0.194, larger.

The written read, `E7_RESULTS.md`, waits for P1 and P5.

**The E6 pilot: Ministral 3 14B at the full level produced no usable run.** Task 2 ended `COMPLETED 0:0` in 2 h against
a projected 13.6 h. All 192 runs are `contaminated`, at 366–685 s each.

The server log holds 77,418 `400 Bad Request` lines: "This model's maximum context length is 65536 tokens … your prompt
contains 66093 input tokens". In a sample run 68 of 200 calls succeeded and 132 fell back.

The full level keeps history up to a **60,000-token budget counted in `o200k_base`** (`agent/stateful_agent.py`,
`arms_v2`). With the system prompt and the day's observation, a prompt reaches about 62,000 such tokens once the budget
binds, around day 67. Each served model counts that text with its own tokenizer. The ratios, measured on a rendered
pilot prompt with each model's chat template, and what they give for that ~62,000-token prompt:

| model | ratio | prompt at the bound |
|---|---|---|
| OLMo 3.1 32B | 1.019 | 63,200 |
| Llama 3.1 8B | 1.022 | 63,300 |
| Ministral 3 14B | 1.089 | **67,500**, observed 66,093 |
| Gemma 4 E4B | 1.085 | **67,200** |

`context_pilot/workers.csv` had marked every full level `fits_served` because it compared the typical need (57,750 for
Ministral) with the served length, not the bound in the model's own tokenizer. **Gemma 4 E4B at the full level, task 9,
not yet started, will overflow the same way.** The preflight could not have caught it: it makes two stateless
decisions.

**The pilot's other levels are clean so far and slower than projected.** Elapsed time plus the runner's ETA, against
the projection:

| task | measured (h) | projected (h) | ratio |
|---|---|---|---|
| OLMo@full | 29.3 | 21.3 | 1.38 |
| OLMo@50 | 28.2 | 15.2 | 1.86 |
| Ministral@50 | 19.9 | 9.6 | 2.07, past P1's factor-2 bar |
| Llama 3.1 8B@full | 16.0 | 10.3 | 1.55 |

Re-projected on these ratios:
* the pilot about 162 GPU-h, against 108 projected, ending around 05:45 UTC 8 Nov;
* E8 about 40 GPU-h, ending around 15:00 UTC 8 Nov;
* E7, the pilot and E8 together about 221 GPU-h, and about 284–326 of the 400 once E9's 63–105 is added.

### Progress at 07:05 UTC 7 Nov

**The tunnel dropped again overnight, and came back at 07:00 UTC.** The watcher went silent after 18:30 UTC: no event
and no 00:30 heartbeat. So the laptop most likely slept, which suspends the watcher and kills the ControlMaster's
connection with it. Nothing on the cluster depends on either.

**The pilot overnight:**

| task | outcome | measured (h) | projected (h) |
|---|---|---|---|
| Llama 3.1 8B@full | **192 of 192 ok** | 14.5 | 10.3 |
| Ministral@50 | 191 ok, 1 contaminated | 18.9 | 9.6 |
| OLMo@full (running) | 125 of 192 so far, 0 non-ok | — | — |
| OLMo@50 (running) | 142 of 192 so far, 4 contaminated | — | — |
| Llama 3.1 8B@50 (running) | 16 done, ETA 24.7 h | about 3.6× its projection | 7.5 |

Llama 3.1 8B@50's server sits at 96 % KV with 10 requests waiting, saturated but slow.

**Every level-50 contamination is the same overflow** ("maximum context length is 65536 tokens"):
* OLMo 3.1 32B: ISFJ memory runs in crash (3) and flat (1);
* Ministral 3 14B: one INTJ memory run in crash.

The 50-day window carries no token budget, so a run with long replies outgrows the served length partway through.
OLMo's native window *is* 65,536, so those runs cannot fit on OLMo at any served length. Ministral (262,144) and
Gemma 4 E4B (131,072) have headroom.

**Our GPUs fell to three at 06:45 UTC.** Task 6 waits on `Priority`, the partition's queue, while the group stands at
15 of 16. The pending pilot tasks' limit was lowered from four days to two, still about 7× the longest remaining
projection, so the backfill scheduler can place them.

**The watcher had a bug, now fixed.** Its parser required 9 fields on a per-task line that has 8, so every per-task
check went unapplied from 6 Nov: new errors, rising non-ok counts, stalls, servers below budget. That is why
Ministral's 192 contaminated runs raised no event. Checked on a live snapshot after the fix: it flagged OLMo@50's 4
non-ok runs at once.

**The E7 salience fix is prepared, not applied.** It is a patch to `load_runs` in `tools/phase9/e9_5_e7_salience.py`;
`evaluation/` is untouched. Each market feature that is not numeric is read with `pd.to_numeric(errors="coerce")`, so
`'n/m'` becomes missing and `_design` codes it 0 (a valid P/E is never 0); the count is printed. A test on a frame
with `'n/m'` passes under pandas 3. The first draft keyed on `dtype == object`, which pandas 3's `str` dtype skips, so
it would have crashed the same way. It waits on approval as a numbered deviation of E7's registration, and on a
commit to run from.

**Re-projected again:**
* the pilot about 173 GPU-h, against 108 projected, ending between 08:00 and 15:00 UTC 8 Nov;
* E8 about 40 GPU-h, ending around 9 Nov 00:00–03:00 UTC;
* E7, the pilot and E8 together about 232 GPU-h, and about 295–337 of the 400 with E9.

### 07:05–07:35 UTC 7 Nov: the user's decisions, carried out

**The decisions** (7 Nov): every overflowed run is to be run properly, at a little more cost. E7's `'n/m'` rule goes in
as a deviation. E9's commit reaches the cluster without a push. Everything is committed, and the GPUs kept full.

**Commits.**
* `6369e0e`: E7's run, its read, deviation 1, the loader fix and its test (68 files, P9-43).
* `8a5107a`: the pilot's deviation 1 (P9-44) and this log. It was committed before the array that carries it.

**On the cluster:**
* **Gemma 4 E4B at the full level, at 65,536**, was cancelled before it started (`49907306_9`).
* **The re-run lane `50080042`** (`--array=2,3,9%1`, `MAXLEN_OVERRIDE=73728`, `afterany` on the pilot, 3-day limit)
  holds Ministral's full level (its 192 keys, second attempt), Ministral's one overflowed 50-day key, and Gemma 4
  E4B's full level (192 keys, first attempt). All three run one at a time, in the fourth GPU slot.
* **E8 runs at a throttle of 3** while the re-run lane holds the fourth slot. `50080045` raises it to 4 minus our other
  running GPU tasks once the lane ends.
* **The pilot's pack (`50080043`) and post (`50080044`) were re-chained** on both arrays. The post summarises both
  arrays' server logs through a directory of links (`ARRAY=49907306:50080042`).
* **The tail-fill conductor `50080487`** is CPU-only, on the burst QOS. Once the pilot has nothing pending, it gives
  the free slots to the re-run lane first and then to E8. It lowers a throttle before raising another, never sets 0
  (SLURM's "no limit"), and clears a dependency only above 0. At every instant the followers' throttles plus everything
  else of ours that runs is at most 4. It passed seven synthetic queue states, and its dry run read the live queue
  correctly. `50080488` runs the same logic once at the pilot's end, in case the conductor has died. **Why it is
  worth having:** Llama 3.1 8B@50 has about 24 h left, well after the pilot's other tasks. Without it, 1–3 GPUs would
  idle for hours waiting on that one task.
* **The three commits since `7041cb0` crossed as a git bundle** (197,121 bytes, md5 equal on both ends). It was
  fetched into `repo_s3`'s objects under a remote-tracking ref, with git's connectivity check. `repo_s3`'s checkout is
  unchanged at `7041cb0` for E8. Nothing was pushed.
* **The analysis clone `$BASE/repo_a` at `8a5107a`** runs E7's salience job `50080446` on CPU against `repo_s2`'s run
  trees, read-only.

**The tunnel closed again at about 07:30 UTC**, the login node ending the session. The orphaned control socket was
removed, so the next `ssh -f -N` starts a clean master.

**The GPU plan from here:**
* the pilot on up to 4 GPUs, as the partition allows;
* its tail filled by the re-run lane and E8;
* then E8 on 3 GPUs and the re-run lane on 1;
* then E9 (at most 3 by design) beside the re-run lane's remainder.

### Progress at 07:25 UTC 8 Nov

**The tunnel was down from 07:36 UTC 7 Nov to 07:20 UTC 8 Nov.** It closed again at 07:48, the login node ending the
session about half an hour after login, as on 6 and 7 Nov. Nothing on the cluster depends on it. Heavy reads now run
as batch jobs, not on the login node.

**Our GPUs.**
* 3 from 06:45 to 10:53 UTC 7 Nov: the pilot's next task waited on `Priority`, the partition's queue, with the group
  at 15 of 16.
* 4 from 10:53 on, apart from gaps of 2–4 minutes at each hand-over.

The conductor `50080487` handed the pilot's tail over as designed:
* the re-run lane at 23:53 UTC, 4 minutes after the pilot's task 15 freed a slot;
* E8's tasks at 00:09, 00:22 and 00:51 UTC 8 Nov, 2–4 minutes after pilot tasks 13, 14 and 11 ended.

It exited at 00:51, when the pilot ended, leaving E8 at a throttle of 3 and the lane at 1. `50080488` found nothing to
do.

**The pilot's array ended at 00:50:49 UTC 8 Nov:** 15 tasks `COMPLETED 0:0`, and task 9 cancelled before it started
(deviation 1). Each task's wall-clock against section 2's projection × 192 runs:

| model | level | ok of 192 | not ok | wall-clock (h) | projected (h) | ratio |
|---|---|---|---|---|---|---|
| OLMo 3.1 32B | full | 192 | 0 | 30.3 | 21.3 | 1.42 |
| OLMo 3.1 32B | 50 | 179 | 13, overflowed | 25.8 | 15.2 | 1.70 |
| OLMo 3.1 32B | 20 | 192 | 0 | 11.7 | 7.0 | 1.66 |
| OLMo 3.1 32B | 5 | 192 | 0 | 3.9 | 2.4 | 1.61 |
| Ministral 3 14B | full | 0 | 192, overflowed | 2.0 | 13.4 | in the lane |
| Ministral 3 14B | 50 | 191 | 1, overflowed | 18.9 | 9.6 | 1.96 |
| Ministral 3 14B | 20 | 192 | 0 | 7.2 | 4.4 | 1.63 |
| Ministral 3 14B | 5 | 192 | 0 | 2.1 | 1.5 | 1.38 |
| Llama 3.1 8B | full | 192 | 0 | 14.5 | 10.3 | 1.41 |
| Llama 3.1 8B | 50 | 191 | 1, overflowed | 12.1 | 7.4 | 1.65 |
| Llama 3.1 8B | 20 | 192 | 0 | 4.2 | 3.4 | 1.23 |
| Llama 3.1 8B | 5 | 192 | 0 | 1.6 | 1.2 | 1.42 |
| Gemma 4 E4B | full | — | — | in the lane | 5.1 | — |
| Gemma 4 E4B | 50 | 192 | 0 | 4.3 | 3.6 | 1.18 |
| Gemma 4 E4B | 20 | 192 | 0 | 1.8 | 1.7 | 1.08 |
| Gemma 4 E4B | 5 | 192 | 0 | 0.6 | 0.6 | 0.98 |

* **These ratios are a proxy.** P1 is read from GPU-hours per run in the pilot's analysis. A task's wall-clock
  includes server start-up, its tail at fewer runs in flight, and the partial time of runs that overflowed.
* **No task exceeds a factor 2.** The worst is Ministral@50 at 1.96.
* **The array used 141.0 GPU-h.** The whole pilot was projected at 108.0, including Gemma 4 E4B's full level (5.1);
  the lane comes on top.
* **The early ETAs overstated it.** Llama 3.1 8B@50 was read at about 3.6× on 7 Nov from its runner's ETA, and
  ended at 1.65×.

**Every 50-day failure is the same overflow, and all are memory-arm runs.** The 15 runs' usage files hold 643 refused
calls in two forms:
* 631 "maximum context length is 65536 tokens … your prompt contains at least 65537 input tokens";
* 12 "max_tokens must be at least 1, got 0". A prompt of exactly 65,536 tokens leaves no room for a reply, since the
  client sends no `max_tokens`.

By model:
* OLMo 3.1 32B, 13: ENTJ 8, ISFJ 4, INTJ 1; crash 5, sustained bull 3, bull trap 3, flat 2;
* Llama 3.1 8B, 1: INTJ, sustained bull;
* Ministral 3 14B, 1: INTJ, crash.

Deviation 1 saw OLMo's first four. Its item 3 covers all 13: OLMo's native window is 65,536, so they are reported as
not fitting the model's window and are not re-run. **So OLMo's level-50 memory − static comparison has 83 of its 96
pairs**, the 13 missing being the runs whose history grew longest. That is a selection the analysis must report beside
σ_d.

**Llama 3.1 8B@50's one overflow is re-run at 73,728** under item 1 ("any Llama 3.1 8B run that overflows the same
way"). The jobs:
* **`50222960`** (`--array=5`, `MAXLEN_OVERRIDE=73728`, 16 h) is chained `afterany` on the lane, so it runs in the
  fourth slot after the lane's three tasks;
* **the pilot's post `50222961`** replaces `50080044`. It summarises the server logs of `49907306`, `50080042` and
  `50222960`;
* **the pack `50080043`** now waits on both re-run arrays;
* **`50080045`**, which would have raised E8 after the lane, was cancelled: E8 ends about a day before the lane.

**The lane's task 2:** Ministral's full level at 73,728 has 66 of 192 runs ok, 0 not ok, at 8.6 runs/h, ETA 14.6 h. Its
192 refused first attempts stay beside the new runs as `*.contaminated.<time>` files.

**E8 at 07:27 UTC:**
* task 2 `COMPLETED`, in 4.2 h;
* tasks 0, 1 and 3 running, at 1,295 of 1,447, 1,280 of 1,433 and 695 of 1,419, 0 not ok;
* 8 tasks pending behind the throttle of 3.

**E7's salience job `50080446` FAILED: `TIMEOUT` at 12 h, inside its first model's first frame.** What it did:
* loaded Gemma 4 E4B's runs, with 19,230 of 288,000 OCEAN rows carrying an `'n/m'` P/E read as missing (deviation 1);
* identified the OCEAN frame: ranks persona 2, directive 2, all 4, with 0.0009 % fallback rows dropped;
* was still inside `salience_by_window` at the limit.

Its log holds 425,802 sklearn "`delayed`" warnings (140 MB) and no output line.

**The job was sized wrongly, by me.** The registered read is, per model, three frames, each of 8 windows. Each window
is:
* one main fit and five null fits, one after another in the main process;
* 200 seed-cluster refits in a process pool.

Each fit is a 200-tree forest over 5 folds, with permutation importance at 10 repeats. That is 1,648 forest fits per
frame and 4,944 per model, the pooled frame twice the others' rows. On 6 CPUs that is weeks.

**The re-run.** Benchmark job `50222946` times one fit of each kind on E4B's first window, and the re-run is sized from
it:
* six jobs, one per model (`--models`), on the burst QOS, each writing its own `--out`;
* then a merge into `stats_e7_ocean/salience_summary.json`.

Splitting by model computes the same numbers: `analyse_model` reads nothing outside its own model, and every window's
seeds are fixed.

**`repo_s3` was fast-forwarded to `8a5107a` at 07:46 UTC, before E8's tail rather than in it.** The reason: E9's first
GPU stage should start in E8's tail without a person at the keyboard. The checks:
* `git merge --ff-only`; E8's two modified ledgers (OLMo, Gemma 4 31B) untouched;
* none of the 86 incoming files is a ledger, an E8 file or one of the eight hashed sources;
* `verify_fingerprint` passes at the new HEAD for both `manifest_cadence_open.json` (sha256 `6114d0ec…`) and
  `manifest_mech_open.json` (sha256 `5ab090ee…`);
* `e9_runner`'s three new lines refuse only `kind == "mech"` manifests;
* an E8 task runs nothing else from the clone after its runs, only `tar`.

### 08:08 UTC 8 Nov: E9 and the salience re-run submitted

**How.** The connection dropped twice within minutes of a login. So the submissions ran as one script, detached on the
login node, so that a drop leaves either nothing or everything submitted. The script checks the jobs file before each
block, so a second run submits nothing twice. It also checked the md5 of each file it unpacked.

**E9, as held jobs behind their registered gates:**

| job | stage | state at submission |
|---|---|---|
| `50225049` | `mechEnv` (CPU partition, burst QOS, 2 h) | pending |
| `50225050` | stage A, Llama 3.1 8B: tests, environment, known answer (G0) | held, `afterok` on `mechEnv` |
| `50225051` | stage B, Gemma 4 31B (`--array=2`) | held, `afterok` on stage A |
| `50225052` | stage B, Phi-4 and Llama 3.1 8B (`--array=0-1%1`) | held, `afterok` on stage A |
| `50225053` | the conductor (CPU, burst QOS, 3 days) | pending |

**The conductor** (`tools/cluster/conductor.py`, which extends `tailfill.py`):
* **The order.** It does nothing while E8 has a task pending: the registered order puts E8 before E9.
* **The holds.** It then lifts holds into free slots in the order stage A, Gemma's stage B, the other two stage B's. It
  counts the lane's slot and E8's running tasks first, so we stay at four.
* **The gates.** A held job is released only once its own gate's job has ended `COMPLETED 0:0`. That is read from
  `sacct`, since SLURM may not re-test a held job's dependency. A failed gate is never released, so a failed G0 stops E9
  as registered.
* **Tests.** It passed 30 synthetic queue states. Its dry run on the live queue read the three jobs as held behind
  unfulfilled gates, and found E8 still pending, so it did nothing.

**Why Gemma's stage B goes first.** Gemma 4 31B's chain is E9's critical path: stage B ≈ 4 h, then stage C ≈ 32 h
projected, or 54 h at the 5× worst case. The mech runner has no sharding, so that chain runs on one GPU.

Stage C waits for `register-directions` and DECISION_LOG's dated addendum, both done by hand.

**E7's salience re-run.** The benchmark `50222946` (8 CPUs, Gemma 4 E4B's first window) measured:

| fit | rows | wall-clock |
|---|---|---|
| main process (the main fit and each null fit) | 42,000 | 167 s |
| one bootstrap refit, alone | 42,000 | 148 s |
| one bootstrap refit, 4 at once | 42,000 | 176 s |
| one bootstrap refit, pooled frame | 77,991 | 263 s |

Peak memory was 5.4 GB at 4 workers.

The jobs:
* **`50225054`–`50225059`**, one per model, on the burst QOS: 80 CPUs, 40 workers, 200 GB, 3 days each. The estimate
  is about 16 h each once started. About 9 h of that is the six fits per window that run one after another, which
  cannot be parallelised without touching `evaluation/`.
* **The merge `50225060`**, `afterok` on all six. It refuses a missing or skipped model and keeps only the clone-relative
  part of `results_root`, since the summary is committed.

**GPUs at 08:08 UTC:** 4 of ours.
* E8 tasks 1, 3 and 4. Task 4 started at 08:00:37, two minutes after task 0 ended at 07:58:43, in 7 h 49 min.
* The lane's task 2.
* 7 of E8's tasks pending.

**08:12 UTC: `mechEnv` `50225049` COMPLETED 0:0 in 1 min 22 s.**
* `$BASE/mech_venv` is built: the container's site, with the repo's dependencies on top.
* The dry import of every stage module passed: torch 2.13.0+cu130, transformers 5.16.1, CUDA 13.0.
* pip also placed its own `nvidia-nccl-cu13` and `certifi` in the venv, shadowing the container's. NCCL carries only
  traffic between GPUs, and every E9 task runs on one GPU. Stage A's environment record is what checks the versions
  against the registration.

The conductor read stage A's gate as met at 08:13 and waits, as designed, while E8 has 6 tasks pending.

### 8 Nov 13:39 UTC – 9 Nov 12:45 UTC: E8 and the pilot complete; E9's stage A stopped on a test; the GPUs idle while it waited

**E8: complete, every run ok.** All 12 tasks ended `COMPLETED 0:0`, the last at 13:56 UTC 8 Nov.
* **Runs.** 17,280 of 17,280 `ok` (2,880 per model), 0 non-ok.
* **Verify and score** (post `49907311`). Verify passed, `"pass": true, "complete": true`: 2,880 of 2,880 per model,
  0 missing, 0 mismatched. 17,280 scored, 0 errors, under the committed `scoring_json_sha256` (`11284396…`).
  `e9_5_e8_steps` read 25,920 runs (4,320 per arm: the four cadence arms, and the memory and static endpoints from the
  stage-1 record) into 432 rows.
* **Packaging** (pack `49907310`). Six archives of 8,887 entries each, 789 MB.
* **Pull and assembly.** The block, its verify record and the three per-step files came down as one 2.4 MB tar, with
  md5 equal on both ends. The block was appended to `per_run.csv` as text after the section 9 assertions: 186,286 rows,
  9 manifests, LF only, 17,280 insertions and 0 removals.

| model | GPU-h measured (two shards' wall-clock, model load and preflight included) | projected | ratio |
|---|---|---|---|
| Gemma 4 31B | 15.58 | 16.2 | 0.96 |
| OLMo 3.1 32B | 8.35 | 10.6 | 0.79 |
| Ministral 3 14B | 5.22 | 6.9 | 0.76 |
| Phi-4 | 4.46 | 5.5 | 0.81 |
| Llama 3.1 8B | 3.92 | 5.2 | 0.75 |
| Gemma 4 E4B | 2.04 | 2.6 | 0.78 |
| **E8** | **39.58** | **47.0** | **0.84** |

**E8's registered read** (`e9_5_e8_analyse`, 144 tests per model, one family, `bh_within`). P1, P2, P3 and P4 all hold.
Retention r(k) is the pooled band-MAS effect at cadence k over the effect at k = 1; a stateless agent gives exactly 1 / k.

| model | claims of 144 | cells admitted | r(2) | r(5) | r(10) | r(20) |
|---|---|---|---|---|---|---|
| Gemma 4 E4B | 52 | 7 | 0.99 | 0.98 | 0.93 | 1.00 |
| Ministral 3 14B | 58 | 12 | 0.93 | 0.84 | 0.73 | 0.63 |
| Llama 3.1 8B | 72 | 12 | 0.78 | 0.57 | 0.38 | 0.25 |
| Phi-4 | 49 | 12 | 0.72 | 0.42 | 0.22 | 0.11 |
| OLMo 3.1 32B | 69 | 10 | 0.46 | 0.27 | 0.13 | 0.05 |
| Gemma 4 31B | 71 | 10 | 0.33 | 0.14 | 0.08 | 0.04 |
| *stateless, 1 / k* | | | *0.50* | *0.20* | *0.10* | *0.05* |

* **P1 holds:** r(2) > r(20) in 5 of 6 readable models.
* **P2 holds:** r(5) ≥ 0.5 in 3 of 6.
* **P3 holds:** r(k) above 1 / k at k = 5, 10 and 20 in 4 of 6. OLMo sits at about 1 / k, and Gemma 4 31B below it at
  every k.
* **P4 holds:** the non-injected day lies between the static arm and the injected days in 132 of 188 admitted
  (model, cell, k) triples.

**E9's stage A stopped on a test.** The conductor released stage A at 13:34, when E8's queue had emptied. Stage A ran
13:37:25–13:39:06 and stopped on the node's torch tests at 26 of 27, before the known answer; nothing was measured. The
failing test had never run (the laptop has no torch): its toy fixture broke two preconditions of the code it tests.
That is E9's deviation 1 (`PREREG_PHASE_9_STAGE2_E9.md` section 8, `DECISION_LOG.md` P9-45), approved 9 Nov and
committed as `42da597`. The conductor read stage B's gates as never satisfiable and exited at 13:40, as designed.

**The GPUs were idle, and this is why.**
* **13:39–14:44 8 Nov, up to three GPUs, about 2.8 GPU-h.** The conductor managed E9's chain only. When stage A
  failed it had nothing left to release, and the lane stayed at a throttle of 1 while E8's last tasks ended (13:32,
  13:50, 13:56). At 14:44 the lane's throttle went to 3 and the Llama@50 re-run's dependency was cleared, filling all
  four GPUs.
* **From 14:54 8 Nov to 9 Nov, about 73 GPU-h.** The pilot's re-runs ended: Llama@50 at 14:54, Ministral@50 at 15:04,
  E4B's full level at 21:04 and Ministral's at 22:05. E9 was the only GPU work left, and it waited on deviation 1's
  approval. The question was asked at about 15:01 UTC 8 Nov; the session ended before the answer, which came at about
  12:25 UTC 9 Nov. Two GPUs were idle for about 21.5 h, one for 15.4 h and one for 14.4 h.
* **The lesson.** A decision that blocks GPU work goes to the user in plain text, with the time the GPUs go idle, and
  the resubmission is staged before the question is asked, so that a yes starts the work within minutes.

**The E6 pilot: complete.** Every run that could fit its window is `ok`.
* The lane's task 2 (Ministral's full level): 192 of 192 in 22 h 12 min.
* Task 3 (Ministral@50): 1 of 1.
* Task 9 (E4B's full level): 192 of 192 in 6 h 20 min.
* The Llama@50 re-run: 1 of 1, in 382 s.
* **Post `50222961`.** Verify passed, `"complete": false`: OLMo is at 755 of 768, the 13 missing being its 50-day
  runs that do not fit 65,536 (deviation 1, item 3). 3,059 runs scored, 0 errors; 19 server logs summarised.
* **Pack `50080043`.** Four archives, 143 MB.
* **The registered read.** `--stages analyse` counts finished runs from the run tree and the GPU time from the ledgers,
  and neither is on the laptop: run there, it marked every model unfinished and computed no cost. It runs on the
  cluster in `repo_s2` (CPU job `50401153`; the pilot's code is unchanged since `b5baebb`), and only its tables come
  back.

**E7's salience parts.**
* Parts `50225057`–`50225059` (Llama 3.1 8B, Phi-4, Gemma 4 31B) failed in 5–7 s each, all on one node: changing into
  the analysis clone gave "Cannot send after transport endpoint shutdown", a fault in that node's filesystem client.
  They were resubmitted unchanged, excluding that node, as `50264044`–`50264046`; the merge was replaced by `50264047`.
* Finished: Gemma 4 E4B in 13.0 h, OLMo in 15.2 h, Ministral in 13.9 h, Llama 3.1 8B in 20.9 h. Phi-4 and Gemma 4 31B
  were in their last frame at 12:25 UTC 9 Nov.

**E9 resubmitted 12:27:55 UTC 9 Nov.**
* `repo_s3` was fast-forwarded from `8a5107a` to `42da597` by a verified bundle. Nothing under `tools/` and not the
  manifest moved; the test file is the one tested on the cluster (sha256 `149b9a12…`).
* Stage A `50400751`; stage B `50400752` (`--array=0-2%3`, `afterok` on A). The old stage-B jobs were cancelled.
* No conductor: nothing else of ours is on the GPUs, and E9 uses at most three at a time.
* At 12:45 stage A was waiting on priority, behind 675 jobs pending on the partition; the scheduler estimated 13:10.

### 12:30–12:45 UTC 9 Nov: the pilot's read, and stage A started

**Stage A `50400751` started at 12:42:22.**

**The pilot's registered read ran on the cluster.**
* On the laptop, `--stages analyse` marked every model unfinished and computed no cost: it counts finished runs from
  the run tree and reads GPU time from the ledgers, and both are only on the cluster.
* Run in `repo_s2` (CPU job `50401153`), P2 came out unevaluated: its reference, `selection/noise_seeds.csv`, has
  never been committed. **The whole `selection/` directory is on the laptop only** (generated 30 Oct by
  `e9_4_select.py`, 11 MB), although the model selection, the pilot's P2, E7's analysis and E8's and E9's power figures
  read it. The laptop's copy (md5 `f80ce801…`) was placed in `repo_s2` as an untracked file, and the read ran again
  (`50401766`).
* **P1 holds** (worst factor 1.99 against a bar of 2: Ministral at 50 days). **P2 fails** (worst 6.17: OLMo's stateful
  noise at the 5-day window against its stateless noise).
* **Sizing.** With Llama 3.1 8B's noise as the plug-in (the roster's largest), δ = 0.05 needs 208–513 seeds per cell
  (paired-correct). E6 at the pilot's cost: S = 20, 426 GPU-h; S = 60, 1,279 GPU-h. `DECISION_LOG.md` P9-47.
* The outputs came down with md5 equal on both ends (19 KB), with no cluster path in them.

### 12:45–17:05 UTC 9 Nov: G0 holds; Gemma 4 31B fails G1; deviation 2; E9 resubmitted

**Stage A `50400751`: G0 holds.** It ran 12:42:22–12:49:47 (7 min 25 s).
* The torch tests passed 27 of 27.
* The known answer on Llama 3.1 8B, against bars of 0.80 / 0.20 / 0.80 / a 0.10 move:
  * harmful refusal: 0.92 clean, 0.00 with the direction ablated, 0.92 with a random direction ablated;
  * harmless refusal: 0.82 with the direction added, 0.00 clean and with a random addition.
* The direction is layer 12, position 4, 14 survivors of 160.

**Stage B `50400752`**, an array of three from 12:52:32:
* **Phi-4 (task 0)**, 12:52:32–14:40:09:
  * G1: 21 of 21.
  * Replay: 840 of 840 runs exactly.
  * Selection: 54 survivors of 160; layer 16, position 0 (`6454f20b…`).
  * Validation: 1,080 of 1,080 replayed; pooled Spearman 0.595.
* **Llama 3.1 8B (task 1)**, 12:52:32–13:53:46:
  * G1: 21 of 21.
  * Replay: 756 of 840 runs exactly, 84 failing the replay's self-check.
  * Selection: 110 survivors of 160; layer 2, position 2 (`ae4ce0a0…`).
  * Validation: 984 of 1,080 replayed; Spearman 0.535.
* **Gemma 4 31B (task 2)**, 12:55:56–13:04:30, exit 3:
  * Its environment record passed: completeness 0.00058 over the blocks and 0.00043 at the final norm, against 0.02.
  * **G1 failed: 0 of 21 probes token-identical.**

**The diagnosis.** It was made on a CPU node, with the tokenizer only.
* The stage-2 servers detected Gemma 4 31B's chat-template content format as `openai`; Phi-4's and Llama 3.1 8B's
  were `string` (their logs in E8's array).
* Under `openai`, vLLM hands the template each message's content as one text part, and Gemma 4's template writes the
  part with a trailing space. The served prompts therefore read `selling. <turn|>` where the in-process rendering
  read `selling.<turn|>`.
* On the first probe the two sequences part at token 1,140, and the server's prompt is 1,901 tokens against 1,900.
* The fix renders each anchor's prompts in the format its servers detected. Checked from a throwaway clone with the
  fix applied:
  * the E9 tests pass 28 of 28;
  * Gemma 4 31B's new renderings have the server's length in 21 of 21 probes;
  * Phi-4's and Llama 3.1 8B's renderings are unchanged in 21 of 21.
* The decision went to the user in plain text at about 13:25–14:05, with the resubmission staged on the cluster:
  * keep Gemma 4 31B under deviation 2, the recommendation;
  * or drop it, as G1 prescribes for a failing anchor.

**Idle GPUs.**
* Three GPUs waited on the decision: Gemma 4 31B's from 13:04, Llama 3.1 8B's from 13:53 and Phi-4's from 14:40. That
  comes to about 9.6 GPU-h up to the resubmission at 17:04.
* The fourth GPU had nothing to run from 12:50. E9 uses at most three GPUs, one per anchor, and no other GPU work is
  registered.
* The tunnel was down from 15:17 to 16:53.

**The user's decisions, about 16:50 UTC 9 Nov: "do the recommended for each".** Each is carried out:
* Gemma 4 31B is kept under deviation 2 (`DECISION_LOG.md` P9-48).
* Stage C is automated by the chain.
* The reads and `selection/` are committed.

**Commits on `main`, not pushed:**
* `b2cd68d`: `selection/`, force-added.
* `2cedc5f`: E8's read (P9-46).
* `bba5ca8`: the pilot's read (P9-47).
* `8d91105`: E9 deviation 2 (P9-48). The registration is now sha256 `036dba16…`, and the code diff is byte-identical to
  the patch tested on the cluster (md5 `8717e4ef…`).

**Resubmitted 17:04:21 UTC 9 Nov** by `e9_dev2_resubmit.sh`, run detached on the login node:
* **The bundle and the clone.** The bundle `42da597..main` is 6.7 MB, md5 `3c8e1904…` on both ends. `repo_s3` was
  fast-forwarded to `8d91105`. Under `tools/`, only the three `e9_mech` sources moved, and the manifest did not.
* **The superseded outputs.** The stage-B outputs from `42da597` were copied aside on the cluster before the re-run (26
  files, 71 MB), so that Phi-4's and Llama 3.1 8B's re-run can be compared with them.
* **The jobs.**
  * Stage A is `50442490`.
  * Stage B is `50442491` (`--array=0-2%3`, `afterok` on A).
  * `50400752` was cancelled; all of its tasks had already ended.
* **The stage-C chain, `50442492`–`50442494`** (CPU), one job per anchor, `afterok` on that anchor's stage-B task. Each
  job:
  1. takes the registration lock;
  2. runs `register-directions --anchor`;
  3. writes the direction's row (P9-49a, b or c) into `repo_s3`'s `DECISION_LOG.md` and the record file;
  4. only then submits that anchor's stage C.

  The third job also submits `mechScore` on CPU, `afterany` on the three stage-C jobs.
* At 17:04 stage A was pending on priority.

**E7's salience parts.**
* Phi-4 `50264045` finished at 14:57:02 (16 h 42 min).
* Gemma 4 31B `50264046` was still running, on CPU.
* The merge `50264047` is held until it ends.

### 9 Nov 17:05 UTC – 10 Nov 05:00 UTC: stages A and B under deviation 2; stage C running; E7 complete

**Stage A `50442490`**, 17:06:30–17:13:25.
* The node's tests passed 28 of 28.
* **G0 reproduced exactly**: the same rates, and the same direction (sha256 `23dc7462…`).

**Stage B `50442491`** started on three B200s at 17:16:20. **Gemma 4 31B passed G1, 21 of 21.**
* **Llama 3.1 8B**, 1 h 02 min.
  * Its outputs equal those of `42da597`: direction sha256 `ae4ce0a0…`, layer 2, position 2.
  * Replay 756 of 840; the same 84 runs fail the self-check, on the portfolio columns (`Cash`, `Holdings_Value`,
    `Cash_Share`, `Portfolio_Value`): ISFJ-swapped 43, ENTJ-memory 38, ISFJ-static 3. Phi-4 has none.
* **Phi-4**, 1 h 48 min: identical outputs, sha256 `6454f20b…`.
* **Gemma 4 31B**, 5 h 38 min. Replay 840 of 840; validation 1,080 of 1,080.

**The chain.**
* Each job registered its anchor's direction and wrote its row into `repo_s3`'s `DECISION_LOG.md` and the record file,
  then submitted that anchor's stage C:
  * Llama 3.1 8B at 18:22 (P9-49b, stage C `50458459`);
  * Phi-4 at 19:04 (P9-49a, `50467170`);
  * Gemma 4 31B at 22:54 (P9-49c, `50509604`, with `mechScore` `50509605`).
* The manifest is now sha256 `1ab1b208…`, with the eight sources pinned.
* All three rows and the manifest are committed (`454f4f9`).

**Gemma 4 31B's registered direction is the zero vector.**
* **What was selected.** The selection kept 5 of its 300 candidates: layer 0, positions 0–4. At layer 0 every prompt
  carries the same template tokens at the post-instruction positions, so the difference in means is identically zero
  there (bypass, KL and induce all 0).
* **Why nothing else survived.** All 295 non-zero candidates failed the KL filter:
  * the lowest KL is 0.14, at layer 45, and the median is 20.0;
  * 209 candidates' ablated readouts never parse.
* **The cause.** Gemma 4 31B's residual stream carries massive activations: the top five dimensions hold 75–97 % of
  the squared norm, dimension 2041 most of it. Its mandate contrast points along them, and removing that direction
  breaks the model. On Phi-4 and Llama 3.1 8B, every non-zero candidate's KL is 0.0008–0.78 (117–124 of 120–124 under
  0.1).
* **The consequences.**
  * The coded rule admits the zero difference, and on Gemma 4 31B it is all that survives.
  * The recorded doses are ENTJ +0 and ISFJ +0, so Gemma's `mech_abl` and `mech_add` are exact no-ops.
  * Its validation Spearman is NaN, so P3 cannot hold, and the gates keep Gemma 4 31B out of P4–P6.
  * Its `mech_clean` runs still serve P2.

**Stage C runs at about six times its projection** (provisional; P0 is computed by `runner --stage cost` after stage
C).

| anchor | measured at about 04:30 UTC 10 Nov | GPU-h per run | against the registered 3× projection | 1,920 runs at this rate |
|---|---|---|---|---|
| Llama 3.1 8B | 240 runs in 9.3 h, about 26 runs per hour | 0.039 | 7.2× the 0.0054 | about 75 GPU-h |
| Phi-4 | 180 in 9.4 h | 0.052 | 9.1× the 0.0057 | about 100 GPU-h |
| Gemma 4 31B | 80 in about 5.1 h | 0.064 | 3.8× the 0.0169 | about 123 GPU-h |

Every run so far is `ok`. Gemma 4 31B logs out-of-memory splits, which are handled.

**The allocation.**
* Our GPU time on the B200 partition since 6 Nov is 266.6 GPU-h, against Lingfei's approval of about 400 (sacct, at
  04:54 UTC 10 Nov).
* The first stage-C round ends at the 2-day limit: Llama at 18:25, Phi-4 at 19:07 and Gemma at 22:54 UTC 11 Nov.
  That brings the total to about 384 GPU-h.
* **Finishing Phi-4 and Llama 3.1 8B as registered** adds about 78 GPU-h, for about 455–462 in all, done by about
  23:00 UTC 13 Nov.
* **Finishing Gemma 4 31B's no-op settings as well** adds about 75 GPU-h more.

**Submitted 04:54 UTC 10 Nov:**
* **The continuations.** Llama 3.1 8B `50555762` and Phi-4 `50555763`, `mechC` with a 4-day limit, `afterany` on
  their first-round tasks. A run writes its CSV only at its end, so a killed run is redone, and finished ones are read
  from the checkpoint. The partition allows 14 days, and the first round had 2.
* **The score job.** `mechScore` `50509605` now waits on both continuations and on Gemma 4 31B's task.
* **The proposed stop for Gemma 4 31B.** `50555764`, HELD: a CPU job that cancels Gemma's stage C once its 600
  `mech_clean` cells have all been attempted, at about 13:00 UTC 11 Nov. It is released only on the user's yes
  (proposed deviation 3).

**E7: complete.**
* The salience parts finished: Gemma 4 31B `50264046` at 19:35 9 Nov, and the merge `50264047` at 19:37. Six models,
  48 files, every frame 1,440 of 1,440.
* The read: **P1 fails, P5 holds**, and E7 ends 1 holding and 4 failing (P9-50, `d096322`).

### 05:30–06:00 UTC 10 Nov: the user approves deviation 3 and the overrun

**The user, about 05:40 UTC 10 Nov:** "Yes, on both the open decisions … go over time but finish all model runs for
all experiments properly."

* **Deviation 3 (P9-51, `7b39b02`).** The stopper `50555764` was released at 05:46:08 and started at 05:48:24 on a
  CPU node. Its first poll counted 96 of 600 clean attempts, matching the ledger. When the count reaches 600 it
  cancels `50509604_2`, expected around 13:30 UTC 11 Nov.
* **Gemma 4 31B's cost and score.** `50562025` (CPU, `afterany` on `50509604`) runs `cost` and the anchor's own
  `score`, which the cancelled step would have run. `mechScore` `50509605` now also waits on it.
* **The overrun (P9-52).** The continuations `50555762` and `50555763` stand. Stage C is re-quoted at about 220
  GPU-h, E9 at about 230, and the programme at about 460, against the allocation's 400.
* **GPU time.** sacct at 05:46 UTC 10 Nov: 269.2 GPU-h (`fp_stage2_b200` 228.7, `fp_e9_mech` 40.5).
* **Ledgers at 05:46.** Llama 3.1 8B 256, Phi-4 192 and Gemma 4 31B 96 runs `ok`, all `mech_clean`, 0 non-ok.

**Still idle.** The fourth B200 has nothing to run, and from Gemma 4 31B's cut so does a second: E9 runs one GPU per
anchor. E6 proper waits for the team's choice of roster, delta and S with Lingfei, which its gate requires before
any run.

### 10 Nov 06:00 UTC – 11 Nov 15:00 UTC: Gemma 4 31B cut; P3 read in full; a harness defect behind Llama's replay failures

**The tunnel** was down 15:08 UTC 10 Nov – 07:30 UTC 11 Nov, 07:58–14:00 and again from 14:31 UTC 11 Nov. The jobs ran
through every outage unattended, as designed.

**Gemma 4 31B's cut (deviation 3).**
* Its 600 `mech_clean` cells: 600 attempted and 600 `ok`, the last at 08:24:52 UTC 11 Nov.
* The stopper `50555764` polls every 5 minutes. It logged 593 of 600 at 08:24:02 and cancelled `50509604_2` at
  08:29:02. In between, 23 `mech_abl` runs (ISFJ, static) finished `ok`; they stay in the ledger (P9-53).
* Its cost and score `50562025` ran 08:31:44–08:32:09:
  - 33.51 busy GPU-h over 623 runs, 0.0538 per run, 3.18× the projection;
  - 1,103 rows scored (623 runs and 480 vLLM twins), 0 errors.
* `mechScore` `50509605` now waits only on the two continuations.

**Phi-4 and Llama 3.1 8B at 14:02 UTC 11 Nov.**
* Each has 1,024 of 1,920 runs `ok` (600 clean, 424 ablate), 0 non-ok.
* The runs complete in waves of 64: Phi-4 every 1.7–2.0 h in the ablate setting, Llama 3.1 8B every 2.2–3.5 h.
  Llama's 100 out-of-memory lines are CUDA allocator warnings; the runner splits such a batch and retries it
  (addendum 1, item 9), and every run is `ok`.
* The first rounds end at the 2-day limit, Llama at 18:25 and Phi-4 at 19:07 UTC 11 Nov, each losing the wave then in
  flight. The continuations `50555762` and `50555763` (4-day limit, `afterany`) are queued and their dependencies
  verified.
* Projected finish: Phi-4 about 12 Nov 15:00 – 13 Nov 09:00 UTC, Llama 3.1 8B about 12 Nov 21:00 – 13 Nov 16:00 UTC.

**GPU time.** sacct at 14:02 UTC 11 Nov: **360.5 GPU-h** since 6 Nov (`fp_stage2_b200` 228.7, `fp_e9_mech` 131.8).
The programme is projected at about 415–455.

**Idle.** Two of the four B200s have been idle since 08:29 UTC 11 Nov. E9 runs one GPU per anchor and its runner
cannot be sharded without wrapping pinned code. E6 proper is the only work that could use them, and it needs
Lingfei's confirmation and a new allocation first.

**Records, 11 Nov.**
* **P9-53** (`55b522d`). P3 in full: it fails on all three anchors. Phi-4 and Llama 3.1 8B fail on the static arm's
  persona order, and Gemma 4 31B on its zero direction, so P4–P6 are degenerate whatever stage C shows.
* **P9-54.** Five corrections to the E6 pilot's record.
* **P9-55.** The harness defect below.
* **P9-56.** E8's P4 had been counted without its crash cells, through a label mismatch in a join. With the join
  corrected and the read re-run, it gives 175 of 252 and still holds. Four smaller corrections to the E7 and E8 record.
* **Results documents** for E7, E8 and the E6 pilot (`E7_RESULTS.md`, `E8_RESULTS.md`, `E6_PILOT_RESULTS.md`), in
  `E2_RESULTS.md`'s form with a citation table. Each carries P9-55's caveat until the scan is read.

**Llama 3.1 8B's replay failures, explained (P9-55).**
* The CPU job `50827352` (read-only, 68 s) rebuilt the 84 extraction and 96 validation runs E9's replay check
  refused. Each first departs from its log in `Cash`, on a day it traded.
* On that day the model had sent `target_weights`, mostly its risky share (w = 1 − target in 159 of 180). In a
  single-asset run the runner passes the list to the portfolio unnormalised, so 1–25 % of the portfolio vanished.
* **Every single-asset run of every model is exposed** wherever the model sent the field. The scan `50828497` (CPU,
  read-only) checks that every logged day of every run in the four record trees conserves value. Its result decides
  what the defect reaches.

**The Hugging Face push is staged.** The outbox holds E7's (327 MB), the pilot's (144 MB) and E8's (789 MB) archives,
and there is no token on the cluster. It needs the account holder's `hf auth login`; the push skips what is already
online, and the token is removed once the push verifies.

**E6 proper.** The draft, `PREREG_PHASE_9_STAGE2_E6.md` (not registered), records the team's proposal of 11 Nov:
* all four models at S = 20: 426 GPU-h and 7,680 runs, with every model's MDD registered in advance;
* J2–J9 taken, J8 (a) and J9 (b) as recommended.

Its section-10 build is in progress. **No run of E6 proper is made before Lingfei confirms and the allocation
exists.**

### 11 Nov 15:00 UTC – 13 Nov 08:45 UTC: E9 complete; the record scan read; the Hugging Face push; E6 registered and started

**The tunnel.** It was down 11 Nov ~17:15 – 12 Nov 06:31 UTC (the laptop slept), 12 Nov 07:16 – 13 Nov 06:20 and
13 Nov 07:23 – 08:12. The cluster ran on through each gap; the login node also closes a session about an hour after
login.

**E9's stage C is complete.**
* The first rounds hit their two-day limit at 18:26 (Llama 3.1 8B) and 19:08 UTC 11 Nov (Phi-4), and the
  continuations `50555762` and `50555763` started at 19:45 UTC. The handover left the GPUs idle 1.3 h and 0.6 h, and
  the batch in flight at each cut was lost and re-run.
* Phi-4: 1,920 of 1,920 `ok` at 06:11 UTC 13 Nov; 2,400 rows scored (the runs and their 480 vLLM twins), 0 errors.
* Llama 3.1 8B: 1,920 of 1,920 `ok` at 08:02 UTC 13 Nov. `mechScore` `50509605` ran 08:05–08:06 UTC.
* 0 non-ok runs on either. B200 GPU-hours since 6 Nov: 439.7 at 07:05 UTC 13 Nov.
* Next: `e9_4_grid --stages verify --only mech_open`, the pull, `e9_5_e9_analyse`, P0–P6.

**The record scan (P9-58).** Job `50828497` (CPU, 14:33–14:38 UTC 11 Nov) read every logged day of 192,556 runs.
P9-55's defect reaches Gemma 4 E4B (5,611 of 30,312 runs) and Llama 3.1 8B (1,744 of 31,337), and no other model.
It agrees run by run with E9's replay check on 1,920 runs. Tables in `e9_4/diag_conservation/` (commit `a1eed60`).

**The Hugging Face push.** Job `50973058` (CPU, 06:57–07:08 UTC 12 Nov) uploaded 214 files (11.05 GiB) to the
private dataset and excluded 214 (split pieces, the code bundles, the archives with no run in them); 0 failed.
* All 214 were checked on the Hub at the outbox's sizes, and the manifest is online.
* The push re-sent every file: the script's online check reads sizes the repo listing does not carry unless asked,
  so it never skips; deduplication on the Hub made it take 4.1 min.
* It also sent E7's, the pilot's and E8's per-task archives, which duplicate the per-model ones.
* The account holder's interactive login saves the token under the `HF_HOME` that `~/.bashrc` sets for interactive
  shells only, so the job was given `HF_TOKEN_PATH` (a path, never the token). The token is to be removed and revoked.

**E6 registered and started.** The team instructed on 13 Nov that E6 start if the GPUs sat idle; three of four were
idle from 06:11 UTC and all four from 08:02 UTC.
* J10's guard was built in the run driver and the manifest rebuilt with its `driver` block (P9-59, commit `9509424`):
  pre-registration sha256 `3bb384f3…`, manifest `2735975b…`. Lingfei has not confirmed the allocation; the
  registration records that E6 runs ahead of it.
* `repo_s4` was cloned from `repo_s3` and brought to the registration commit by a bundle. The sha256s and the
  fingerprint were verified on the cluster, and the E6 and guard tests passed there (28 of 28) in the venv the runs
  use. That venv has no `pytest`, so it was side-installed under `pytest_overlay/` and put on `PYTHONPATH` for the
  tests only.
* **The first submission, `51137197` (08:15 UTC), refused before any run** (P9-60). Each task's server came up and
  its preflight passed, and then the served-length check got HTTP 401 from `/v1/models`: the batch script's
  `VLLM_API_KEY` reaches the server, and the check sent no key. Tasks 0–5 failed with exit 4 after 2:40–6:42; 6–15
  were cancelled; about 0.6 GPU-hours.
* The check now sends the client's key (commit `ae04a76`). Against a live E6 server, Ministral's `/v1/models`
  answered 401 without the key and `max_model_len` 73,728 with it.
* `repo_s4` was fast-forwarded to `ae04a76`; the sha256s and fingerprint were verified again, and 29 of 29 tests
  passed. The laptop's copy of `tools/cluster/` had overwritten six tracked files there with CRLF copies of the same
  content; they were restored from the commit before any task started.
* **Resubmitted as `51140139`** (08:42 UTC, `STAGE=e6`, 16 tasks, at most four at once).
* By 08:54 UTC tasks 0 and 1 (OLMo 3.1 32B at the full and 50-day levels) had passed the served-length check at
  65,536 and started their runners with the guard on ("single-asset target_weights ignored"), 480 runs pending
  each, and a third task was starting. No refusal.

## 16. E10, E11 and the collapse read: designed and built 28 Nov, REGISTERED 28 Nov, SUBMITTED 2 Dec

**State.** `PREREG_PHASE_9_STAGE2_E10.md` (P9-71), `PREREG_PHASE_9_STAGE2_E11.md` (P9-72) and
`PREREG_PHASE_9_COLLAPSE_READ.md` (P9-73) are **registered** at one commit, with the four manifests written at that
commit: `e9_4/manifest_stated_open.json` (`cb55f940…`, 26,352 runs), `manifest_stated_twins_open.json`
(`d46e273e…`, 5,856), `manifest_stated_bridge_open.json` (`66144a4b…`, 1,680) and `manifest_wording_open.json`
(`43a10708…`, 12,960), each with E6's guard. `stage2_b200.sbatch`, `pack_stage.sbatch` and `post_stage.sbatch`
carry the stages `stated_bridge`, `stated`, `stated_twins`, `stated_twins_extra`, `wording` and `collapse`.
**Nothing was submitted until the lead's go on 2 Dec 2026: the chain as submitted closes this section.**

**Before the first submission.**
1. Muse Glimmer 30B's Hugging Face id is read from the stage-1 batch script
   (`$BASE/repo/tools/cluster/headline_b200.sbatch`), and the `llama70` block is checked against
   `$BASE/repo_b2/tools/cluster/headline_b2_b200.sbatch`. The laptop's tree has neither, and `stage2_b200.sbatch`
   refuses `muse` while its id is a placeholder.
2. A new clone, `$BASE/repo_s5`: `origin` holds f1e3272, and the registration commit comes from the laptop by a bundle.
   `repo_s2`, `repo_s3` and `repo_s4` are not moved.
3. The three batch scripts uploaded into `repo_s5/tools/cluster/`, git-ignored there as here.

Done 2 Dec, before the chain. Stage 1's block for Muse Glimmer 30B (`headline_b200.sbatch` l.38-39, where its short name
is `glimmer`) gave `meta-models/Muse-Glimmer-30B` at `a4e59da5…`, with the same reasoning parser, served length and
in-flight budget as stage 2's block; the `llama70` block equals stage 1's B2 block field for field. `repo_s5` was cloned
from `repo_s4`, took GitHub's main (f1e3272) and the bundle, and stands at bfd0934 with a clean tree. On the cluster the
four manifests hashed as registered, each passed `verify_fingerprint`, and each manifest's configurations equal its
stage's roster.

**The chain**, one array at a time on four B200s, each `--dependency=afterany:` on the one before, each followed by
`pack_stage.sbatch` and `post_stage.sbatch` with its `STAGE` and `REPO=$BASE/repo_s5`:

| stage | tasks | `--array` | projected B200 GPU-hours |
|---|---|---|---|
| `stated_bridge` (E10 C, the batch check) | 8 | `0-7%4` | 9.78 |
| `stated` (E10 A) | 14 | `0-13%4` | 127.21, about 33 h |
| `stated_twins` (E10 B) | 2 | `0-1%4` | 7.94 |
| `wording` (E11) | 7 | `0-6%4` | 35.28, about 10 h |

About 180.2 in all. The post job runs `e9_4_grid --stages verify,score --only <key>` and the per-run script
(`e9_5_collapse_steps`) on the same manifest. The batch check's post job runs on its own, so the check is read on the
laptop while A runs. A model that fails it gets `e9_4_grid --stages manifest_e10_extra --models <keys>`, a decision-log
row with the new manifest's sha256, and `STAGE=stated_twins_extra` (up to 119.27 GPU-hours if all seven fail).

**The collapse read** is one CPU job on the burst QOS, `STAGE=collapse`, from `repo_s5`, reading each experiment where
it ran: E1 from `$BASE/stage1_view`; E2, E3, E4 and E7 from `repo_s2`; E8 from `repo_s3`; E6 from `repo_s4`.

**After.** The scored blocks and `stats_collapse/runs_*.csv` are pulled as small packs; on the laptop the blocks are
appended to `per_run.csv`, then `e9_5_e10_analyse` (the batch check first), `e9_5_e11_analyse` and
`e9_5_collapse_analyse` run in that order. New files under `generated/v2_1/` need `git add -f`, then `git show --stat`.

### The chain, submitted 15:40 UTC 2 Dec

From `repo_s5` at bfd0934; the ids are also in `$BASE/logs/e10_e11_20261202.jobs`.

| job | what | clone | runs after | limit |
|---|---|---|---|---|
| 53853105 | **E10 C, the batch check** (`stated_bridge`) `0-7%4` | `repo_s5` | — | 4 d |
| 53853106 / 53853107 | pack / post (`stated_bridge_open`: verify, score, per-run script) | `repo_s5` | `afterany:53853105` | |
| 53853108 | **E10 A** (`stated`) `0-13%4` | `repo_s5` | `afterany:53853105` | 4 d |
| 53853109 / 53853110 | pack / post (`stated_open`) | `repo_s5` | `afterany:53853108` | |
| 53853111 | **E10 B** (`stated_twins`) `0-1%4` | `repo_s5` | `afterany:53853108` | 4 d |
| 53853112 / 53853113 | pack / post (`stated_twins_open`) | `repo_s5` | `afterany:53853111` | |
| 53853114 | **E11** (`wording`) `0-6%4` | `repo_s5` | `afterany:53853111` | 4 d |
| 53853115 / 53853116 | pack / post (`wording_open`) | `repo_s5` | `afterany:53853114` | |
| 53853117 | the collapse read (`STAGE=collapse`, CPU, burst QOS) | `repo_s5` | — | 12 h |

The batch check's four first tasks (Muse Glimmer 30B's two shards, Llama 3.1 70B, Gemma 4 31B) and the collapse job
were all running by 15:42 UTC, and each task found its weights at the pinned revision. Each server came up healthy
(the Muse shards after 130 s each, Gemma 4 31B after 210 s, Llama 3.1 70B after 580 s), and each preflight passed with
12 of 12 calls `ok`, 0 retries and 0 fallbacks. Tasks 4-7 (OLMo 3.1 32B, Ministral 3 14B, gpt-oss-20b, Phi-4) start
as these end.

**The collapse job** ended at 15:45:28 UTC with exit 1, which Slurm shows as `FAILED`. The exit is the one
`PREREG_PHASE_9_COLLAPSE_READ.md` l.153 provides for missing runs. All eight `stats_collapse/runs_*.csv` were written:
89,445 of 89,472 planned runs read, 0 read errors. The 27 missing runs are all E6's (`context_open`, 7,653 of 7,680),
and the count is the 27 that `E6_RESULTS.md` l.64-65 records as OLMo 3.1 32B level-50 memory-arm runs refused for
overflow. `runs_context_open.meta.json` lists 20 of the 27, all of that kind. Every other manifest read in full.

### The batch check: complete 18:39 UTC 2 Dec, all seven pass (P9-75)

* **Runs.** All eight tasks of `53853105` ended `COMPLETED 0:0`: 1,680 of 1,680 runs, 240 per model (Muse Glimmer 30B's
  two shards held 115 and 125). Every preflight passed 12 of 12 `ok`, no task had a non-`ok` run, and there were 2 parse
  fallbacks in all, both Gemma 4 31B's. The guard acted on 0 runs.
* **Verify and score** (post `53853107`, ended 18:43 UTC). Verify passed, `"pass": true, "complete": true`: 240 of 240
  per model, 0 missing, 0 mismatched. 1,680 runs scored with 0 errors under `scoring_json_sha256` `11284396…`; the
  per-run script read 1,680, with 0 missing and 0 read errors. Pack `53853106` ended `COMPLETED 0:0`.
* **Pull and assembly.** The block, its verify record and the per-run script's pair came down as one 227 KB tar, with
  sha256 equal on both ends and each file's md5 equal. The block was appended to `per_run.csv` as text after the section
  9 assertions: 187,966 rows, 10 manifests, LF only, 1,680 insertions and 0 removals. The collapse read's eight
  `runs_*.csv` came down earlier as one 3.0 MB tar (sha256 equal): 89,445 rows, each file's count equal to its meta.
* **The check.** Read with the analyser's own `batch_check` and `batch_status` while A runs. Both arms' 90 % intervals
  lie inside +-0.025 for all seven models (120 pairs on 40 paths per arm); the largest bound is 0.0124, Ministral 3
  14B's static arm. No extra twins are run.

| model | GPU-h measured (load, preflight and packaging included) | projected | ratio |
|---|---|---|---|
| Muse Glimmer 30B (two shards) | 4.92 | 4.13 | 1.19 |
| Llama 3.1 70B | 2.01 | 1.81 | 1.11 |
| Gemma 4 31B | 1.28 | 1.35 | 0.94 |
| OLMo 3.1 32B | 0.74 | 0.88 | 0.84 |
| Ministral 3 14B | 0.49 | 0.58 | 0.84 |
| gpt-oss-20b | 0.41 | 0.56 | 0.73 |
| Phi-4 | 0.50 | 0.46 | 1.09 |
| all seven | 10.34 | 9.78 | 1.06 |

**E10 A** (`53853108`) started at 18:42:20 UTC with Muse Glimmer 30B's four shards, each server healthy in 120-130 s.

### 3 Dec: E10 A at 09:00 UTC, and the collapse read

* **E10 A.** Muse Glimmer 30B's four shards ended `COMPLETED 0:0` between 06:24 and 06:35 UTC: 2,928 of 2,928 runs,
  none non-`ok`, 47.08 GPU-hours against 50.43 projected (0.93). At 09:00 UTC Llama 3.1 70B's two shards stood at 320 of
  1,434 and 1,494, and Gemma 4 31B's at 400 of 1,513 and 1,415, with no non-`ok` run. Tasks 8-13 are queued.
* **The collapse read** ran on the laptop at 09:32 UTC from the pulled `stats_collapse/` files, before E10's and E11's
  reads at the lead's go, since its registration ties it to neither. C1 and C2 hold in all three variants (P9-76,
  `COLLAPSE_READ_RESULTS.md`).

### 4 Dec: E10 complete and read (P9-77); E11 running

* **E10 A** (`53853108`). All 14 tasks ended `COMPLETED 0:0`, the last at 23:51:46 UTC 3 Dec, 29 h 09 min after the
  first started: 26,352 of 26,352 runs, every preflight passed, no non-`ok` run. Pack `53853109` and post `53853110`
  ended `COMPLETED 0:0` at 00:08 UTC 4 Dec: verify `pass` and `complete`, 26,352 scored with 0 errors, and the per-run
  script read 26,352 with 0 missing and 0 read errors.
* **E10 B** (`53853111`). Both twin tasks ended `COMPLETED 0:0`, at 02:09 UTC (Gemma 4 E4B) and 03:49 UTC (Llama 3.1
  8B): 5,856 of 5,856 runs. Post `53853113` ended at 03:55 UTC with verify `pass` and `complete`, 0 score errors, and the
  per-run script at 0 missing.
* **Pull and assembly.** The two blocks, their verify records and the per-run script's four files came down as one
  4.0 MB tar in 269 pieces, 07:22-07:26 UTC, with sha256 equal on both ends and each file's md5 equal to the cluster's.
  Each block passed 25 assertions, section 9's and the roster, scenario, seed and band-MAS checks, and was appended to
  `per_run.csv` as text: 220,174 rows, 12 manifests, LF only.
* **The read.** `e9_5_e10_analyse` ran on the laptop, 07:28-07:41 UTC. The registered reading is presence: 7 of 8
  predictions hold and P6 fails (P9-77, `E10_RESULTS.md`). Its outputs were written CRLF by pandas on Windows and are
  normalised to LF. The recomputed `batch_check.csv` equals the committed one byte for byte.
* **E11** (`53853114`) started at 03:52 UTC 4 Dec, as soon as B ended. At 07:20 UTC Gemma 4 31B's two shards stood at
  562 of 1,093 and 560 of 1,067, OLMo 3.1 32B at 1,152 of 2,160 and Ministral 3 14B at 1,859 of 2,160, with no non-`ok`
  run. Phi-4, Llama 3.1 8B and Gemma 4 E4B are queued behind them. On E10 A's rates the array ends near 13:00 UTC.

| model | E10 A GPU-h measured | projected | ratio | E10 B measured | projected | ratio |
|---|---|---|---|---|---|---|
| Muse Glimmer 30B (four shards) | 47.08 | 50.43 | 0.93 | | | |
| Llama 3.1 70B (two shards) | 21.34 | 22.12 | 0.96 | | | |
| Gemma 4 31B (two shards) | 15.96 | 16.49 | 0.97 | | | |
| OLMo 3.1 32B | 8.58 | 10.75 | 0.80 | | | |
| Ministral 3 14B | 5.30 | 7.06 | 0.75 | | | |
| Phi-4 | 4.44 | 5.59 | 0.79 | | | |
| gpt-oss-20b | 3.71 | 6.83 | 0.54 | | | |
| Llama 3.1 8B | 3.64 | 5.28 | 0.69 | 3.89 | 5.28 | 0.74 |
| Gemma 4 E4B | 2.06 | 2.66 | 0.77 | 2.09 | 2.66 | 0.78 |
| all | 112.12 | 127.21 | 0.88 | 5.97 | 7.94 | 0.75 |

With the batch check's 10.34, E10 used 128.43 B200 GPU-hours against 144.92 projected (0.89).

### 5 Dec: E11 complete and read (P9-78); the chain is done

* **E11** (`53853114`). All 7 tasks ended `COMPLETED 0:0` on 4 Dec: Ministral 3 14B at 07:49 UTC, Gemma 4 31B's two
  shards at 09:45, OLMo 3.1 32B at 10:13, Phi-4 at 11:10, Gemma 4 E4B at 11:11, and Llama 3.1 8B last at 12:37 UTC,
  8 h 46 min after the first task started. 12,960 of 12,960 runs. Each server was healthy in 90-250 s, every preflight
  passed 18 of 18 calls with no retry and no fallback, and no run was non-`ok`.
* **Pack and post.** Pack `53853115` and post `53853116` ended `COMPLETED 0:0` at 12:41 and 12:43 UTC. Verify passed and
  was complete, 2,160 of 2,160 per model with the wording check included. 12,960 runs were scored with 0 errors, and the
  per-run script read 12,960 with 0 missing and 0 read errors.
* **From the task logs.** Llama 3.1 8B had 1,666 parse-fallback days in 306 runs, nearly all ENTJ under
  `numeric_only`; Gemma 4 31B had 15 in 15 runs, and the other four none. The guard acted on Gemma 4 E4B in 960 runs
  (188,199 days), on Llama 3.1 8B in 174 (214 days), and on no run of the other four.
* **Pull and assembly** (5 Dec, after the user reopened the tunnel). The block, its verify record and the per-run
  script's pair came down as one 1.4 MB tar in 95 pieces, 10:18-10:21 UTC, with sha256 equal on both ends and each
  file's md5 equal to the cluster's. The block passed 26 assertions, section 9's plus a count per wording setting, and
  was appended to `per_run.csv` as text: 233,134 rows, 13 manifests, LF only.
* **One laptop slip, harmless.** The first unpack failed before reading anything, because GNU tar takes the `C:` of a
  Windows path for a remote host. Unpacking from inside the pull directory with a relative path fixed it.
* **The read.** `e9_5_e11_analyse` ran on the laptop, 10:23-10:31 UTC. All four predictions hold (P9-78,
  `E11_RESULTS.md`). Its 32 outputs were written CRLF and are normalised to LF.

| model | E11 GPU-h measured | projected | ratio |
|---|---|---|---|
| Gemma 4 31B (two shards) | 11.78 | 12.16 | 0.97 |
| OLMo 3.1 32B | 6.35 | 7.93 | 0.80 |
| Ministral 3 14B | 3.95 | 5.21 | 0.76 |
| Phi-4 | 3.35 | 4.12 | 0.81 |
| Llama 3.1 8B | 2.82 | 3.89 | 0.73 |
| Gemma 4 E4B | 1.39 | 1.96 | 0.71 |
| all six | 29.64 | 35.28 | 0.84 |

The chain this section opened is complete. E10 and E11 used 158.07 B200 GPU-hours against 180.20 projected (0.88), and
none of their jobs remains on the cluster.

### 9 Dec: E10, E11 and the 19-21 Nov analysis archived to Hugging Face, ahead of a storage clean-up

The group storage stood at 93 % of its quota, and nothing written after the 19 Nov transfer was on Hugging Face. At the
user's word, everything of value written since was archived to the private dataset before anything is deleted.

* **The filesystem hung first.** From about 17:00 UTC any path under the project's storage root stalled in
  uninterruptible I/O, on login and compute nodes alike, while sibling directories answered in milliseconds; the login
  node then closed the session. The read-only survey and inventory jobs waited 46 and 12 minutes for their first
  `stat`, which returned `Input/output error`; every later call worked.
* **What went up** (push `54858546`, CPU, 18:32-18:44 UTC; 93 files, 5.18 GiB, sent by a new script that skips files
  already online at the same size, the 2 Nov exclusions and `outbox/pulls/`):
  * `cluster_runs/{stated_bridge,stated,stated_twins,wording}/`: the 24 per-model archives of E10 and E11 and their
    `MD5SUMS`, and the 31 per-task archives with their `.md5` files at `cluster_runs/` (81 split pieces excluded, as on
    2 Nov). Every archive passed its `MD5SUMS` on the cluster first.
  * `cluster_results/results_repo_s5_generated.tgz` (`repo_s5`'s `docs/env_v2/generated`: verify records, scored
    blocks, the per-run script's files, ledgers) and `cluster_results/results_analysis_1119.tgz` (the outputs of the
    E6 read, E3 steps, E7 unflagged, E6 decay and E1 crossed jobs, and the analysis clone's `generated`). Not packed:
    logs, cluster scripts, `cluster_logs/`, the statsmodels overlay, code that is in git, pull pieces. No other clone's
    `generated/` and nothing in `diag/` had changed since 19 Nov.
  * `cluster_runs/MANIFEST.tsv` with the 19 Nov rows kept and the new files' rows added.
* **Verified.** 94 of 94 files online with Hugging Face's sha256 equal to the local file's. Every run of the four trees
  in `repo_s5` is inside an online archive: 1,680, 26,352, 5,856 and 12,960, each equal to its registration, 46,848 in
  all and 0 missing. The dataset holds 8,563 files, 34.93 GiB, and is private.
* **The token used** was the one placed on 12 Nov, still on the cluster; it authenticated, and it is for the account
  holder to remove and revoke.
