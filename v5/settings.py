# AI assistance: OpenAI Codex (https://openai.com/codex/).
"""Read the previously frozen inputs; no calibration at runtime. Code: OpenAI Codex."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RESPONSE_HASH = "a84c87f7242b0057b9d7046a445c71aecbb056d344c7dffd94a3cf4b357ab18d"

def read_verified(name, digest):
    raw = (ROOT / "data" / name).read_bytes()
    if hashlib.sha256(raw).hexdigest() != digest:
        raise ValueError(f"Frozen input hash mismatch: {name}")
    return json.loads(raw)

def fitted():
    response = read_verified("news_response.json", RESPONSE_HASH)
    fit = read_verified("v4_fit.json", response["volatility_params_hash"])
    model = dict(fit["volatility_model"], news_scale=response["amplitude"])
    return fit, model, response["news_pass"]
