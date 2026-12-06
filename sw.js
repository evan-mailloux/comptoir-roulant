const V='comptoir-84f847cc4b';
const PRE=["./", "fonts/fonts.css", "fonts/lilita-latin.woff2", "fonts/lilita-latinext.woff2", "fonts/nunito-latin.woff2", "fonts/nunito-latinext.woff2", "icons/apple-touch-icon.png", "icons/icon-192.png", "icons/icon-512.png", "index.html", "manifest.webmanifest"];
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(PRE)).then(()=>self.skipWaiting()))});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(n=>n!==V).map(n=>caches.delete(n)))).then(()=>self.clients.claim()))});
self.addEventListener('fetch',e=>{
 const r=e.request;if(r.method!=='GET'||new URL(r.url).origin!==location.origin)return;
 if(r.mode==='navigate'){
  // Page du jeu : reseau d'abord (mises a jour), cache si hors ligne.
  e.respondWith(fetch(r).then(x=>{const c=x.clone();caches.open(V).then(k=>k.put('./',c));return x}).catch(()=>caches.match('./')));
  return}
 e.respondWith(caches.match(r).then(x=>x||fetch(r)));
});
