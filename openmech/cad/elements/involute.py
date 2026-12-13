"""Profili 2D di ingranaggi a evolvente veri (shapely, piano trasversale, mm).

- Evolvente su cerchio base, angolo di pressione 20 gradi nel piano trasversale.
- Sole e corona di un epicicloidale sono generati per inviluppo con un utensile a forma di
  satellite all'interasse di lavoro: lo spostamento di profilo richiesto viene da sé.
- Dente 0 centrato sull'angolo 0 (da +Y verso +Z quando il profilo è estruso lungo X).

Origine: modello della trasmissione Prius P410 (progetto ibrido-toyota). Controllo di compenetrazione
0,000 mm² su sei coppie in 24 posizioni (vedi openmech.cad.elements.interference).
"""
import numpy as np
from shapely.geometry import Polygon, Point
from shapely.ops import unary_union
from shapely import affinity

ALPHA=np.radians(20.0)
def inv(a): return np.tan(a)-a

def involute_gear(z,m,x=0.0,add=1.0,ded=1.25,npts=14):
    """profilo esterno 2D (u,v), dente 0 centrato su angolo 0"""
    r=z*m/2; rb=r*np.cos(ALPHA); ra=r+m*(add+x); rf=r-m*(ded-x)
    s=m*(np.pi/2+2*x*np.tan(ALPHA)); psi=s/(2*r)
    def th(rho):
        rho=np.maximum(rho,rb); a=np.arccos(rb/rho); return psi+inv(ALPHA)-inv(a)
    r0=max(rf,rb)
    rr=np.linspace(r0,ra,npts)
    flank=[(rho,th(rho)) for rho in rr]
    pts=[]
    pa=2*np.pi/z
    for k in range(z):
        c=k*pa
        # fondo: da rf a r0 radiale, fianco destro sale (angolo -th), punta, fianco sinistro scende
        seq=[(rf,c-th(r0)-0.0)]
        seq+=[(rho,c-t) for rho,t in flank]
        tip=np.linspace(-th(ra),th(ra),4)[1:-1]
        seq+=[(ra,c+t) for t in tip]
        seq+=[(rho,c+t) for rho,t in flank[::-1]]
        seq+=[(rf,c+th(r0))]
        # raccordo di fondo verso il dente successivo
        g0=c+th(r0); g1=c+pa-th(r0)
        seq+=[(rf,g) for g in np.linspace(g0,g1,5)[1:-1]]
        pts+=seq
    P=Polygon([(rho*np.cos(t),rho*np.sin(t)) for rho,t in pts]).buffer(0)
    return P,dict(r=r,rb=rb,ra=ra,rf=rf)

def generated(zg,zc,m,a,internal,blank_r,cutter_add=1.25,steps=90):
    """dentatura per inviluppo: ruota zg generata dal coltello zc (satellite) a interasse a.
    Per una corona: blank_r = raggio di punta interno; per un sole: raggio di punta esterno."""
    cut,_=involute_gear(zc,m,add=cutter_add,ded=1.25,npts=16)
    pa=2*np.pi/zg
    th0=pa/2                                    # vano centrato tra dente 0 e dente 1
    span=np.linspace(th0-1.6*pa,th0+1.6*pa,steps)
    polys=[]
    for th in span:
        if internal: ph=th*(1-zg/zc)-np.pi/zc
        else:        ph=th+np.pi-np.pi/zc+(zg/zc)*th
        c=affinity.rotate(cut,ph,origin=(0,0),use_radians=True)
        c=affinity.translate(c,a*np.cos(th),a*np.sin(th))
        polys.append(c)
    sweep=unary_union(polys)
    # tieni solo il vano centrato su th0
    wedge=Polygon([(0,0)]+[(400*np.cos(t),400*np.sin(t)) for t in np.linspace(th0-pa/2,th0+pa/2,8)])
    space=sweep.intersection(wedge)
    spaces=unary_union([affinity.rotate(space,k*pa,origin=(0,0),use_radians=True) for k in range(zg)])
    return spaces

def ring_gear(zg,zc,m,a,outer):
    rf_c=zc*m/2-1.25*m
    tip=a+rf_c+0.25*m                            # punta interna della corona, con gioco di fondo
    ann=Point(0,0).buffer(outer,resolution=96).difference(Point(0,0).buffer(tip,resolution=96))
    sp=generated(zg,zc,m,a,True,tip)
    return ann.difference(sp).buffer(0)

def sun_gear(zg,zc,m,a,bore):
    rf_c=zc*m/2-1.25*m
    tip=a-rf_c-0.25*m
    blank=Point(0,0).buffer(tip,resolution=96)
    sp=generated(zg,zc,m,a,False,tip)
    g=blank.difference(sp)
    if bore: g=g.difference(Point(0,0).buffer(bore,resolution=48))
    return g.buffer(0)

def ext_gear(z,m,x=0.0,bore=0.0,add=1.0):
    P,_=involute_gear(z,m,x=x,add=add)
    if bore: P=P.difference(Point(0,0).buffer(bore,resolution=48))
    return P
