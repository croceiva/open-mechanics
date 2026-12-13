"""Mappa di rendimento del motore: forma indicativa (fascia D), linea di consumo minimo e punti di funzionamento.

    python3 2d/mappa_rendimento.py   # -> build/ibrido-toyota/2d/
"""
import math, numpy as np
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from comune import *
# ---------- mappa di efficienza (illustrativa)
n=np.linspace(1000,5200,220); L=np.linspace(0.02,1,200); NN,LL=np.meshgrid(n,L)
eta=0.385*np.exp(-0.55*((NN-2300)/1900)**2)*(1-np.exp(-5.2*LL))*(1-0.35*np.clip(LL-0.88,0,1))
x0,y0,w,h=360,160,1200,760
X=lambda v:x0+(v-1000)/4200*w; Yl=lambda l:y0+h-(l)*h
cs=plt.contour(NN,LL,eta,levels=[0.18,0.24,0.29,0.33,0.355,0.372])
svg=''
for i,lev in enumerate(cs.levels):
    for seg in cs.allsegs[i]:
        if len(seg)<3: continue
        d="M"+" L".join(f"{X(a):.1f},{Yl(b):.1f}" for a,b in seg)
        op=.25+.12*i
        svg+=f'<path d="{d}" fill="none" stroke="#4FC3FF" stroke-opacity="{op:.2f}" stroke-width="{1.2+0.5*i:.1f}"/>'
# isola di massima efficienza
svg+=f'<ellipse cx="{X(2300):.1f}" cy="{Yl(0.8):.1f}" rx="70" ry="38" fill="#4FC3FF" fill-opacity=".22" filter="url(#gl2)"/>'
# linea ottima (illustrativa): passa per l'isola di massima efficienza
on=np.array([1000,1300,1700,2300,3000,3800,4600,5200]); ol=np.array([0.30,0.50,0.66,0.80,0.87,0.91,0.94,0.96])
nn=np.linspace(1000,5200,60); ll=np.interp(nn,on,ol)
d="M"+" L".join(f"{X(a):.1f},{Yl(b):.1f}" for a,b in zip(nn,ll))
svg+=f'<path d="{d}" fill="none" stroke="#BDEBFF" stroke-width="6" filter="url(#gl2)" opacity=".9"/><path d="{d}" fill="none" stroke="#fff" stroke-width="2"/>'
# punti di funzionamento con cambio a marce (città)
rng=np.random.default_rng(3)
for _ in range(70):
    a=rng.uniform(1300,3600); b=abs(rng.normal(0.18,0.09))+0.03
    svg+=f'<circle cx="{X(a):.1f}" cy="{Yl(b):.1f}" r="5" fill="#8FA5BE" fill-opacity=".55"/>'
svg+=f'<line x1="{x0}" y1="{y0+h}" x2="{x0+w}" y2="{y0+h}" stroke="#5C7390"/><line x1="{x0}" y1="{y0}" x2="{x0}" y2="{y0+h}" stroke="#5C7390"/>'
svg+=T(x0+w,y0+h+44,22,"GIRI MOTORE","#8FA5BE","end","JB")+T(x0-20,y0-18,22,"COPPIA","#8FA5BE","start","JB")
open(OUT/"mappa_rendimento.html","w").write(page(svg))
