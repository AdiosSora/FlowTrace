/* v0.60: local vendor integrations. Domain data remains authoritative. */
(()=>{'use strict';const stats={anime:0,sortable:0,floating:0,driver:0};const hit=k=>stats[k]++;
function wireSort(root){
 let list=root?.querySelector('.flowList30');if(!list||!window.Sortable)return false;
 let owner=D,scenario=S(),startRows=null;
 try{
  ui63.sort(list,{draggable:'[data-flow30]',forceFallback:true,fallbackTolerance:4,chosenClass:'sortChosen60',dragClass:'sortDrag60',
   onMove:()=>D===owner&&S()===scenario&&!nativeBusy&&!imageBusy&&!storageError&&$('editorOverlay').hidden,
   onStart:()=>{startRows=window.workspace58?.snapshotRows()},
   onEnd:e=>{
    const rows=startRows;startRows=null;
    if(!list.isConnected)return;
    if(D!==owner||S()!==scenario){render();return}
    let actual=[...list.querySelectorAll(':scope>[data-flow30]')].map(x=>x.dataset.flow30),before=ordered().map(q=>q.c.id);
    if(actual.length===before.length&&actual.every((v,i)=>v===before[i]))return;
    if(!commitScenarioOrder30(scenario,actual,e.item.dataset.flow30)){render();return}
    window.workspace58?.playRows(rows);hit('sortable');
   }
  });return true;
 }catch(e){console.warn('Sortable fallback',e);return false}
}
function positionMenu(menu,x,y){const ref={getBoundingClientRect:()=>new DOMRect(x,y,0,0)};ui63.position(ref,menu,{placement:'bottom-start',offset:4}).then(ok=>{if(ok){menu.dataset.floating60='1';hit('floating')}})}
let tourInstance=null;function tour(kind="overview"){let make=window.driver?.js?.driver;if(!make||!$('editorOverlay').hidden||dlg.open)return;tourInstance?.destroy();let target={design:'design',run:'run',graph:'assets',flow:'assets',io:'io'}[kind];if(target){action({dataset:{act:'page',page:target}});if(page!==target)return;if(kind==='graph'||kind==='flow'){if(!leaveAsset312())return;assetMenu31(kind==='graph'?'edges':'flows')}}let specific={flow:[['#flowPick31','業務フロー','登録済みフローを選択できます。'],['#lane31','業務の流れ','表示密度を切り替え、操作メニューから編集・試験追加できます。']],io:[['#main','成果物・入出力','出力前の警告を確認し、必要な形式で保存します。']],design:[['.flowList30','試験の並び','ドラッグで試験の順序を調整できます。'],['.flow30','試験設計','各操作の期待結果を設定します。']],run:[['.r73-list,.list291','試験の選択','実施する試験を選びます。'],['.r73-act,.judgeDock55','判定','証跡と確認結果を記録してから判定します。']],graph:[['.diagram31','画面遷移図','画面・機能と遷移線を確認できます。'],['.graphModes53','操作モード','閲覧・編集・試験設計を切り替えます。'],['#basketButton42','試験追加かご','選択した経路をまとめて登録します。']]};let steps=(specific[kind]||[['#workspaceNav54','作業工程','システム定義から成果物まで、ここで作業を切り替えます。'],['#paletteButton41','横断検索','画面・試験・操作を検索します。Ctrl+Kでも開きます。'],['#basketButton42','試験追加かご','経路・定義を集め、まとめて試験に登録できます。'],['#main','現在の作業','この領域で作業します。ガイドを閉じれば元の状態に戻ります。']]).filter(([s])=>{let e=document.querySelector(s);return e&&e.getBoundingClientRect().width&&e.getBoundingClientRect().height}).map(([element,title,description])=>({element,popover:{title,description}}));if(!steps.length)return;tourInstance=make({steps,animate:motion58.enabled(),showProgress:true,allowClose:true,nextBtnText:'次へ',prevBtnText:'前へ',doneBtnText:'完了',progressText:'{{current}} / {{total}}',onDestroyed:()=>{tourInstance=null}});tourProject=D;tourPage=page;tourInstance.drive();hit('driver')}
let tourProject=null;let tourPage=null;
new MutationObserver(()=>{if(tourInstance&&(!tourInstance.isActive()||tourProject!==D||tourPage!==page||dlg.open||!$('editorOverlay').hidden)){tourInstance.destroy()}}).observe(document.body,{childList:true,subtree:true});
document.addEventListener('motion58change',()=>tourInstance?.destroy());window.vendor60={wireSort,positionMenu,tour,hit,stats};
})();
