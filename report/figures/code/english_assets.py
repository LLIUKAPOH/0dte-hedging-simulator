"""Build the English report figures and the standalone depth explorer.

Prepared with OpenAI Codex (https://openai.com/codex/).
Run with the v5 environment from any directory. The four original figure
scripts supply the data selection, calculations, plot design and filenames.
The interactive explorer reuses the full embedded results, without rerunning
the simulator or requiring access to the repository in a browser.
"""
from pathlib import Path
import json
import re
import runpy
from unittest.mock import patch

import matplotlib
matplotlib.use("Agg")
from matplotlib.figure import Figure
from matplotlib.text import Text
from matplotlib.ticker import FuncFormatter

CODE = Path(__file__).resolve().parent
REPORT = CODE.parents[1]
EN = REPORT / "figures/en"
SOURCE = REPORT.parent / "comparison/hedge-frequency-and-rv/h3-rv-depth/Глубина и хедж.html"
CYRILLIC = re.compile(r"[А-Яа-яЁё]")
PLOT_LABELS = {
    "Глубина рынка D, ×": "Market depth D (×)",
    "Весь день": "Full day",
    "Последний час минус предыдущий": "Final hour minus preceding hour",
    "Эффект хеджирования, п.п.": "Hedging effect (pp)",
    "Доля стабилизаций, %": "Pairs with lower RV (%)",
    "Положительная гамма": "Long gamma",
    "Отрицательная гамма": "Short gamma",
    "Глубина, ×": "Market depth (×)",
    "Среднее |расхождение|, %": "Mean absolute price gap (%)",
    "95%-ный ДИ среднего": "95% CI for the mean",
    "Среднее по 256 сценариям": "Mean across 256 scenarios",
    "Минут после развилки": "Minutes since the hedge freeze began",
    "Базовая v5": "Baseline v5",
    "Уход глубины\nпосле движения": "Depth falls after\na large price move",
    "Пять страйков": "Five strikes",
    "Пять страйков, равная\nгамма на открытии": "Five strikes with matched\nopening gamma",
    "Лимит цены и спред": "Price limit and spread",
    "H1 · дневной эффект": "H1 · Full-day effect",
    "H2 · усиление к закрытию": "H2 · Change in the final hour",
    "Контраст RV, п.п.": "RV contrast (pp)",
    "Дневные доходности": "Daily returns",
    "Модули дневных доходностей": "Absolute daily returns",
    "v5, среднее": "v5 mean",
    "v5, от 10-го до 90-го процентиля": "v5 10th–90th percentiles",
    "Все дилеры одновременно": "All dealers trade together",
    "Группы в разные минуты": "Dealer groups trade at staggered times",
    **{f"{i} мин": f"{i} min" for i in (1, 3, 5, 15)},
}


def label(value):
    """Localize axis, tick, legend and annotation text before export."""
    value = PLOT_LABELS.get(value, value)
    if CYRILLIC.search(value):
        raise ValueError(f"Missing translation for figure label {value!r}")
    return re.sub(r"(?<=\d),(?=\d)", ".", value)


def figures():
    EN.mkdir(parents=True, exist_ok=True)
    save = Figure.savefig

    def save_english(fig, destination, *args, **kwargs):
        # Reapply numerical formatting on each draw, including tight SVG exports.
        for ax in fig.axes:
            for axis in (ax.xaxis, ax.yaxis):
                original = axis.get_major_formatter()
                if isinstance(original, FuncFormatter):
                    axis.set_major_formatter(FuncFormatter(
                        lambda x, pos, fmt=original: label(fmt(x, pos))
                    ))
        for item in fig.findobj(match=Text):
            item.set_text(label(item.get_text()))
        dest = EN / Path(destination).name
        if dest.name == "replication.svg":
            # Keep the v5 threshold label below the dashed 50% reference line.
            for note in fig.axes[0].texts:
                x, y = note.get_position()
                if y < 0:
                    note.set_position((x, y - 11))
        elif dest.name == "market-acf.svg":
            fig.subplots_adjust(left=.103, bottom=.34)
            fig.axes[0].set_ylabel("Autocorrelation", fontsize=9)
            fig.text(.51, .141, "Lag (trading days)", ha="center", fontsize=9)
        elif dest.name == "hedge-timing.svg":
            fig.subplots_adjust(bottom=.347)
            fig.text(.51, .142, "Mean difference in daily RV (pp)", ha="center", fontsize=9)
        elif dest.name == "rolling-freeze.png":
            fig.tight_layout()
        save(fig, dest, *args, **kwargs)

    # Redirect only the drawing scripts' exports. Each uses its own style defaults.
    with patch.object(Figure, "savefig", save_english):
        for script in ("figures.py", "figures_price.py", "figures_robustness.py", "figures_validation.py"):
            with matplotlib.rc_context():
                runpy.run_path(str(CODE / script), run_name="__main__")


