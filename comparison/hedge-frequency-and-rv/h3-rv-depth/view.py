# OpenAI Codex (https://openai.com/codex/).
"""Build a self-contained depth selector and plot from the published statistics. Prepared with OpenAI Codex."""
import base64
import csv
from io import BytesIO
import json
from pathlib import Path
# In a complete checkout the shared viewer includes both dealer positions.
# Older standalone packages still build the original positive-gamma display.
if __name__ == "__main__":
    expanded = Path(__file__).resolve().parents[1] / "h3-signed-rv-depth" / "build_view.py"
    if expanded.is_file():
        import runpy
        runpy.run_path(str(expanded), run_name="__main__")
        raise SystemExit(0)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator

HERE = Path(__file__).resolve().parent
with (HERE / 'summary.csv').open() as f:
    rows = [{k:float(v) for k,v in r.items()} for r in csv.DictReader(f)]
depths = sorted({r['depth'] for r in rows})
fig, axes = plt.subplots(1, 3, figsize=(12,3.4), sharey=True, layout="constrained")
for ax, step in zip(axes, (1,5,15)):
    ax.axhline(50, linestyle='--', color='#a3aca9', linewidth=1)
    for hedge, color in zip((1,5,15), ('#07766c','#a34414','#5456a6')):
        part = sorted((r for r in rows if r['hedge']==hedge and r['rv_minutes']==step),key=lambda r:r['depth'])
        ax.plot([r['depth'] for r in part],[100*r['fraction'] for r in part],color=color,linewidth=2)
        hit=[r for r in part if r['p_holm']<.05]
        ax.scatter([r['depth'] for r in hit],[100*r['fraction'] for r in hit],color=color,s=12)
    ax.set_xscale('log',base=2)
    ax.xaxis.set_major_locator(FixedLocator([.5,1,2,4,8,12]))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x,_:f'{x:g}'.replace('.',',')))
    ax.xaxis.set_minor_locator(NullLocator())
    ax.set_title(f'Шаг RV {step} мин',loc='left',fontweight='bold')
    ax.set_xlabel('Глубина, ×')
    ax.set_ylim(-3,103)
    ax.set_yticks([0,25,50,75,100])
    ax.spines[['top','right']].set_visible(False)
    ax.grid(alpha=.14)
axes[0].set_ylabel('Пар со снижением RV, %')
out=BytesIO()
fig.savefig(out,format='png',dpi=150)
plt.close(fig)
html = """<!DOCTYPE html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>H3 · Глубина и хеджирование</title><style>
*{box-sizing:border-box}body{margin:0;color:#163d40;background:#f5f7f5;font:16px/1.5 Arial,sans-serif}main{max-width:1100px;margin:auto;padding:32px 24px 55px}h1{font-size:clamp(1.8rem,5vw,2.8rem);line-height:1.12;margin:10px 0}h2{margin:0 0 8px}p{margin:8px 0 18px}.block{background:white;border:1px solid #d3ddda;border-radius:10px;padding:22px;margin:18px 0}.controls{display:flex;align-items:center;gap:15px;flex-wrap:wrap}input{accent-color:#07766c;flex:1;min-width:120px}select{font:inherit;padding:4px 6px}.scroll{overflow-x:auto}table{width:100%;min-width:650px;border-collapse:collapse;margin:12px 0}th,td{text-align:left;padding:10px;border-bottom:1px solid #c8d5d1}th{background:#eaf2ef}td strong,td span{display:block}td strong{font-size:1.2rem}td span,small{font-size:.80rem}td.hit{background:#e3f5ed}img{width:100%;min-width:650px}.legend{display:flex;flex-wrap:wrap;gap:20px;font-weight:bold}.note{color:#476365;font-size:.9rem}
</style><main><h1>Как глубина меняет эффект хеджа</h1><p>v5 · Положительная гамма · 256 пар на каждой глубине · Контроль удерживает начальный хедж до закрытия.</p>
<section class="block"><div class="controls"><label for="pick"><b>Глубина рынка</b></label><select id="pick"></select><input id="slider" aria-label="Глубина по сетке" type="range" min="0" max="39"></div>
<div class="scroll"><table><thead><tr><th>Интервал хеджа</th><th>RV по 1 мин</th><th>RV по 5 мин</th><th>RV по 15 мин</th></tr></thead><tbody id="body"></tbody></table></div>
<div class="note">В ячейке — число пар со снижением RV, средняя разность «динамический − фиксированный» в п.п., индивидуальный 95%-ный бутстрэп-интервал и p Холма. Цветом выделено значимое большинство снижений.</div></section>
<section class="block"><h2>Доля снижений на всей сетке</h2><div class="legend"><span style="color:#07766c">Хедж 1 мин</span><span style="color:#a34414">Хедж 5 мин</span><span style="color:#5456a6">Хедж 15 мин</span></div><div class="scroll"><img alt="Доля пар со снижением RV в зависимости от глубины для каждого расписания и шага RV" src="data:image/png;base64,@IMG@"></div><div class="note">Точки отмечают значимое большинство после поправки Холма по 369 проверкам. Линии соединяют проверенные глубины. Обе сетки времени начинаются при открытии.</div></section></main>
<script>const rows=@ROWS@, depths=@DEPTHS@;
const pick=document.getElementById('pick'),slider=document.getElementById('slider'),body=document.getElementById('body');
const fmt=x=>x.toLocaleString('ru-RU',{maximumSignificantDigits:4});
depths.forEach((d,i)=>pick.add(new Option(fmt(d)+'×',i)));
function draw(i){pick.value=i;slider.value=i;body.innerHTML=[1,5,15].map(h=>'<tr><th>'+h+' мин</th>'+[1,5,15].map(k=>{
const r=rows.find(x=>x.depth===depths[i]&&x.hedge===h&&x.rv_minutes===k);
return '<td class="'+(r.p_holm<.05?'hit':'')+'"><strong>'+r.wins+'/256</strong><span>Δ '+fmt(r.mean_pp)+' п.п.</span><span>ДИ ['+fmt(r.ci_low)+'; '+fmt(r.ci_high)+']</span><small>p = '+(r.p_holm<.0001?r.p_holm.toExponential(2):fmt(r.p_holm))+'</small></td>'}).join('')+'</tr>').join('');}
pick.onchange=()=>draw(+pick.value);slider.oninput=()=>draw(+slider.value);draw(depths.indexOf(1));</script></html>"""
(HERE/'Глубина и хедж.html').write_text(html.replace('@IMG@',base64.b64encode(out.getvalue()).decode())
                                        .replace('@ROWS@',json.dumps(rows)).replace('@DEPTHS@',json.dumps(depths)),
                                        encoding='utf-8')
