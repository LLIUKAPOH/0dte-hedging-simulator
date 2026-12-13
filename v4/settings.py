# AI assistance: OpenAI Codex (https://openai.com/codex/).
"""Immutable release selector; every path is local. Original code: OpenAI Codex."""
from pathlib import Path
import hashlib
import json

ROOT = Path(__file__).resolve().parent

def fitted():
    path = ROOT / "data/v4_fit.json"
    raw = path.read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    if digest != (ROOT / "data/fit.sha256").read_text().strip():
        raise ValueError("Frozen calibration hash mismatch; validate calibration before use.")
    fit = json.loads(raw)
    release = json.loads((ROOT / "release.json").read_text())
    return fit, fit[release["model_key"]], digest
