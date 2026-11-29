"""サンプルシステム（植物の観察記録）を組み立て、アプリで復元できる JSON に書き出す。

アプリ自身の処理（sample74.js → import31）で、画面遷移図 → 業務フロー → 試験シナリオの順に作る。
出力：samples/FlowTrace_サンプル_植物の観察記録.json
使い方：python tools/make_sample.py
"""
from pathlib import Path
import json
import sys
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tests'))
from ui_source import load_ui  # noqa: E402

MEM = ('<head><script>const m=new Map();Object.defineProperty(window,"localStorage",'
       '{value:{getItem:k=>m.get(k)??null,setItem:(k,v)=>m.set(k,String(v)),removeItem:k=>m.delete(k)}});</script>')

with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page()
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.set_content(load_ui(ROOT / 'src/TestEvidenceStudio/ui/index.html').replace('<head>', MEM, 1))
    state = page.evaluate('buildFlowTraceSample(), JSON.parse(JSON.stringify(D))')
    summary = page.evaluate("""() => ({
      nodes: D.assets31.nodes.length, edges: D.assets31.edges.length, flows: D.assets31.flows.length,
      tests: ordered().length, checks: ordered().reduce((n, q) => n + q.c.expected.length, 0),
      numbers: ordered().map(q => testNo73(q.c) + ' ' + q.c.action) })""")
    browser.close()

assert not errors, errors
out = ROOT / 'samples/FlowTrace_サンプル_植物の観察記録.json'
out.write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding='utf-8')
print(out.name, out.stat().st_size, 'bytes')
print(json.dumps(summary, ensure_ascii=False, indent=1))
