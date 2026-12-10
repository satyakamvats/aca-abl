#!/usr/bin/env python3
import argparse,csv,json,pathlib

LLC_KB=256; LINE_BYTES=64; LLC_LINES=LLC_KB*1024//LINE_BYTES
POLICIES={
 "baseline":(0,0,"actual baseline policy must be read from fork"),
 "lru":(4,0,"4-bit way position per line"),
 "srrip":(2,0,"2-bit RRPV per line"),
 "ship":(2+14+1,14*0+49152,"2-bit RRPV + 14-bit signature + 1-bit outcome; 16Kx3-bit SHCT"),
 "pacman_m":(2,0,"2-bit RRPV plus prefetch bit"),
 "pacman_h":(2,0,"2-bit RRPV plus prefetch bit"),
 "pacman_hm":(2,0,"2-bit RRPV plus prefetch bit")}
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--out",default="results/storage.csv");args=ap.parse_args(); out=pathlib.Path(args.out);out.parent.mkdir(parents=True,exist_ok=True)
 fields=["policy","llc_lines","policy_bits_per_line","prefetch_bit_per_line","instrumentation_bits_per_line","table_bits","policy_bytes","prefetch_metadata_bytes","instrumentation_bytes","total_added_bytes","llc_budget_bytes","budget_fraction","notes"]
 with out.open("w",newline="",encoding="utf-8") as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
  for p,(bits,tbits,note) in POLICIES.items():
   prefetch=1 if p!="baseline" else 0; instr=1 if p!="baseline" else 0; pb=bits*LLC_LINES//8; mb=(prefetch*LLC_LINES+7)//8; ib=(instr*LLC_LINES+7)//8; total=pb+mb+ib+(tbits+7)//8
   w.writerow({"policy":p,"llc_lines":LLC_LINES,"policy_bits_per_line":bits,"prefetch_bit_per_line":prefetch,"instrumentation_bits_per_line":instr,"table_bits":tbits,"policy_bytes":pb,"prefetch_metadata_bytes":mb,"instrumentation_bytes":ib,"total_added_bytes":total,"llc_budget_bytes":LLC_KB*1024,"budget_fraction":total/(LLC_KB*1024),"notes":note})
 print(out)
if __name__=="__main__":main()
