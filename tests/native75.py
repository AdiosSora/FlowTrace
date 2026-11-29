"""v0.75 段階6: C# の保存まわりの試験（tests/native20）を、全回帰から呼ぶ。

native20 は ProjectStore・SnapshotBackup・CaptureCleanup のソースをそのまま取り込んで、一時フォルダーで動かす。
段階6で足したこと：使っていない撮影画像の選び方（今の保存・前回の保存に名前がある画像と、7日より新しい画像は残す）。
dotnet がない環境では、確かめられないことを書いて失敗にする。
"""
from pathlib import Path
import shutil
import subprocess
import sys

R = Path(__file__).resolve().parents[1]
PROJECT = R / 'tests/native20/NativeStorageTests.csproj'
TIMEOUT_SECONDS = 300


def main():
    if not shutil.which('dotnet'):
        print('NG  dotnet が見つからないため、C# の試験を確かめられません')
        sys.exit(1)
    r = subprocess.run(['dotnet', 'run', '--project', str(PROJECT)], cwd=R, capture_output=True,
                       text=True, encoding='utf-8', errors='replace', timeout=TIMEOUT_SECONDS)
    passed = [x for x in r.stdout.splitlines() if x.startswith('PASS ')]
    for line in passed:
        print('OK  ' + line[5:])
    if r.returncode != 0:
        print('NG  C# の試験が失敗しました')
        print((r.stdout + r.stderr)[-3000:])
    print('native75', 'OK' if r.returncode == 0 else 'NG', f'（{len(passed)} 件）')
    sys.exit(r.returncode and 1)


if __name__ == '__main__':
    main()
