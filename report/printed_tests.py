"""Build the printed follow-up tables directly from the checked study results.

Reuses supplementary_tests.py. Prepared with OpenAI Codex (https://openai.com/codex/).
Running this script checks both report sources. It does not rerun the model.
"""
from html import escape
from pathlib import Path
import re
from supplementary_tests import build

# Localized text for the Russian edition of the report.
import json as _json
RU = _json.loads((Path(__file__).resolve().parents[0] / "Report.ru.json").read_text(encoding="utf-8"))


def tables(en):
    sections = build(en)
    def L(ru, english):
        return english if en else ru

    def group(source, n):
        results = [rows for _, _, _, data, count, rows in sections
                   if count == n and isinstance(data, str) and data.endswith(source)]
        if len(results) != 1:
            raise ValueError((source, n, len(results)))
        return results[0]

    def number(value, places):
        s = f"{value:.{places}f}".replace("-", "−")
        return s if en else s.replace(".", ",")

    def prob(p):
        if p == 1:
            return "1"
        if p >= 0.001:
            return number(p, 4)
        m, e = f"{p:.2e}".split("e")
        return f"{number(float(m), 2)}·10<sup>−{abs(int(e))}</sup>"

    def table(key, rows, names, statistic, first):
        labels = [first, L(RU["effect"], 'Effect'), L(RU["label_95_ci"], '95% CI'), statistic,
                  '<i>p</i>', L(RU["holm_i_p_i"], 'Holm <i>p</i>'), L(RU["reject_h_2"], 'Reject H₀')]
        output = [f'<table class="data compact" id="follow-{key}"><thead><tr>' +
                  "".join(f'<th scope="col">{s}</th>' for s in labels) + '</tr></thead><tbody>']
        for r, name in zip(rows, names, strict=True):
            assert r.n == "256" or r.test == 'B≠'
            share = r.unit == '%'
            digits = 2 if share else 5
            bounds = '[' + number(r.lo, digits) + L('; ', ', ') + number(r.hi, digits) + ']'
            stat = str(int(r.stat)) if share else number(r.stat, 5 if r.test == 'B≠' else 2)
            effect = number(r.estimate, digits) + ('%' if share else '')
            fields = [escape(name), effect, bounds, stat, prob(r.p), prob(r.holm),
                      L(RU["yes"], 'Yes') if r.holm < .05 else L(RU["no"], 'No')]
            output.append('<tr>' + ''.join(f'<td>{cell}</td>' for cell in fields) + '</tr>')
        output.append('</tbody></table>')
        return '\n'.join(output)

    rv = group('h3-rv-report-check/hypotheses.csv', 12)
    delta = group('h3-current-auction/summary.csv', 6)
    full = group('h2-hour-boundaries/results/h2.csv', 7)
    change = group('h2-hour-boundaries/results/h2.csv', 3)
    season = group('h2-news-seasonality/primary.csv', 2)
    execution = group('03-execution/hypotheses.csv', 64)
    limited = [r for r in execution if r.label.startswith(L(RU["limit_and_spread_2"], 'Limit and spread ·'))
               and (r.label.endswith('k=1') or 'H2 · k=3' in r.label)]
    assert len(limited) == 5 and 'H3_lag' in limited[2].label and 'H2' in limited[-1].label
    strikes = next(rows for _, title, _, _, _, rows in sections if title == L(RU["strikes_five"],'Strikes · Five'))
    five = next(r for r in strikes if r.label == 'H2 · k=1')
    label = L(RU["contrast_min"], 'Contrast · min')
    unit = L(RU["minute_suffix"], ' min')
    names = [L(RU["both_rules_2"],'Both rules') + ' · 1'] + [
        L(RU["full_hour"],'Full hour') + ' · ' + str(k) if full_hour else
        L(RU["full_blocks"],'Full blocks') + ' · ' + str(k)
        for k in (3,5,15) for full_hour in (True,False)]
    assert [r.test for r in delta] == ['K+', 'K+', 'K≠'] * 2
    delta_names = [name+' · '+str(k) for k in (1,5) for name in
                   L([RU["lag_fixed"], RU["current_fixed_2"], RU["current_lag"]],
                     ['Lag − fixed', 'Current − fixed', 'Current − lag'])]
    return {
        "rv":table("rv", rv, [r.label.replace('k=', '') + unit for r in rv], '<i>t</i> / <i>K</i>', L(RU["test_interval"], 'Test · interval')),
        "delta":table("delta",delta,delta_names,'<i>K</i>',label),
        "windows":table("windows",full+change,names+[L(RU["change"],'Change')+' · '+str(k) for k in (3,5,15)],'<i>t</i>',label),
        "mechanisms":table("mechanisms",season+[five]+limited,
            L([RU["flat_news_profile"], RU["flat_baseline_2"],RU["five_strikes"],'H1 · 1','H2 · 1',RU["h3_lag_1"],RU["h3_current_1"],'H2 · 3'],
              ['Flat news profile','Flat − baseline','Five strikes','H1 · 1','H2 · 1','H3 lag · 1','H3 current · 1','H2 · 3']),
            '<i>t</i> / <i>K</i>',label),
    }


def check_printed():
    for en, name in ((True, 'Report.html'), (False, RU["full_manuscript"])):
        source = Path(__file__).with_name(name).read_text(encoding="utf-8")
        for key, content in tables(en).items():
            assert content in source, (name, key)


if __name__ == '__main__':
    check_printed()
    print('Verified 36 printed follow-up comparisons in each language.')
