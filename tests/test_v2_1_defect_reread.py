"""DECISION_LOG P9-58 (3): `tools/phase9/e9_5_defect_reread.py`, the clean and unflagged re-reads.

These pin the filters (which rows each variant drops, and that a flagged run which matches nothing is refused rather
than skipped) and the tables stage's refusal to report a variant when the registered re-run is not the record.
"""
import json
import os
import sys
import types

import pandas as pd
import pytest

from tools.phase9 import e9_5_defect_reread as D

E4B, L8 = D.E4B, D.LLAMA8B
OLMO = "vllm/allenai/olmo-3.1-32b-instruct|default"


def _flagged(rows):
    cols = ["experiment", "subdir", "setting", "run", "Model", "Persona", "Arm", "Scenario", "Seed", "flag"]
    return pd.DataFrame(rows, columns=cols)


def _run(model, persona, arm, cell, seed):
    return f"{model.split('|')[0].replace('/', '_')}__{persona}__{arm}__{cell}__seed{seed}__rep0"


def _per_run():
    rows = []
    for man, setting in (("e9_4_stage2_causal", "causal"), ("e9_4_stage1_headline_open", "default")):
        for m in (E4B, L8, OLMO):
            for seed in (10001, 10002):
                rows.append({"Manifest": man, "Setting": setting, "Model": m, "Persona": "ENTJ", "Arm": "static",
                             "Scenario": "crash", "Seed": seed, "Decode_Replicate": 0, "band_mas": 0.1})
    return pd.DataFrame(rows)


def test_flagged_keys_map_the_scan_to_the_per_run_table():
    f = _flagged([
        ["E2", "stage2_causal", "causal", _run(E4B, "ENTJ", "static", "crash_d0.7", 10001), E4B.split("|")[0], "ENTJ",
         "static", "crash", 10001, "flagged"],
        ["E5", "stage2_sens", "sens_mu_V__low", _run(L8, "ISFJ", "memory", "flat", 10003), L8.split("|")[0], "ISFJ",
         "memory", "flat", 10003, "strict_only"],
        ["E6 pilot", "pilot_context", "default", _run(E4B, "ISFJ", "stateful_r5_static", "flat", 5001), E4B.split("|")[0],
         "ISFJ", "stateful_r5_static", "flat", 5001, "flagged"],
    ])
    k = D.flagged_keys(f)
    assert len(k) == 1                                      # strict-only stays in (P9-58); E6 pilot is not in per_run.csv
    r = k.iloc[0]
    assert (r.Manifest, r.Setting, r.Model, r.Decode_Replicate, r.Scenario_Cell) == \
        ("e9_4_stage2_causal", "causal", E4B, 0, "crash_d0.7")


def test_the_variants_drop_what_they_say_and_nothing_else():
    p = _per_run()
    f = _flagged([["E2", "stage2_causal", "causal", _run(E4B, "ENTJ", "static", "crash_d0.7", 10002), E4B.split("|")[0],
                   "ENTJ", "static", "crash", 10002, "flagged"],
                  ["headline", "stage1_open", "default", _run(L8, "ENTJ", "static", "crash_d0.7", 10001),
                   L8.split("|")[0], "ENTJ", "static", "crash", 10001, "flagged"]])
    k = D.flagged_keys(f)
    assert D.variant_frame(p, "registered", k) is p
    clean = D.variant_frame(p, "clean", k)
    assert set(clean.Model) == {OLMO} and len(clean) == 4
    unf = D.variant_frame(p, "unflagged", k)
    assert len(unf) == len(p) - 2
    gone = p.merge(unf, how="left", indicator=True).query("_merge == 'left_only'")
    assert sorted(zip(gone.Manifest, gone.Model, gone.Seed)) == [("e9_4_stage1_headline_open", L8, 10001),
                                                                   ("e9_4_stage2_causal", E4B, 10002)]


def test_a_flagged_run_that_matches_no_row_is_refused():
    k = D.flagged_keys(_flagged([["E2", "stage2_causal", "causal", _run(E4B, "ENTJ", "static", "crash_d0.7", 10099),
                                  E4B.split("|")[0], "ENTJ", "static", "crash", 10099, "flagged"]]))
    with pytest.raises(SystemExit):
        D.variant_frame(_per_run(), "unflagged", k)


