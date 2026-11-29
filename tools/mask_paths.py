"""試験の記録から、Windows のユーザー名が入ったパスを伏せる。

試験の記録を Git に入れたり PR や Issue に貼ったりすると、利用者名が残るため、
記録を保存したあとに次のように実行する。改行コードは変えない。

    python tools/mask_paths.py <記録のファイル>
"""
import re
import sys
from pathlib import Path

HOME = str(Path.home())                      # 例: C:\Users\<名前>
USER_DIR = HOME.rsplit('\\', 1)[0] + '\\<user>'
# 一時の作業フォルダー（%TEMP%\<名前>\<id>\<id>\scratchpad）は、場所そのものに意味がないのでまとめて伏せる
SCRATCH = re.compile(re.escape(HOME) + r'\\AppData\\Local\\Temp\\(?:[^\\]+\\){3}scratchpad')


def mask(text: str) -> str:
    text = SCRATCH.sub('<作業フォルダー>', text)
    text = text.replace(HOME, USER_DIR)
    return text.replace(HOME.replace('\\', '/'), USER_DIR.replace('\\', '/'))


def main(paths: list[str]) -> None:
    if not paths:
        sys.exit('伏せるファイルを指定してください（例: python tools/mask_paths.py <記録のファイル>）')
    for path in paths:
        original = Path(path).read_bytes().decode('utf-8')
        masked = mask(original)
        if masked != original:
            Path(path).write_bytes(masked.encode('utf-8'))
        print(f'{path}: {"伏せました" if masked != original else "変更なし"}')


if __name__ == '__main__':
    main(sys.argv[1:])
