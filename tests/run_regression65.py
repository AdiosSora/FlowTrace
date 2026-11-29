"""Run all browser functional/regression tests serially; excludes measurement/helper scripts."""
from pathlib import Path
import subprocess,sys,json,time
root=Path(__file__).resolve().parents[1]; files=sorted(p for p in (root/'tests').glob('*.py') if p.stem not in ('ui_source','run_regression65') and not p.stem.startswith(('perf','measure')));results=[]
for p in files:
 t=time.monotonic();print('\n=== '+p.name+' ===',flush=True)
 try: rc=subprocess.run([sys.executable,'-u',str(p)],cwd=root,timeout=180).returncode
 except subprocess.TimeoutExpired:rc=124
 results.append(dict(name=p.name,code=rc,seconds=round(time.monotonic()-t,1)))
print(json.dumps(results,ensure_ascii=False,indent=2));sys.exit(any(r['code'] for r in results))
