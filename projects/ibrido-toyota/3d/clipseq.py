"""Filma una sequenza scritta in JS (funzione SEQ(t) che muove camera e pezzi di film.html).

    python3 projects/ibrido-toyota/3d/clipseq.py seq07.js 12   # file della sequenza, durata in s
    -> build/ibrido-toyota/3d/seq07.mp4 (fotogrammi in build/ibrido-toyota/3d/seq07/)
"""
import asyncio, sys
from pathlib import Path
from playwright.async_api import async_playwright
ROOT = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(ROOT))
from openmech.tools.browser import open_page  # noqa: E402
OUTDIR = ROOT / "build" / "ibrido-toyota" / "3d"; OUTDIR.mkdir(parents=True, exist_ok=True)
PAGE = "projects/ibrido-toyota/3d/film.html"
SEQ = Path(__file__).resolve().parent / sys.argv[1]; DUR = float(sys.argv[2]); FPS = 30
FR = OUTDIR / SEQ.stem; FR.mkdir(exist_ok=True)
import subprocess  # noqa: E402


async def main():
    async with async_playwright() as p:
        b, pg, errs = await open_page(p, PAGE, (1280, 720))
        await pg.wait_for_function("window.FILM && FILM.ready()",timeout=180000)
        await pg.evaluate("FILM.manual=true;FILM.mode('ths');FILM.R.toneMappingExposure=0.62;document.querySelectorAll('.lab').forEach(e=>e.style.display='none')")
        await pg.add_script_tag(path=str(SEQ))
        N=int(DUR*FPS)
        for i in range(N):
            await pg.evaluate(f"SEQ({i/FPS})")
            await pg.screenshot(path=str(FR / f"{i:05d}.jpg"),type="jpeg",quality=88)
            if errs: print(errs[:3]); break
        await b.close()
asyncio.run(main())
subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate",str(FPS),"-i",str(FR / "%05d.jpg"),"-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",str(OUTDIR / f"{SEQ.stem}.mp4")],check=True)
print("done")
