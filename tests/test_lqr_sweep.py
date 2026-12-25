import unittest

from run_lqr_sweep import run_sweep


class LQRSweepTests(unittest.TestCase):
    def test_small_sweep_reports_matched_metrics_and_failures(self):
        grid = {
            "plant_a": (0.9, 1.0),
            "plant_b": (1.0,),
            "initial_state": (-1.0, 1.0),
            "disturbance": (0.0,),
            "q": (1.0,),
            "r": (0.01,),
        }
        result = run_sweep(grid, steps=20)
        self.assertEqual(result["summary"]["condition_count"], 4)
        self.assertEqual(result["summary"]["failure_count"], 0)
        self.assertEqual(len(result["conditions"]), 4)
        self.assertIn("mean_paired_cost_delta", result["summary"])

    def test_sweep_is_deterministic(self):
        grid = {
            "plant_a": (1.0,),
            "plant_b": (1.0,),
            "initial_state": (-0.5, 0.5),
            "disturbance": (0.0,),
            "q": (1.0,),
            "r": (0.01,),
        }
        self.assertEqual(run_sweep(grid, steps=10), run_sweep(grid, steps=10))

    def test_invalid_grid_and_steps_fail_closed(self):
        with self.assertRaises(ValueError):
            run_sweep({}, steps=10)
        with self.assertRaises(ValueError):
            run_sweep({**{
                "plant_a": (1.0,), "plant_b": (1.0,), "initial_state": (1.0,),
                "disturbance": (0.0,), "q": (1.0,), "r": (0.01,)
            }}, steps=0)


if __name__ == "__main__":
    unittest.main()