def _steps():
    rows = []
    for m in (E4B, OLMO):
        for arm in ("static", "memory", "memory_k5"):
            for seed in (10001, 10002):
                rows.append({"Model": m, "Persona": "ENTJ", "Scenario_Cell": "crash_d0.7", "arm": arm, "Seed": seed,
                             "n_days": 200, "dist_all": 0.01, "n_injected": 40.0 if arm == "memory_k5" else float("nan")})
    return pd.DataFrame(rows)


def test_e8_steps_lose_the_flagged_cadence_and_headline_runs():
    f = _flagged([
        ["E8", "stage2_cadence", "cadence", _run(E4B, "ENTJ", "memory_k5", "crash_d0.7", 10001), E4B.split("|")[0],
         "ENTJ", "memory_k5", "crash", 10001, "flagged"],
        ["headline", "stage1_open", "default", _run(E4B, "ENTJ", "static", "crash_d0.7", 10002), E4B.split("|")[0],
         "ENTJ", "static", "crash", 10002, "flagged"],
        # outside E8's frame (another persona): ignored, not a refusal
        ["headline", "stage1_open", "default", _run(E4B, "INTJ", "static", "crash_d0.7", 10002), E4B.split("|")[0],
         "INTJ", "static", "crash", 10002, "flagged"],
    ])
    s = D.variant_steps(_steps(), "unflagged", D.flagged_keys(f))
    assert len(s) == len(_steps()) - 2
    assert not ((s.Model == E4B) & (s.arm == "memory_k5") & (s.Seed == 10001)).any()
    assert set(D.variant_steps(_steps(), "clean", D.flagged_keys(f)).Model) == {OLMO}


def test_e8_steps_refuse_a_cell_spelled_differently():
    f = _flagged([["E8", "stage2_cadence", "cadence", _run(E4B, "ENTJ", "memory_k5", "crash", 10001), E4B.split("|")[0],
                   "ENTJ", "memory_k5", "crash", 10001, "flagged"]])
    with pytest.raises(SystemExit):
        D.variant_steps(_steps(), "unflagged", D.flagged_keys(f))


def test_salience_clean_drops_the_two_models_and_unflagged_has_none():
    sal = {"models": {E4B: {"gate": 1}, L8: {"gate": 2}, OLMO: {"gate": 3}},
           "assembled_from_parts": [{"model": E4B}, {"model": OLMO}]}
    c = D.variant_salience(sal, "clean")
    assert list(c["models"]) == [OLMO] and c["assembled_from_parts"] == [{"model": OLMO}]
    assert set(sal["models"]) == {E4B, L8, OLMO}             # the registered summary is not touched
    assert D.variant_salience(sal, "unflagged") is None and D.variant_salience(sal, "registered") is sal


def _contrasts(claims, est=0.1):
    return pd.DataFrame([{"family": "Q3|C", "question": "Q3", "tier": "C", "contrast": "memory - static", "Persona": p,
                          "Scenario_Cell": "flat", "metric": "band_mas", "estimate": est, "claim": c}
                         for p, c in claims])


def test_compare_claims_counts_gains_losses_and_unmatched_rows():
    a = _contrasts([("ENTJ", True), ("ISFJ", False), ("INTJ", True)])
    b = _contrasts([("ENTJ", False), ("ISFJ", True), ("ESTP", True)], est=0.3)
    c = D.compare_claims(a, b)
    assert (c["rows"], c["gained"], c["lost"], c["only_registered"], c["only_variant"]) == (2, 1, 1, 1, 1)
    assert abs(c["max_abs_estimate_change"] - 0.2) < 1e-12 and len(c["flips"]) == 2


def _write(d, preds, claims, name="m_v21_contrasts.csv"):
    os.makedirs(d, exist_ok=True)
    pd.DataFrame(preds, columns=["experiment", "prediction", "verdict", "evidence"]).to_csv(
        os.path.join(d, "predictions.csv"), index=False)
    _contrasts(claims).to_csv(os.path.join(d, name), index=False)


