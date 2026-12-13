"""Ciclo p-V ideale: Otto 10:1 contro espansione prolungata 9,5/13 (log-log).

    python3 2d/ciclo_pv.py   # -> build/ibrido-toyota/2d/
"""
import math, numpy as np
from comune import *
# ---------- ciclo p-V: Otto 10:1 contro espansione prolungata 9,5/13 (log-log)
g=1.4; cv=0.718; q=1800; T1=300
def states(rc,re):
    p2=rc**g; T2=T1*rc**(g-1); T3=T2+q/cv; p3=p2*T3/T2; p4=p3*(1/re)**g
    return dict(rc=rc,re=re,p2=p2,p3=p3,p4=p4)
O=states(10,10); M=states(9.5,13)
x0,y0,w,h=260,150,1240,760
lx=lambda V: x0+(math.log10(V)-math.log10(0.8))/(math.log10(15)-math.log10(0.8))*w
ly=lambda p: y0+h-(math.log10(p)-math.log10(0.8))/(math.log10(160)-math.log10(0.8))*h
def path(pts): return "M"+" L".join(f"{lx(V):.1f},{ly(p):.1f}" for V,p in pts)
def cyc(S,closeV):
    pts=[]
    for V in np.linspace(S['rc'],1,40): pts.append((V,(S['rc']/V)**g))       # compressione da (rc,1)
    pts.append((1,S['p3']))
    for V in np.linspace(1,S['re'],60): pts.append((V,S['p3']*(1/V)**g))      # espansione
    pts.append((S['re'],1)); pts.append((S['rc'],1))
    return pts
s=''
for V in (1,2,5,10):
    s+=f'<line x1="{lx(V):.1f}" y1="{y0}" x2="{lx(V):.1f}" y2="{y0+h}" stroke="#4FC3FF" stroke-opacity=".07"/>'
for p in (1,10,100):
    s+=f'<line x1="{x0}" y1="{ly(p):.1f}" x2="{x0+w}" y2="{ly(p):.1f}" stroke="#4FC3FF" stroke-opacity=".07"/>'
# area guadagnata: espansione oltre V=10
ext=[(V,M['p3']*(1/V)**g) for V in np.linspace(9.5,13,30)]+[(13,1),(9.5,1)]
s+=f'<path d="{path(ext)}Z" fill="#4FC3FF" fill-opacity=".22"/>'
s+=f'<path d="{path(cyc(O,10))}Z" fill="none" stroke="#8FA5BE" stroke-width="3" stroke-dasharray="10 7"/>'
s+=f'<path d="{path(cyc(M,13))}Z" fill="none" stroke="#4FC3FF" stroke-width="4" filter="url(#gl)"/>'
s+=f'<line x1="{x0}" y1="{y0+h}" x2="{x0+w}" y2="{y0+h}" stroke="#5C7390"/><line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y0+h}" stroke="#5C7390"/>'
s+=T(x0+w,y0+h+44,22,"VOLUME","#8FA5BE","end","JB")+T(x0-20,y0-18,22,"PRESSIONE","#8FA5BE","start","JB")
s+=T(lx(3.2),ly(45),24,"OTTO 10:1 (tratteggio)","#8FA5BE","start","JB")+T(lx(3.2),ly(45)+36,24,"ATKINSON 9,5 / 13","#4FC3FF","start","JB")+T(lx(13)+18,ly(1.7),22,"espansione in più","#4FC3FF","start","JB")
open(OUT/"ciclo_pv.html","w").write(page(s))
