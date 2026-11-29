from ft78 import session


def main():
    with session() as (pg, check):
        pg.emulate_media(reduced_motion='no-preference')
        pg.evaluate('motion58.set("standard")')

        pg.evaluate('setPage("run")')
        pg.wait_for_selector('#run73')
        slide_fwd = pg.evaluate('''() => {
          const el = document.querySelector('#main > *');
          return !!el && el.classList.contains('ft-slide-in') && el.dataset.ftSlideDir === 'fwd';
        }''')
        check(slide_fwd, '1B 進む画面切り替えで ft-slide-in と fwd が付く')

        pg.wait_for_selector('header.top.ft-running .ft-run-fill')
        pg.wait_for_selector('header.top.ft-running .ft-run-dot')
        run_dot_anim = pg.evaluate('''() => {
          const dot = document.querySelector('header.top.ft-running .ft-run-dot');
          return !!dot && getComputedStyle(dot).animationName === 'ft-run-breathe';
        }''')
        check(run_dot_anim, '4-3B 実施中ヘッダーの塗り・点滅クラスが付く')

        pg.click('.r73-act [data-act="capture26"]')
        check(pg.evaluate('!document.querySelector(".ft-shot-fly, .ft-vf, .ft-flash, .ft-shot-new")'),
              '4-1B 撮影で枠・光り・飛び込み・サムネイル拡大を出さない')

        pg.click('.r73-judge [data-act="judge26"][data-result="OK"]')
        ok_mark = pg.evaluate('!!document.querySelector(".r73-badge.ok.ft-judge-ok")')
        check(ok_mark, '4-2B OK 判定で ft-judge-ok が付く')

        pg.click('.r73-judge [data-act="judge26"][data-result="NG"]')
        pg.wait_for_selector('#dialogform textarea[name="reason"]')
        win_fade = pg.evaluate('''() => {
          const cs = getComputedStyle(dlg);
          return dlg.classList.contains('ft-win-fade') && cs.animationName === 'none' && cs.transform === 'none' && cs.transitionProperty.includes('opacity');
        }''')
        check(win_fade, '3A 別ウィンドウは縮めず opacity フェードと ft-win-fade のみ')
        pg.fill('#dialogform textarea[name="reason"]', 'テスト理由')
        pg.click('#dialogform button[type="submit"]')
        pg.wait_for_function('!dlg.open')
        ng_mark = pg.evaluate('!!document.querySelector(".r73-check.ft-judge-ng") && !!document.querySelector(".r73-reason.ft-reason-open")')
        check(ng_mark, '4-2B NG 判定で ft-judge-ng と ft-reason-open が付く')

        pg.click('#manualSave42')
        pg.wait_for_selector('#manualSave42.ft-saved .ft-save-l2')
        saved_btn = pg.evaluate('document.getElementById("manualSave42").classList.contains("ft-saved") && !!document.querySelector("#manualSave42 .ft-save-l2")')
        check(saved_btn, '4-5B 保存ボタンに ft-saved と保存済み表示が付く')

        pg.evaluate('''() => {
          const rows = ordered();
          rows.forEach(q => { q.c.steps23 = null; });
          const makeShot = c => {
            const k = 'image';
            const p = c.phases?.[0];
            const z = { id: id(), n: ++c.serial, seq: ++D.seq, kind: k, phaseId: p?.id || '', phaseName: p?.name || '' };
            c.shots.push(z);
            return z;
          };
          rows.slice(0, -1).forEach(q => {
            const z = makeShot(q.c);
            q.c.expected.forEach(e => { e.links = [z.id]; e.result = 'OK'; });
          });
          const last = rows.at(-1).c;
          const z = makeShot(last);
          last.expected.forEach(e => { e.links = [z.id]; e.result = ''; });
          selection = last.id;
          last.focus = 0;
          render();
          last.expected.forEach(e => { e.result = 'OK'; });
          render();
        }''')
        all_done = pg.evaluate('''() => ({
          head: !!document.querySelector('.r73-listhead.ft-alldone'),
          pop: !!document.querySelector('.r73-listhead.ft-alldone-pop'),
          badge: !!document.querySelector('.r73-listhead .ft-done-badge'),
          msg: !!document.querySelector('.r73-listhead .ft-done-msg'),
          confetti: document.querySelectorAll('.ft-confetti').length
        })''')
        check(all_done['head'] and all_done['pop'] and all_done['badge'] and all_done['msg'] and all_done['confetti'] == 0, f'4-6A 全件済みで ft-alldone 系が付き紙吹雪なし {all_done}')
        for last_result in ['OK', 'NG', '保留']:
            tone = pg.evaluate('''result => {
              ordered().at(-1).c.expected.forEach(e => { e.result = result; });
              render();
              const head = document.querySelector('.r73-listhead');
              const probe = document.createElement('i');
              probe.style.color = 'var(--ft-ok, #2E7D4F)';
              head.append(probe);
              const ok = getComputedStyle(probe).color;
              probe.remove();
              return {
                done: head.classList.contains('ft-alldone'),
                badge: getComputedStyle(head.querySelector('.ft-done-badge')).backgroundColor === ok,
                msg: getComputedStyle(head.querySelector('.ft-done-msg')).color === ok
              };
            }''', last_result)
            green = last_result == 'OK'
            check(tone == {'done': True, 'badge': green, 'msg': green}, f'4-6A 全件判定の完了表示は全部 OK のときだけ緑(最後が {last_result}) {tone}')

        pg.evaluate('setPage("design")')
        slide_back = pg.evaluate('''() => {
          const el = document.querySelector('#main > *');
          return !!el && el.classList.contains('ft-slide-in') && el.dataset.ftSlideDir === 'back';
        }''')
        check(slide_back, '1B 戻る画面切り替えで back が付く')

        pg.evaluate("()=>{setPage('assets');assetMenu31('edges')}")
        pg.wait_for_selector('.grouped40[data-layout40=ready]', timeout=20000)
        pg.wait_for_selector('.grouped40 svg .ft-trg')
        trgs = pg.evaluate('''() => {
          const items = [...document.querySelectorAll('.grouped40 svg .ft-trg')];
          const okKinds = new Set(['press', 'input', 'time', 'ext']);
          return {
            count: items.length,
            valid: items.every(g => okKinds.has(g.dataset.trigger) && !!g.querySelector('.ft-trg-ico') && !!g.querySelector('.ft-trg-label')?.textContent.trim())
          };
        }''')
        check(trgs['count'] > 0 and trgs['valid'], f'2A 遷移図の矢印にきっかけアイコンと文字が付く {trgs}')

        pg.wait_for_selector('.floatingTools54.ft-acc-bar.ft-acc-open .barToggle78 .ft-bar-chev')
        pg.click('.floatingTools54 .barToggle78')
        pg.wait_for_function('!document.querySelector(".floatingTools54").classList.contains("ft-acc-open")')
        closed_ok = pg.evaluate('!document.querySelector(".floatingTools54").classList.contains("ft-acc-open")')
        pg.click('.floatingTools54 .barToggle78')
        pg.wait_for_function('document.querySelector(".floatingTools54").classList.contains("ft-acc-open")')
        opened_ok = pg.evaluate('document.querySelector(".floatingTools54").classList.contains("ft-acc-open")')
        check(closed_ok and opened_ok, '4-4B 下メニューバーの開閉で ft-acc-open が切り替わる')

        pg.wait_for_timeout(400)
        reach = '''() => {
          const bar = document.querySelector('.floatingTools54');
          const items = [...bar.querySelectorAll('button:not(.barToggle78), summary')].filter(b => b.getClientRects().length && !b.disabled);
          const hit = items.filter(b => { b.focus(); return document.activeElement === b; }).length;
          document.activeElement?.blur();
          return { shown: items.length, hit };
        }'''
        before = pg.evaluate(reach)
        closing = pg.evaluate('''async reach => {
          document.querySelector('.floatingTools54 .barToggle78').click();
          await new Promise(requestAnimationFrame);
          await new Promise(requestAnimationFrame);
          return eval(reach)();
        }''', reach)
        check(before['hit'] > 0 and closing['shown'] > 0 and closing['hit'] == 0, f'4-4B 閉じる動きの間はバーの中のボタンへ移動できない 開いている時 {before} 閉じる途中 {closing}')
        pg.click('.floatingTools54 .barToggle78')
        pg.wait_for_timeout(400)
        reopened = pg.evaluate(reach)
        check(reopened == before, f'4-4B 閉じる途中で開き直すとボタンへ移動できる {reopened}')
        pg.click('.floatingTools54 .barToggle78')
        pg.wait_for_timeout(400)
        pg.click('.floatingTools54 .barToggle78')
        pg.wait_for_timeout(400)
        reopened = pg.evaluate(reach)
        left = pg.evaluate('document.querySelectorAll(".floatingTools54 [inert]").length')
        check(reopened == before and left == 0, f'4-4B 閉じ切ってから開き直しても inert が残らない {reopened} {left}')

        pg.emulate_media(reduced_motion='reduce')
        pg.wait_for_timeout(120)
        pg.evaluate('()=>{selection=ordered()[1].c.id;setPage("run")}')
        pg.wait_for_selector('#run73')
        pg.wait_for_selector('header.top.ft-running .ft-run-dot')
        reduced_page = pg.evaluate('''() => {
          const el = document.querySelector('#main > *');
          const dot = document.querySelector('header.top.ft-running .ft-run-dot');
          const fill = document.querySelector('header.top.ft-running .ft-run-fill');
          return {
            flag: document.documentElement.dataset.motion58,
            pageAnims: el ? el.getAnimations().length : -1,
            dotAnim: dot ? getComputedStyle(dot).animationName : '',
            fillDur: fill ? getComputedStyle(fill).transitionDuration : '',
            dlgDur: getComputedStyle(dlg).transitionDuration
          };
        }''')
        check(reduced_page['flag'] == 'off' and reduced_page['pageAnims'] == 0 and reduced_page['dotAnim'] == 'none' and reduced_page['fillDur'] == '0s' and reduced_page['dlgDur'] == '0s', f'reduced-motion でページ・実施中・別ウィンドウの動きが止まる {reduced_page}')

        before_shots = pg.evaluate('currentCase().shots.length')
        pg.click('.r73-act [data-act="capture26"]')
        reduced_shot = pg.evaluate('''() => ({
          shots: currentCase().shots.length,
          fly: document.querySelectorAll('.ft-shot-fly').length,
          vf: document.querySelectorAll('.ft-vf').length
        })''')
        check(reduced_shot['shots'] == before_shots + 1 and reduced_shot['fly'] == 0 and reduced_shot['vf'] == 0, f'reduced-motion で 4-1B 撮影アニメが止まる {reduced_shot}')


if __name__ == '__main__':
    main()
