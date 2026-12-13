"""Foto di inquadrature fisse di film.html, descritte in un JSON.

    python3 projects/ibrido-toyota/3d/shoot.py inquadrature.json
    inquadrature.json: [{"out": "hero.png", "mode": "ths", "v": 90, "ne": 1600, "cam": [px,py,pz,tx,ty,tz,fov], ...}]
    -> build/ibrido-toyota/3d/<out>
"""
import asyncio, sys
from pathlib import Path
from playwright.async_api import async_playwright
ROOT = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(ROOT))
from openmech.tools.browser import open_page  # noqa: E402
OUTDIR = ROOT / "build" / "ibrido-toyota" / "3d"; OUTDIR.mkdir(parents=True, exist_ok=True)
PAGE = "projects/ibrido-toyota/3d/film.html"
shots = __import__("json").load(open(sys.argv[1]))


async def main():
    async with async_playwright() as p:
        b, pg, errs = await open_page(p, PAGE, (1920, 1080))
        await pg.wait_for_function("window.FILM && FILM.ready()",timeout=180000)
        await pg.evaluate("FILM.manual=true")
        for s in shots:
            await pg.evaluate("""s=>{const F=FILM;F.mode(s.mode||'ths');F.set(s.v??90,s.ne??1600);
              F.st.block=s.block??true; F.fin.visible=s.fin??true; if(F.CV)F.CV.gear=s.gear||3;
              F.exp(!!s.exp); F.R.toneMappingExposure=s.expo??0.62; F.angles(s.th??0.6,s.ps??0.0);
              if(s.cam)F.view(...s.cam); F.render();}""",s)
            await pg.wait_for_timeout(300)
            await pg.screenshot(path=str(OUTDIR / s['out']))
            print("shot",s['out'])
        print("errors",errs[:5])
        await b.close()
asyncio.run(main())
