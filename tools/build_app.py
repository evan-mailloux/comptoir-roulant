#!/usr/bin/env python3
"""Construit la version application (PWA) a partir de la source de l'artefact.

Usage : python3 -I build_app.py SOURCE_index.html DOSSIER_ASSETS DOSSIER_SORTIE
- SOURCE : /mnt/project-files/jeu/index.html (l'artefact, inchange)
- ASSETS : dossier contenant fonts/ et icons/ (jeu/app-build/assets)
- SORTIE : dossier a publier (racine du site)
La version du cache du service worker = empreinte du contenu, donc chaque
nouvelle version du jeu est recuperee automatiquement par l'application.
"""
import hashlib, shutil, sys, pathlib, json

src, assets, out = (pathlib.Path(a) for a in sys.argv[1:4])
html = src.read_text(encoding="utf-8")

FONTS_OLD = [
    '<link rel="preconnect" href="https://fonts.googleapis.com">\n',
    '<link href="https://fonts.googleapis.com/css2?family=Lilita+One&family=Nunito:wght@500;700;800&display=swap" rel="stylesheet">\n',
]
for s in FONTS_OLD:
    assert html.count(s) == 1, s
html = html.replace(FONTS_OLD[0], "")
HEAD = (
    '<link rel="stylesheet" href="fonts/fonts.css">\n'
    '<link rel="manifest" href="manifest.webmanifest">\n'
    '<meta name="theme-color" content="#ffd257">\n'
    '<meta name="mobile-web-app-capable" content="yes">\n'
    '<meta name="apple-mobile-web-app-capable" content="yes">\n'
    '<meta name="apple-mobile-web-app-title" content="Comptoir">\n'
    '<link rel="apple-touch-icon" href="icons/apple-touch-icon.png">\n'
    '<link rel="icon" href="icons/icon-192.png">\n'
)
html = html.replace(FONTS_OLD[1], HEAD)

# Enregistrement du service worker + stockage persistant (evite l'effacement
# de la sauvegarde par le navigateur quand l'appareil manque de place).
REG = (
    "<script>\n"
    "if('serviceWorker' in navigator){addEventListener('load',()=>{navigator.serviceWorker.register('sw.js').catch(()=>{})})}\n"
    "if(navigator.storage&&navigator.storage.persist){navigator.storage.persist().catch(()=>{})}\n"
    "</script>\n</body>"
)
assert html.count("</body>") == 1
html = html.replace("</body>", REG)

# Texte de l'ecran de sauvegarde, adapte a l'application.
OLD_SYNC = "syncTxt='Sauvegarde sur cet appareil. Utilise le code pour changer d\\'appareil.';"
assert html.count(OLD_SYNC) == 1, "texte syncTxt introuvable"
html = html.replace(OLD_SYNC, "syncTxt='Sauvegarde automatique dans l\\'application, sur cet appareil. Pour changer d\\'appareil, copie le code ci-dessous.';")

if out.exists():
    shutil.rmtree(out)
out.mkdir(parents=True)
shutil.copytree(assets / "fonts", out / "fonts")
shutil.copytree(assets / "icons", out / "icons")
(out / "index.html").write_text(html, encoding="utf-8")

manifest = {
    "name": "Le Comptoir Roulant",
    "short_name": "Comptoir",
    "description": "Un jeu de gestion pour apprendre la comptabilite.",
    "lang": "fr",
    "start_url": "./",
    "scope": "./",
    "display": "standalone",
    "orientation": "portrait",
    "background_color": "#ffd257",
    "theme_color": "#ffd257",
    "icons": [
        {"src": "icons/icon-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
        {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
        {"src": "icons/icon-512.png", "sizes": "512x512", "type": "image/png", "purpose": "maskable"},
    ],
}
(out / "manifest.webmanifest").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")

files = sorted(str(p.relative_to(out)).replace("\\", "/") for p in out.rglob("*") if p.is_file())
h = hashlib.sha256()
for f in files:
    h.update(f.encode()); h.update((out / f).read_bytes())
ver = h.hexdigest()[:10]
pre = ["./"] + [f for f in files if not f.endswith(".svg")]
sw = f"""const V='comptoir-{ver}';
const PRE={json.dumps(pre)};
self.addEventListener('install',e=>{{e.waitUntil(caches.open(V).then(c=>c.addAll(PRE.map(u=>new Request(u,{{cache:'reload'}})))).then(()=>self.skipWaiting()))}});
self.addEventListener('activate',e=>{{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(n=>n.startsWith('comptoir-')&&n!==V).map(n=>caches.delete(n)))).then(()=>self.clients.claim()))}});
self.addEventListener('fetch',e=>{{
 const r=e.request;if(r.method!=='GET'||new URL(r.url).origin!==location.origin)return;
 if(r.mode==='navigate'){{if(new URL(r.url).pathname.slice(new URL(self.registration.scope).pathname.length).includes('/'))return;
  // Page du jeu : reseau d'abord (mises a jour), cache si hors ligne ou reseau trop lent.
  const net=fetch(r).then(x=>{{if(x&&x.ok){{const c=x.clone();e.waitUntil(caches.open(V).then(k=>k.put('./',c)));return x}}return caches.match('./').then(c=>c||x)}});
  const slow=new Promise(ok=>setTimeout(ok,4000)).then(()=>caches.match('./'));
  e.respondWith(Promise.race([net.catch(()=>caches.match('./')),slow.then(x=>x||net)]).then(x=>x||caches.match('./')));
  return}}
 e.respondWith(caches.match(r).then(x=>x||fetch(r)));
}});
"""
(out / "sw.js").write_text(sw, encoding="utf-8")
(out / ".nojekyll").write_text("")
print("ok", ver, len(files) + 2, "fichiers")
