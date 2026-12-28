/* Offline cache. VERSION is written by tools/stamp.py, so every release gets its own cache. */
const VERSION='660ffa7962';
const NAME='splitlane-'+VERSION;
const FILES=['./','index.html','game.js','pwa.js','manifest.webmanifest','icons/apple-touch-icon.png','icons/icon-192.png','icons/icon-512.png','icons/maskable-512.png'];
self.addEventListener('install',e=>e.waitUntil(
 caches.open(NAME).then(c=>c.addAll(FILES.map(f=>new Request(f,{cache:'reload'})))).then(()=>self.skipWaiting())));
self.addEventListener('activate',e=>e.waitUntil(
 caches.keys().then(k=>Promise.all(k.filter(n=>n.startsWith('splitlane-')&&n!==NAME).map(n=>caches.delete(n)))).then(()=>self.clients.claim())));
self.addEventListener('fetch',e=>{
 const r=e.request,u=new URL(r.url);
 if(r.method!=='GET'||u.origin!==location.origin||u.pathname.endsWith('.apk'))return;
 e.respondWith(caches.open(NAME).then(async c=>{
  const hit=await c.match(r,{ignoreSearch:true})||(r.mode==='navigate'?await c.match('index.html'):null);
  return hit||fetch(r);
 }));
});
