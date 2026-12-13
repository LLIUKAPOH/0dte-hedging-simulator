"""Build a self-contained Russian explorer. Code prepared with OpenAI Codex (https://openai.com/codex/)."""
from pathlib import Path
import argparse
import csv
import json

HERE=Path(__file__).resolve().parent
GRID=HERE.parents[1]/'hedge-frequency-and-rv/h3-schedule-grid-replication'
ROOT=HERE.parents[2]

def read(file):
    with file.open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f))

def build():
    original=json.loads((ROOT/'v5/results/tests.json').read_text())['tests']['H3_positive_gamma']
    pure=read(GRID/'summary.csv')
    mixed=read(HERE/'summary.csv')
    data={}
    for r in pure:
        key=':'.join([r['gamma'], str(float(r['depth'])).removesuffix('.0'),r['clock'],r['hedge'],r['rv_minutes']])
        assert key not in data and int(r['n'])==256
        data[key]=[int(r['wins']),int(r['losses']),float(r['mean_pp']),float(r['ci_low']),float(r['ci_high']),
                   float(r['p_holm']),r['direction'],int(r['lower_001']),int(r['higher_001'])]
    assert len(data)==2560
    mix={}
    for r in mixed:
        key=':'.join([r['buyers'],str(float(r['depth'])).removesuffix('.0'),r['clock'],r['hedge'],r['step'],r['window']])
        assert key not in mix and int(r['n'])==256
        mix[key]=[int(r['lower']),int(r['higher']),float(r['mean_pp']),float(r['rv']),float(r['fixed'])]
        if r['buyers'] in ('0','20') and r['window']=='day':
            prev=data[('1' if r['buyers']=='20' else '-1')+':'+key.split(':',1)[1].removesuffix(':day')]
            assert mix[key][:2]==prev[:2] and abs(mix[key][2]-prev[2])<1e-12
    assert len(mix)==1920
    assert original['statistic']==1 and original['n']==64 and not original['reject']
    payload={'depths':sorted({float(r['depth']) for r in pure}),'pure':data,'mix':mix}
    template=(HERE/'table.html.in').read_text()
    return template.replace('/*DATA*/',json.dumps(payload,allow_nan=False,separators=(',',':')))

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, nargs="?", default=ROOT / "output/H3-depth.html")
    parser.add_argument("--check", action="store_true", help="Verify the saved HTML without writing files")
    args = parser.parse_args()
    page = build().encode("utf-8")
    if args.check:
        if args.output.read_bytes() != page:
            raise SystemExit(f"{args.output} differs from the generated explorer")
        print("Verified 2,560 single-sign cells and 1,920 fixed-count cells in the saved HTML.")
    else:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_bytes(page)
