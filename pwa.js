'use strict';
/* Installing and offline use. Does nothing inside the Android app, which already ships its files. */
(()=>{
 const $=i=>document.getElementById(i),web=/^https?:$/.test(location.protocol);
 for(const n of['gesturestart','gesturechange','contextmenu'])addEventListener(n,e=>e.preventDefault(),{passive:false});
 if(!web)return;
 const installed=()=>matchMedia('(display-mode: standalone),(display-mode: fullscreen)').matches||navigator.standalone===true;
 const apple=/iPhone|iPad|iPod/.test(navigator.userAgent)||(navigator.platform==='MacIntel'&&navigator.maxTouchPoints>1);
 let ask=null;const btn=$('oI'),off=$('off');
 const refresh=()=>btn.classList.toggle('hide',installed()||!(ask||apple));
 addEventListener('beforeinstallprompt',e=>{e.preventDefault();ask=e;refresh()});
 addEventListener('appinstalled',()=>{ask=null;btn.classList.add('hide')});
 const share='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 15V3M8 7l4-4 4 4M7 11H5v10h14V11h-2"/></svg>';
 btn.onclick=async()=>{
  if(ask){const p=ask;ask=null;p.prompt();await p.userChoice;refresh();return}
  $('is').innerHTML=`<li>Tap Share ${share} in Safari. On newer iPhones it can be behind the ••• button.</li><li>Scroll down and tap <b>Add to Home Screen</b>.</li><li>Tap <b>Add</b>, then open Splitlane from its icon once while online.</li>`;
  $('inst').classList.remove('hide')};
 $('ic').onclick=()=>$('inst').classList.add('hide');
 refresh();
 const say=t=>{off.textContent=t;off.classList.remove('hide')};
 if(!('serviceWorker'in navigator)||!isSecureContext)return;
 navigator.serviceWorker.register('sw.js').then(()=>navigator.serviceWorker.ready).then(()=>{
  say(installed()?'Works offline.':'Saved for offline play.');
  if(installed()&&navigator.storage&&navigator.storage.persist)navigator.storage.persist().catch(()=>{});
 }).catch(()=>say('Offline play is not available in this browser.'));
 // look for a new version when the app comes back to the front
 document.addEventListener('visibilitychange',()=>{if(!document.hidden)navigator.serviceWorker.getRegistration().then(r=>r&&r.update()).catch(()=>{})});
})();
