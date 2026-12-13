# OpenAI Codex (https://openai.com/codex/).
"""Group consecutive tested depths into readable intervals. Generated with OpenAI Codex."""
import csv
from itertools import groupby
from pathlib import Path

HERE = Path(__file__).resolve().parent
STEPS = (1, 3, 5, 15)


def as_ranges(depths, selected):
    """Combine adjacent *grid points*; an omitted grid point breaks a range."""
    result = []
    for include, batch in groupby(depths, key=selected.__contains__):
        if include:
            values = [f"{d:g}".replace(".", ",") for d in batch]
            result.append(values[0] if len(values) == 1 else f"{values[0]}–{values[-1]}")
    return " / ".join(result) if result else "—"


def main():
    with (HERE / "winners.csv").open(newline="") as src:
        rows = list(csv.DictReader(src))
    depths = sorted({float(r["depth"]) for r in rows})
    lines = ["# Результаты прямых сравнений по глубинам", "",
             "Диапазон объединяет соседние проверенные точки сетки. Глубина дана в кратных базовой. "
             "Числа в столбцах альтернатив обозначают глубины, на которых соответствующее расписание "
             "дало значимо меньшую RV, чем хедж раз в 3 минуты. Эти столбцы могут пересекаться. "
             "В последнем столбце выбор между 3 минутами и альтернативами остался открытым.", ""]
    for clock, title in [("open", "От открытия"), ("pooled", "После усреднения фаз внутри сценария")]:
        lines += [f"## {title}", "",
                  "| Гамма | Шаг RV, мин | 3 мин обходят всех | 1 мин лучше 3 | 5 мин лучше 3 | 15 мин лучше 3 | Выбор открыт |",
                  "|---|---:|---|---|---|---|---|"]
        for sign in (1, -1):
            for k in STEPS:
                part = [r for r in rows if int(r["gamma"]) == sign and int(r["rv_minutes"]) == k and r["clock"] == clock]
                if len(part) != len(depths):
                    raise ValueError("Incomplete list of depth decisions")
                selected = [{float(r["depth"]) for r in part if r["winner"] == "3"}]
                selected.extend({float(r["depth"]) for r in part if str(h) in r["better_than_3"].split()}
                                for h in (1, 5, 15))
                selected.append({float(r["depth"]) for r in part if r["winner"] == "unresolved"})
                if set.union(*selected) != set(depths):
                    raise ValueError("Unclassified depth")
                fields = ["+" if sign == 1 else "−", str(k), *(as_ranges(depths, group) for group in selected)]
                lines.append("| " + " | ".join(fields) + " |")
        lines.append("")
    (HERE / "DEPTHS.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
