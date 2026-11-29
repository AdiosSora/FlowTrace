# v0.74: 左ナビは作業工程の表示（#ftSteps）に置き換えたため、画面の切り替えは工程のボタンで行う
from ui_source import load_ui
from pathlib import Path
from tempfile import TemporaryDirectory
import os,json,zipfile
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]; H=load_ui(R/'src/TestEvidenceStudio/ui/index.html')
STUB='<script>const store312=new Map();Object.defineProperty(window,"localStorage",{value:{getItem:k=>store312.get(k)||null,setItem:(k,v)=>store312.set(k,v)}});</script>'
with TemporaryDirectory(prefix='flowtrace_exchange_') as tmp, sync_playwright() as p:
 out=Path(tmp)
 b=p.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox']);pg=b.new_page(viewport={'width':1024,'height':768},accept_downloads=True);errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));policy={'accept':False};pg.on('dialog',lambda d:d.accept() if policy['accept'] else d.dismiss());pg.set_default_timeout(5000);pg.set_content(H.replace('<head>','<head>'+STUB,1));pg.evaluate("D=blankProject();sid=D.scenarios[0].id;ensureData();D.dismiss25=true;selection=null;setPage('design')")
 def tab(k):
  if k=='exchange':
   pg.locator('#ftSteps [data-page=io]').click();pg.locator('.utility52>summary').click();pg.locator('[data-act=exchange312]').click()
  else:pg.locator(f'#assetNav312 [data-tab={k}]').click()
 def act(k):
  target=pg.locator(f'#assetPage312 [data-act={k}]').first
  if not target.is_visible():
   target.locator('xpath=ancestor::details[1]/summary').click()
  target.click()
 def fill(**kw):
  for k,v in kw.items():pg.locator(f'#assetPage312 [name={k}]').fill(v)
 def submit():pg.locator('#assetForm312 [type=submit]').click()
 pg.locator('#ftSteps [data-page=assets]').click();pg.locator('.hierNav48').get_by_role('button',name='全機能一覧').click();assert not pg.locator('#dlg').evaluate('e=>e.open');act('node31');fill(group='観察の記録',target='書きとめ画面',feature='保存');submit();act('node31');fill(group='見分けの手がかり',target='見くらべ画面',feature='比較');submit();ids=pg.evaluate('model31().nodes.map(n=>n.id)')
 tab('edges');act('edge31');pg.locator('#fromPick50').click();pg.locator('#chooser50 input').fill('書きとめ画面');pg.locator('#chooser50 button').filter(has_text='保存').click();pg.locator('#toPick50').click();pg.locator('#chooser50 input').fill('見くらべ画面');pg.locator('#chooser50 button').filter(has_text='画面・確認先そのもの').click();pg.locator('.details50 summary').click();fill(actor='観察者A',op='見くらべを開く',expect='葉の写真が並ぶ');submit();assert not pg.locator('#dlg').evaluate('e=>e.open');print('PASS dedicated node and transition edit, no modal')
 tab('flows');act('newFlow312');fill(name='葉の見分け');row=pg.locator('.assetFlowRow312').first
 for k,v in {'actor':'観察者A','target':'書きとめ画面','feature':'保存','action':'観察を書きとめる','checks':'呼び名が残る\n日付が残る'}.items():row.locator(f'[data-f312={k}]').fill(v)
 pg.locator('#flowAdd312').click();row=pg.locator('.assetFlowRow312').nth(1)
 for k,v in {'actor':'調査者B','target':'見くらべ画面','feature':'比較','action':'葉の形を見くらべる','checks':'違いを書ける'}.items():row.locator(f'[data-f312={k}]').fill(v)
 submit();assert pg.evaluate('model31().flows[0].actions.length===2&&model31().flows[0].actions[0].checks.length===2');assert pg.locator('.laneStep31').count()==2;print('PASS direct business-flow authoring, multiple checks')
 tab('changes');act('change31');fill(name='花の色欄の改修',description='色の選び方');# dirty navigation should reject
 tab('edges');pg.locator('.confirm34 [data-cancel34]').click();assert pg.locator('[name=description]').input_value()=='色の選び方';submit();act('impact31');pg.locator(f'[name=kind_{ids[0]}]').select_option('直接影響');pg.locator(f'[name=reason_{ids[0]}]').fill('選び方の変更');submit();assert pg.evaluate('model31().changes[0].impacts.length===1');print('PASS unsaved draft guard, change and impact editing')
 import xml.etree.ElementTree as ET
 for view,fmt in [('edges','screen'),('flows','business')]:
  tab(view)
  target=pg.locator(f'[data-act=diagramOut312][data-format={fmt}]');
  if not target.is_visible():target.locator('xpath=ancestor::details[1]/summary').click()
  with pg.expect_download(timeout=10000) as d:target.click()
  data=d.value.path().read_bytes();assert ET.fromstring(data).tag.endswith('svg');(out/f'asset312_{fmt}.svg').write_bytes(data)
 print('PASS both diagram SVG downloads')
 pg.evaluate("let m48=clone(model31());m48.catalog48={groups:['空グループ'],screens:[{group:'空グループ',target:'未定義画面',type:'画面'}]};commit31(m48,'空の画面定義追加');window.saved312=JSON.stringify(cleanAssets312(model31()))");tab('exchange');pg.screenshot(path=str(out/'exchange312.png'),full_page=True)
 for fmt in ['json','xlsx','template']:
  with pg.expect_download(timeout=20000) as dl:pg.locator(f'[data-act=exchangeOut312][data-format={fmt}]').click()
  path=out/('asset312_'+fmt+('.json' if fmt=='json' else '.xlsx'));path.write_bytes(dl.value.path().read_bytes());assert path.stat().st_size>0
  if fmt!='json':
   with zipfile.ZipFile(path) as z:assert z.testzip() is None and 'xl/workbook.xml' in z.namelist()
 print('PASS JSON, XLSX, empty workbook downloads')
 # Import same data: no additions. Change content without changing ID: full rejection.
 pg.locator('#assetFile312').set_input_files(str(out/'asset312_json.json'));pg.wait_for_function("document.getElementById('assetImportReport312').textContent.includes('同一 2件')");assert pg.locator('#assetApply312').is_disabled();bad=json.loads((out/'asset312_json.json').read_text());bad['assets']['nodes'][0]['group']='違う分類';pg.locator('#assetFile312').set_input_files({'name':'bad.json','mimeType':'application/json','buffer':json.dumps(bad,ensure_ascii=False).encode()});pg.wait_for_function("document.getElementById('assetImportReport312').textContent.includes('上書きしません')");assert pg.evaluate('JSON.stringify(cleanAssets312(model31()))===saved312');print('PASS duplicate skip, collision rejection without writes')
 # Roundtrip both formats into fresh project, compare exact canonical structure.
 for fmt in ['json','xlsx']:
  pg.evaluate("D=blankProject();sid=D.scenarios[0].id;selection=null;ensureData();setPage('design')");pg.locator('#ftSteps [data-page=assets]').click();tab('exchange');pg.locator('#assetFile312').set_input_files(str(out/('asset312_'+fmt+('.json' if fmt=='json' else '.xlsx'))));pg.wait_for_function("!document.getElementById('assetApply312').disabled");assert pg.evaluate('model31().nodes.length===0');pg.locator('#assetApply312').click();assert pg.evaluate("fmt=>{let a=cleanAssets312(model31()),b=JSON.parse(saved312);if(fmt==='xlsx')for(let m of [a,b])for(let k of exchangeKeys312)for(let x of m[k])for(let f of metaKeys312)delete x[f];return JSON.stringify(a)===JSON.stringify(b)}",fmt);print('PASS '+fmt+' import preview, commit and definition roundtrip')
 assert not errs,errs;assert pg.evaluate('document.documentElement.scrollWidth<=innerWidth');b.close()
