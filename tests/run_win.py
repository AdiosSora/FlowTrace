"""Windows で既存のブラウザ試験を動かすための実行補助。

既存の試験は Linux の chromium（/usr/bin/chromium など）を前提にしている。
ここでは Playwright の起動処理だけを差し替え、存在しない実行ファイルの指定を外して
Playwright 同梱の Chromium を使う。試験の中身・判定は変更しない。

使い方:
  python tests/run_win.py               # 全回帰（run_regression65.py と同じ対象）
  python tests/run_win.py ui68_continuity.py poc49.py   # 指定した試験だけ
"""
from pathlib import Path
import json
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
TIMEOUT_SECONDS = 180
EXCLUDED = ('ui_source', 'run_regression65', 'run_win', 'ft78')

BOOT = r'''
import os, runpy, sys
from playwright.sync_api import BrowserType
_orig = BrowserType.launch
def _launch(self, *a, **k):
    p = k.get("executable_path")
    if p and not os.path.exists(p):
        k.pop("executable_path")
    elif p is None:
        k.pop("executable_path", None)
    return _orig(self, *a, **k)
BrowserType.launch = _launch
target = sys.argv[1]
sys.argv = [target] + sys.argv[2:]
sys.path.insert(0, os.path.dirname(target))
runpy.run_path(target, run_name="__main__")
'''


def pick_tests(names):
    tests_dir = ROOT / 'tests'
    if names:
        return [tests_dir / n for n in names]
    return sorted(
        p for p in tests_dir.glob('*.py')
        if p.stem not in EXCLUDED and not p.stem.startswith(('perf', 'measure'))
    )


def main():
    results = []
    for path in pick_tests(sys.argv[1:]):
        started = time.monotonic()
        print(f'\n=== {path.name} ===', flush=True)
        try:
            code = subprocess.run(
                [sys.executable, '-X', 'utf8', '-u', '-c', BOOT, str(path)],
                cwd=ROOT, timeout=TIMEOUT_SECONDS,
            ).returncode
        except subprocess.TimeoutExpired:
            code = 124
        results.append({'name': path.name, 'code': code,
                        'seconds': round(time.monotonic() - started, 1)})
    print(json.dumps(results, ensure_ascii=False, indent=1))
    failed = [r['name'] for r in results if r['code']]
    print(f'\n合計 {len(results)} 本 / 失敗 {len(failed)} 本', failed)
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
