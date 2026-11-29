import re
from ft78 import UI, session, goto

DROPPED = {'data-act', 'data-float57', 'data-flow-float57', 'data-layout40', 'data-k75'}


def css_data_attrs():
    names = set()
    for f in (UI / 'styles').rglob('*.css'):
        names |= set(re.findall(r'\[\s*(data-[a-z0-9-]+)', f.read_text(encoding='utf-8-sig')))
    return names


def kept_data_attrs():
    src = (UI / 'scripts/motion74.js').read_text(encoding='utf-8-sig')
    body = re.search(r'GHOST_STYLE_DATA = new Set\(\((.*?)\)\.split', src, re.S)
    return {f'data-{a}' for a in ''.join(re.findall(r"'([^']*)'", body.group(1) if body else '')).split()}


def main():
    with session() as (pg, check):
        kept, used = kept_data_attrs(), css_data_attrs()
        check(not (used - kept - DROPPED), f'CSS が見る data-* は残像で残すか、外すと決めた一覧にある {sorted(used - kept - DROPPED)}')
        check(not (kept & DROPPED), f'残す一覧に操作用の属性が無い {sorted(kept & DROPPED)}')
        goto(pg, 'asset31', 'screens')
        seen, bad = 0, set()
        for page in ['design', 'quality', 'io', 'home42', 'design']:
            r = pg.evaluate('''async ([page, kept]) => { setPage(page);
              for (let i = 0; i < 20; i++) { const g = [...document.querySelectorAll('.ft-slide-ghost')];
                if (g.length) { const all = g.flatMap(w => [...w.querySelectorAll('*')]);
                  return { nodes: all.length, bad: [...new Set(all.flatMap(n => n.getAttributeNames().filter(a => a === 'id' || a === 'name' || (a.startsWith('data-') && !kept.includes(a)))))] }; }
                await new Promise(requestAnimationFrame); }
              return { nodes: 0, bad: [] }; }''', [page, sorted(used - DROPPED)])
            seen += 1 if r['nodes'] else 0
            bad |= set(r['bad'])
            pg.wait_for_timeout(350)
        check(seen >= 3, f'画面切替の残像を調べられた {seen} 回')
        check(not bad, f'残像に id・name・操作用の data-* が残らない {sorted(bad)}')


main()
