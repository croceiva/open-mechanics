"""Linee del tempo: lunga (dal ciclo Atkinson) e dalla TRW alla Yaris.

    python3 2d/storia.py   # -> build/ibrido-toyota/2d/
"""
import math, numpy as np
from comune import *
# ---------- linea del tempo
ev=[(1882,"Atkinson","ciclo a espansione lunga"),(1900,"Lohner-Porsche","primo ibrido serie"),(1957,"Miller","brevetto US 2.817.322"),
    (1971,"TRW","EMT · US 3.566.717"),(1994,"Toyota G21","progetto auto del XXI secolo"),(1997,"Prius","THS, primo ibrido di serie"),
    (2004,"THS-II","tensione più alta"),(2009,"Prius 3","riduttore per MG2"),(2012,"Yaris Hybrid","stesso schema, più compatto")]
s=f'<line x1="120" y1="560" x2="1800" y2="560" stroke="#4FC3FF" stroke-opacity=".5" stroke-width="2"/>'
for i,(yr,name,sub) in enumerate(ev):
    x=150+i*200; up=i%2==0; y=430 if up else 690
    s+=f'<line x1="{x}" y1="560" x2="{x}" y2="{y+(40 if up else -40)}" stroke="#4FC3FF" stroke-opacity=".4"/>'
    s+=f'<circle cx="{x}" cy="560" r="10" fill="#050C18" stroke="#4FC3FF" stroke-width="3" filter="url(#gl)"/>'
    s+=T(x,y-30,40,str(yr),'#E6F2FF','middle','SG')+T(x,y+6,22,name,'#4FC3FF','middle','JB')+T(x,y+34,16,sub,'#8FA5BE','middle','JB')
open(OUT/"storia_lunga.html","w").write(page(s))
# ---------- linea del tempo dalla TRW in poi
ev=[(1971,"TRW","brevetto US 3.566.717"),(1994,"Toyota G21","obiettivo: ibrida"),(1997,"Prius","THS, primo ibrido di serie"),(2004,"THS-II","tensione più alta"),(2009,"Prius 3","riduttore per MG2"),(2012,"Yaris Hybrid","la prima utilitaria full hybrid in Europa")]
s=f'<line x1="140" y1="560" x2="1780" y2="560" stroke="#4FC3FF" stroke-opacity=".5" stroke-width="2"/>'
for i,(yr,name,sub) in enumerate(ev):
    x=230+i*292; up=i%2==0; y=420 if up else 700
    s+=f'<line x1="{x}" y1="560" x2="{x}" y2="{y+(44 if up else -44)}" stroke="#4FC3FF" stroke-opacity=".4"/>'
    s+=f'<circle cx="{x}" cy="560" r="11" fill="#050C18" stroke="#4FC3FF" stroke-width="3" filter="url(#gl)"/>'
    s+=T(x,y-34,48,str(yr),'#E6F2FF','middle','SG')+T(x,y+6,24,name,'#4FC3FF','middle','JB')+T(x,y+38,18,sub,'#8FA5BE','middle','JB')
open(OUT/"storia_trw_yaris.html","w").write(page(s))
