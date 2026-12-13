import json, sys, asyncio
from playwright.async_api import async_playwright
shots=json.load(open(sys.argv[1]))
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(args=["--use-gl=swiftshader","--enable-webgl","--ignore-gpu-blocklist"])
        pg=await b.new_page(viewport={"width":1920,"height":1080})
        errs=[]; pg.on("pageerror",lambda e:errs.append(str(e))); pg.on("console",lambda m: errs.append(m.text) if m.type=="error" else None)
        async def cdn(route):
            u=route.request.url
            if "cdn.jsdelivr.net/npm/three@0.128.0/" in u:
                await route.fulfill(path="node_modules/three/"+u.split("three@0.128.0/")[1],content_type="application/javascript")
            else: await route.abort()
        await pg.route("https://**/*",cdn)
        await pg.goto("http://localhost:8765/film.html")
        await pg.wait_for_function("window.FILM && FILM.ready()",timeout=180000)
        await pg.evaluate("FILM.manual=true")
        for s in shots:
            await pg.evaluate("""s=>{const F=FILM;F.mode(s.mode||'ths');F.set(s.v??90,s.ne??1600);
              F.st.block=s.block??true; F.fin.visible=s.fin??true; if(F.CV)F.CV.gear=s.gear||3;
              F.exp(!!s.exp); F.R.toneMappingExposure=s.expo??0.62; F.angles(s.th??0.6,s.ps??0.0);
              if(s.cam)F.view(...s.cam); F.render();}""",s)
            await pg.wait_for_timeout(300)
            await pg.screenshot(path=s['out'])
            print("shot",s['out'])
        print("errors",errs[:5])
        await b.close()
asyncio.run(main())
