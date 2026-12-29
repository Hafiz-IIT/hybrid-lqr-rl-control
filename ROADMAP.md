# Roadmap

## Completed
- [x] Scalar discrete-time LQR solver and Riccati residual diagnostics
- [x] Fixed bounded cubic residual controller
- [x] Matched initial-state, plant, disturbance, horizon, saturation and cost comparisons
- [x] Frozen 576-condition parameter sweep with failure accounting
- [x] Shared external cost metric reported with an explicit non-comparability caveat
- [x] Deterministic tests and CI artifacts

## Remaining research work
1. Add tracking references, time-varying disturbances and stochastic disturbance families.
2. Add state/action constraints and compare against a constrained optimization-based controller.
3. Train a residual policy with a documented training/evaluation split; retain the fixed residual as an ablation.
4. Expand the plant family and report stability/divergence diagnostics across all conditions.
5. Pre-register a matched benchmark shared with the residual-RL study, including identical plants, limits, seeds and costs.
6. Independently reproduce the sweep and verify manuscript tables against raw outputs.

Current result is negative for the fixed residual on the declared grid: LQR has lower mean cost. Preserve that result. The residual is hand-designed, not trained RL; no stability proof or hardware validation is claimed.
