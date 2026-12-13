"""I modi di funzionamento della THS: per ogni modo il ripartitore di fronte e il diagramma a leva.

    python3 2d/modi.py [render_3d.png]   # il PNG facoltativo fa da sfondo alla proposta con i contagiri
"""
import sys, math, json
from pathlib import Path
from comune import *
MODES=[
 ("avvio","Avviamento da fermo",0,1000,dict(mg1=1,eng=-0.5)),
 ("ricarica","Ricarica da fermo",0,1200,dict(eng=1,mg1=-0.4)),
 ("partenza","Partenza in elettrico",20,0,dict(ring=1)),
 ("retro","Retromarcia",-15,0,dict(ring=-1)),
 ("citta","Città in elettrico",50,0,dict(ring=0.6)),
 ("limite","Limite elettrico",74,0,dict(ring=0.6)),
 ("avvioforz","Avvio obbligato",74,1000,dict(mg1=1,eng=-0.5,ring=0.6)),
 ("crociera","Crociera",90,1600,dict(eng=1,mg1=-0.4,ring=0.6)),
 ("gas","Più gas: il regime sale",90,3200,dict(eng=1,mg1=-0.5,ring=1)),
 ("max","Massima accelerazione",100,5200,dict(eng=1,mg1=-0.5,ring=1)),
 ("ricircolo","Alta velocità: ricircolo",150,2400,dict(eng=1,mg1=-0.4,ring=0.6)),
 ("regen","Frenata rigenerativa",60,0,dict(ring=-1)),
 ("bmode","Modalità B",60,2500,dict(eng=-0.7,mg1=0.4,ring=-1)),
]
def frame(v,ne,tq,th=0.4,ps=0.0,gauges=False):
    K=kin(v,ne)
    s=psd(520,540,3.7,th,ps,K)
    s+=nomogram(1080,190,520,620,K,tq)
    return s,K
if __name__=="__main__":
    out={}
    for key,name,v,ne,tq in MODES:
        s,K=frame(v,ne,tq)
        open(OUT/f"modo_{key}.html","w").write(page(s)); out[key]=dict(name=name,v=v,**{k:round(x) for k,x in K.items()})
    # proposta B: contagiri su render 3D
    K=kin(90,1600)
    g=''.join(gauge(560+i*270,880,105,val,key,label=lab) for i,(val,key,lab) in enumerate(((K['mg1'],'mg1','MG1'),(K['ne'],'eng','MOTORE'),(K['wheel'],'ring','RUOTE'),(K['mg2'],'mg2','MG2'))))
    bg=Path(sys.argv[1]).resolve().as_uri() if len(sys.argv)>1 else ""
    html=page(g).replace('<svg ',f'<img src="{bg}" style="position:absolute;left:0;top:-120px;width:1920px;opacity:.95"><svg ')
    open(OUT/"proposta_contagiri.html","w").write(html)
    # proposta C: frecce sulla sezione (solo ripartitore grande)
    open(OUT/"proposta_frecce.html","w").write(page(psd(960,540,4.6,0.4,0.0,kin(50,0))))
    json.dump(out,open(OUT/"modi.json","w"),indent=1)
    print(json.dumps(out,indent=0)[:1500])
