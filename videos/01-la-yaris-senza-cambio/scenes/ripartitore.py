import pickle, numpy as np, sys
import os
HERE=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,os.path.join(HERE,"..","..",".."))
from shapely import affinity
D=pickle.load(open(os.path.join(HERE,"..","models","gears.pkl"),"rb")); G=D["G"];Z=D["Z"];a1=D["a1"]
FD=""  # font non usati: la tavola non ha testo
FONTS=f"""@font-face{{font-family:'SG';font-weight:600;src:url('file://{FD}/space-grotesk/files/space-grotesk-latin-600-normal.woff2')}}
@font-face{{font-family:'SG';font-weight:400;src:url('file://{FD}/space-grotesk/files/space-grotesk-latin-400-normal.woff2')}}
@font-face{{font-family:'JB';font-weight:400;src:url('file://{FD}/jetbrains-mono/files/jetbrains-mono-latin-400-normal.woff2')}}"""
C=dict(eng='#8AA6C6',mg1='#4FC3FF',ring='#E6F2FF',mg2='#8F9BFF',fin='#B8C7D6',gnd='#5C7390',mute='#8FA5BE',bg='#050C18')
def page(svg,title,sub):
    return f"""<html><head><meta charset="utf-8"><style>{FONTS}
body{{margin:0;width:1920px;height:1080px;background:{C['bg']};background-image:radial-gradient(ellipse at 50% 45%,#0B1D38 0%,#050C18 70%);overflow:hidden;font-family:SG}}
.t{{position:absolute;left:80px;top:56px;color:#E6F2FF;font-size:54px;font-weight:600;text-shadow:0 0 22px rgba(79,195,255,.45)}}
.s{{position:absolute;left:80px;top:128px;color:{C['mute']};font-size:26px}}
.f{{position:absolute;left:80px;bottom:40px;color:{C['mute']};font:18px JB}}
svg{{position:absolute;left:0;top:0}}
.scan{{position:absolute;inset:0;background:repeating-linear-gradient(0deg,rgba(92,180,255,.035) 0 1px,transparent 1px 3px)}}
</style></head><body>{svg}<div class="t">{title}</div><div class="s">{sub}</div><div class="scan"></div></body></html>"""
def path(g,tx,ty,sc,rot=0):
    g=affinity.rotate(g,rot,origin=(0,0),use_radians=True)
    out=""
    for p in (g.geoms if g.geom_type=='MultiPolygon' else [g]):
        for ring in [p.exterior]+list(p.interiors):
            xy=np.asarray(ring.coords)
            out+="M"+" L".join(f"{tx+x*sc:.2f},{ty-y*sc:.2f}" for x,y in xy)+"Z "
    return out
def T(x,y,s,txt,col='#E6F2FF',anchor='start',fam='SG',w=400):
    return f'<text x="{x}" y="{y}" fill="{col}" font-family="{fam}" font-size="{s}" font-weight="{w}" text-anchor="{anchor}">{txt}</text>'
# ================= 1. ripartitore vista frontale =================
cx,cy,sc=960,540,4.75
ps=0.04; th=0.12
svg=f'<svg width="1920" height="1080" viewBox="0 0 1920 1080"><defs><filter id="gl"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>'
# portatreno (piastra) sotto
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union
pl=unary_union([Point(0,0).buffer(a1*0.55)]+[Point(a1*np.cos(t),a1*np.sin(t)).buffer(17) for t in th+np.arange(4)*np.pi/2]+[Polygon([(0,0),(a1*np.cos(t-.28),a1*np.sin(t-.28)),(a1*np.cos(t+.28),a1*np.sin(t+.28))]).buffer(7) for t in th+np.arange(4)*np.pi/2]).difference(Point(0,0).buffer(15))
svg+=f'<path d="{path(pl,cx,cy,sc)}" fill="{C["eng"]}" fill-opacity=".10" stroke="{C["eng"]}" stroke-opacity=".7" stroke-width="2" stroke-dasharray="10 6" fill-rule="evenodd"/>'
pr=th+(Z['p']/Z['r'])*0  # placeholder
phr=th+np.pi*Z['p']/Z['r']+(Z['s']/Z['r'])*(th-ps)
svg+=f'<path d="{path(G["ringP"],cx,cy,sc,phr)}" fill="{C["ring"]}" fill-opacity=".10" stroke="{C["ring"]}" stroke-width="1.6" fill-rule="evenodd" filter="url(#gl)"/>'
svg+=f'<path d="{path(G["sun"],cx,cy,sc,ps)}" fill="{C["mg1"]}" fill-opacity=".14" stroke="{C["mg1"]}" stroke-width="1.6" fill-rule="evenodd" filter="url(#gl)"/>'
for i in range(4):
    t=th+i*np.pi/2; ph=t+np.pi-np.pi/Z['p']+(Z['s']/Z['p'])*(t-ps)
    svg+=f'<path d="{path(G["pin"],cx+a1*np.cos(t)*sc,cy-a1*np.sin(t)*sc,sc,ph)}" fill="{C["eng"]}" fill-opacity=".14" stroke="{C["eng"]}" stroke-width="1.6" fill-rule="evenodd" filter="url(#gl)"/>'
    svg+=f'<circle cx="{cx+a1*np.cos(t)*sc:.1f}" cy="{cy-a1*np.sin(t)*sc:.1f}" r="{7*sc:.1f}" fill="none" stroke="{C["eng"]}" stroke-width="2"/>'
# richiami
def callout(x0,y0,x1,y1,col,lines,anchor='start'):
    s=f'<circle cx="{x0}" cy="{y0}" r="6" fill="{col}"/><polyline points="{x0},{y0} {x1},{y1} {x1+(260 if anchor=="start" else -260)},{y1}" fill="none" stroke="{col}" stroke-width="1.6"/>'
    for k,(txt,sz,fam,c2) in enumerate(lines):
        s+=T(x1+(12 if anchor=='start' else -12),y1-14+ k*0 if k==0 else y1+24+ (k-1)*30,sz,txt,c2 or col,anchor,fam)
    return s
svg+='</svg>'
open("ripartitore.html","w").write(page(svg,"",""))
