import unittest
from hybrid_controller import ControllerConfig, action, simulate

class RolloutTests(unittest.TestCase):
    def test_action_is_bounded(self):
        cfg = ControllerConfig(action_limit=0.4)
        self.assertLessEqual(abs(action(100.0, cfg)), 0.4)

    def test_rollout_shapes(self):
        result = simulate(0.5, steps=7)
        self.assertEqual(len(result["states"]), 8)
        self.assertEqual(len(result["actions"]), 7)
        self.assertEqual(len(result["stage_costs"]), 7)

    def test_zero_steps(self):
        self.assertEqual(simulate(1.0, steps=0)["states"], [1.0])
    def test_invalid_step_and_numeric_types_are_rejected(self):
        for steps in (True, 1.5, -1):
            with self.subTest(steps=steps), self.assertRaises(ValueError):
                simulate(1.0, steps=steps)
        for initial in (True, "1.0", float("nan")):
            with self.subTest(initial=initial), self.assertRaises(ValueError):
                simulate(initial, steps=1)


if __name__ == "__main__": unittest.main()
