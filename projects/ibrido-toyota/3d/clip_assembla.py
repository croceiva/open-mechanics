"""Clip: la trasmissione passa da esplosa a montata mentre la camera gira intorno.

    python3 projects/ibrido-toyota/3d/clip_assembla.py   -> build/ibrido-toyota/3d/clip_assembla.mp4
"""
import asyncio, sys
from pathlib import Path
from playwright.async_api import async_playwright
ROOT = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(ROOT))
from openmech.tools.browser import open_page  # noqa: E402
OUTDIR = ROOT / "build" / "ibrido-toyota" / "3d"; OUTDIR.mkdir(parents=True, exist_ok=True)
PAGE = "projects/ibrido-toyota/3d/film.html"
import math, subprocess  # noqa: E402,E401
FR = OUTDIR / "fr_assembla"; FR.mkdir(exist_ok=True)
N = 100


async def main():
    async with async_playwright() as p:
        b, pg, errs = await open_page(p, PAGE, (1280, 720))
        await pg.wait_for_function("window.FILM && FILM.ready()",timeout=180000)
        await pg.evaluate("FILM.manual=true;FILM.mode('ths');FILM.set(90,1600);FILM.st.block=false;FILM.R.toneMappingExposure=0.62")
        for i in range(N):
            t=i/(N-1); u=min(1,max(0,(t-0.15)/0.7)); u=u*u*(3-2*u)
            ang=-0.75+0.5*t; r=1500; tx,ty,tz=-40,20,-90
            cam=[tx+r*math.sin(ang),ty+430,tz+r*math.cos(ang),tx,ty,tz,34]
            await pg.evaluate("""([f,cam,i])=>{FILM.expf(f);FILM.view(...cam);FILM.st.th=i*0.05;FILM.st.ps=-i*0.02;FILM.render();}""",[1-u,cam,i])
            await pg.screenshot(path=str(FR / f"{i:04d}.jpg"),type="jpeg",quality=88)
        await b.close()
asyncio.run(main())
subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate","30","-i",str(FR / "%04d.jpg"),"-c:v","libx264","-preset","veryfast","-crf","23","-pix_fmt","yuv420p",str(OUTDIR / "clip_assembla.mp4")],check=True)
print("ok")
