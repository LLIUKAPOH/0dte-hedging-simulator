"""Render the two self-contained README graphics from v5. No JS or external fonts.

Run after build.py. Code prepared with OpenAI Codex (https://openai.com/codex/).
"""
import argparse
import csv
import json
import math
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
BLUE, ORANGE = "#2147b1", "#bf501b"


def path(points):
    return "M" + " ".join(f"{x:.2f},{y:.2f}" for x, y in points)


def cover(narrow):
    # The same example as in the linked replay. Both indices start the day at 100.
    page = (ROOT / "output/index.html").read_text(encoding="utf-8")
    data = json.loads(page.split('id="data">', 1)[1].split("</script>", 1)[0])
    assert data["depths"][0] == 0.5 and data["seed"] == 20261122
    lines = []
    for mode in data["series"]["-1"][0]["replay"]:
        session = mode[2]
        prices = [100 * math.exp(sum(session[:m]) / data["scale"]) for m in range(330, 391)]
        assert min(prices) > 99.7 and max(prices) < 100.5
        lines.append(path((614 + i * 7.75, 210 - (p - 100) * 235) for i, p in enumerate(prices)))
    if narrow:
        width, height, offset, tick = 560, 446, "-535 110", 21
        heading = '''<text x="24" y="36" font-size="21" font-weight="600">Financial Mathematics</text>
<text x="536" y="36" class="small" text-anchor="end">HSE University  /  2026</text>
<path d="M24 54H536" stroke="#9cb8f2"/>
<text x="22" y="104" font-size="38" font-weight="700" letter-spacing="-1" textLength="514" lengthAdjust="spacingAndGlyphs">0DTE hedging &amp; market depth</text>
<text x="24" y="140" class="small">Call sellers  /  0.5× depth  /  Final hour</text>
<path d="M24 177h48" stroke="white" stroke-width="3.4"/>
<text x="84" y="184" font-size="22">Rebalanced</text>
<path d="M284 177h48" stroke="#ffb784" stroke-dasharray="8 4" stroke-width="3.4"/>
<text x="344" y="184" font-size="22">Fixed hedge</text>'''
    else:
        width, height, offset, tick = 1120, 356, "0 0", 19
        heading = '''<path d="M45 68H1075 M282 26V48" stroke="#9cb8f2"/>
<text x="45" y="44" font-size="21" font-weight="600">Financial Mathematics</text>
<text x="298" y="44" class="small">HSE University  /  2026</text>
<text x="42" y="165" class="head" textLength="454" lengthAdjust="spacingAndGlyphs">0DTE hedging</text>
<text x="42" y="241" class="head" textLength="487" lengthAdjust="spacingAndGlyphs">&amp; market depth</text>
<text x="46" y="309" class="small">Call sellers  /  0.5× depth  /  Final hour</text>
<path d="M648 37H694" stroke="white" stroke-width="3.4"/>
<text x="705" y="44" font-size="21">Rebalanced</text>
<path d="M874 37H917" stroke="#ffb784" stroke-dasharray="8 4" stroke-width="3.4"/>
<text x="930" y="44" font-size="21">Fixed hedge</text>'''
    return f'''<svg id="still" xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">
<title id="title">0DTE hedging and market depth</title>
<desc id="desc">Last hour of one simulation. Call sellers at half depth, seed 20261122, third measured session. Price indices start the day at 100. In this example the rebalanced market swings more near the close.</desc>
<style>
text{{font-family:"Helvetica Neue",Arial,sans-serif;fill:white}}
.head{{font-size:71px;font-weight:700;letter-spacing:-2.1px}}
.small{{font-size:21px;fill:#e3eeff}}
.tick{{font-size:{tick}px;fill:#cfdeff}}
@media (prefers-reduced-motion:no-preference){{
 .wipe{{animation:scan 4.5s ease-in-out both}}
 .pointer{{animation:scan 4.5s ease-in-out both,fade 4.5s both}}
 @keyframes scan{{from{{transform:translateX(-465px)}}to{{transform:translateX(0)}}}}
 @keyframes fade{{0%,100%{{opacity:0}}10%,86%{{opacity:.64}}}}
}}
#still:target *{{animation:none!important}}
</style>
<defs>
 <clipPath id="reveal"><rect class="wipe" x="610" y="80" width="472" height="212"/></clipPath>
 <g id="paths" fill="none" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round">
  <path d="{lines[1]}" stroke="#fff"/>
  <path d="{lines[0]}" stroke="#ffb784" stroke-dasharray="9 6"/>
 </g>
</defs>
<rect width="{width}" height="{height}" rx="11" fill="#203f9d"/>
{heading}
<g transform="translate({offset})">
<g stroke="#99b7ff" stroke-opacity=".36" fill="none">
 <path d="M614 116H1079 M614 163H1079 M614 210H1079 M614 257H1079"/>
</g>
<g class="tick" text-anchor="end"><text x="603" y="122">100.4</text><text x="603" y="169">100.2</text><text x="603" y="216">100.0</text><text x="603" y="263">99.8</text></g>
<use href="#paths" opacity=".20"/>
<g clip-path="url(#reveal)"><use href="#paths"/></g>
<path class="pointer" d="M1079 92V282" stroke="#fff" stroke-width="1.6" opacity="0"/>
<g class="tick"><text x="614" y="309">15:00</text><text x="846" y="309" text-anchor="middle">15:30</text><text x="1079" y="309" text-anchor="end">16:00</text></g>
</g>
</svg>
'''


