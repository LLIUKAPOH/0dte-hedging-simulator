"""Build the project's offline H3 depth explorer. Prepared with OpenAI Codex."""
import csv
import json
from itertools import product
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "h3-rv-depth"
NEW = HERE.parent / "h3-schedule-grid-replication"
OUTPUT = ORIGINAL / "Глубина и хедж.html"
STEPS = (1, 3, 5, 15)


def read_cells(path, dataset):
    direct = dataset == "direct"
    schedule = "reference" if direct else "hedge"
    cells = []
    with path.open(encoding="utf-8", newline="") as source:
        for row in csv.DictReader(source):
            cell = {key: int(row[key]) for key in (schedule, "rv_minutes", "wins", "losses", "ties", "n")}
            cell.update({key: float(row[key]) for key in
                         ("depth", "fraction", "mean_pp", "ci_low", "ci_high", "p_holm")})
            if dataset == "historical":
                cell.update(gamma=1, direction="lower" if cell["p_holm"] < .05 else "inconclusive")
            else:
                cell.update(gamma=int(row["gamma"]), direction=row["direction"])
            cell["clock"] = row.get("clock", "open")
            if dataset in ("new", "direct"):
                for key in ("lower_001", "higher_001"):
                    cell[key] = int(row[key])
            cells.append(cell)
    return cells


def validate(cells, depths, signs, hedges, steps, clocks, schedule="hedge"):
    keys = {(r["gamma"], r["depth"], r[schedule], r["rv_minutes"], r["clock"]) for r in cells}
    expected = set(product(signs, depths, hedges, steps, clocks))
    if keys != expected or len(cells) != len(expected):
        raise ValueError(f"Incomplete or duplicated table for {schedule}, {clocks}")


def main():
    reference = read_cells(ORIGINAL / "summary.csv", "historical")
    signed = read_cells(HERE / "summary.csv", "signed")
    depths = sorted({r["depth"] for r in reference})
    if len(depths) != 40:
        raise ValueError("Expected the project's 40 depths")
    validate(reference, depths, [1], [1, 5, 15], [1, 5, 15], ["open"])
    validate(signed, depths, [-1, 1], STEPS, STEPS, ["open"])
    payload = {"signed": signed, "reference": reference, "depths": depths}
    if NEW.is_dir():
        fresh = read_cells(NEW / "summary.csv", "new")
        direct = read_cells(NEW / "direct.csv", "direct")
        validate(fresh, depths, [-1, 1], STEPS, STEPS, ["open", "pooled"])
        validate(direct, depths, [-1, 1], [1, 5, 15], STEPS, ["open", "pooled"], "reference")
        payload.update(fresh=fresh, direct=direct)
    template = (HERE / "view_template.html.in").read_text(encoding="utf-8")
    contents = json.dumps(payload, allow_nan=False, separators=(",", ":"))
    OUTPUT.write_text(template.replace("/*TABLE_DATA*/", contents), encoding="utf-8")


if __name__ == "__main__":
    main()
