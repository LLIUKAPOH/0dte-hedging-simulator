# OpenAI Codex (https://openai.com/codex/).
"""Check the frequency summary when all paired RVs coincide. Prepared with OpenAI Codex."""
import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

import summarize


class FrequencyTests(unittest.TestCase):
    def test_all_pairs_tied(self):
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "mechanism").mkdir()
            for path, columns in [(root, ["rv_frozen", "rv_1", "rv_5", "rv_15"]),
                                  (root / "mechanism", ["rv_filtered_1", "rv_filtered_5", "rv_filtered_15"])]:
                with (path / "raw.csv").open("w", newline="") as out:
                    writer = csv.writer(out)
                    writer.writerow(["seed", *columns])
                    for seed in range(45_000_000, 45_000_256):
                        writer.writerow([seed, *([1.] * len(columns))])
            with patch.object(summarize, "HERE", root):
                summarize.summarize()
            with (root / "summary.csv").open(newline="") as source:
                rows = list(csv.DictReader(source))
        self.assertEqual(len(rows), 6)
        for row in rows:
            self.assertEqual((row["ties"], row["nonzero"], row["fraction"]), ("256", "0", ""))
            self.assertEqual(float(row["p_holm"]), 1.)
            self.assertEqual(float(row["mean_pp"]), 0.)
