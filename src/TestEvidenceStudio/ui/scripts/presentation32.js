// v0.32: presentation enhancements only; preserve legacy action and persistence contracts.
icons.ui32edges='<rect x="2" y="3" width="7" height="6" rx="1"/><rect x="15" y="15" width="7" height="6" rx="1"/><path d="M5.5 9v9H15m-3-3 3 3-3 3"/>';
icons.ui32flows='<rect x="3" y="2" width="7" height="5" rx="1"/><rect x="14" y="10" width="7" height="5" rx="1"/><rect x="3" y="18" width="7" height="5" rx="1"/><path d="M6.5 7v5.5H14M17.5 15v5.5H10"/>';
const userZoom32={owner:null,value:0};
function decorate32(){
 const nav=$('assetNav312');if(nav){const symbols={nodes:'folder',edges:'ui32edges',flows:'ui32flows',changes:'edit',add:'plus',exchange:'download'};for(const b of nav.querySelectorAll('button[data-tab]')){if(!b.querySelector('svg'))b.insertAdjacentHTML('afterbegin',I(symbols[b.dataset.tab]||'info'));}}
 const root=$('assetPage312');if(!root)return;const diagram=root.querySelector('.diagram31');if(!diagram||diagram.previousElementSibling?.classList.contains('diagramTools32'))return;
 const svg=diagram.querySelector('svg');if(!svg)return;const width=Number(svg.getAttribute('width'))||720;diagram.style.setProperty('--diagram-width32',width+'px');diagram.setAttribute('tabindex','0');diagram.setAttribute('aria-label','画面遷移図。スクロールで移動できます。');
 const tools=document.createElement('div');tools.className='diagramTools32';tools.innerHTML='<span class="diagramHint32">ノード・線を選択して詳細を開く</span><button type="button" aria-label="縮小" data-zoom32="out">−</button><output aria-live="polite">100%</output><button type="button" aria-label="拡大" data-zoom32="in">＋</button><button type="button" data-zoom32="fit">全体表示</button><button type="button" data-zoom32="reset">100%</button>';
 diagram.before(tools);
 const legend=diagram.nextElementSibling,cards=legend?.nextElementSibling;
 if(legend?.tagName==='SMALL'&&cards?.classList.contains('assetCards31')){const work=document.createElement('div');work.className='diagramWorkspace32';const canvas=document.createElement('section');canvas.className='diagramCanvas32';const detail=document.createElement('section');detail.className='diagramList32';detail.innerHTML='<h3>登録済みの遷移</h3>';tools.before(work);work.append(canvas,detail);canvas.append(tools,diagram,legend);detail.append(cards);}
 let zoom=1;function apply(z,byUser=true){zoom=Math.max(.25,Math.min(2.5,z));if(byUser){userZoom32.owner=D;userZoom32.value=zoom}diagram.style.setProperty('--diagram-zoom32',String(zoom));diagram.dataset.zoom32=String(zoom);tools.querySelector('output').textContent=Math.round(zoom*100)+'%';tools.querySelector('[data-zoom32=out]').disabled=zoom<=.25;tools.querySelector('[data-zoom32=in]').disabled=zoom>=2.5;}
 tools.addEventListener('click',e=>{const b=e.target.closest('[data-zoom32]');if(!b)return;const op=b.dataset.zoom32;if(op==='in')apply(zoom+.25);if(op==='out')apply(zoom-.25);if(op==='reset')apply(1);if(op==='fit')fit();});
 function fit(byUser=true){{const current=diagram.querySelector("svg")||svg, h=Number(current.getAttribute("height"))||1,w=Number(current.getAttribute("width"))||width;let safe=diagram.closest(".diagramCanvas32")?._safe57?.()||0;apply(Math.min(1,(diagram.clientWidth-12)/w,Math.max(50,diagram.clientHeight-safe-12)/h),byUser);diagram.scrollTop=diagram.scrollLeft=0;}}
 diagram._applyZoom50=apply;
 // v0.75 D-1: 初めて開いたときは全体が収まる倍率にする。利用者が倍率を変えたあとは、描き直してもその倍率を保つ
 if(userZoom32.owner===D&&userZoom32.value)apply(userZoom32.value,false);else{apply(1,false);requestAnimationFrame(()=>{if(diagram.isConnected&&userZoom32.owner!==D)fit(false)})}
}
const assetForm32Base=assetForm312;assetForm312=function(...args){const result=assetForm32Base(...args);decorate32();return result};
const render32Base=render;render=function(){render32Base();document.body.dataset.page32=page;for(const b of $('nav').querySelectorAll('[data-page]')){if(b.dataset.page===page)b.setAttribute('aria-current','page');else b.removeAttribute('aria-current')}decorate32()};
