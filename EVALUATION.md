# Evaluation Protocol

## Implemented comparison

The repository now includes a scalar discrete-time LQR baseline. For the plant

\[
x_{t+1}=a x_t+b u_t
\]

it iterates the scalar algebraic Riccati equation for the quadratic objective
\[
J=\sum_t(qx_t^2+ru_t^2),\quad q>0,\ r>0.
\]

The resulting unconstrained gain is evaluated with the same actuator saturation
limit as the fixed-residual hybrid controller. Both policies receive identical
initial state, plant parameters, constant disturbance, horizon, and cost
weights through `compare_hybrid_to_lqr`.

Reported metrics are cumulative cost, terminal absolute error, peak absolute
state, and saturation fraction. The Riccati residual and iteration count are
also returned by the solver.

## Interpretation constraints

- Saturating the unconstrained LQR policy makes it a constrained rollout of an
  unconstrained optimum, not a solution to the constrained optimal-control
  problem.
- The hybrid residual is fixed and hand-designed; it is not a learned RL policy.
- The plant is scalar and simulated. No hardware, stochastic disturbance
  distribution, or real-world system identification is included.
- A low cost on this plant is not a general stability proof.
- Results must be generated on a preregistered parameter grid and reported
  across all matched conditions, including unstable/divergent cases. Do not
  select a favorable initial state or disturbance after inspecting results.

## Current evidence status

The scalar Riccati solver, matched rollout comparison, and regression tests are
implemented. No broad empirical claim or hardware validation is made. The
next research step is a frozen multi-condition sweep with uncertainty analysis
and an independently specified plant family.


## Frozen matched-condition sweep

`run_lqr_sweep.py` evaluates the fixed cubic-residual controller against the scalar LQR baseline across a deterministic grid of plant coefficients, initial states, constant disturbances, and quadratic cost weights. It records all matched conditions, failures, per-condition costs, terminal errors, peak states, saturation fractions, and paired cost differences. CI executes the sweep and archives the JSON output. The grid-point win rate is descriptive, not a population estimate. The LQR rollout applies the same actuator saturation but is not the constrained-optimal solution. No learned policy or formal stability guarantee is claimed.
