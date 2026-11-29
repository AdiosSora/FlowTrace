let captureQuestion45=null, capturePermit45=false, captureApproved45=null;
function imageMismatch45(){let s=step23(currentCase());return s&&!['none','any','image'].includes(s.kind)}
function finishCapture45(ok){
  const q=captureQuestion45;if(!q)return;
  captureQuestion45=null;
  const valid=q.project===D&&q.c===currentCase()&&q.token===captureContext()&&!storageError&&$('editorOverlay').hidden;
  if(dlg.open&&dlg.querySelector('#captureText45'))dlg.close();
  send({type:'capturePrompt',id:q.id,message:''});publishContext();q.resolve(!!ok&&valid);
}
async function approveCapture45(transition=false){
  if(captureQuestion45||page!=='run'||!currentCase()||dlg.open||!$('editorOverlay').hidden||storageError)return false;
  if(transition&&!currentCase().shots.some(z=>z.kind==='image')){notify('先に遷移元の画像を撮影してください');return false}
  if(!imageMismatch45())return true;
  const message=`現在の確認には「${kinds23[step23(currentCase()).kind]}」が必要です。「画像」を補足証跡として登録しますか？この登録だけでは証跡条件を満たしません。`;
  return new Promise(resolve=>{
    const q=captureQuestion45={id:id(),project:D,c:currentCase(),token:captureContext(),resolve};
    modal('撮影の確認',`<p id="captureText45">${esc(message)}</p>`,'登録する',()=>finishCapture45(true));
    send({type:'capturePrompt',id:q.id,message});publishContext();
  });
}
function permittedCapture45(fn){capturePermit45=true;try{return fn()}finally{capturePermit45=false}}
dlg.addEventListener('close',()=>{if(captureQuestion45&&!dlg.open)finishCapture45(false)});
const renderCapture45=render;render=function(...args){
  if(captureApproved45&&(captureApproved45.project!==D||captureApproved45.c!==currentCase()||captureApproved45.token!==captureContext()))captureApproved45=null;
  if(captureQuestion45&&(captureQuestion45.project!==D||captureQuestion45.c!==currentCase()||captureQuestion45.token!==captureContext()))finishCapture45(false);
  return renderCapture45.apply(this,args);
};
const registerCapture45=registerShot;registerShot=function(img,edit=false){
  if(capturePermit45)return registerCapture45(img,edit);
  if(captureQuestion45||dlg.open)return null;
  if(!imageMismatch45())return registerCapture45(img,edit);
  const transition=transitionPending13;transitionPending13=false;
  return approveCapture45().then(ok=>ok?permittedCapture45(()=>{transitionPending13=transition;return registerShot(img,edit)}):null);
};
const transitionCapture45=captureTransition13;captureTransition13=function(){
  if(HOST)return transitionCapture45();
  if(captureQuestion45||dlg.open)return;
  approveCapture45(true).then(ok=>{if(ok)permittedCapture45(()=>transitionCapture45())});
};
const notifyCapture45=notify;notify=function(text){
  if(page==='run')send({type:'captureNotice',message:String(text)});
  return notifyCapture45(text);
};
if(HOST)HOST.addEventListener('message',async e=>{
  const m=e.data;
  if(m.type==='captureAnswer'&&captureQuestion45?.id===m.id)finishCapture45(m.ok===true);
  if(m.type==='captureFinished'&&captureApproved45?.request===m.request)captureApproved45=null;
  if(m.type==='captureCheck'){
    captureApproved45=null;
    let valid=false;
    try{
      const project=D,c=currentCase(),token=captureContext();
      const ok=m.token===token&&!imageBusy&&await approveCapture45(m.transition);
      valid=!!ok&&project===D&&c===currentCase()&&token===captureContext();
      captureApproved45=valid?{request:m.request,source:m.mode||'window',transition:!!m.transition,token,project,c}:null;
    }catch(err){
      captureQuestion45=null;notify('撮影の確認に失敗したため、撮影を中止しました');
    }finally{
      // 例外でも必ず答える。答えないと、撮影する側が待ったままになる
      nativeBusy=false;
      try{publishContext()}finally{send({type:'captureDecision',request:m.request,token:m.token,ok:valid})}
    }
  }
});
