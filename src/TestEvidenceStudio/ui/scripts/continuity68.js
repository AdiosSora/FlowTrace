/* v0.68: continuity of same-workspace redraws, separate from explicit navigation. */
(()=>{'use strict';
const selectors=['#main','.assetPage312','.assetBody31','#assetForm312>.body','.definitionDetail53','.definitionTree53','.diagram31','.diagramList32','.lane31','#lane31','.laneViewport57','.laneScroll31','.flowList30','.designDetail54','.list291','.ws291>section','.reviewList52','.erCanvas49'];
let pending=null,depth=0,serial=0,navigating=false;
const scope=()=>[page,page==='assets'?assetTab31:'',sid];
const equal=(a,b)=>a.every((v,i)=>v===b[i]);
const overview=()=>page!=='assets'||!!document.querySelector('#assetForm312 .assetBody31');
function snapshot(){let graph=document.querySelector('.diagramWorkspace32 .diagram31'),sc=scope();return {owner:D,sc,selection,windowY:window.scrollY,windowX:window.scrollX,surfaceZoom:['.assetBody31','.erArea49'].map(sel=>[sel,document.querySelector(sel)?._zoom57?.value]).filter(([,z])=>Number.isFinite(z)),positions:selectors.map(s=>{let n=document.querySelector(s);return n?[s,n.scrollLeft,n.scrollTop]:null}).filter(Boolean),graph:graph?{zoom:Number(graph.dataset.zoom32)||1,pads:['Left','Right','Top','Bottom'].map(k=>[k,graph.style.getPropertyValue('--anchor'+k+'57')])}:null};}
function matches(s){return s&&s.owner===D&&equal(s.sc,scope())&&overview()}
function apply(s){if(!matches(s))return;let g=document.querySelector('.diagramWorkspace32 .diagram31');if(g&&s.graph){for(let [k,v] of s.graph.pads)if(v)g.style.setProperty('--anchor'+k+'57',v);if(Number(g.dataset.zoom32)!==s.graph.zoom)g._applyZoom50?.(s.graph.zoom)}for(let [sel,z] of s.surfaceZoom){let surface=document.querySelector(sel)?._zoom57;if(surface&&surface.value!==z)surface.apply(z)}for(let [sel,x,y] of s.positions){if(page==='run'&&selection!==s.selection&&sel==='.list291')continue;let n=document.querySelector(sel);if(n){n.scrollLeft=x;n.scrollTop=y}}window.scrollTo(s.windowX,s.windowY)}
function restore(s){if(!matches(s))return;let token=++serial;apply(s);requestAnimationFrame(()=>{if(token===serial)apply(s)});}
// Capture before switching an overview to an inline form. Retain until returning or explicitly leaving.
let formBase=assetForm312;assetForm312=function(title,...args){if(title!=='システム情報・改修'&&page==='assets'&&overview())pending=snapshot();return formBase(title,...args)};
let menuBase=assetMenu31;assetMenu31=function(target=assetTab31,...args){let s=!navigating&&target===assetTab31&&page==='assets'?(overview()?snapshot():pending):null;let result=menuBase(target,...args);if(!depth){if(s&&matches(s))restore(s);pending=null}return result};
let renderBase=render;render=function(...args){if(depth)return renderBase(...args);let s=!navigating&&overview()?snapshot():null;depth++;try{return renderBase(...args)}finally{depth--;if(matches(s))restore(s);if(pending&&(pending.owner!==D||!equal(pending.sc,scope())))pending=null}};
// Explicit navigation cancels an outstanding restore. User gestures take precedence over a scheduled restore.
let pageBase=setPage;setPage=function(p,...args){if(p===page)return pageBase(p,...args);serial++;pending=null;navigating=true;try{return pageBase(p,...args)}finally{navigating=false}};
for(let ev of ['pointerdown','wheel','keydown'])document.addEventListener(ev,()=>{serial++},{capture:true,passive:true});
})();
