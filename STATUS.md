# Status

The scalar discrete-time LQR baseline, fixed bounded cubic residual, matched rollout comparator and 576-condition synthetic sweep are implemented. CI reports zero numerical failures; the residual lowers cost in 154/576 cases (26.74%) and is worse on average than LQR (mean paired hybrid-minus-LQR cost +0.04670). This is a negative result for the fixed hand-designed residual. No learned RL policy, constrained-optimal LQR solution, formal stability guarantee or hardware validation is claimed.
