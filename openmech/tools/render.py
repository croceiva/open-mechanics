"""Foto in PNG, con Chromium (Playwright).

    # un pezzo 3D, attraverso openmech/viewer/inspect.html
    python3 -m openmech.tools.render build/cad/engine/piston.glb piston.png [--az 35 --el 22 --zoom 1 --ex 0 --ports]

    # tavole 2D (pagine HTML 1920x1080): un PNG accanto a ogni HTML
    python3 -m openmech.tools.render build/ibrido-toyota/2d/*.html [--scale 2]

Per il 3D serve three.js in locale: una volta `cd openmech/viewer && npm install`.
"""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright

from openmech.tools.browser import CHROMIUM_ARGS, three_file, serve

ROOT = Path(__file__).resolve().parents[2]


def pages(html_files, scale=1, size=(1920, 1080)):
    """Fotografa pagine HTML locali; restituisce i PNG scritti accanto."""
    out = []
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--allow-file-access-from-files"])
        pg = b.new_page(viewport={"width": size[0], "height": size[1]}, device_scale_factor=scale)
        for f in html_files:
            f = Path(f).resolve()
            pg.goto(f.as_uri())
            pg.wait_for_timeout(250)
            png = f.with_suffix(".png")
            pg.screenshot(path=str(png))
            out.append(png)
        b.close()
    return out


def model(src, out, az=35, el=22, zoom=1, ex=0, ports=False, size=(1600, 1000)):
    """Fotografa un GLB del repository con il viewer."""
    base = serve()
    rel = "../../" + str(Path(src).resolve().relative_to(ROOT))
    url = f"{base}openmech/viewer/inspect.html?src={rel}&clean=1&az={az}&el={el}&zoom={zoom}&ex={ex}"
    errs = []
    with sync_playwright() as p:
        b = p.chromium.launch(args=CHROMIUM_ARGS)
        pg = b.new_page(viewport={"width": size[0], "height": size[1]})
        pg.route("https://cdn.jsdelivr.net/npm/three@0.128.0/**",
                 lambda r: r.fulfill(path=three_file(r.request.url), content_type="application/javascript"))
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
        pg.goto(url)
        pg.wait_for_function("window.INSPECT && (INSPECT.ready || INSPECT.error)", timeout=120000)
        if ports:
            pg.evaluate("INSPECT.ports(true)")
        pg.wait_for_timeout(400)
        pg.screenshot(path=out)
        b.close()
    if errs:
        print("errori console:", errs[:5])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src", nargs="+", help="un .glb e il PNG di uscita, oppure una o più pagine .html")
    ap.add_argument("--az", type=float, default=35)
    ap.add_argument("--el", type=float, default=22)
    ap.add_argument("--zoom", type=float, default=1)
    ap.add_argument("--ex", type=float, default=0)
    ap.add_argument("--ports", action="store_true")
    ap.add_argument("--size", default="1600x1000")
    ap.add_argument("--scale", type=float, default=1, help="solo pagine 2D: 2 per il 4K")
    a = ap.parse_args()
    if all(s.endswith(".html") for s in a.src):
        for f in pages(a.src, a.scale):
            print(f)
        return
    if len(a.src) != 2 or not a.src[0].endswith(".glb"):
        ap.error("per il 3D: un file .glb e il PNG di uscita")
    w, h = map(int, a.size.split("x"))
    print(model(a.src[0], a.src[1], a.az, a.el, a.zoom, a.ex, a.ports, (w, h)))


if __name__ == "__main__":
    main()
