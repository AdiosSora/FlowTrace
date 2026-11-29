"""Create the review shell around the actual v0.73 UI; only demo data/review hooks are injected."""
from pathlib import Path
import base64,re,sys
root=Path(__file__).resolve().parents[2];ui=root/'src/TestEvidenceStudio/ui';sys.path.insert(0,str(root/'tests'));from ui_source import load_ui
s=(root/'mock/patch/review_shell.html').read_text(encoding='utf-8');assert s.count('__APP_B64__')==1
fixture=(root/'mock/patch/demo_fixture.js').read_text(encoding='utf-8').replace('v0.34 PoC','v0.73 試験実施刷新版').replace("selection=ordered()[1].c.id;setPage('design')","selection=ordered()[1].c.id;setPage('home42')")
# Extra master assets only: keep existing sample scenario unchanged.
extra = """const extraNodes=[['m6','観察地点の地図','地点を追加','観察の記録','画面'],['m7','花ごよみ画面','月の切り替え','ふりかえり','画面'],['m8','地点別の開花日の表','データ確認','ふりかえり','DB'],['m9','季節アルバム画面','表紙の選択','ふりかえり','画面']].map(([id,target,feature,group,type])=>({id,target,feature,group,type}));model.nodes.push(...extraNodes);const exdef=(i,actor,op,check)=>transitionDef31(extraNodes[i],actor,'結合試験環境',op,check,'image');const exAdd=exdef(0,'観察係','地図に新しい観察地点を追加する','追加した地点が地図に表示されること'),exDays=exdef(2,'システム','観察メモの記録から地点ごとの開花日を数える','数えた開花日が観察メモの記録と一致すること'),exMonth=exdef(1,'まとめ係','花ごよみの月を切り替える','選んだ月に開花した記録だけが並ぶこと'),exCover=exdef(3,'まとめ係','アルバムの表紙にする写真を選ぶ','選んだ写真が表紙に表示されること');for(let [a,b,t,d] of [['m6','m1','業務引継ぎ',exAdd],['m4','m8','DB確認',defs[3]],['m8','m7','画面遷移',exDays],['m7','m9','画面遷移',exMonth],['m9','m1','画面遷移',exCover]])model.edges.push({id:'grouped-'+a+'-'+b,from:a,to:b,type:t,def:clone(d)});model.flows.push({id:'flow40',name:'観察地点の追加から表紙選びまでの通し確認',actions:[defs[0],defs[1],exAdd,defs[2],defs[3],defs[4],exDays,exMonth,defs[5],exCover]});"""
fixture=fixture.replace(" D=blankProject();",extra+" for(let e of model.edges){let n=model.nodes.find(n=>n.id===e.to);if(n){e.to=screenRef51(n);e.def.arrival50='screen'}} D=blankProject();",1)
# Test data only, no disk persistence or Windows access. Existing review context/target-pick contract retained.
inner=load_ui(ui/'index.html').replace('<head>','<head><script>const reviewMem40=new Map();Object.defineProperty(window,"localStorage",{value:{getItem:k=>reviewMem40.get(k)||null,setItem:(k,v)=>reviewMem40.set(k,v),removeItem:k=>reviewMem40.delete(k)}});</script>',1)
inner=inner.replace('</body>',"<script>const saveLabel40Mock=updateSaveLabel;updateSaveLabel=function(){saveLabel40Mock();if($('saveLabel'))$('saveLabel').textContent=storageError?'保存失敗':'試用データ（メモリ）'};</script><script>"+fixture+'</script></body>')
s=s.replace('__APP_B64__',base64.b64encode(inner.encode()).decode())
dst=Path(sys.argv[1]) if len(sys.argv)>1 else root/'mock/UIレビュー_v0.73_本体操作体験版.html';dst.write_text(s,encoding='utf-8')