def _runs(work, rc=None, skip=()):
    rc = rc or {}
    (work / "runs.json").write_text(json.dumps([{"experiment": "E2", "variant": v, "rc": rc.get(v, 0), "seconds": 1.0}
                                                for v in D.VARIANTS if v not in skip]))


def test_tables_refuse_when_the_registered_rerun_is_not_the_record(tmp_path, monkeypatch):
    e94, work = tmp_path / "e94", tmp_path / "work"
    monkeypatch.setattr(D, "E94", str(e94))
    out = D.EXPERIMENTS["E2"]["out"]
    _write(str(e94 / out), [["E2", "P1", "holds", "x"]], [("ENTJ", True)])
    for v in D.VARIANTS:
        (work / v).mkdir(parents=True)
        (work / v / "per_run.csv").write_text("a\n1\n")
    _runs(work)
    _write(str(work / "clean" / out), [["E2", "P1", "fails", "y"]], [("ENTJ", False)])
    _write(str(work / "unflagged" / out), [["E2", "P1", "holds", "z"]], [("ENTJ", True)])
    _write(str(work / "registered" / out), [["E2", "P1", "fails", "x"]], [("ENTJ", True)])     # not the record
    with pytest.raises(SystemExit):
        D.stage_tables(str(work), ["E2"], str(tmp_path / "tables"))
    _write(str(work / "registered" / out), [["E2", "P1", "holds", "x"]], [("ENTJ", True)])     # the record
    s = D.stage_tables(str(work), ["E2"], str(tmp_path / "tables"))
    assert s["predictions_moved"]["clean"] == [{"experiment": "E2", "prediction": "P1", "registered": "holds", "clean": "fails"}]
    assert s["predictions_moved"]["unflagged"] == [] and s["claims"]["clean"] == {"gained": 0, "lost": 1}
    flips = pd.read_csv(tmp_path / "tables" / "claim_flips.csv")
    assert len(flips) == 1 and flips.iloc[0]["variant"] == "clean"
    assert bool(flips.iloc[0]["claim_registered"]) is True and bool(flips.iloc[0]["claim_variant"]) is False


def _three_identical(tmp_path, monkeypatch, name="m_v21_contrasts.csv"):
    e94, work = tmp_path / "e94", tmp_path / "work"
    monkeypatch.setattr(D, "E94", str(e94))
    out = D.EXPERIMENTS["E2"]["out"]
    for d in [e94 / out] + [work / v / out for v in D.VARIANTS]:
        _write(str(d), [["E2", "P1", "holds", "x"]], [("ENTJ", True)], name)
    for v in D.VARIANTS:
        (work / v / "per_run.csv").write_text("a\n1\n")
    return e94 / out, work, out


def test_tables_refuse_a_run_that_failed_or_never_finished(tmp_path, monkeypatch):
    _, work, _ = _three_identical(tmp_path, monkeypatch)
    for kw in ({"rc": {"clean": 1}}, {"skip": ("unflagged",)}):
        _runs(work, **kw)
        with pytest.raises(SystemExit, match="E2 (clean: rc=1|unflagged: no finished run)"):
            D.stage_tables(str(work), ["E2"], str(tmp_path / "tables"))
    (work / "runs.json").unlink()
    with pytest.raises(SystemExit, match="no finished run"):
        D.stage_tables(str(work), ["E2"], str(tmp_path / "tables"))
    _runs(work)
    assert D.stage_tables(str(work), ["E2"], str(tmp_path / "tables"))["claims"]["clean"] == {"gained": 0, "lost": 0}


