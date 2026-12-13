"""Fotografa un modello 3D con openmech/viewer/inspect.html (Playwright + Chromium software).

    python3 -m openmech.tools.render build/cad/engine/piston.glb out.png [--az 35 --el 22 --zoom 1 --ex 0 --ports]

Serve three.js in locale: una volta `cd openmech/viewer && npm install`.
"""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

from openmech.tools.browser import CHROMIUM_ARGS, three_file, serve

ROOT = Path(__file__).resolve().parents[2]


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
    base = serve()
    src = "../../" + str(Path(a.src).resolve().relative_to(ROOT))
    url = f"{base}openmech/viewer/inspect.html?src={src}&clean=1&az={a.az}&el={a.el}&zoom={a.zoom}&ex={a.ex}"
    with sync_playwright() as p:
        b = p.chromium.launch(args=CHROMIUM_ARGS)
        pg = b.new_page(viewport={"width": w, "height": h})
        pg.route("https://cdn.jsdelivr.net/npm/three@0.128.0/**",
                 lambda r: r.fulfill(path=three_file(r.request.url), content_type="application/javascript"))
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
