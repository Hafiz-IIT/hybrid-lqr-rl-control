"""Scalar discrete-time LQR baseline for matched synthetic controller experiments."""
from __future__ import annotations

import math
from typing import Any

from hybrid_controller import ControllerConfig, simulate


def _finite(name: str, value: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{name} must be finite numeric")
    value = float(value)
    if not math.isfinite(value):
        raise ValueError(f"{name} must be finite numeric")
    return value


def solve_scalar_lqr(
    plant_a: float,
    plant_b: float,
    *,
    q: float = 1.0,
    r: float = 0.01,
    tolerance: float = 1e-12,
    max_iterations: int = 10000,
) -> dict[str, float | int]:
    """Iterate the scalar discrete-time algebraic Riccati equation.

    Model: x[t+1] = a*x[t] + b*u[t]. Objective:
    sum(q*x[t]^2 + r*u[t]^2). This is an exact LQR baseline for the
    stated scalar model, not a certificate for the hybrid controller.
    """
    a, b = _finite("plant_a", plant_a), _finite("plant_b", plant_b)
    q, r = _finite("q", q), _finite("r", r)
    tolerance = _finite("tolerance", tolerance)
    if q <= 0 or r <= 0 or tolerance <= 0:
        raise ValueError("q, r and tolerance must be positive")
    if isinstance(max_iterations, bool) or not isinstance(max_iterations, int) or max_iterations < 1:
        raise ValueError("max_iterations must be a positive integer")
    p = q
    for iteration in range(1, max_iterations + 1):
        denominator = r + b * b * p
        if not math.isfinite(denominator) or denominator <= 0:
            raise OverflowError("Riccati denominator is not finite and positive")
        cross = a * b * p
        next_p = q + a * a * p - (cross * cross) / denominator
        if not math.isfinite(next_p) or next_p <= 0:
            raise ValueError("Riccati iteration did not produce a positive finite solution")
        if abs(next_p - p) <= tolerance * max(1.0, abs(next_p)):
            p = next_p
            gain = (a * b * p) / (r + b * b * p)
            residual = q + a * a * p - ((a * b * p) ** 2) / (r + b * b * p) - p
            return {"gain": gain, "riccati_value": p, "iterations": iteration, "residual": residual}
        p = next_p
    raise ValueError("scalar Riccati iteration did not converge; check stabilizability and parameters")


def simulate_lqr(
    initial_state: float,
    *,
    steps: int = 50,
    plant_a: float = 1.0,
    plant_b: float = 1.0,
    q: float = 1.0,
    r: float = 0.01,
    action_limit: float | None = None,
    disturbance: float = 0.0,
) -> dict[str, list[float]]:
    initial_state = _finite("initial_state", initial_state)
    a, b = _finite("plant_a", plant_a), _finite("plant_b", plant_b)
    q, r = _finite("q", q), _finite("r", r)
    disturbance = _finite("disturbance", disturbance)
    if q <= 0 or r <= 0:
        raise ValueError("q and r must be positive")
    if isinstance(steps, bool) or not isinstance(steps, int) or steps < 0:
        raise ValueError("steps must be a non-negative integer")
    if action_limit is not None:
        action_limit = _finite("action_limit", action_limit)
        if action_limit <= 0:
            raise ValueError("action_limit must be positive")
    gain = float(solve_scalar_lqr(a, b, q=q, r=r)["gain"])
    states, actions, costs = [initial_state], [], []
    for _ in range(steps):
        x = states[-1]
        u = -gain * x
        if action_limit is not None:
            u = max(-action_limit, min(action_limit, u))
        next_state = a * x + b * u + disturbance
        cost = q * x * x + r * u * u
        if not math.isfinite(next_state) or not math.isfinite(cost):
            raise OverflowError("LQR rollout produced a non-finite state or cost")
        actions.append(u)
        costs.append(cost)
        states.append(next_state)
    return {"states": states, "actions": actions, "stage_costs": costs}


def compare_hybrid_to_lqr(
    initial_state: float,
    *,
    steps: int = 50,
    plant_a: float = 1.0,
    plant_b: float = 1.0,
    disturbance: float = 0.0,
    config: ControllerConfig | None = None,
    q: float = 1.0,
    r: float = 0.01,
) -> dict[str, dict[str, float]]:
    """Compare both policies on the same scalar plant and constant disturbance."""
    config = ControllerConfig() if config is None else config
    if not isinstance(config, ControllerConfig):
        raise TypeError("config must be a ControllerConfig")
    hybrid = simulate(initial_state, steps, plant_a, plant_b, config, disturbance, q, r)
    lqr = simulate_lqr(
        initial_state, steps=steps, plant_a=plant_a, plant_b=plant_b,
        q=q, r=r, action_limit=config.action_limit, disturbance=disturbance,
    )

    def metrics(result: dict[str, list[float]]) -> dict[str, float]:
        actions, states = result["actions"], result["states"]
        saturated = sum(abs(u) >= config.action_limit - 1e-12 for u in actions)
        return {
            "cumulative_cost": sum(result["stage_costs"]),
            "terminal_absolute_error": abs(states[-1]),
            "peak_absolute_state": max(abs(x) for x in states),
            "saturation_fraction": saturated / len(actions) if actions else 0.0,
            "common_lqr_cost_q1_r0_1": sum(
                x * x + 0.1 * u * u for x, u in zip(states[:-1], actions)
            ),
        }

    return {"hybrid": metrics(hybrid), "lqr": metrics(lqr)}