def test_a_missing_table_passes_only_for_the_two_models_in_the_clean_variant(tmp_path, monkeypatch):
    olmo_f = D.TWO_SLUGS[0].replace("google_gemma-4-e4b-it", "allenai_olmo-3_1-32b-instruct") + "_v21_contrasts.csv"
    e4b_f = D.TWO_SLUGS[0] + "_v21_contrasts.csv"
    committed, work, out = _three_identical(tmp_path, monkeypatch, olmo_f)
    _contrasts([("ENTJ", True)]).to_csv(committed / e4b_f, index=False)
    for v in ("registered", "unflagged"):
        _contrasts([("ENTJ", True)]).to_csv(work / v / out / e4b_f, index=False)
    _runs(work)
    s = D.stage_tables(str(work), ["E2"], str(tmp_path / "tables"))          # E4B's table absent from clean: fine
    c = pd.read_csv(tmp_path / "tables" / "claims.csv")
    assert c.loc[(c.file == e4b_f) & (c.variant == "clean"), "status"].tolist() == ["model not in the variant"]
    assert s["claims"]["unflagged"] == {"gained": 0, "lost": 0}
    (work / "unflagged" / out / e4b_f).unlink()                             # absent from unflagged: refused
    with pytest.raises(SystemExit, match="not produced by the unflagged re-run"):
        D.stage_tables(str(work), ["E2"], str(tmp_path / "tables"))
    _contrasts([("ENTJ", True)]).to_csv(work / "unflagged" / out / e4b_f, index=False)
    (work / "clean" / out / olmo_f).unlink()                                # another model's, absent from clean: refused
    with pytest.raises(SystemExit, match="not produced by the clean re-run"):
        D.stage_tables(str(work), ["E2"], str(tmp_path / "tables"))


def test_an_empty_family_table_holds_no_claim(tmp_path, monkeypatch):
    committed, work, out = _three_identical(tmp_path, monkeypatch)
    for d in [committed] + [work / v / out for v in D.VARIANTS]:
        (d / "vllm_google_gemma-4-31b-it_default_e9_family.csv").write_text("\n")   # E9's Gemma 4 31B, deviation 3
    _runs(work)
    D.stage_tables(str(work), ["E2"], str(tmp_path / "tables"))
    assert set(pd.read_csv(tmp_path / "tables" / "claims.csv")["file"]) == {"m_v21_contrasts.csv"}


def test_an_analyser_that_raises_fails_its_own_run_with_the_traceback_logged(tmp_path, monkeypatch):
    fake = types.ModuleType("fake_analyser")
    fake.E94 = fake.OUT = None

    def main():
        raise RuntimeError("table went missing")
    fake.main = main
    monkeypatch.setitem(sys.modules, "fake_analyser", fake)
    monkeypatch.setitem(D.EXPERIMENTS, "EX", {"module": "fake_analyser", "out": "stats_ex"})
    r = D.run_one(("EX", "clean", str(tmp_path)))
    assert (r["experiment"], r["variant"], r["rc"]) == ("EX", "clean", 1)
    assert "RuntimeError: table went missing" in (tmp_path / "clean" / "EX.log").read_text(encoding="utf-8")
    assert fake.OUT == str(tmp_path / "clean" / "stats_ex")


def test_the_path_probe_refuses_a_work_directory_too_deep_for_e5(tmp_path, monkeypatch):
    real_open = open

    def short_paths_only(p, *a, **k):                       # Windows without long-path support, on any system
        if len(os.path.abspath(p)) > 259:
            raise FileNotFoundError(2, "No such file or directory", p)
        return real_open(p, *a, **k)
    monkeypatch.setattr(D, "open", short_paths_only, raising=False)
    deep = tmp_path / ("d" * max(1, 150 - len(str(tmp_path)) - 1))     # its directories fit; E5's longest name does not
    with pytest.raises(SystemExit, match="pass a shorter --work"):
        D.probe_paths(str(deep), ["registered"], ["E5"])
    D.probe_paths(str(tmp_path / "w"), list(D.VARIANTS), ["E5"])
    assert os.listdir(tmp_path / "w" / "registered" / "stats_e5_sensitivity") == []
    D.probe_paths(str(deep), ["registered"], ["E2"])        # only E5 writes names that long


def test_every_flagged_run_of_the_record_matches_one_per_run_row():
    p = pd.read_csv(os.path.join(D.E94, "per_run.csv"), usecols=D.RUN_KEY)
    k = D.flagged_keys(pd.read_csv(D.FLAGGED))
    assert len(k) == 7419 - 137 - 131 - 23 - 5                # less the E6 pilot, E9 stage C and roster pilot runs
    assert len(D.drop_flagged(p, k)) == len(p) - len(k)


