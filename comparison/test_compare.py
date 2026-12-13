# OpenAI Codex (https://openai.com/codex/).
"""Regression checks for incomplete panels and tied H3 pairs. Prepared with OpenAI Codex."""
import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import numpy as np

from compare import EXPECTED, observations, available_mean


class ComparisonTests(unittest.TestCase):
    def write_panel(self, path, keys, day=1.0):
        with (path / "replications.csv").open("w", newline="") as out:
            writer = csv.writer(out)
            writer.writerow(("seed", "depth", "gamma", "dynamic", "day", "previous", "last", "hour_change"))
            writer.writerows((*key, day, .3, .4, .1) for key in keys)

    def test_missing_seed_block(self):
        with TemporaryDirectory() as directory:
            path = Path(directory)
            self.write_panel(path, (key for key in EXPECTED if key[0] != 20261122))
            with self.assertRaisesRegex(ValueError, "20 missing scenarios"):
                observations(path)

    def test_nan_is_invalid_rv(self):
        with TemporaryDirectory() as directory:
            path = Path(directory)
            self.write_panel(path, [min(EXPECTED)], day=float("nan"))
            with self.assertRaisesRegex(ValueError, "invalid RV"):
                observations(path)

    def test_tied_resamples(self):
        means = available_mean(np.array([[0., 1.], [1., np.nan], [np.nan, np.nan]]))
        np.testing.assert_equal(means, [.5, 1., np.nan])
