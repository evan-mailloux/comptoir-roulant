const V='comptoir-a7a2fa7a03';
const PRE=["./", "fonts/fonts.css", "fonts/lilita-latin.woff2", "fonts/lilita-latinext.woff2", "fonts/nunito-latin.woff2", "fonts/nunito-latinext.woff2", "icons/apple-touch-icon.png", "icons/icon-192.png", "icons/icon-512.png", "index.html", "manifest.webmanifest"];
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(PRE.map(u=>new Request(u,{cache:'reload'})))).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(n=>n.startsWith('comptoir-')&&n!==V).map(n=>caches.delete(n)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
 const r=e.request;if(r.method!=='GET'||new URL(r.url).origin!==location.origin)return;
 if(r.mode==='navigate'){if(new URL(r.url).pathname.slice(new URL(self.registration.scope).pathname.length).includes('/'))return;
  // Page du jeu : reseau d'abord (mises a jour), cache si hors ligne ou reseau trop lent.
  const net=fetch(r).then(x=>{if(x&&x.ok){const c=x.clone();e.waitUntil(caches.open(V).then(k=>k.put('./',c)));return x}return caches.match('./').then(c=>c||x)});
  const slow=new Promise(ok=>setTimeout(ok,4000)).then(()=>caches.match('./'));
  e.respondWith(Promise.race([net.catch(()=>caches.match('./')),slow.then(x=>x||net)]).then(x=>x||caches.match('./')));
  return}
 e.respondWith(caches.match(r).then(x=>x||fetch(r)));
});
