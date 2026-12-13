"""Fotografa un modello con viewer/inspect.html (Playwright + Chromium software).

    python3 tools/render.py build/components/piston.glb out.png [--az 35 --el 22 --zoom 1 --ex 0 --ports]

three.js r128 deve essere installato in tools/node_modules (cd tools && npm install): il CDN
jsdelivr può essere bloccato dal proxy, quindi le sue richieste vengono servite in locale.
"""
import argparse
import functools
import http.server
import threading
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
THREE = ROOT / "tools" / "node_modules" / "three"


def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass
    h = functools.partial(Quiet, directory=str(ROOT))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--az", type=float, default=35)
    ap.add_argument("--el", type=float, default=22)
    ap.add_argument("--zoom", type=float, default=1)
    ap.add_argument("--ex", type=float, default=0)
    ap.add_argument("--ports", action="store_true")
    ap.add_argument("--size", default="1600x1000")
    a = ap.parse_args()
    w, h = map(int, a.size.split("x"))
    srv = serve()
    port = srv.server_address[1]
    src = "../" + str(Path(a.src).resolve().relative_to(ROOT))
    url = f"http://127.0.0.1:{port}/viewer/inspect.html?src={src}&clean=1&az={a.az}&el={a.el}&zoom={a.zoom}&ex={a.ex}"
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        pg = b.new_page(viewport={"width": w, "height": h})
        pg.route("https://cdn.jsdelivr.net/npm/three@0.128.0/**",
                 lambda r: r.fulfill(path=str(THREE / r.request.url.split("three@0.128.0/")[1]),
                                     content_type="application/javascript"))
        errs = []
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.goto(url)
        pg.wait_for_function("window.INSPECT && (INSPECT.ready || INSPECT.error)", timeout=120000)
        if a.ports:
            pg.evaluate("INSPECT.ports(true)")
        pg.wait_for_timeout(400)
        pg.screenshot(path=a.out)
        b.close()
    if errs:
        print("errori console:", errs[:5])
    print(a.out)


if __name__ == "__main__":
    main()
