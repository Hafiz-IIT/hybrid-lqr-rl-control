import unittest

from hybrid_controller import ControllerConfig
from lqr_baseline import compare_hybrid_to_lqr, simulate_lqr, solve_scalar_lqr


class ScalarLQRTests(unittest.TestCase):
    def test_riccati_solution_has_small_residual(self):
        result = solve_scalar_lqr(1.0, 1.0)
        self.assertGreater(result["riccati_value"], 0)
        self.assertLess(abs(result["residual"]), 1e-10)
        self.assertGreater(result["iterations"], 0)

    def test_lqr_rollout_reduces_nominal_scalar_state(self):
        result = simulate_lqr(1.0, steps=20, plant_a=1.0, plant_b=1.0)
        self.assertEqual(len(result["states"]), 21)
        self.assertLess(abs(result["states"][-1]), 1e-6)

    def test_matched_comparison_reports_decision_relevant_metrics(self):
        result = compare_hybrid_to_lqr(1.0, steps=20, config=ControllerConfig(action_limit=1.0))
        for policy in ("hybrid", "lqr"):
            self.assertEqual(set(result[policy]), {
                "cumulative_cost", "terminal_absolute_error",
                "peak_absolute_state", "saturation_fraction",
                "common_lqr_cost_q1_r0_1",
            })
            self.assertGreaterEqual(result[policy]["common_lqr_cost_q1_r0_1"], 0.0)
        self.assertLess(result["lqr"]["cumulative_cost"], result["hybrid"]["cumulative_cost"])

    def test_uncontrollable_unstable_plant_does_not_fake_a_solution(self):
        with self.assertRaises(ValueError):
            solve_scalar_lqr(1.2, 0.0, max_iterations=100)

    def test_invalid_cost_and_iteration_arguments_are_rejected(self):
        for kwargs in ({"q": 0}, {"r": -1}, {"max_iterations": True}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                solve_scalar_lqr(1.0, 1.0, **kwargs)


if __name__ == "__main__":
    unittest.main()
