"""Chromium per fotografare e filmare le pagine 3D.

Le pagine caricano three.js r128 da jsdelivr, che dal sandbox può essere bloccato: qui quelle
richieste sono servite dai file di openmech/viewer/node_modules (una volta:
cd openmech/viewer && npm install). Il repository è servito in http da un server locale, così
le pagine trovano modelli e font con percorsi relativi.

    async with async_playwright() as p:
        b, pg, errs = await open_page(p, "projects/ibrido-toyota/3d/film.html")
"""
import functools
import http.server
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
THREE = ROOT / "openmech" / "viewer" / "node_modules" / "three"
CDN = "cdn.jsdelivr.net/npm/three@0.128.0/"
CHROMIUM_ARGS = ["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"]


def three_file(url):
    """Percorso locale del file three.js chiesto da `url`, o None se non è three.js."""
    if CDN not in url:
        return None
    return str(THREE / url.split(CDN)[1])


def serve(root=ROOT):
    """Server http in un thread, sulla radice del repository. Restituisce l'url di base."""
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(root)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return f"http://127.0.0.1:{srv.server_address[1]}/"


async def open_page(p, rel_path, size=(1920, 1080)):
    """Apre una pagina del repository (percorso relativo alla radice). -> (browser, page, errori)"""
    base = serve()
    b = await p.chromium.launch(args=CHROMIUM_ARGS)
    pg = await b.new_page(viewport={"width": size[0], "height": size[1]})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)

    async def route(r):
        f = three_file(r.request.url)
        if f:
            await r.fulfill(path=f, content_type="application/javascript")
        elif "fonts.googleapis.com" in r.request.url:     # font web: si usano quelli locali
            await r.fulfill(body="", content_type="text/css")
        else:
            await r.abort()
    await pg.route("https://**/*", route)
    await pg.goto(base + rel_path)
    return b, pg, errs
