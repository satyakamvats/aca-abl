#!/usr/bin/env python3
"""Create a self-contained, filterable HTML campaign dashboard."""
import argparse
import csv
import html
import json
import pathlib


def read_csv(path):
    return list(csv.DictReader(open(path, encoding="utf-8", newline="")))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--metrics", required=True)
    ap.add_argument("--summary", required=True)
    ap.add_argument("--output", required=True)
    args = ap.parse_args()
    metrics = read_csv(args.metrics)
    summary = read_csv(args.summary)
    payload = json.dumps({"metrics": metrics, "summary": summary}, ensure_ascii=False)
    out = pathlib.Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(f'''<!doctype html>
<html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>P09 Full Campaign Dashboard</title>
<style>
:root {{ --navy:#123b5d; --blue:#246f9f; --pale:#eef5fb; --line:#d7e2ea; }}
body {{ margin:0; background:linear-gradient(135deg,#eef5fb,#fbfdff); color:#17202a; font:14px Segoe UI,Arial,sans-serif; }}
main {{ max-width:1500px; margin:0 auto; padding:30px 34px 60px; }}
h1 {{ color:var(--navy); margin:0 0 4px; }} h2 {{ color:#174d72; border-bottom:2px solid var(--line); padding-bottom:8px; margin-top:30px; }}
.subtitle {{ color:#607080; margin-top:0; }} .controls,.cards {{ display:flex; flex-wrap:wrap; gap:12px; }}
.control,.card {{ background:white; border:1px solid #e1e9ef; border-radius:10px; padding:12px 16px; box-shadow:0 3px 12px #d9e3ec; }}
label {{ display:block; color:#62727d; font-size:12px; margin-bottom:4px; }} select {{ min-width:170px; padding:8px; border:1px solid #b9cad7; border-radius:6px; }}
.card {{ min-width:150px; }} .card small {{ color:#62727d; display:block; }} .card strong {{ color:var(--navy); display:block; font-size:25px; margin-top:5px; }}
.note {{ background:#fff8df; border-left:6px solid #e0ad2f; border-radius:6px; padding:14px 16px; line-height:1.5; }}
.bars {{ background:white; border-radius:10px; padding:18px; box-shadow:0 2px 10px #d5dee6; }}
.barrow {{ display:grid; grid-template-columns:180px minmax(140px,1fr) 110px; align-items:center; gap:14px; margin:11px 0; }}
.bar {{ height:24px; border-radius:5px; background:linear-gradient(90deg,#1f648f,#65b7d4); min-width:3px; }}
table {{ border-collapse:separate; border-spacing:0; width:100%; background:white; font-size:12px; box-shadow:0 2px 10px #d5dee6; border-radius:8px; overflow:hidden; }}
th,td {{ border-bottom:1px solid #e1e8ee; padding:9px 10px; text-align:left; vertical-align:top; }} th {{ background:#1f5d85; color:#fff; }} tr:nth-child(even) {{ background:#f7fbfe; }}
.muted {{ color:#607080; }} .ok {{ color:#14734b; font-weight:700; }} .bad {{ color:#b33a2b; font-weight:700; }}
@media(max-width:900px) {{ main {{ padding:18px; }} .barrow {{ grid-template-columns:120px minmax(80px,1fr) 90px; }} table {{ font-size:10px; }} th,td {{ padding:6px; }} }}
</style></head><body><main>
<h1>P09 Full Campaign Dashboard</h1><p class="subtitle">Measured comparison of seven LLC policies across the fixed 32-trace P09 matrix.</p>
<div class="controls"><div class="control"><label>Bandwidth</label><select id="config"></select></div><div class="control"><label>Collection</label><select id="suite"></select></div><div class="control"><label>Split</label><select id="split"></select></div></div>
<div class="cards" id="cards"></div><h2>Speed-up comparison</h2><div class="note" id="note"></div><div class="bars" id="bars"></div>
<h2>Measured run table</h2><table><thead><tr><th>Policy</th><th>Suite</th><th>Split</th><th>Trace</th><th>IPC</th><th>Instructions</th><th>Cycles</th><th>LLC MPKI</th><th>Prefetch fills</th><th>Useless evictions</th><th>Status</th></tr></thead><tbody id="rows"></tbody></table>
<p class="muted">Generated from results/metrics.csv and results/summary.csv. Compare only rows with the same trace, bandwidth mode, warm-up, and simulation length.</p>
<script>const DATA={payload}; const M=DATA.metrics, S=DATA.summary;
const policies=['baseline','lru','srrip','ship','pacman_m','pacman_h','pacman_hm']; const names={{baseline:'DRRIP baseline',lru:'LRU',srrip:'SRRIP',ship:'SHiP-PC',pacman_m:'PACMan-M',pacman_h:'PACMan-H',pacman_hm:'PACMan-HM'}};
function opts(id,values){{const e=document.getElementById(id); e.innerHTML='<option value="all">All</option>'+values.map(x=>'<option>'+x+'</option>').join('');}}
opts('config',[...new Set(M.map(x=>x.config))]); opts('suite',[...new Set(M.map(x=>x.suite))]); opts('split',[...new Set(M.map(x=>x.split))]);
['config','suite','split'].forEach(id=>document.getElementById(id).onchange=render);
function selected(){{return M.filter(x=>['config','suite','split'].every(k=>document.getElementById(k).value==='all'||x[k]===document.getElementById(k).value));}}
function render(){{const rows=selected(); const key=x=>[x.config,x.suite,x.split,x.trace_id].join('|'); const base={{}}; rows.filter(x=>x.policy==='baseline').forEach(x=>base[key(x)]=+x.ipc); const by={{}}; rows.forEach(x=>{{if(x.policy!=='baseline'&&base[key(x)]){{(by[x.policy]??=[]).push(+x.ipc/base[key(x)]);}}}});
document.getElementById('cards').innerHTML=[['Completed rows',rows.filter(x=>x.status==='ok').length],['Traces',new Set(rows.map(x=>x.trace_id)).size],['Policies',new Set(rows.map(x=>x.policy)).size],['Average IPC',rows.length?(rows.reduce((a,x)=>a+(+x.ipc||0),0)/rows.length).toFixed(3):'—']].map(x=>'<div class="card"><small>'+x[0]+'</small><strong>'+x[1]+'</strong></div>').join('');
const eligible=Object.values(by).flat(); const max=Math.max(...eligible,1); document.getElementById('bars').innerHTML=policies.slice(1).map(p=>{{const a=by[p]||[]; const v=a.length?a.reduce((x,y)=>x+y,0)/a.length:null; return '<div class="barrow"><b>'+names[p]+'</b><div class="bar" style="width:'+(v?Math.max(3,v/max*100):3)+'%"></div><span>'+(v?v.toFixed(3)+'×':'No result')+'</span></div>';}}).join('');
document.getElementById('note').textContent=rows.length+' measured rows in this view. Bars show mean same-trace speed-up relative to DRRIP; higher is better.';
document.getElementById('rows').innerHTML=rows.map(x=>'<tr><td>'+names[x.policy]+'</td><td>'+x.suite+'</td><td>'+x.split+'</td><td>'+x.trace_id+'</td><td>'+x.ipc+'</td><td>'+x.instructions+'</td><td>'+x.cycles+'</td><td>'+x.llc_mpki+'</td><td>'+x.prefetch_fill_count+'</td><td>'+x.useless_prefetch_evictions+'</td><td class="'+(x.status==='ok'?'ok':'bad')+'">'+x.status+'</td></tr>').join('');}}
render();</script></main></body></html>''', encoding="utf-8")
    print(out)


if __name__ == "__main__":
    main()