def _mech():
    rows = []
    for m in (L8, "vllm/microsoft/phi-4|default"):
        for setting, arms in (("mech_clean", ("memory", "static", "trader")), ("mech_abl", ("memory", "static", "trader")),
                              ("vllm_default", ("memory", "static"))):
            for arm in arms:
                for seed in (10061, 10062):
                    rows.append({"Manifest": "x", "Setting": setting, "Model": m, "Persona": "ENTJ", "Arm": arm,
                                 "Scenario": "flat", "Seed": seed, "Decode_Replicate": 0, "band_mas": 0.1})
    return pd.DataFrame(rows)


def test_e9_drops_its_flagged_stage_c_runs_and_twins_and_nothing_else():
    f = _flagged([
        ["E9 stage C", "stage2_mech", "mech_abl", _run(L8, "ENTJ", "memory", "flat", 10061), L8.split("|")[0], "ENTJ",
         "memory", "flat", 10061, "flagged"],
        ["headline (B2)", "stage1_open", "", _run(L8, "ENTJ", "memory", "flat_d0.7", 10062), L8.split("|")[0], "ENTJ",
         "memory", "flat", 10062, "flagged"],                                  # a twin
        ["headline (B2)", "stage1_open", "", _run(L8, "ENTJ", "memory", "flat_d0.7", 10005), L8.split("|")[0], "ENTJ",
         "memory", "flat", 10005, "flagged"],                                  # a headline run that is not E9's twin
        ["E3", "stage2_slice", "common_start", _run(L8, "ENTJ", "memory", "flat", 10061), L8.split("|")[0], "ENTJ",
         "memory", "flat", 10061, "flagged"],                                  # E3's, not E9's
    ])
    k = D.e9_flagged_keys(f)
    assert sorted(zip(k.Setting, k.Seed)) == [("mech_abl", 10061), ("vllm_default", 10005), ("vllm_default", 10062)]
    t = _mech()
    assert D.e9_variant(t, "registered", k) is t
    assert set(D.e9_variant(t, "clean", k).Model) == {"vllm/microsoft/phi-4|default"}
    u = D.e9_variant(t, "unflagged", k)
    gone = t.merge(u, how="left", indicator=True).query("_merge == 'left_only'")
    assert sorted(zip(gone.Setting, gone.Arm, gone.Seed)) == [("mech_abl", "memory", 10061), ("vllm_default", "memory", 10062)]
    stray = D.e9_flagged_keys(_flagged([["E9 stage C", "stage2_mech", "mech_abl", _run(L8, "ENTJ", "memory", "flat", 10099),
                                         L8.split("|")[0], "ENTJ", "memory", "flat", 10099, "flagged"]]))
    with pytest.raises(SystemExit):
        D.e9_variant(t, "unflagged", stray)


def test_every_flagged_e9_run_matches_one_row_of_its_table():
    t = pd.read_csv(os.path.join(D.E94, D.EXPERIMENTS["E9"]["out"], D.E9_TABLE))
    k = D.e9_flagged_keys(pd.read_csv(D.FLAGGED))
    assert len(D.e9_variant(t, "unflagged", k)) == len(t) - 131 - 36     # stage C, and Llama 3.1 8B's flagged twins
    assert len(D.e9_variant(t, "clean", k)) == len(t) - 1920 - 480        # Llama 3.1 8B's stage C and its twins


# ---------------------------------------------------------------------------------------------------- E1 and E3 (P9-63/64)
def test_e1_is_read_and_its_notes_name_its_own_predictions():
    from tools.phase9 import e9_5_e1_analyse as A
    assert D.EXPERIMENTS["E1"] == {"module": "tools.phase9.e9_5_e1_analyse", "out": "stats_e1_headline"}
    rows = [{"Model": m, "Persona": p, "metric": "band_mas", "pooled_mean": 0.01, "n_pairs": 488, "ci_lo": 0.0,
             "ci_hi": 0.02} for m in A.SIX + A.THREE for p in ("ISFJ", "INTJ", "ENTJ")]
    ids = {p.pid for p in A.predictions(pd.DataFrame(rows), {m: 0.01 for m in A.SIX + A.THREE}, set(A.SIX + A.THREE))}
    assert set(D.NOTES["E1"]) <= ids
    # every prediction that names one of the two models is noted for the clean variant
    assert {i for i in ids if "Gemma 4 E4B" in i or "Llama 3.1 8B" in i} <= set(D.NOTES["E1"])


