"""Repeat same workload three times with minimap closed and open, on chosen source tree."""
import sys
from pathlib import Path
R=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1];sys.path.insert(0,str(R/'tests'))
s=(R/'tests/perf59.py').read_text().replace('R=Path(__file__).resolve().parents[1]','R=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]').replace('import shutil, json, time','import shutil, json, time, sys')
a=s.index(' a=metrics();');end=s.index('assert not errors',a);body=s[a:end].strip().rstrip(';');s=s[:a]+''' for opened in [False,True]:
  pg.locator('#mini43').evaluate('(e,v)=>e.open=v',opened);pg.wait_for_timeout(200)
  for repeat in range(3):
   print('MINI',opened,'repeat',repeat,flush=True)
   '''+body+'\n   pg.wait_for_timeout(120)\n '+s[end:];exec(compile(s,'bench60','exec'))
