#!/usr/bin/env python3
import csv,pathlib,html
def svg(path,title,lines):
    body=[f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="420"><rect width="100%" height="100%" fill="white"/><text x="30" y="42" font-family="serif" font-size="24">{html.escape(title)}</text>']
    for i,line in enumerate(lines): body.append(f'<text x="40" y="{90+i*28}" font-family="monospace" font-size="16">{html.escape(line)}</text>')
    body.append('</svg>'); pathlib.Path(path).write_text('\n'.join(body),encoding='utf-8')
def main():
    out=pathlib.Path('figures');out.mkdir(exist_ok=True)
    summary=list(csv.DictReader(open('results/summary.csv',encoding='utf-8'))) if pathlib.Path('results/summary.csv').exists() else []
    storage=list(csv.DictReader(open('results/storage.csv',encoding='utf-8'))) if pathlib.Path('results/storage.csv').exists() else []
    svg(out/'figure_1_results_status.svg','Figure 1. Geometric-mean speedup status', ['No measured summary rows are present.' if not summary else f'{len(summary)} measured policy/config/suite/split groups.', 'Run scripts/parse_results.py on raw ChampSim outputs, then scripts/bootstrap_stats.py.'])
    svg(out/'figure_2_storage.svg','Figure 2. Added-state accounting', [f"{r['policy']}: {r['total_added_bytes']} bytes; {r['budget_fraction']} of 256 KB" for r in storage] or ['Storage accounting pending.'])
if __name__=='__main__':main()