def test_e3_steps_variants():
    summary = {"models": {E4B: {"n_flagged": 3, "shares": {"s": "reg"}, "gate": {"auc": 0.6},
                                "unflagged": {"shares": {"s": "unf"}, "gate": {"auc": 0.7}}},
                          OLMO: {"n_flagged": 0, "shares": {"s": "reg"}, "gate": {"auc": 0.5}}}}
    runs = pd.DataFrame({"Model": [E4B, E4B, OLMO, L8], "flagged": [True, False, False, True]})
    s, r = D.variant_e3_steps(summary, runs, "registered")
    assert s is summary and r is runs
    s, r = D.variant_e3_steps(summary, runs, "clean")
    assert list(s["models"]) == [OLMO] and list(r["Model"]) == [OLMO]
    s, r = D.variant_e3_steps(summary, runs, "unflagged")
    assert s["models"][E4B]["shares"] == {"s": "unf"} and s["models"][E4B]["gate"]["auc"] == 0.7
    assert s["models"][OLMO]["shares"] == {"s": "reg"} and len(r) == 2 and not r["flagged"].any()
    assert summary["models"][E4B]["shares"] == {"s": "reg"}                    # the record is not touched
    del summary["models"][E4B]["unflagged"]
    with pytest.raises(SystemExit, match="no computation without them"):
        D.variant_e3_steps(summary, runs, "unflagged")


def test_tables_keep_the_rows_of_experiments_not_tabled_now(tmp_path, monkeypatch):
    committed, work, out = _three_identical(tmp_path, monkeypatch)
    _runs(work)
    tables = tmp_path / "tables"
    D.stage_tables(str(work), ["E2"], str(tables))
    p = pd.read_csv(tables / "predictions.csv")
    p.loc[len(p)] = {"experiment": "E7", "prediction": "P5", "registered": "holds", "clean": "fails",
                     "unflagged": "holds"}
    p.to_csv(tables / "predictions.csv", index=False)
    s = D.stage_tables(str(work), ["E2"], str(tables))                     # E2 re-tabled, E7's row kept
    q = pd.read_csv(tables / "predictions.csv")
    assert sorted(q["experiment"]) == ["E2", "E7"] and s["rows_kept_from_earlier_tables"]["predictions.csv"] == ["E7"]
    assert s["experiments"] == ["E2", "E7"] and s["experiments_tabled_last"] == ["E2"]
    assert {"experiment": "E7", "prediction": "P5", "registered": "holds", "clean": "fails"} in s["predictions_moved"]["clean"]


def test_e6_pilot_p2_ratio_and_the_flagged_filter():
    import numpy as np
    rng = np.random.default_rng(0)
    pilot, head = [], []
    for p in ("ISFJ", "ENTJ"):
        for sc in ("flat", "crash"):
            for s in range(5001, 5011):
                base = rng.random()
                d = 0.2 * rng.standard_normal()
                pilot += [{"Manifest": D.PILOT_MANIFEST, "Model": E4B, "Persona": p, "Arm": a, "Scenario": sc, "Seed": s,
                           "band_mas": base + (d if a.endswith("memory") else 0.0)}
                          for a in ("stateful_r5_static", "stateful_r5_memory")]
            for s in range(10001, 10011):
                base = rng.random()
                d = 0.1 * rng.standard_normal()
                head += [{"Model": E4B, "Persona": p, "Arm": a, "Scenario": sc, "Seed": s,
                          "band_mas": base + (d if a == "memory" else 0.0)} for a in ("static", "memory")]
    pilot, head = pd.DataFrame(pilot), pd.DataFrame(head)
    r = D.e6_pilot_ratios(pilot, head).iloc[0]
    from tools.phase9.e9_2_pilot import sigma_r1
    from tools.phase9 import e9_4_context_pilot as CP
    s5 = sigma_r1(CP.frame(pilot), "band_mas")["sigma_d_R1"]
    hd = head.pivot_table(index=["Persona", "Scenario", "Seed"], columns="Arm", values="band_mas")
    rms = float(np.sqrt(((hd["memory"] - hd["static"]).groupby(level=["Persona", "Scenario"]).std(ddof=1) ** 2).mean()))
    assert abs(r["sigma_level5"] - s5) < 1e-12 and abs(r["sigma_stateless_rms"] - rms) < 1e-12
    assert abs(r["factor"] - max(s5 / rms, rms / s5)) < 1e-12 and r["n_pairs_level5"] == 40
    fl = pd.DataFrame([{"experiment": "E6 pilot", "flag": "flagged", "Model": E4B.split("|")[0], "Persona": "ISFJ",
                        "Arm": "stateful_r5_memory", "Scenario": "flat", "Seed": 5001}])
    assert len(D._drop_flagged_runs(pilot, fl, ("E6 pilot",))) == len(pilot) - 1
    with pytest.raises(SystemExit, match="rows match them"):
        D._drop_flagged_runs(pilot, fl.assign(Seed=4999), ("E6 pilot",))