# Phrases occur in the controls, explanatory text and JS-generated captions.
# Translate only the interface. Never parse numbers into a new JSON payload.
INTERFACE = {
    'lang="ru"': 'lang="en"',
    "Глубина рынка и хеджирование · v5": "Market depth and hedging · v5",
    "Как глубина меняет эффект хеджа": "Market depth, hedging and realized volatility",
    "Модель v5 · 256 пар на каждой глубине · В активных режимах дилеры обновляют позицию одновременно по расписанию. В контрольном прогоне они держат начальный хедж до закрытия.":
        "Model v5 compares daily realized volatility (RV) in 256 paired scenarios at each depth. "
        "Under dynamic hedging, all dealers rebalance at the same scheduled times. "
        "Under fixed hedging, they hold the opening hedge until the close.",
    "Страницы анализа": "Tables and charts by dealer gamma",
    " · Таблица": " · Table",
    " · Графики": " · Charts",
    "Серия и способ измерения RV": "Scenario set and RV sampling",
    "Серия сценариев": "Scenario set",
    "Новые 256 сценариев": "New sample · 256 scenarios",
    "Прежние 256 · оба знака гаммы": "Earlier sample · both gamma signs",
    "Прежние 256 · исходная таблица H3 (+γ)": "Earlier sample · original H3 grid (+γ)",
    "Отсчёт блоков RV": "RV sampling",
    "От открытия": "Start at the open",
    "Среднее по сдвигам начала блока": "Average across all starting offsets",
    "Выбор глубины рынка": "Select market depth",
    "Глубина рынка по сетке": "Market depth on the simulation grid",
    "Глубина рынка": "Market depth",
    "Динамический хедж против фиксированного": "Dynamic versus fixed hedging",
    "Крупным шрифтом показано число пар со снижением дневной RV. Δ — средняя разность «динамический хедж минус фиксированный» в процентных пунктах. ДИ — индивидуальный 95%-ный интервал для среднего. Значимость большинства определяет тест знаков.":
        "Bold counts show how often dynamic hedging reduces daily RV. "
        "Δ is the mean paired difference in RV (dynamic minus fixed), in percentage points (pp). "
        "We report a pointwise 95% bootstrap confidence interval (CI) for each mean. "
        "The sign test assesses whether a majority of pairs shows a change in the same direction.",
    "Доля пар со снижением RV, %": "Share of pairs with lower daily RV under dynamic hedging (%)",
    "Линии соединяют исследованные глубины на логарифмической шкале. Точки отмечают значимое большинство. Пунктир по горизонтали соответствует 50%, вертикаль показывает выбранную глубину.":
        "The horizontal axis shows market depth on a log scale. "
        "Dots mark statistically significant majorities. "
        "The dashed line marks 50% and the vertical line indicates the selected depth.",
    "'ru-RU'": "'en-US'",
    ".replace('.',',')": "",
    "Большинство снижений": "Most pairs show lower RV",
    "Большинство повышений": "Most pairs show higher RV",
    "Без значимого большинства": "No significant majority",
    "Сценарии 48000000–48000255.": "Scenario IDs 48,000,000–48,000,255.",
    "Сценарии 45000000–45000255.": "Scenario IDs 45,000,000–45,000,255.",
    "Для каждого сценария RV усреднена по всем сдвигам начала блока. При сдвиге учитываются и короткие интервалы у открытия и закрытия.":
        "We include partial intervals at the open and close and average RV across all starting offsets within each scenario.",
    "Блоки доходностей отсчитываются от открытия каждой сессии.":
        "The first return interval starts at the open of each session.",
    "Для прежней серии таблицы опубликованы с отсчётом от открытия.":
        "The earlier sample uses return intervals starting at the open.",
    "Положительная гамма": "Long gamma",
    "Отрицательная гамма": "Short gamma",
    "графики по глубинам": "results across market depths",
    "таблица при глубине ": "results at depth ",
    "Прежняя таблица H3 при положительной гамме. Зелёный фон и точки отмечают большинство снижений после односторонней проверки с поправкой Холма по 369 тестам.":
        "Original H3 grid for long gamma. Green cells and dots mark a significant majority of RV reductions "
        "at the 5% level. The grid uses one-sided sign tests. The Holm adjustment covers the 360 cells "
        "and nine additional comparisons between the two extreme depths.",
    "Новая серия. Для сравнений с фиксированным хеджем поправка Холма охватывает 2 560 проверок по двум отсчётам RV.":
        "In the new sample, the Holm adjustment covers 2,560 comparisons with fixed hedging across both RV sampling methods.",
    "Прежняя серия. Для сравнений с фиксированным хеджем поправка Холма охватывает 1 280 проверок по двум знакам гаммы.":
        "In the earlier sample, the Holm adjustment covers 1,280 comparisons with fixed hedging across both gamma signs.",
    "Двусторонний тест знаков, уровень 5%. Зелёный фон означает значимое большинство снижений, персиковый — повышений.":
        "We use two-sided sign tests at the 5% level. Green cells mark a significant majority of decreases "
        "in RV and peach cells a significant majority of increases.",
    "Интервал хеджа": "Hedge interval",
    "RV по '+k+' мин": "'+k+'-min RV",
    " мин</th>": " min</th>",
    " п.п.</small>": " pp</small>",
    "Более 0,01 п.п. ↓": "Over 0.01 pp ↓",
    "ДИ [": "CI [",
    "fmt(r.ci_low)+'; '": "fmt(r.ci_low)+', '",
    "p Холма ": "Holm-adjusted p = ",
    "Хедж '+h+' мин": "'+h+'-min hedge interval",
    "Шаг RV '+k+' мин": "RV sampling interval · '+k+' min",
    "Доли по глубинам доступны в таблице на соседней странице.":
        "Open the table for this gamma sign to see the counts at each depth.",
    "</style>": """
#clockNote{margin-top:8px}
.settings label{max-width:100%;grid-template-columns:minmax(0,1fr)}
@media(max-width:550px){
    nav,.legend{display:grid;grid-template-columns:repeat(2,minmax(0,1fr))}
    nav a{text-align:center}
    .legend{gap:6px;font-size:.8rem}
}
</style>""",
}


def explorer():
    before, data_and_after = SOURCE.read_text(encoding="utf-8").split("const data=", maxsplit=1)
    payload, after = data_and_after.split(";\n", maxsplit=1)
    data = json.loads(payload)
    if [len(data[key]) for key in ("depths", "fresh", "signed", "reference")] != [40, 2560, 1280, 360]:
        raise ValueError("The depth grid changed. Review the test families before publishing.")
    ui = before + "const data=__PAYLOAD__;\n" + after
    for ru, en in INTERFACE.items():
        if ru not in ui:
            raise ValueError(f"Missing interface text {ru!r}")
        ui = ui.replace(ru, en)
    if CYRILLIC.search(ui):
        raise ValueError("Untranslated interface text in the depth explorer")
    ui = ui.replace("<script>", "<script>\n// Interactive table prepared with OpenAI Codex (https://openai.com/codex/).", 1)
    (REPORT / "H3-depth.html").write_text(ui.replace("__PAYLOAD__", payload), encoding="utf-8")


if __name__ == "__main__":
    figures()
    explorer()
