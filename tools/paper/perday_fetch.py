"""Fetch run archives from the off-site backup and reduce each to a compact per-day table.

    python tools/paper/perday_fetch.py <out folder> <frame name> <archive path in the backup> [...]

    python tools/paper/perday_fetch.py D:/perday frame_none_daily cluster_runs/headline_vllm_<model>_<job>_<n>.tgz ...
    python tools/paper/perday_tables.py D:/perday

Each run's daily record (200 rows, with the day's cash share, the stated target, the rationale and the fields the
prompt showed) is in the run archives of the private backup (tools/hf_backup.py names the repository), not in this
repository. For each archive this script downloads it into a folder of its own under <out>/_archives, runs
perday_reduce.py on it with `python -I` (standard library only: a downloaded archive is read, never extracted or
executed), and deletes the archive. Three archives at a time. The reduced tables land in
<out>/<frame name>/<archive name>/, which perday_tables.py reads; the frame names it knows are frame_none_daily
(the daily-block experiment's two arms, with the second run for the two models that have one), frame_once_both
(the placement experiment) and frame_wording (the wording experiment, which holds the numeric target).

The paper's day-level numbers were built on 27 December 2026 from nine archives of the daily-block experiment
(seven first runs and the two second runs), nine of the placement experiment and six of the wording experiment.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))


def repo_id() -> str:
    from hf_backup import HF_REPO          # the one place that names the backup
    return HF_REPO


def one(out: str, frame: str, name: str):
    from huggingface_hub import hf_hub_download
    tag = os.path.basename(name).replace(".tgz", "")
    red = os.path.join(out, frame, tag)
    if os.path.exists(os.path.join(red, "runs.csv")) and os.path.exists(os.path.join(red, "days.csv.gz")):
        return tag, "already reduced"
    dest = os.path.join(out, "_archives", frame, tag)
    os.makedirs(dest, exist_ok=True)
    t = time.time()
    local = hf_hub_download(repo_id(), name, repo_type="dataset", local_dir=dest)
    got = f"{os.path.getsize(local) / 2**20:.0f} MiB in {time.time() - t:.0f} s"
    p = subprocess.run([sys.executable, "-I", os.path.join(HERE, "perday_reduce.py"), red, local], capture_output=True, text=True)
    shutil.rmtree(dest, ignore_errors=True)
    if p.returncode != 0:
        return tag, "REDUCE FAILED: " + p.stderr.strip()[-400:]
    return tag, got + "; " + p.stdout.strip()[-160:]


def main() -> int:
    if len(sys.argv) < 4:
        print(__doc__)
        return 2
    out, frame, names = sys.argv[1], sys.argv[2], sys.argv[3:]
    bad = 0
    with ThreadPoolExecutor(3) as ex:
        for tag, note in ex.map(lambda n: one(out, frame, n), names):
            print(f"{tag}: {note}", flush=True)
            bad += "FAILED" in note
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