def depth_chart(narrow):
    with (ROOT / "v5/results/sensitivity.csv").open(encoding="utf-8", newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["gamma"] == "-1"]

    if narrow:
        width, height = 560, 510
        left, right, bottom = 90, 515, 410
        previous, last = (24, 87), (290, 87)
        title = (24, 44)
    else:
        width, height = 1080, 498
        left, right, bottom = 113, 998, 398
        previous, last = (408, 42), (745, 42)
        title = (36, 50)

    def x(depth):
        return left + (float(depth) - .5) * (right - left) / 1.5

    def y(value):
        return bottom - 3400 * float(value)

    elements = []
    for value in (0.08, 0.06, 0.04, 0.02, 0):
        grid_y = y(value)
        elements.append(f'<path d="M{left-13} {grid_y:.1f}H{right+20}" stroke="#c4d2ea" stroke-width="1.4"/>')
        elements.append(f'<text x="{left-25}" y="{grid_y+7:.1f}" text-anchor="end">{value:.2f}</text>')
    for key, color in [("previous", BLUE), ("last", ORANGE)]:
        series = [r for r in rows if r["window"] == key]
        assert len(series) == 5
        # Separate paired error bars at each depth, especially at 2×.
        offset = -9 if key == "previous" else 9
        curve = path((x(r["depth"]) + offset, y(r["mean_pp"])) for r in series)
        elements.append(f'<g stroke="{color}" stroke-width="2" fill="{color}">')
        elements.append(f'<path fill="none" d="{curve}" opacity=".23" stroke-width="4"/>')
        elements.append(f'<path class="trace {key}" pathLength="100" '
                        f'd="{curve}" fill="none" stroke-width="4"/>')
        for r in series:
            u, v = x(r["depth"]) + offset, y(r["mean_pp"])
            a, b = y(r["ci95_low"]), y(r["ci95_high"])
            elements.append(f'<path d="M{u} {a:.2f}V{b:.2f} M{u-7} {a:.2f}h14 M{u-7} {b:.2f}h14"/>')
            if key == "previous":
                elements.append(f'<circle cx="{u}" cy="{v:.2f}" r="5"/>')
                elements.append(f'<text x="{u-offset}" y="{bottom+41}" stroke="none" fill="#193661" '
                                f'text-anchor="middle">{float(r["depth"]):g}×</text>')
            else:
                elements.append(f'<rect x="{u-5}" y="{v-5:.2f}" width="10" height="10"/>')
        elements.append("</g>")
    marks = "\n".join(elements)
    return f'''<svg id="still" xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">
<title id="title">Hedging effect by market depth for call sellers</title>
<desc id="desc">For call sellers, the mean effect on hourly realized volatility is larger in the final hour at every depth. At half depth it rises from 0.03087 to 0.06909 percentage points. Vertical bars show 95% intervals for each estimate.</desc>
<style>
text{{font:23px "Helvetica Neue",Arial,sans-serif;fill:#183261}}
@media (prefers-reduced-motion:no-preference){{
 .trace{{stroke-dasharray:100;animation:draw 2.7s cubic-bezier(.32,.1,.35,1) both}}
 .last{{animation-delay:.55s}}
 @keyframes draw{{from{{stroke-dashoffset:100}}to{{stroke-dashoffset:0}}}}
}}
#still:target *{{animation:none!important}}
</style>
<rect x="1" y="1" width="{width-2}" height="{height-2}" rx="10" fill="white" stroke="#c7d6f0" stroke-width="2"/>
<text x="{title[0]}" y="{title[1]}" style="font-size:26px;font-weight:600">Effect on hourly RV (pp)</text>
<g transform="translate({previous[0]} {previous[1]})">
 <path d="M0 0h48" stroke="{BLUE}" stroke-width="4"/><circle cx="24" cy="0" r="6" fill="{BLUE}"/>
 <text x="59" y="8">14:00–15:00 ET</text>
</g>
<g transform="translate({last[0]} {last[1]})">
 <path d="M0 0h48" stroke="{ORANGE}" stroke-width="4"/><rect x="18" y="-6" width="12" height="12" fill="{ORANGE}"/>
 <text x="59" y="8">15:00–16:00 ET</text>
</g>
{marks}
<text x="{(left+right)/2}" y="{bottom+79}" text-anchor="middle">Market depth</text>
</svg>
'''


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for name, build in [("session", cover), ("market-depth", depth_chart)]:
        for narrow in (False, True):
            suffix = "-mobile" if narrow else ""
            target = Path(__file__).with_name(f"{name}{suffix}.svg")
            contents = build(narrow).encode("utf-8")
            ET.fromstring(contents)
            if args.check:
                if target.read_bytes() != contents:
                    raise SystemExit(f"Rebuild {target.name} with python report/explorer/figures.py")
            else:
                target.write_bytes(contents)
