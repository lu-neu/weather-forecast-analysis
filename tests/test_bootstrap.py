import unittest

import numpy as np

from src.bootstrap import paired_block_bootstrap


class TestBootstrap(unittest.TestCase):

    def test_constant_improvement(self):
        baseline = [2, 3, 4, 5]
        model = [1, 2, 3, 4]

        result = paired_block_bootstrap(
            baseline, model, block_size=2
        )

        self.assertAlmostEqual(result["improvement"], 1.0)
        self.assertAlmostEqual(result["ci_lower"], 1.0)
        self.assertAlmostEqual(result["ci_upper"], 1.0)

    def test_reproducibility(self):
        baseline = [2, 4, 3, 5, 1, 6]
        model = [1, 3, 2, 4, 2, 3]

        result_1 = paired_block_bootstrap(
            baseline, model, block_size=2, random_state=42
        )

        result_2 = paired_block_bootstrap(
            baseline, model, block_size=2, random_state=42
        )

        self.assertEqual(result_1, result_2)

    def test_invalid_inputs(self):
        with self.assertRaises(ValueError):
            paired_block_bootstrap(
                [1, 2, 3], [1, 2], block_size=2
            )

        with self.assertRaises(ValueError):
            paired_block_bootstrap(
                [1, np.nan], [1, 2], block_size=2
            )

        with self.assertRaises(ValueError):
            paired_block_bootstrap(
                [1, 2], [1, 2], block_size=3
            )