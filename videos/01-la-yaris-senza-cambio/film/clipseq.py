import asyncio, os, subprocess, sys
from playwright.async_api import async_playwright
OUT=sys.argv[1]; DUR=float(sys.argv[2]); FPS=30
os.makedirs(OUT,exist_ok=True)
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--use-gl=swiftshader","--enable-webgl","--ignore-gpu-blocklist"])
        pg=await b.new_page(viewport={"width":1280,"height":720})
        errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
        async def cdn(route):
            u=route.request.url
            if "cdn.jsdelivr.net/npm/three@0.128.0/" in u:
                await route.fulfill(path="node_modules/three/"+u.split("three@0.128.0/")[1],content_type="application/javascript")
            else: await route.abort()
        await pg.route("https://**/*",cdn)
        await pg.goto("http://localhost:8765/film.html")
        await pg.wait_for_function("window.FILM && FILM.ready()",timeout=180000)
        await pg.evaluate("FILM.manual=true;FILM.mode('ths');FILM.R.toneMappingExposure=0.62;document.querySelectorAll('.lab').forEach(e=>e.style.display='none')")
        await pg.add_script_tag(path="seq07.js")
        N=int(DUR*FPS)
        for i in range(N):
            await pg.evaluate(f"SEQ({i/FPS})")
            await pg.screenshot(path=f"{OUT}/{i:05d}.jpg",type="jpeg",quality=88)
            if errs: print(errs[:3]); break
        await b.close()
asyncio.run(main())
subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate",str(FPS),"-i",f"{OUT}/%05d.jpg","-c:v","libx264","-preset","veryfast","-crf","21","-pix_fmt","yuv420p",f"{OUT}.mp4"],check=True)
print("done")
