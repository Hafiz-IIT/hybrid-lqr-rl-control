# Status

The scalar discrete-time LQR baseline, fixed bounded cubic residual, matched rollout comparator and 576-condition synthetic sweep are implemented. CI reports zero numerical failures; the residual lowers cost in 154/576 cases (26.74%) and is worse on average than LQR (mean paired hybrid-minus-LQR cost +0.04670). This is a negative result for the fixed hand-designed residual. No learned RL policy, constrained-optimal LQR solution, formal stability guarantee or hardware validation is claimed.


A post-hoc common external metric J_common = sum(x_t^2 + 0.1*u_t^2) was computed on all 576 conditions using each controller's applied action. Mean hybrid common cost was 1.72742; mean LQR common cost was 1.70367; mean paired difference was +0.02375 (positive favors LQR). The same formula is reported in the companion residual-RL study, but plant/condition grids and total-action limits differ; this is not a direct comparison. [CI run 52159719208](https://github.com/Hafiz-IIT/hybrid-lqr-rl-control/actions/runs/52159719208).
