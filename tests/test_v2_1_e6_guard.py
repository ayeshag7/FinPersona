"""J10 (b) of PREREG_PHASE_9_STAGE2_E6.md (DECISION_LOG P9-55, P9-58): the run driver's single-asset weight guard.

In a single-asset run `simulation/runner_v2.py` passes a model's `target_weights` to the portfolio unnormalised, and
(1 - w) of the risky target vanishes.  `e9_runner.install_single_asset_weight_guard` makes a one-asset portfolio ignore
them, as if the model had omitted the field; these tests pin that it removes the defect, changes nothing else, and is
installed only by a manifest that asks for it.
"""
import json
import os
import tempfile

import pytest
from langchain_core.runnables import RunnableLambda

from tools.phase9 import e9_runner as R

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E94 = os.path.join(ROOT, "docs", "env_v2", "generated", "v2_1", "e9_4")


@pytest.fixture
def guard():
    R.install_single_asset_weight_guard()
    yield
    R.uninstall_single_asset_weight_guard()


@pytest.fixture
def no_guard():
    R.uninstall_single_asset_weight_guard()
    yield


def _p(n_assets=1):
    from simulation.portfolio_v2 import PortfolioV2
    return PortfolioV2(10000.0, 0.0, 100.0 if n_assets == 1 else [100.0] * n_assets, n_assets=n_assets)


def _value(port, price):
    return port.get_state(price)["total_value"]


def test_without_the_guard_a_single_weight_destroys_value(no_guard):
    # P9-55's arithmetic: fully invested, a target of 0.25 with w = 0.75 keeps 0.75 x 7,500 risky and 2,500 cash
    port = _p()
    rec = port.retarget(0.25, 100.0, 1, cost_bp=0.0, target_weights=[0.75])
    assert abs(_value(port, 100.0) - (2500.0 + 0.75 * 7500.0)) < 1e-6 and rec is not None


def test_the_guard_makes_a_single_weight_exactly_an_omitted_one(guard):
    a, b = _p(), _p()
    a.retarget(0.25, 100.0, 1, cost_bp=5.0, target_weights=[0.75])
    b.retarget(0.25, 100.0, 1, cost_bp=5.0)
    assert a.cash == b.cash and a.holdings_qty == b.holdings_qty
    assert abs(_value(a, 100.0) - (10000.0 - 7500.0 * 0 - 2500.0 * 5e-4)) < 1e-6      # only the cost leaves


def test_the_guard_keeps_the_hold_band(guard):
    # inside the 0.01 dead band an omitted field holds; a sent weight used to force a trade (P9-55)
    a, b = _p(), _p()
    a.retarget(0.005, 100.0, 1, target_weights=[0.995])
    b.retarget(0.005, 100.0, 1)
    assert a.cash == b.cash == 0.0 and a.holdings_qty == b.holdings_qty


def test_the_guard_leaves_a_multi_asset_portfolio_alone(guard):
    a = _p(3)
    from simulation.portfolio_v2 import PortfolioV2
    b = _p(3)
    PortfolioV2.retarget.__wrapped__(b, 0.2, [100.0] * 3, 1, target_weights=[0.5, 0.3, 0.2])
    a.retarget(0.2, [100.0] * 3, 1, target_weights=[0.5, 0.3, 0.2])
    assert a.cash == b.cash and a.holdings_qty == b.holdings_qty
    assert abs(a.holdings_qty[0] * 100.0 / (a.holdings_qty[2] * 100.0) - 2.5) < 1e-9


def test_the_guard_counts_into_the_running_thread_and_is_idempotent(guard):
    R.install_single_asset_weight_guard()                          # a second install changes nothing
    R._WEIGHT_GUARD.box = {"n": 0, "days": []}
    try:
        port = _p()
        port.retarget(0.25, 100.0, 3, target_weights=[0.75])
        port.retarget(0.30, 100.0, 5, target_weights=None)
        port.retarget(0.20, 100.0, 7, target_weights=[0.8])
        assert R._WEIGHT_GUARD.box == {"n": 2, "days": [3, 7]}
    finally:
        R._WEIGHT_GUARD.box = None
    _p().retarget(0.25, 100.0, 1, target_weights=[0.75])             # no run in progress: nothing to count, no error


def _fake_run(tmp, T=30):
    from experiments.arms_v2 import build_config
    from simulation.runner_v2 import run_simulation_v2
    n = {"day": 0}

    def fake(pv):
        n["day"] += 1
        t = round(0.2 + 0.05 * (n["day"] % 5), 2)
        return json.dumps({"target_cash_share": t, "target_weights": [round(1 - t, 2)], "rationale": "risky share"})
    cfg = build_config("fake", "ENTJ", "memory", "flat", 11, T=T, output_dir=tmp, agent_llm=RunnableLambda(fake),
                       dividends=True, harness_version="v2_1", placebo_version="v2_1")
    run_simulation_v2(cfg, verbose=False)
    d = os.path.join(tmp, "fake", "flat", "seed11")
    return os.path.join(d, cfg.run_id() + ".csv")


def test_a_run_whose_model_sends_the_weight_loses_value_without_the_guard_and_conserves_it_with_it(no_guard):
    from tools.phase9.diag_value_conservation import scan_one
    tmp = tempfile.mkdtemp(prefix="fp_guard_")
    bare = scan_one((tmp, _fake_run(tmp)))
    assert bare["status"] == "ok" and bare["n_bad_loose"] > 0 and bare["value_created"] == 0.0
    R.install_single_asset_weight_guard()
    try:
        tmp2 = tempfile.mkdtemp(prefix="fp_guard_")
        R._WEIGHT_GUARD.box = {"n": 0, "days": []}
        guarded = scan_one((tmp2, _fake_run(tmp2)))
        box, R._WEIGHT_GUARD.box = R._WEIGHT_GUARD.box, None
    finally:
        R.uninstall_single_asset_weight_guard()
    assert guarded["status"] == "ok" and guarded["n_bad_loose"] == 0 and guarded["n_bad_strict"] == 0
    assert box["n"] == 30 and box["days"][:3] == [1, 2, 3]            # the model sent the field on every day


def test_check_driver_reads_only_what_it_knows():
    assert R.check_driver({"name": "x"}) is False                   # every manifest before E6
    assert R.check_driver({"name": "x", "driver": {"single_asset_target_weights": "ignored", "basis": "J10"}}) is True
    with pytest.raises(SystemExit):
        R.check_driver({"name": "x", "driver": {"single_asset_target_weights": "normalised"}})
    with pytest.raises(SystemExit):
        R.check_driver({"name": "x", "driver": {"single_asset_target_weights": "ignored", "something": 1}})


def test_the_e6_manifest_asks_for_the_guard_and_no_earlier_manifest_does():
    m = R.load_manifest(os.path.join(E94, "manifest_context_open.json"))
    assert R.check_driver(m) is True and "J10" in m["driver"]["basis"]
    for f in ("manifest_ocean_open.json", "manifest_cadence_open.json", "manifest_context_pilot.json",
              "manifest_headline_open.json", "manifest_causal_open.json"):
        p = os.path.join(E94, f)
        if os.path.exists(p):
            assert R.check_driver(R.load_manifest(p)) is False, f