def test_salience_unflagged_takes_the_rebuild_and_refuses_a_flagged_model_left_as_registered():
    sal = {"models": {E4B: {"gate": 1}, L8: {"gate": 2}, OLMO: {"gate": 3}}}
    unf = {"models": {E4B: {"gate": 10}, L8: {"gate": 20}}}
    fl = pd.DataFrame([{"experiment": "E7", "flag": "flagged", "Model": E4B.split("|")[0]},
                       {"experiment": "E3", "flag": "flagged", "Model": L8.split("|")[0]}])
    s = D.variant_salience(sal, "unflagged", unf, fl)
    assert s["models"] == {E4B: {"gate": 10}, L8: {"gate": 20}, OLMO: {"gate": 3}} and s["variant"] == "unflagged"
    assert sal["models"][E4B] == {"gate": 1}                 # the registered summary is not touched
    with pytest.raises(SystemExit, match="no rebuild without them"):
        D.variant_salience(sal, "unflagged", {"models": {E4B: {"gate": 10}}}, fl)
    with pytest.raises(SystemExit, match="was skipped"):
        D.variant_salience(sal, "unflagged", {"models": {E4B: {"skipped": "x"}, L8: {"gate": 20}}}, fl)


def test_e7_salience_drops_exactly_the_flagged_runs():
    from tools.phase9 import e9_5_e7_salience as S
    d = pd.DataFrame([{"Persona": p, "Arm": "static", "Scenario": "flat", "Seed": s, "Decode_Replicate": 0, "Day": day}
                      for p in ("ISFJ", "ENTJ") for s in (10001, 10002) for day in (1, 2)])
    keys = pd.DataFrame([{"Persona": "ENTJ", "Arm": "static", "Scenario": "flat", "Seed": 10002, "Decode_Replicate": 0}])
    out, n = S.drop_runs(d, keys)
    assert n == 1 and len(out) == 6 and not ((out["Persona"] == "ENTJ") & (out["Seed"] == 10002)).any()
    assert S.drop_runs(d, keys.iloc[0:0])[1] == 0
    with pytest.raises(SystemExit, match="runs of the frame match them"):
        S.drop_runs(d, keys.assign(Seed=10009))
    # a flagged run of a persona the frame does not hold (an OCEAN run against the MBTI pair) is not this frame's
    assert S.drop_runs(d, keys.assign(Persona="O2_aggressive"))[1] == 0


def test_e6_variants_and_the_scan_that_licenses_unflagged(tmp_path):
    t = pd.DataFrame({"Model": [E4B, L8, OLMO], "x": [1, 2, 3]})
    assert D.e6_variant(t, "registered") is t
    assert list(D.e6_variant(t, "clean")["Model"]) == [OLMO]
    ok, bad = tmp_path / "ok.json", tmp_path / "bad.json"
    ok.write_text(json.dumps({"n_runs": 3, "n_scanned": 3, "n_bad_runs": 0}))
    bad.write_text(json.dumps({"n_runs": 3, "n_scanned": 3, "n_bad_runs": 1}))
    assert D.e6_variant(t, "unflagged", str(ok)) is t
    with pytest.raises(SystemExit, match="1 flagged runs"):
        D.e6_variant(t, "unflagged", str(bad))
    assert D.EXPERIMENTS["E6"]["out"] == "stats_e6_context" and set(D.NOTES["E6"]) == {"P1", "P2", "P3"}
