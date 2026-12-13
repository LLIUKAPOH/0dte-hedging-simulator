# OpenAI Codex (https://openai.com/codex/).
"""Locked seed list and grids for the H3 replication. OpenAI Codex."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SEEDS = tuple(range(44_000_000, 44_000_256))
OLD = (.5,.75,1.,1.25,1.5,1.75,2.,2.25,2.5,3.,4.,6.,8.,12.)
GRID = {
    "v4": sorted(set(OLD) | {i/100 for i in range(120,206,5)}),
    "v5": sorted(set(OLD) | {i/8 for i in range(24,53)}),
}
ANCHORS = {"v4":1.75,"v5":6.}
