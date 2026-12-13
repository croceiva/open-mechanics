import asyncio, math, os, subprocess
from playwright.async_api import async_playwright
os.makedirs("fr3d",exist_ok=True)
N=100
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--use-gl=swiftshader","--enable-webgl","--ignore-gpu-blocklist"])
        pg=await b.new_page(viewport={"width":1280,"height":720})
        async def cdn(route):
            u=route.request.url
            if "cdn.jsdelivr.net/npm/three@0.128.0/" in u:
                await route.fulfill(path="node_modules/three/"+u.split("three@0.128.0/")[1],content_type="application/javascript")
            else: await route.abort()
        await pg.route("https://**/*",cdn)
        await pg.goto("http://localhost:8765/film.html")
        await pg.wait_for_function("window.FILM && FILM.ready()",timeout=180000)
        await pg.evaluate("FILM.manual=true;FILM.mode('ths');FILM.set(90,1600);FILM.st.block=false;FILM.R.toneMappingExposure=0.62")
        for i in range(N):
            t=i/(N-1); u=min(1,max(0,(t-0.15)/0.7)); u=u*u*(3-2*u)
            ang=-0.75+0.5*t; r=1500; tx,ty,tz=-40,20,-90
            cam=[tx+r*math.sin(ang),ty+430,tz+r*math.cos(ang),tx,ty,tz,34]
            await pg.evaluate("""([f,cam,i])=>{FILM.expf(f);FILM.view(...cam);FILM.st.th=i*0.05;FILM.st.ps=-i*0.02;FILM.render();}""",[1-u,cam,i])
            await pg.screenshot(path=f"fr3d/{i:04d}.jpg",type="jpeg",quality=88)
        await b.close()
asyncio.run(main())
subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate","30","-i","fr3d/%04d.jpg","-c:v","libx264","-preset","veryfast","-crf","23","-pix_fmt","yuv420p","clip_assembla.mp4"],check=True)
print("ok")
