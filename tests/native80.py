"""ZIP 控えの往復・安全上限・壊れた控えの拒否を確かめる。"""
from pathlib import Path
import os
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT / 'tests/native80/Systems80Tests.csproj'


def main():
    if not shutil.which('dotnet'):
        print('NG  dotnet が見つからないため、C# の試験を確かめられません')
        return 1
    env = dict(os.environ, DOTNET_CLI_TELEMETRY_OPTOUT='1')
    commands = [
        ['dotnet', 'restore', str(PROJECT), '--ignore-failed-sources', '-p:NuGetAudit=false'],
        ['dotnet', 'run', '--no-restore', '--project', str(PROJECT), '-p:UseSharedCompilation=false'],
    ]
    for command in commands:
        result = subprocess.run(command, cwd=ROOT, env=env, capture_output=True,
                                text=True, encoding='utf-8', errors='replace', timeout=160)
        for line in result.stdout.splitlines():
            if line.startswith('PASS '):
                print('OK  ' + line[5:], flush=True)
        if result.returncode:
            print('NG  C# の試験を完了できませんでした（依存は追加しません）')
            print((result.stdout + result.stderr)[-5000:])
            return 1
    print('native80 OK', flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
