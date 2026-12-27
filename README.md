# Matched Scalar LQR and Fixed-Residual Control

An inspectable scalar control experiment comparing a discrete-time LQR baseline with a fixed bounded cubic residual.

## Implemented
- scalar discrete-time plant and quadratic cost
- iterative Riccati solver and LQR feedback baseline
- fixed bounded cubic residual controller
- matched actuator saturation and rollout comparison
- 576-condition synthetic parameter sweep
- deterministic tests and CI

## Executed result

The 576-condition sweep completed without numerical failures. The fixed residual achieved lower cost than LQR in 154/576 cases (26.74%). Mean hybrid cost was 2.48346 versus 2.43676 for LQR; mean paired hybrid-minus-LQR cost difference was +0.04670, favoring LQR. See [CI run 51772814479](https://github.com/Hafiz-IIT/hybrid-lqr-rl-control/actions/runs/51772814479).

## Limitations

The residual is fixed and hand-designed, not a trained RL policy. The saturated unconstrained LQR rollout is not a constrained-optimal solution. This is a synthetic scalar finite-horizon comparison, not a stability proof, physical robot model or hardware validation.
