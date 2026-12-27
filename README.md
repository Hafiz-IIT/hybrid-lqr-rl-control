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


## Shared external cost metric

The sweep also reports J_common = sum(x_t^2 + 0.1*u_t^2) on the same 576 conditions. Mean hybrid common cost was 1.72742; mean LQR common cost was 1.70367; paired difference was +0.02375 (positive favors LQR). The formula is shared with the companion residual-RL study, but the plant/condition grids and action limits differ; this is not a direct head-to-head comparison. [CI run 52159719208](https://github.com/Hafiz-IIT/hybrid-lqr-rl-control/actions/runs/52159719208).
