/* Shared, interruptible Web Animations motion. No persistent business-state changes. */
(()=>{'use strict';
const key='ux58.motion', mq=matchMedia('(prefers-reduced-motion: reduce)');let level='rich';try{let v=localStorage.getItem(key);if(['off','minimal','standard','rich'].includes(v))level=v;else if(JSON.parse(localStorage.getItem('ux43.prefs')||'{}').motion===false)level='off'}catch{}
const active=new Map(), easing='cubic-bezier(.2,.8,.2,1)';const root=document.documentElement;
function enabled(kind='standard'){return !mq.matches&&level!=='off'&&(kind==='micro'||level!=='minimal')&&(kind!=='rich'||level==='rich')}
function stop(el){active.get(el)?.cancel();active.delete(el)}
function stopAll(){for(let a of [...active.values()])a.cancel();active.clear()}
function apply(){root.dataset.motion58=mq.matches?'off':level;root.dataset.motion43=enabled('micro')?'on':'off';if(!enabled('micro'))stopAll();try{localStorage.setItem(key,level)}catch{}}
function set(v){if(!['off','minimal','standard','rich'].includes(v))return;level=v;stopAll();apply();document.dispatchEvent(new CustomEvent('motion58change'))}
function animate(el,frames,duration=180,kind='standard'){if(!el?.isConnected||!el.animate||!enabled(kind))return;stop(el);let a=el.animate(frames,{duration:Math.round(duration*(level==='rich'?1.1:level==='minimal'?.7:1)),easing,fill:'none'});active.set(el,a);let clear=()=>{if(active.get(el)===a)active.delete(el)};a.finished.then(clear,clear);return a}
function enter(el,axis='Y'){return animate(el,[{opacity:.72,transform:`translate${axis}(5px)`},{opacity:1,transform:'none'}],170)}
function pulse(el){if(!el?.isConnected||!enabled('micro'))return;if(!window.anime?.animate)return animate(el,[{opacity:.55},{opacity:1}],170,'micro');stop(el);let prev=el.style.opacity,a,wrapper;let cleanup=()=>{el.style.opacity=prev;if(active.get(el)===wrapper)active.delete(el)};try{a=window.anime.animate(el,{opacity:[.55,1],duration:Math.round(170*(level==='rich'?1.1:level==='minimal'?.7:1)),ease:'outCubic',onComplete:cleanup});wrapper={cancel(){a.cancel();cleanup()}};active.set(el,wrapper);window.vendor60?.hit('anime');return wrapper}catch{cleanup();return animate(el,[{opacity:.55},{opacity:1}],170,'micro')}}
function spring(el,onStart=()=>{}){if(!el?.isConnected||!enabled('rich')||!window.Motion?.animate)return;stop(el);let prev=el.style.scale,a,wrapper;const cleanup=()=>{if(active.get(el)===wrapper){active.delete(el);el.style.scale=prev}};try{a=Motion.animate(el,{scale:[.96,1]},{type:'spring',stiffness:460,damping:28});wrapper={cancel(){a.stop();cleanup()}};active.set(el,wrapper);onStart();Promise.resolve(a).then(cleanup,cleanup);return wrapper}catch{el.style.scale=prev;return animate(el,[{opacity:.8},{opacity:1}],170)}}
function flip(el,dx,dy){if(Math.hypot(dx,dy)<2)return;return animate(el,[{transform:`translate(${dx}px,${dy}px)`},{transform:'none'}],320)}
function sweep(el){return animate(el,[{opacity:.5},{opacity:1}],240)}
let cleanupFrame=0;new MutationObserver(records=>{if(!active.size||cleanupFrame||!records.some(r=>r.removedNodes.length))return;cleanupFrame=requestAnimationFrame(()=>{cleanupFrame=0;for(let el of active.keys())if(!el.isConnected)stop(el)})}).observe(document.body,{subtree:true,childList:true});
mq.addEventListener('change',()=>{stopAll();apply();document.dispatchEvent(new CustomEvent('motion58change'))});apply();window.motion58={enabled,animate,enter,pulse,spring,flip,sweep,stop,stopAll,set,get level(){return level},get activeCount(){return active.size}};
})();
