# AI assistance: OpenAI Codex (https://openai.com/codex/).
"""Invariants of minute-scale empirical calibration. Generated with OpenAI Codex."""
import math
import unittest
from unittest.mock import patch
import hashlib
import tempfile
from pathlib import Path
from zipfile import ZipFile

from support.calibration import MEMBER, describe_sessions, sessions_from_archive


class SessionFilterTest(unittest.TestCase):
    def test_regular_session_does_not_import_overnight_jump(self):
        rows = ["timestamp,open,close,session"]
        first = "2022-08-01"
        second = "2022-08-02"
        # Two flat days with a large overnight gap and a partial third session.
        for date, price, size in [(first, 100, 390), (second, 110, 390), ("2022-08-03", 120, 1)]:
            rows.append(f"{date} 09:29:00,90,90,pre")
            for i in range(size):
                hour, minute = divmod(570 + i, 60)
                rows.append(f"{date} {hour:02}:{minute:02}:00,{price},{price},reg")
        raw = ("\n".join(rows) + "\n").encode()
        with tempfile.TemporaryDirectory() as tmp, patch("support.calibration.MEMBER_SHA256", hashlib.sha256(raw).hexdigest()):
            path = Path(tmp) / "sample.zip"
            with ZipFile(path, "w") as z:
                z.writestr(MEMBER, raw)
            days, excluded = sessions_from_archive(path)
        self.assertEqual(excluded, {"2022-08-03": 1})
        self.assertEqual(days, {first: [0.0]*390, second: [0.0]*390})

    def test_daily_and_hour_windows_use_equal_length_log_returns(self):
        returns = [0.0]*270 + [0.001]*60 + [-0.002]*60
        metrics = describe_sessions([returns])
        self.assertAlmostEqual(metrics["rv_prev_hour"], math.sqrt(60)*0.001)
        self.assertAlmostEqual(metrics["rv_last_hour"], math.sqrt(60)*0.002)
        self.assertAlmostEqual(metrics["daily_rv_mean"], math.sqrt(60*5e-6))
