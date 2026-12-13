"""Atkinson/Miller (chiusura ritardata dell'aspirazione) ed EGR raffreddato.

    python3 2d/miller_egr.py   # -> build/ibrido-toyota/2d/
"""
import math, numpy as np
from comune import *
# ---------- Atkinson/Miller ed EGR
def cyl(cx,pist_y,iv_open,mixture_back=False):
    o=f'<rect x="{cx-120}" y="260" width="240" height="460" fill="none" stroke="#8AA6C6" stroke-width="3"/>'
    o+=f'<path d="M{cx-120},260 L{cx-60},200 L{cx+60},200 L{cx+120},260" fill="none" stroke="#8AA6C6" stroke-width="3"/>'
    o+=f'<rect x="{cx-118}" y="{pist_y}" width="236" height="110" rx="6" fill="#8AA6C6" fill-opacity=".25" stroke="#A9C2DA" stroke-width="2"/>'
    o+=f'<line x1="{cx}" y1="{pist_y+60}" x2="{cx}" y2="{pist_y+260}" stroke="#A9C2DA" stroke-width="16" stroke-opacity=".6"/>'
    vy=205+(30 if iv_open else 0)
    o+=f'<line x1="{cx-60}" y1="120" x2="{cx-60}" y2="{vy}" stroke="#4FC3FF" stroke-width="6"/><path d="M{cx-90},{vy} L{cx-30},{vy} L{cx-45},{vy-10} L{cx-75},{vy-10}Z" fill="#4FC3FF" fill-opacity=".5" stroke="#4FC3FF"/>'
    o+=f'<line x1="{cx+60}" y1="120" x2="{cx+60}" y2="205" stroke="#8F9BFF" stroke-width="6"/><path d="M{cx+30},205 L{cx+90},205 L{cx+75},195 L{cx+45},195Z" fill="#8F9BFF" fill-opacity=".5" stroke="#8F9BFF"/>'
    o+=f'<rect x="{cx-116}" y="262" width="232" height="{pist_y-264}" fill="#4FC3FF" fill-opacity=".10"/>'
    if mixture_back:
        o+=f'<path d="M{cx-40},{pist_y-40} C{cx-60},300 {cx-80},250 {cx-150},150" fill="none" stroke="#4FC3FF" stroke-width="5" stroke-dasharray="12 8" marker-end="url(#ah)" filter="url(#gl)"/>'
    return o
s=cyl(430,640,False)+cyl(1010,520,True,True)
# EGR: dallo scarico all'aspirazione passando per il radiatore
s+=f'<path d="M1500,820 L1500,300 L1800,300 L1800,820" fill="none" stroke="#8F9BFF" stroke-width="5" stroke-opacity=".7"/>'
s+=f'<rect x="1740" y="470" width="120" height="180" rx="8" fill="#8F9BFF" fill-opacity=".12" stroke="#8F9BFF" stroke-width="2"/>'
for k in range(9): s+=f'<line x1="1748" y1="{482+k*19}" x2="1852" y2="{482+k*19}" stroke="#8F9BFF" stroke-opacity=".6"/>'
s+=f'<path d="M1800,780 L1800,700" stroke="#8F9BFF" stroke-width="5" marker-end="url(#ah)" fill="none" filter="url(#gl)"/><path d="M1680,300 L1580,300" stroke="#4FC3FF" stroke-width="5" marker-end="url(#ah)" fill="none" filter="url(#gl)"/>'
s+=f'<circle cx="1650" cy="300" r="16" fill="#050C18" stroke="#4FC3FF" stroke-width="3"/>'
s+=T(430,800,24,"OTTO","#8FA5BE","middle","JB")+T(1010,800,24,"ATKINSON / MILLER","#4FC3FF","middle","JB")+T(1650,880,24,"EGR RAFFREDDATO","#8F9BFF","middle","JB")
open(OUT/"miller_egr.html","w").write(page(s))
