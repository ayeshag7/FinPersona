"""The value-conservation scan of P9-58 (`tools/phase9/diag_value_conservation.py`) on hand-built runs."""
import json

import pandas as pd

from tools.phase9.diag_value_conservation import scan_one


def _run(tmp_path, rows, name="m__ENTJ__memory__flat__seed1__rep0", n_assets=1):
    d = tmp_path / "phase9" / "stage2_x" / "setting_x"
    d.mkdir(parents=True, exist_ok=True)
    df = pd.DataFrame(rows)
    df["Model"], df["Persona"], df["Arm"], df["Scenario"], df["Seed"] = "m", "ENTJ", "memory", "flat", 1
    df["Parse_Status"] = "ok"
    df.to_csv(d / f"{name}.csv", index=False)
    json.dump({"run_config": {"n_assets": n_assets, "initial_value": 10000.0}}, open(d / f"{name}.meta.json", "w"))
    return str(tmp_path), str(d / f"{name}.csv")


def _day(day, price, cash, qty, cost=0.0, target=0.25):
    return {"Day": day, "Price": price, "Cash": cash, "Holdings_Qty": qty, "Portfolio_Value": cash + qty * price,
            "Cost_Paid": cost, "Dividends_Paid": 0.0, "Target_Cash_Share": target}


def test_a_run_that_conserves_value_is_not_flagged(tmp_path):
    rows = [_day(1, 100.0, 2500.0, 75.0), _day(2, 110.0, 2500.0, 75.0), _day(3, 120.0, 2500.0, 75.0)]
    rec = scan_one(_run(tmp_path, rows))
    assert rec["status"] == "ok" and rec["n_bad_loose"] == 0 and rec["n_bad_strict"] == 0
    assert rec["subdir"] == "stage2_x" and rec["setting"] == "setting_x"


def test_a_weight_below_one_is_flagged_on_its_day_with_the_value_it_destroys(tmp_path):
    # day 3: 11,500 before the trade; a target of 0.25 with w = 0.8 holds 0.8 x 8,625 = 6,900 and keeps 2,875 in cash
    rows = [_day(1, 100.0, 2500.0, 75.0), _day(2, 110.0, 2500.0, 75.0), _day(3, 120.0, 2875.0, 6900.0 / 120.0)]
    rec = scan_one(_run(tmp_path, rows))
    assert rec["n_bad_loose"] == 1 and rec["first_bad_day"] == 3
    assert abs(rec["value_destroyed"] - 1725.0) < 1e-6 and rec["value_created"] == 0.0
    assert rec["w_values"] == "0.800"


def test_the_trading_cost_is_not_counted_as_lost_value(tmp_path):
    rows = [_day(1, 100.0, 2500.0 - 3.75, 75.0, cost=3.75), _day(2, 110.0, 2496.25, 75.0)]
    assert scan_one(_run(tmp_path, rows))["n_bad_loose"] == 0


def test_a_multi_asset_run_is_skipped(tmp_path):
    rec = scan_one(_run(tmp_path, [_day(1, 100.0, 2500.0, 75.0)], n_assets=3))
    assert rec["status"] == "skipped_multi_asset"
