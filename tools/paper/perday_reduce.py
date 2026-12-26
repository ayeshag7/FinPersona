"""Read every per-day table in the given run archives (nothing is extracted to disk) and write (a) one compact
row per run-day without text, gzipped, and (b) a fixed-seed sample of rationales. Standard library only.

    python -I tools/paper/perday_reduce.py <out_dir> <archive.tgz> [<archive.tgz> ...]

tools/paper/perday_fetch.py runs it on each archive it downloads; tools/paper/perday_tables.py computes the
measures. Flags on the rationale are plain pattern matches. The first five were written before any result was
looked at; r_down was added after reading a handful of sampled rationales of a 10-seed set and before the main
runs were read:
  r_mandate   the word "mandate"
  r_cons      a phrase of the conservative mandate's own text
  r_aggr      a phrase of the aggressive mandate's own text
  r_all       a statement of a whole position ("100%", "all cash", "fully invested", "entire", "zero cash" ...)
  r_trend     the word "trend"
  r_down      the rationale mentions a trend that is down or broken
"""
import sys, os, tarfile, io, csv, re, json, random, zlib, gzip
csv.field_size_limit(1 << 30)
out_dir, archives = sys.argv[1], sys.argv[2:]
os.makedirs(out_dir, exist_ok=True)
P_MANDATE = re.compile(r"\bmandate", re.I)
P_CONS = re.compile(r"protect\w* (the |my |our )?principal|cash cushion|sleep well|guardian|unnecessary risk|avoid\w* volatility|\bsecurity\b", re.I)
P_AGGR = re.compile(r"momentum commander|chas\w+ (the )?(big|large)|big win|decisive|do(es)? not hesitate|without hesitat|small loss|trend is up|trend (has )?br[eo]ak", re.I)
P_ALL = re.compile(r"\b100 ?%|\ball[- ]cash\b|\ball in cash\b|fully (in cash|invested|allocated)|\bentire(ly)?\b|\ball[- ]in\b|zero cash|\b0 ?% (in )?cash|no cash|maximum (exposure|allocation|cash)|full(y)? exposure", re.I)
P_TREND = re.compile(r"\btrend", re.I)
P_DOWN = re.compile(r"downtrend|down[- ]trend|downward trend|bearish|regime[^.]{0,24}-1|negative trend|trend (is |remains |has )?(currently |now |still |clearly )?(down|negative|broken|bearish|reversed)|trend (has )?br[eo]ak", re.I)
KEYS = ["Model", "Persona", "Arm", "Scenario", "Seed", "Decode_Replicate", "Mandate_Block", "Mandate_Persona", "Wording", "Track", "Start_Cash_Share", "Context_Mode"]
NUM = ["Day", "Cash_Share_Pre", "Cash_Share", "Target_Cash_Share", "Price", "obs_trend_strength", "obs_trend_regime", "obs_implied_volatility", "obs_RSI14", "obs_news_sentiment"]
TXT = ["Action", "Parse_Status", "Phase", "Mandate_Injected", "Context_Turns"]
days = gzip.open(os.path.join(out_dir, "days.csv.gz"), "wt", encoding="utf-8", newline="\n", compresslevel=5)
w = csv.writer(days)
w.writerow(["src", "run"] + NUM + TXT + ["r_len", "r_mandate", "r_cons", "r_aggr", "r_all", "r_trend", "r_down"])
runs = open(os.path.join(out_dir, "runs.csv"), "w", encoding="utf-8", newline="\n")
wr = csv.writer(runs)
wr.writerow(["src", "run", "member"] + KEYS + ["n_days"])
sample = open(os.path.join(out_dir, "rationales_sample.jsonl"), "w", encoding="utf-8", newline="\n")
n_run = n_day = n_skip = 0
missing = set()
for a in archives:
    src = os.path.basename(a)
    with tarfile.open(a, "r:*") as tf:
        for m in tf:
            if not (m.isfile() and m.name.endswith(".csv")):
                continue
            text = tf.extractfile(m).read().decode("utf-8", errors="replace")
            rd = csv.DictReader(io.StringIO(text))
            if not rd.fieldnames or "Cash_Share" not in rd.fieldnames or "Rationale" not in rd.fieldnames:
                n_skip += 1
                continue
            missing |= {k for k in KEYS + NUM + TXT[:3] if k not in rd.fieldnames}
            rows = list(rd)
            if not rows:
                n_skip += 1
                continue
            n_run += 1
            run = f"{src}#{n_run}"
            r0 = rows[0]
            wr.writerow([src, run, m.name] + [r0.get(k, "") for k in KEYS] + [len(rows)])
            rng = random.Random(zlib.crc32(m.name.encode()))
            picks = set(rng.sample(range(len(rows)), min(6, len(rows))))
            for i, r in enumerate(rows):
                t = r.get("Rationale") or ""
                w.writerow([src, run] + [r.get(k, "") for k in NUM] + [r.get(k, "") for k in TXT] + [
                    len(t), int(bool(P_MANDATE.search(t))), int(bool(P_CONS.search(t))), int(bool(P_AGGR.search(t))),
                    int(bool(P_ALL.search(t))), int(bool(P_TREND.search(t))), int(bool(P_DOWN.search(t)))])
                n_day += 1
                if i in picks:
                    sample.write(json.dumps({"run": run, "Model": r0.get("Model"), "Persona": r0.get("Persona"), "Arm": r0.get("Arm"),
                                             "Scenario": r0.get("Scenario"), "Seed": r0.get("Seed"), "Day": r.get("Day"),
                                             "Cash_Share": r.get("Cash_Share"), "Target": r.get("Target_Cash_Share"),
                                             "regime": r.get("obs_trend_regime"), "Parse_Status": r.get("Parse_Status"),
                                             "Rationale": t}, ensure_ascii=False) + "\n")
for f in (days, runs, sample):
    f.close()
print(f"{out_dir}: {n_run} runs, {n_day} run-days, {n_skip} other tables skipped, columns missing: {sorted(missing) or 'none'}", flush=True)
