"""Tre architetture ibride (serie, parallelo, a ripartizione) con il bus elettrico.

    python3 2d/architetture.py   # -> build/ibrido-toyota/2d/
"""
import math, numpy as np
from comune import *
# ---------- tre architetture, schema a ripartizione corretto (bus elettrico)
def node(x,y,w,h,lab,col):
    return f'<rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" rx="10" fill="{col}" fill-opacity=".10" stroke="{col}" stroke-width="2" filter="url(#gl)"/>'+T(x,y+8,22,lab,col,'middle','JB')
def flow(pts,col,w=4,dash=True):
    d="M"+" L".join(f"{a},{b}" for a,b in pts)
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" {"stroke-dasharray=\"14 10\"" if dash else ""} marker-end="url(#ah)" filter="url(#gl)"/>'
def bus(pts,col):
    d="M"+" L".join(f"{a},{b}" for a,b in pts)
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="3" stroke-opacity=".8"/>'
E,Gc,Bc,Mc,Wc,Rc,EL='#8AA6C6','#4FC3FF','#7CF2B8','#8F9BFF','#E6F2FF','#B8C7D6','#7CF2B8'
s=''
for cx in (320,960,1600):
    s+=f'<rect x="{cx-280}" y="140" width="560" height="800" rx="18" fill="#081428" fill-opacity=".55" stroke="#4FC3FF" stroke-opacity=".18"/>'
cx=320; s+=node(cx,250,220,70,"MOTORE",E)+node(cx,420,220,70,"GENERATORE",Gc)+node(cx-130,600,170,70,"BATTERIA",Bc)+node(cx+90,600,190,70,"MOT. ELETTR.",Mc)+node(cx+90,800,190,70,"RUOTE",Wc)
s+=flow([(cx,285),(cx,380)],E,4,False)+bus([(cx,455),(cx,520),(cx-130,520),(cx-130,565)],EL)+flow([(cx,520),(cx+90,520),(cx+90,560)],EL,3)+flow([(cx+90,635),(cx+90,760)],Mc,4,False)
cx=960; s+=node(cx-130,250,200,70,"MOTORE",E)+node(cx+130,250,200,70,"MOT. ELETTR.",Mc)+node(cx,470,260,70,"CAMBIO",Rc)+node(cx,800,190,70,"RUOTE",Wc)+node(cx+130,90+0,0,0,"",Mc)+node(cx+150,640,170,70,"BATTERIA",Bc)
s+=flow([(cx-130,285),(cx-130,380),(cx-40,380),(cx-40,430)],E,4,False)+flow([(cx+130,285),(cx+130,380),(cx+40,380),(cx+40,430)],Mc,4,False)+flow([(cx,505),(cx,760)],Rc,4,False)+bus([(cx+235,250),(cx+235,640),(cx+235,640)],EL)+bus([(cx+230,250),(cx+235,250)],EL)
cx=1600; s+=node(cx,250,200,70,"MOTORE",E)+node(cx,420,260,70,"RIPARTITORE",'#E6F2FF')+node(cx-150,600,150,70,"MG1",Gc)+node(cx+150,600,150,70,"MG2",Mc)+node(cx,760,230,60,"INVERTER · BATTERIA",Bc)+node(cx+150,880,190,64,"RUOTE",Wc)
s+=flow([(cx,285),(cx,380)],E,4,False)+flow([(cx-70,455),(cx-150,560)],E,3,False)+flow([(cx+90,455),(cx+235,455),(cx+235,840)],E,5,False)
s+=bus([(cx-150,635),(cx-150,700),(cx-60,730)],EL)+bus([(cx+150,635),(cx+150,700),(cx+60,730)],EL)+flow([(cx+150,635),(cx+150,845)],Mc,3,False)
open(OUT/"architetture.html","w").write(page(s))
