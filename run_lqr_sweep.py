"""Run a frozen matched-condition sweep of fixed-residual hybrid control vs scalar LQR."""
from __future__ import annotations

import json
import math
from pathlib import Path
from statistics import mean, median

from hybrid_controller import ControllerConfig
from lqr_baseline import compare_hybrid_to_lqr


DEFAULT_GRID = {
    "plant_a": (0.8, 0.95, 1.0, 1.05),
    "plant_b": (0.8, 1.0, 1.2),
    "initial_state": (-1.5, -0.75, 0.75, 1.5),
    "disturbance": (-0.05, 0.0, 0.05),
    "q": (1.0, 2.0),
    "r": (0.01, 0.05),
}


def run_sweep(grid=DEFAULT_GRID, *, steps=50, config=None):
    required = set(DEFAULT_GRID)
    if not isinstance(grid, dict) or set(grid) != required:
        raise ValueError("grid must provide exactly the declared parameter dimensions")
    if isinstance(steps, bool) or not isinstance(steps, int) or steps < 1:
        raise ValueError("steps must be a positive integer")
    for key, values in grid.items():
        if not isinstance(values, (tuple, list)) or not values:
            raise ValueError(f"{key} must be a non-empty sequence")
        if any(isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v) for v in values):
            raise ValueError(f"{key} values must be finite numbers")
    cfg = config or ControllerConfig()
    rows, failures = [], []
    for a in grid["plant_a"]:
        for b in grid["plant_b"]:
            for initial in grid["initial_state"]:
                for disturbance in grid["disturbance"]:
                    for q in grid["q"]:
                        for r in grid["r"]:
                            condition = {
                                "plant_a": a, "plant_b": b, "initial_state": initial,
                                "disturbance": disturbance, "q": q, "r": r,
                            }
                            try:
                                result = compare_hybrid_to_lqr(
                                    initial, steps=steps, plant_a=a, plant_b=b,
                                    disturbance=disturbance, config=cfg, q=q, r=r,
                                )
                                delta = result["hybrid"]["cumulative_cost"] - result["lqr"]["cumulative_cost"]
                                rows.append({
                                    **condition,
                                    "hybrid": result["hybrid"],
                                    "lqr": result["lqr"],
                                    "paired_cost_delta": delta,
                                    "hybrid_lower_cost": delta < 0,
                                })
                            except (ValueError, OverflowError, ArithmeticError) as exc:
                                failures.append({**condition, "error_type": type(exc).__name__, "message": str(exc)})
    deltas = [row["paired_cost_delta"] for row in rows]
    wins = sum(row["hybrid_lower_cost"] for row in rows)
    common_hybrid = [row["hybrid"]["common_lqr_cost_q1_r0_1"] for row in rows]
    common_lqr = [row["lqr"]["common_lqr_cost_q1_r0_1"] for row in rows]
    common_deltas = [a - b for a, b in zip(common_hybrid, common_lqr)]
    summary = {
        "condition_count": len(rows),
        "failure_count": len(failures),
        "hybrid_lower_cost_count": wins,
        "hybrid_lower_cost_rate": wins / len(rows) if rows else None,
        "mean_paired_cost_delta": mean(deltas) if deltas else None,
        "median_paired_cost_delta": median(deltas) if deltas else None,
        "minimum_paired_cost_delta": min(deltas) if deltas else None,
        "maximum_paired_cost_delta": max(deltas) if deltas else None,
        "mean_hybrid_cost": mean(row["hybrid"]["cumulative_cost"] for row in rows) if rows else None,
        "mean_lqr_cost": mean(row["lqr"]["cumulative_cost"] for row in rows) if rows else None,
        "common_cost_definition": "sum(x_t^2 + 0.1*u_t^2), using each controller's actually applied action",
        "mean_hybrid_common_lqr_cost": mean(common_hybrid) if common_hybrid else None,
        "mean_lqr_common_lqr_cost": mean(common_lqr) if common_lqr else None,
        "mean_paired_common_lqr_cost_delta_hybrid_minus_lqr": mean(common_deltas) if common_deltas else None,
    }
    return {
        "protocol": {
            "grid": {key: list(values) for key, values in grid.items()},
            "steps": steps,
            "controller_config": {
                "prior_gain": cfg.prior_gain, "residual_gain": cfg.residual_gain,
                "residual_limit": cfg.residual_limit, "action_limit": cfg.action_limit,
            },
            "objective": "paired finite-horizon quadratic cost; lower is better",
        },
        "summary": summary,
        "conditions": rows,
        "failures": failures,
        "limitations": [
            "scalar synthetic plant family only",
            "constant disturbance per trajectory",
            "fixed hand-designed cubic residual; no learned policy",
            "saturated unconstrained LQR is not constrained-optimal",
            "grid-point win rate is descriptive, not a population estimate",
            "finite-horizon cost is not a formal stability certificate",
        ],
    }


if __name__ == "__main__":
    result = run_sweep()
    output = Path("results/lqr_matched_sweep.json")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result["summary"], indent=2, sort_keys=True))
