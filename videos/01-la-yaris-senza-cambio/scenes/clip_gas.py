import sys, math, subprocess, os
sys.path.insert(0,'.')
from viz import *
from playwright.sync_api import sync_playwright
os.makedirs("fr_gas",exist_ok=True)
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
        open("fr_gas/f.html","w").write(page(svg))
        pg.goto("file:///home/claude/sb/fr_gas/f.html"); pg.screenshot(path=f"fr_gas/{i:04d}.jpg",type="jpeg",quality=88)
    b.close()
subprocess.run(["ffmpeg","-y","-loglevel","error","-framerate","30","-i","fr_gas/%04d.jpg","-c:v","libx264","-preset","veryfast","-crf","23","-pix_fmt","yuv420p","-vf","scale=1280:-2","clip_gas.mp4"],check=True)
print("ok")
