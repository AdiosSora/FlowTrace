"""v0.75 段階7: 新しい試験番号（S1-02 など）を、試験実施以外の画面・Excel 出力・取り込みにも出す。

確かめること
1. シナリオ設計・品質確認の一覧に「S1-02（1-2-1-1）」の形で出る（旧項番は分類番号として括弧で添える）。
2. エンジンに渡す試験は number が旧項番のまま（階層の組み立てに使う）で、testNo73・label75 が足される。証跡には testNo73 が足される。
3. 出力した Excel のテスト項目表に新しい番号が出る。
4. 取り込みは、旧項番・「S1-02（1-2-1-1）」・セル内改行の書き方を、どれも分類番号に読み替える。
   新しい番号だけでは階層が分からないので、そのまま返して呼び出し元の検査に任せる。
5. 操作ステップのテンプレートは新しい番号つきで出し、そのまま貼り戻しても読める。
6. ここまでの操作で、保存データ D は変わらない。
"""
from pathlib import Path
import io
import shutil
import sys
import zipfile
from playwright.sync_api import sync_playwright
from ui_source import load_ui

R = Path(__file__).resolve().parents[1]
UI = R / 'src/TestEvidenceStudio/ui'
HEAD = ('<head><script>const mem75=new Map();Object.defineProperty(window,"localStorage",{value:{getItem:k=>mem75.has(k)?mem75.get(k):null,'
        'setItem:(k,v)=>mem75.set(k,String(v)),removeItem:k=>mem75.delete(k)}});</script>')
SNAP_D = '(()=>{let x=JSON.parse(JSON.stringify(D));delete x.resume25;if(x.project42)delete x.project42.resume;return JSON.stringify(x)})()'

failures = []


def check(cond, what):
    print(('OK  ' if cond else 'NG  ') + what)
    if not cond:
        failures.append(what)


def main():
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
        pg = b.new_page(viewport={'width': 1440, 'height': 900})
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.set_content(load_ui(UI / 'index.html').replace('<head>', HEAD, 1))
        pg.evaluate((R / 'mock/patch/demo_fixture.js').read_text(encoding='utf-8'))
        before = pg.evaluate(SNAP_D)

        # 1. 画面の表示
        pg.evaluate('setPage("design")')
        pg.wait_for_timeout(300)
        small = pg.locator('.designDetail54 small').first.inner_text()
        check(small.startswith('S1-') and '（' in small, f'シナリオ設計の詳細に新しい番号が出る: {small}')
        pg.evaluate('setPage("summary")')
        pg.wait_for_timeout(300)
        rows = pg.locator('.issue52 strong').all_inner_texts()
        check(rows and all(' / S1-' in t for t in rows), f'品質確認の一覧が新しい番号つき（{len(rows)}件）')
        b23 = pg.locator('.issues23 b').all_inner_texts()
        check(b23 and all(t.startswith('S1-') for t in b23), f'要確認の一覧が新しい番号つき（{len(b23)}件）')

        # 2. エンジンに渡すデータ
        snap = pg.evaluate('''()=>{let v=snapshotEngine([S()]);return {cases:v.cases.map(c=>[c.number,c.testNo73,c.label75]),
          ev:v.evidences.map(e=>[e.number,e.testNo73])}}''')
        nums = pg.evaluate('ordered(S()).map(q=>[q.num,testNo73(q.c,S())])')
        check([c[0] for c in snap['cases']] == [n[0] for n in nums], 'エンジンの number は旧項番のまま')
        check([c[1] for c in snap['cases']] == [n[1] for n in nums], 'エンジンの testNo73 は試験実施と同じ番号')
        check(all(c[2] == f'{c[1]}（{c[0]}）' for c in snap['cases']), 'label75 は「新しい番号（旧項番）」')

        # 4. 取り込みの番号の読み替え
        got = pg.evaluate('''["1-2-1-1","S1-02（1-2-1-1）","S1-02 (1-2-1-1)","S1-02\\n1-2-1-1","S1-02","  1-1-1-1 ",""].map(classNo75)''')
        check(got == ['1-2-1-1', '1-2-1-1', '1-2-1-1', '1-2-1-1', 'S1-02', '1-1-1-1', ''], f'classNo75 の読み替え: {got}')

        # 5. 操作ステップのテンプレートの貼り戻し
        res = pg.evaluate('''()=>{let rows=templateRows24(S());if(!rows.length)return {n:0};
          let tsv=rows.map(r=>r.map(v=>String(v).includes('（')?v:v).join('\\t')).join('\\n');
          try{let plan=parseSteps24(tsv,S());return {n:rows.length,first:rows[0][0],plan:plan.length,ok:true}}catch(e){return {n:rows.length,first:rows[0][0],err:e.message}}}''')
        check(res.get('n', 0) == 0 or str(res.get('first', '')).startswith('S1-'), f'テンプレートの番号が新しい番号つき: {res.get("first")}')
        check(res.get('n', 0) == 0 or res.get('ok'), f'テンプレートをそのまま貼り戻せる: {res}')

        # 6. 保存データ
        check(pg.evaluate(SNAP_D) == before, '画面の操作と取り込みの確認で D が変わらない')

        # 証跡つきで確かめる（ここからは証跡を足すので D は変わる）
        pg.evaluate('setPage("run");selection=ordered(S())[0].c.id;registerShot(null,false);registerShot(null,false)')
        ev = pg.evaluate('snapshotEngine([S()]).evidences.map(e=>[e.number,e.testNo73])')
        check(len(ev) == 2 and all(e[1] and e[1].startswith('S1-') and e[1][-3:] == e[0][-3:] for e in ev),
              f'証跡に testNo73 が足される: {ev}')
        # 3. 出力した Excel
        raw = pg.evaluate('''async()=>{let en=await engineReady,v=await en.excel(snapshotEngine([S()]));
          return Array.from(new Uint8Array(v instanceof Blob?await v.arrayBuffer():v))}''')
        z = zipfile.ZipFile(io.BytesIO(bytes(raw)))
        text = ''.join(z.read(n).decode('utf-8') for n in z.namelist() if n.endswith('.xml'))
        first = snap['cases'][0]
        check(f'{first[1]}\n{first[0]}' in text or f'{first[1]}&#10;{first[0]}' in text,
              f'テスト項目表の A 列に「{first[1]}」と分類番号がセル内改行で入る')
        check(f'{first[1]}（{first[0]}）' in text, '証跡シートの見出しに「新しい番号（旧項番）」が入る')

        check(not errors, f'ページのエラーなし {errors[:3]}')
        b.close()
    if failures:
        print('FAILED', len(failures))
        sys.exit(1)
    print('PASS number75')


if __name__ == '__main__':
    main()
