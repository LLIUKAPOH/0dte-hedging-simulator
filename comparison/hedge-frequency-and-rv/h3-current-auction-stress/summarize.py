# Implementation prepared with OpenAI Codex (https://openai.com/codex/).
"""H3 on the current-price stress panel. The independent observation is a seed."""
from functools import lru_cache
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile
from typing import NamedTuple

import numpy as np
import pandas as pd
from scipy.stats import binomtest

HERE = Path(__file__).resolve().parent
grid_spec = spec_from_file_location("previous_grid_summary", HERE.parent / "h3-schedule-grid-replication/summarize.py")
grid = module_from_spec(grid_spec)
grid_spec.loader.exec_module(grid)
sys.path.insert(0, str(HERE.parents[1] / "hypothesis-checks/agent-population-behavior"))
from population_study import SCENARIOS
from holm_history import current_effects

MODES = ("fixed", "lag", "current")
SEEDS = np.arange(48_000_000, 48_000_256)
COMPOSITION = ("depth_only", "flow_only")
FLOW = ("news_half", "news_double", "client_half", "client_double")


class Cell(NamedTuple):
    scenario: str
    depth: float
    units: int
    hedge: int
    window: str
    rv_minutes: int
    clock: str


def expected_cells():
    configurations = {("base", depth, 650) for depth in grid.DEPTHS}
    configurations.update((s, 1.0, 650) for s in (*SCENARIOS, *COMPOSITION, *FLOW))
    configurations.update(("base", 1.0, units) for units in (0, 325, 1300))
    days = {Cell(s, d, u, h, "day", k, c)
            for s, d, u in configurations for h in grid.STEPS for k in grid.STEPS
            for c in ("open", "phase_mean")}
    hours = {Cell(s, 1., 650, 1, w, k, "phase_mean") for s in (*SCENARIOS, *COMPOSITION)
             for w in ("previous", "last") for k in grid.STEPS}
    return days | hours


def read_panel(path):
    frame = pd.read_csv(path, converters={mode: float for mode in MODES}).sort_values("seed")
    panel = {}
    for key, group in frame.groupby(list(Cell._fields), sort=True):
        np.testing.assert_array_equal(group.seed.to_numpy(), SEEDS, err_msg=f"Wrong seeds for {key}")
        values = group[list(MODES)].to_numpy()
        if not np.isfinite(values).all() or (values < 0).any():
            raise ValueError(f"Invalid RV for {key}")
        panel[Cell(*key)] = values
    expected = expected_cells()
    if panel.keys() != expected:
        raise ValueError(f"Missing cells {expected - panel.keys()}; extra {panel.keys() - expected}")
    for key, values in panel.items():
        if key.rv_minutes == 1 and key.window == "day" and key.clock == "phase_mean":
            np.testing.assert_array_equal(values, panel[key._replace(clock="open")])
        if key.units == 0:
            np.testing.assert_array_equal(values[:, 1], values[:, 0])
            np.testing.assert_array_equal(values[:, 2], values[:, 0])
    return panel


@lru_cache(maxsize=None)
def p_more_declines(wins, n):
    if n == 0:
        return 1.
    return binomtest(wins, n, alternative="greater").pvalue


def make_tables(panel):
    summary, direct = [], []
    effects, differences = [], []
    h3_family, rule_family = [], []
    for key, values in panel.items():
        fixed, lag, current = values.T
        infer = key.window == "day" and key.clock == "phase_mean" and key.units > 0 and key.scenario not in COMPOSITION
        for contrast, delta in (("current-fixed", current - fixed), ("current-lag", current - lag),
                                ("lag-fixed", lag - fixed)):
            row = dict(**key._asdict(), contrast=contrast, **grid.describe(delta),
                       family="descriptive", p_holm=None, direction=None)
            if infer and contrast == "current-fixed":
                row.update(family="H3", p=p_more_declines(row["wins"], row["nonzero"]))
                h3_family.append(row)
            elif infer and contrast == "current-lag":
                row["family"] = "current_vs_lag"
                rule_family.append(row)
            else:
                row["p"] = None
            summary.append(row)
            effects.append(delta)
    # Include the historical signs for Holm only. The extra records never
    # enter the eligible panel, the bootstrap or the exported tables.
    excluded = current_effects()
    extra_h3, extra_rule = [], []
    for h in grid.STEPS:
        for x, y in zip(excluded[h, "current"], excluded[h, "lag"], strict=True):
            row = grid.describe(x)
            row["p"] = p_more_declines(row["wins"], row["nonzero"])
            extra_h3.append(row)
            extra_rule.append(grid.describe(x - y))
    for eligible, extra in ((h3_family, extra_h3), (rule_family, extra_rule)):
        assert len(eligible) == 1008 and len(extra) == 16
        grid.adjust(eligible + extra)

    for depth in grid.DEPTHS:
        for step in grid.STEPS:
            target = Cell("base", depth, 650, 3, "day", step, "phase_mean")
            for alternative in grid.ALTERNATIVES:
                delta = panel[target][:, 2] - panel[target._replace(hedge=alternative)][:, 2]
                direct.append(dict(**target._asdict(), reference=alternative, **grid.describe(delta),
                                   family="hedge_3_vs_1_5_15", p_holm=None, direction=None))
                differences.append(delta)
    if len(direct) != 480:
        raise ValueError("Unexpected number of direct schedule comparisons")
    grid.adjust(direct)

    weights = grid.bootstrap_weights(len(SEEDS))
    grid.intervals(summary, effects, weights)
    grid.intervals(direct, differences, weights)
    winners = []
    for offset in range(0, len(direct), len(grid.ALTERNATIVES)):
        rows = direct[offset:offset + len(grid.ALTERNATIVES)]
        cell = Cell(**{name: rows[0][name] for name in Cell._fields})
        fixed, _, current = panel[cell].T
        winners.append(dict(**cell._asdict(), **grid.classify(rows, (current - fixed).mean()),
                            all_three_mean_advantage_above_001=all(r["mean_pp"] < -.01 for r in rows)))
    return summary, direct, winners


def write(name, rows):
    with NamedTemporaryFile(dir=HERE, mode="w", delete=False, newline="") as handle:
        pd.DataFrame(rows).to_csv(handle, index=False)
    Path(handle.name).replace(HERE / name)


if __name__ == "__main__":
    tables = make_tables(read_panel(HERE / "pairs.csv.gz"))
    for name, rows in zip(("summary.csv", "schedule_direct.csv", "schedule_winners.csv"), tables, strict=True):
        write(name, rows)
