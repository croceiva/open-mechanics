"""Clip: a 90 km/h si preme il gas, il motore sale da 1600 a 3200 giri e MG1 cambia verso.

    python3 2d/clip_piu_gas.py   # -> build/ibrido-toyota/2d/clip_piu_gas.mp4
"""
import sys, math, subprocess, os
from comune import *
from playwright.sync_api import sync_playwright
FR=OUT/"fr_gas"; FR.mkdir(exist_ok=True)
fps=30; N=150; th=0.4; ps=0.0; SLOW=1/30
tq=dict(eng=1,mg1=-0.5,ring=1)
with sync_playwright() as p:
    b=p.chromium.launch(args=["--allow-file-access-from-files"]); pg=b.new_page(viewport={"width":1920,"height":1080})
    for i in range(N):
        t=i/fps
        u=min(1,max(0,(t-1.0)/2.5)); u=u*u*(3-2*u)
        ne=1600+1600*u; K=kin(90,ne)
        th+=ne/60*2*math.pi/fps*SLOW; ps+=K['mg1']/60*2*math.pi/fps*SLOW
        svg=psd(520,540,3.7,th,ps,K)+nomogram(1080,190,520,620,K,tq)
        open(FR/"f.html","w").write(page(svg))
        pg.goto((FR/"f.html").as_uri()); pg.screenshot(path=str(FR/f"{i:04d}.jpg"),type="jpeg",quality=88)
    b.close()
subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate","30","-i",str(FR/"%04d.jpg"),"-c:v","libx264","-preset","veryfast","-crf","23","-pix_fmt","yuv420p","-vf","scale=1280:-2",str(OUT/"clip_piu_gas.mp4")],check=True)
print("ok")
