"""Sezione longitudinale motore + trasmissione, in stile ologramma (SVG in una pagina 1920x1080).

    python3 2d/sezione.py ibrido  [angolo_manovella_gradi] [uscita.html]   # motore + THS-II P410
    python3 2d/sezione.py manuale [angolo_manovella_gradi] [uscita.html]   # motore + frizione + cambio 5 marce

Il motore (prima metà) è comune ai due casi; cambia la trasmissione. Per animare: un
fotogramma per angolo di manovella, poi ffmpeg. Uscita predefinita in build/ibrido-toyota/2d/.
"""
import numpy as np, math, sys
from shapely.geometry import box, Polygon, Point, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity
from comune import OUT as OUTDIR
MODE=sys.argv[1] if len(sys.argv)>1 else "ibrido"
assert MODE in ("ibrido","manuale"), "modo: ibrido | manuale"
TH=float(sys.argv[2]) if len(sys.argv)>2 else 60.0   # angolo di manovella, gradi
OUT=sys.argv[3] if len(sys.argv)>3 else str(OUTDIR/f"sezione_{MODE}.html")
S=1.086; OX=1058; OY=453 if MODE=="ibrido" else 500
X=lambda x: OX+x*S; Y=lambda y: OY-y*S
COL=dict(eng='#8AA6C6',steel='#A9C2DA',mg1='#4FC3FF',ring='#E6F2FF',mg2='#8F9BFF',gnd='#5C7390',fin='#B8C7D6',cu='#BFE6FF',glow='#4FC3FF')
out=[]
def P(geom):
    if geom.is_empty: return ""
    gs=geom.geoms if hasattr(geom,'geoms') else [geom]
    d=""
    for g in gs:
        if g.geom_type!='Polygon': continue
        for r in [g.exterior]+list(g.interiors):
            c=np.asarray(r.coords); d+="M"+" L".join(f"{X(x):.1f},{Y(y):.1f}" for x,y in c)+"Z "
    return d
def cut(geom,key,rot=45):
    out.append(f'<path d="{P(geom)}" fill="url(#h{key}{"b" if rot<0 else ""})" stroke="{COL[key]}" stroke-width="1.3" fill-rule="evenodd"/>')
def vis(geom,key,op=.16,sw=1.3,dash=None):
    d=f' stroke-dasharray="{dash}"' if dash else ''
    out.append(f'<path d="{P(geom)}" fill="{COL[key]}" fill-opacity="{op}" stroke="{COL[key]}" stroke-width="{sw}" fill-rule="evenodd"{d}/>')
def ln(x0,y0,x1,y1,key,w=1,dash=None,op=1):
    d=f' stroke-dasharray="{dash}"' if dash else ''
    out.append(f'<line x1="{X(x0):.1f}" y1="{Y(y0):.1f}" x2="{X(x1):.1f}" y2="{Y(y1):.1f}" stroke="{COL[key]}" stroke-width="{w}" stroke-opacity="{op}"{d}/>')
def cl(x0,x1,y): ln(x0,y,x1,y,'gnd',1,"18 4 3 4",.8)
def B(x0,x1,y0,y1): return box(min(x0,x1),min(y0,y1),max(x0,x1),max(y0,y1))
def both(g,yc=0): return unary_union([g,affinity.scale(g,1,-1,origin=(0,yc))])
def R(x0,x1,r0,r1,yc=0): return both(B(x0,x1,yc+r0,yc+r1),yc)
def teeth(x0,x1,r0,r1,key,beta=18,yc=0,pitch=None,sign=1):
    for sg in (1,-1):
        g=B(x0,x1,yc+sg*r0,yc+sg*r1); vis(g,key,.22,1.2)
        h=abs(r1-r0); t=math.tan(math.radians(beta))*h*sign*sg
        n=int((x1-x0)/3.2)
        for k in range(n+1):
            xa=x0+(x1-x0)*k/n; xb=xa+t
            if x0<=xb<=x1: ln(xa,yc+sg*r0,xb,yc+sg*r1,key,.7,None,.55)
        if pitch: ln(x0-3,yc+sg*pitch,x1+3,yc+sg*pitch,key,.8,"10 3 2 3",.9)
def bearing(x0,x1,r0,r1,yc=0,key='steel'):
    for sg in (1,-1):
        cut(B(x0,x1,yc+sg*r0,yc+sg*(r0+(r1-r0)*.28)),key)
        cut(B(x0,x1,yc+sg*(r1-(r1-r0)*.28),yc+sg*r1),key)
        rr=min(x1-x0,(r1-r0)*.44)/2
        out.append(f'<circle cx="{X((x0+x1)/2):.1f}" cy="{Y(yc+sg*(r0+r1)/2):.1f}" r="{rr*S:.1f}" fill="{COL[key]}" fill-opacity=".35" stroke="{COL[key]}" stroke-width="1"/>')
def stack(x0,x1,r0,r1,key,step=2.2,yc=0):   # pacco lamierini
    for sg in (1,-1):
        vis(B(x0,x1,yc+sg*r0,yc+sg*r1),key,.13,1.2)
        n=int((x1-x0)/step)
        for k in range(1,n): ln(x0+k*step,yc+sg*r0,x0+k*step,yc+sg*r1,key,.6,None,.35)
def endturn(x0,x1,r0,r1,key='cu'):
    for sg in (1,-1):
        g=B(x0,x1,sg*r0,sg*r1).buffer(-4).buffer(4)
        vis(g,key,.30,1.1)
        for k in range(1,4): ln(x0+3,sg*(r0+(r1-r0)*k/4),x1-3,sg*(r0+(r1-r0)*k/4),key,.5,None,.4)

# ===================== MOTORE =====================
Pp=87.5; bore=80.5; rc=44.15; L=142.0; CH=30.0
xb0,xb1=-470,-40
cx=[xb0+40+Pp*(i+.5) for i in range(4)]
xm=[xb0+40+Pp*j for j in range(5)]
throw=[0,math.pi,math.pi,0]; offs=[0,540,180,360]     # ordine 1-3-4-2
th=math.radians(TH)
def piston_y(a): return rc*math.cos(a)+math.sqrt(L*L-(rc*math.sin(a))**2)+CH
def cyc(i): return (TH-offs[i])%720
def lift(c,o,dur=240,h=8.5):
    d=(c-o)%720
    return h*math.sin(math.pi*d/dur) if d<dur else 0.0
# coppa olio
pan_o=Polygon([(xb0+2,-58),(xb0+2,-110),(xb0+30,-168),(xb1-30,-168),(xb1-2,-110),(xb1-2,-58)])
pan=pan_o.difference(pan_o.buffer(-3.2))
oil=pan_o.buffer(-3.2).intersection(B(xb0,xb1,-170,-140))
vis(oil,'glow',.10,0)
xs=np.linspace(xb0+40,xb1-20,80); 
out.append('<polyline points="'+" ".join(f"{X(x):.1f},{Y(-140+1.2*math.sin(x/9)):.1f}" for x in xs)+f'" fill="none" stroke="{COL["glow"]}" stroke-opacity=".5" stroke-width="1"/>')
# pescante
pk=unary_union([B(-262,-254,-152,-70),B(-262,-215,-78,-70)]); vis(pk,'gnd',.25,1)
vis(B(-280,-236,-160,-152),'gnd',.25,1)
cut(pan,'gnd',-45)
# cinghia/pulegge e catena distribuzione (davanti)
cut(B(-512,-492,-72,72).difference(R(-513,-491,0,14)),'steel')
for k in range(5): ln(-512+4*k+2,72,-512+4*k+2,66,'steel',.8)
vis(B(-486,-476,-30,30),'steel',.25)               # pignone albero
vis(B(-486,-476,333-52,333+52),'steel',.25)        # ruota camme
vis(B(-485,-477,-30,385).difference(B(-484,-478,-24,327)),'steel',.08,1,"3 3")
cut(B(-496,-490,-62,368),'gnd',-45)               # coperchio distribuzione
# albero motore
crank=[]
def webshape(a):
    sh=unary_union([Point(0,0).buffer(30),Point(rc,0).buffer(26),Polygon([(0,-22),(rc,-20),(rc,20),(0,22)])]
       +[Polygon([(0,0)]+[(72*math.cos(t),72*math.sin(t)) for t in np.linspace(math.pi-.95,math.pi+.95,20)])])
    c=np.asarray(sh.exterior.coords); yv=c[:,0]*math.cos(a)-c[:,1]*math.sin(a)
    return yv.min(),yv.max()
for i in range(4):
    a=th+throw[i]; yp=rc*math.cos(a)
    lo,hi=webshape(a)
    for xa,xbb in ((xm[i]+11,cx[i]-12),(cx[i]+12,xm[i+1]-11)):
        crank.append(B(xa,xbb,lo,hi).buffer(-3).buffer(3))
    crank.append(B(cx[i]-12,cx[i]+12,yp-22,yp+22))
for j in range(5): crank.append(B(xm[j]-11,xm[j]+11,-24,24))
crank.append(B(xb1-11,xb1+8,-34,34))              # flangia posteriore
crank.append(B(xb0-25,xm[0]-11,-17,17))           # naso anteriore
cut(unary_union(crank),'steel')
for i in range(4):
    a=th+throw[i]; yp=rc*math.cos(a); ln(cx[i]-12,yp,cx[i]+12,yp,'steel',.7,"6 2 1 2",.7)
# basamento
blk=B(xb0,xb1,-58,217)
for c in cx: blk=blk.difference(B(c-bore/2,c+bore/2,95,218))
for j in range(4):
    blk=blk.difference(B(xm[j]+11,xm[j+1]-11,-59,96))
blk=blk.difference(B(xb0+5,xb0+13,108,206)).difference(B(xb1-13,xb1-5,108,206))   # camicie d'acqua
for j in range(5): blk=blk.difference(B(xm[j]-11.5,xm[j]+11.5,-24.5,24.5))
cut(blk,'eng')
for j in range(5):
    ln(xm[j]-11 if j else xb0,0,xm[j]+11 if j<4 else xb1,0,'eng',1)      # piano cappelli di banco
    for dx in (-7,7): ln(xm[j]+dx,-50,xm[j]+dx,-30,'eng',.8,"3 2")
cut(B(xb0,xb1,217,219.5),'steel')                                       # guarnizione
# testata
hd=B(xb0,xb1,219.5,338)
hd=hd.difference(B(xb0+8,xb1-8,262,339))                                # vano distribuzione
for c in cx:
    hd=hd.difference(Polygon([(c-39,219),(c-35,231),(c+35,231),(c+39,219)]))
    hd=hd.difference(B(c-6.5,c+6.5,229,263))
hd=hd.difference(B(xb0+3,xb0+6,228,330)).difference(B(xb1-6,xb1-3,228,330))
hd=hd.difference(B(xb0+14,xb1-14,240,254))                              # camicia d'acqua testata
for c in cx: hd=hd.union(B(c-11,c+11,239,255))
# valvole, molle, punterie, camme (visibili oltre il piano di taglio)
camy=333
for i,c in enumerate(cx):
    li=lift(cyc(i),350); 
    for dx in (-17,17):
        vx=c+dx
        head=Polygon([(vx-15,229-li),(vx+15,229-li),(vx+12,233-li),(vx+3,237-li),(vx-3,237-li),(vx-12,233-li)])
        vis(head,'eng',.28,1.1)
        vis(B(vx-2.8,vx+2.8,236-li,300-li),'eng',.25,1)
        top=296-li; n=7; pts=[]
        for k in range(n*2+1):
            yy=262+(top-262)*k/(n*2); pts.append((vx+(13 if k%2 else -13),yy))
        out.append('<polyline points="'+" ".join(f"{X(a):.1f},{Y(b):.1f}" for a,b in pts)+f'" fill="none" stroke="{COL["eng"]}" stroke-width="1.1" stroke-opacity=".85"/>')
        vis(B(vx-15.5,vx+15.5,296-li,318-li),'steel',.22,1.1)
        psi=math.radians(cyc(i)/2.0)
        up=15+8.5*max(0,math.cos(psi-math.pi))**3
        vis(B(vx-8,vx+8,camy-15-li,camy+up).buffer(-2.5).buffer(2.5),'steel',.30,1.1)
vis(B(xb0+8,xb1-8,camy-9,camy+9),'steel',.14,1)
for j in range(5): vis(B(xm[j]-9,xm[j]+9,camy-14,camy+14),'eng',.06,.8,"3 2")
cut(hd,'eng')
# candele + bobine (sul piano di taglio)
for c in cx:
    cut(B(c-11,c+11,262,338).difference(B(c-7,c+7,262,339)),'eng')
    vis(B(c-4,c+4,231,247),'steel',.35,1); vis(B(c-6,c+6,247,262),'steel',.25,1)
    vis(B(c-5,c+5,262,300),'ring',.22,1); vis(B(c-6,c+6,300,345),'gnd',.30,1)
    vis(B(c-14,c+14,345,385).buffer(-2).buffer(2),'gnd',.30,1.1)
# coperchio punterie
cov=Polygon([(xb0,338),(xb0+12,360),(xb1-12,360),(xb1,338)]); cut(cov.difference(cov.buffer(-3.5)).difference(B(xb0+1,xb1-1,337,340)),'gnd',-45)
for c in cx: vis(B(c-12,c+12,357,361),'gnd',.4,1)
# bielle e pistoni
for i,c in enumerate(cx):
    a=th+throw[i]; yp=rc*math.cos(a); ypin=piston_y(a)-CH+0.0; ytop=piston_y(a)
    yw=ytop-CH
    cy_=cyc(i)
    if cy_<150:
        k=1-cy_/150
        out.append(f'<path d="{P(B(c-bore/2,c+bore/2,ytop,231).union(Polygon([(c-39,219),(c-35,231),(c+35,231),(c+39,219)])))}" fill="url(#burn)" fill-opacity="{.25+.6*k:.2f}"/>')
    elif 540<cy_<720:
        out.append(f'<path d="{P(B(c-bore/2,c+bore/2,ytop,231))}" fill="{COL["glow"]}" fill-opacity="{.04+.10*(cy_-540)/180:.2f}"/>')
    rod=unary_union([B(c-10,c+10,yp,yw),B(c-13,c+13,yp-30,yp+30).buffer(-4).buffer(4),B(c-11,c+11,yw-14,yw+14).buffer(-4).buffer(4)])
    vis(rod,'steel',.22,1.2); ln(c,yp+30,c,yw-14,'steel',.8,None,.6)
    ln(c-13,yp,c+13,yp,'steel',1)
    for dx in (-9,9): ln(c+dx,yp-30,c+dx,yp-6,'steel',.8,"3 2")
    pis=B(c-40,c+40,ytop-56,ytop).difference(B(c-33,c+33,ytop-57,ytop-11))
    pis=pis.difference(B(c-41,c-35,ytop-57,ytop-24)).union(B(c-40,c-35,ytop-50,ytop-24).buffer(0)).difference(B(c-41,c-38,ytop-57,ytop-30))
    for gy in (5,10,15.5):
        pis=pis.difference(B(c-41,c-37,ytop-gy-1.4,ytop-gy+1.4)).difference(B(c+37,c+41,ytop-gy-1.4,ytop-gy+1.4))
    pis=pis.union(B(c-33,c-18,yw-13,yw+13)).union(B(c+18,c+33,yw-13,yw+13))
    cut(pis,'eng')
    cut(B(c-31,c+31,yw-8.5,yw+8.5),'steel')
    for gy in (5,10,15.5):
        for sg in (-1,1): vis(B(c+sg*40.2,c+sg*37.6,ytop-gy-1,ytop-gy+1),'steel',.6,.6)
for c in cx: cl_=ln(c,90,c,236,'gnd',.8,"14 4 2 4",.6)

if MODE=="ibrido":
    # ===================== TRASMISSIONE =====================
    # carter
    env=unary_union([B(-42,-2,-140,140),B(-2,82,-104,104),B(82,200,-122,122),B(196,312,-134,134),B(312,336,-58,58),
                     B(12,192,-348,-96),B(20,96,-538,-252),B(-16,138,-448,-342)]).buffer(5).buffer(-5)
    case=env.buffer(8).difference(env)
    case=case.union(R(-10,-2,36,140)).union(R(76,82,36,104)).union(R(191,199,34,134)).union(R(310,318,34,134))
    case=case.union(B(12,22,-262,-188)).union(B(178,188,-262,-188))           # supporti contralbero
    case=case.union(B(-14,-4,-440,-350)).union(B(124,134,-440,-350))          # supporti differenziale
    case=case.difference(B(-15,-3,-409,-382)).difference(B(123,135,-409,-382))
    cut(case,'gnd',-45)
    vis(R(336,350,12,48),'gnd',.22,1.1)                                        # pompa olio
    # smorzatore
    cut(R(-40,-36,0,122),'steel')
    cut(R(-33,-30,26,118),'eng'); cut(R(-16,-13,26,118),'eng')
    for sg in (1,-1):
        out.append(f'<circle cx="{X(-22.5):.1f}" cy="{Y(sg*92):.1f}" r="{10.5*S:.1f}" fill="none" stroke="{COL["eng"]}" stroke-width="1.1"/>')
        for k in range(4): out.append(f'<ellipse cx="{X(-22.5):.1f}" cy="{Y(sg*92):.1f}" rx="{(10.5-2.5*k)*S:.1f}" ry="{10.5*S:.1f}" fill="none" stroke="{COL["eng"]}" stroke-width=".6" stroke-opacity=".6"/>')
    cut(R(-33,-13,13,26),'eng')
    # albero d'ingresso (passante fino alla pompa)
    vis(B(-36,124,-13,13),'eng',.30,1.3); vis(B(124,342,-10,10),'eng',.30,1.3)
    # MG1
    vis(B(-1,116,18,22).union(B(-1,116,-22,-18)),'mg1',.30,1.1)
    bearing(-1,7,22,36); bearing(68,76,22,36)
    cut(R(28,48,22,31),'mg1')
    stack(15,60,58,104,'mg1')
    for sg in (1,-1): vis(B(15,60,sg*60,sg*74),'cu',.30,1)
    endturn(0,15,61,88); endturn(60,75,61,88)
    stack(17,58,31,56.5,'mg1',2.2)
    for sg in (1,-1): vis(B(18,57,sg*47,sg*52),'mg1',.55,.8)
    # ripartitore di potenza (30/23/78, m 2.2)
    teeth(93,117,30.5,35.5,'mg1',18,pitch=33)
    cut(R(91,119,22,30.5),'mg1')
    for sg in (1,-1):
        pin=B(93,117,sg*31.9,sg*86.9)
        cut(pin.difference(B(92,118,sg*37.5,sg*81.3)).difference(B(92,118,sg*52.4,sg*66.4)),'eng')
    for sg in (1,-1):
        for yy,yy2 in ((31.9,37.5),(81.3,86.9)):
            g=B(93,117,sg*yy,sg*yy2); vis(g,'eng',.22,1.1)
            for k in range(8): ln(93+3*k,sg*yy,93+3*k+(sg*-1)*1.8,sg*yy2,'eng',.6,None,.5)
        ln(90,sg*59.4,120,sg*59.4,'eng',.8,"10 3 2 3",.8)
        vis(B(86,124,sg*52.4,sg*66.4),'steel',.30,1.1)
        for k in range(7): out.append(f'<circle cx="{X(95+3.5*k):.1f}" cy="{Y(sg*(52.4-1.6)):.1f}" r="{1.3*S:.1f}" fill="{COL["steel"]}" fill-opacity=".6"/>')
    cut(R(86,91,24,74),'eng'); cut(R(119,124,13,74),'eng')
    # corona composta (corona PSD + ruota di rinvio + corona riduttore MG2)
    drum=unary_union([B(88,128,88.5,97),B(128,162,82,105.8),B(155,163,62,82),B(158,186,60.5,66)])
    cut(both(drum),'ring')
    teeth(93,117,83.6,88.5,'ring',18,pitch=85.8,sign=-1)
    teeth(132,158,105.8,114.6,'ring',18,pitch=110.7)
    teeth(162,182,56,60.5,'ring',18,pitch=58,sign=-1)
    bearing(118,127,97,113)
    # riduttore MG2 (22/18/58, m 2) — portatreno fisso
    teeth(162,182,19.5,24,'mg2',18,pitch=22)
    for sg in (1,-1):
        g=B(162,182,sg*20,sg*60)
        cut(g.difference(B(161,183,sg*23.5,sg*56.5)).difference(B(161,183,sg*35,sg*45)),'gnd',-45)
        for yy,yy2 in ((20,23.5),(56.5,60)): vis(B(162,182,sg*yy,sg*yy2),'gnd',.25,1)
        vis(B(158,191,sg*35,sg*45),'steel',.30,1)
        ln(159,sg*40,192,sg*40,'gnd',.8,"10 3 2 3",.8)
    cut(R(158,161,24,52),'gnd',-45); cut(R(187,191,22,80),'gnd',-45)
    # MG2
    vis(B(158,322,14,19).union(B(158,322,-19,-14)),'mg2',.30,1.1)
    cut(R(160,184,19,19.5),'mg2')
    bearing(199,207,19,34); bearing(302,310,19,34)
    cut(R(245,265,19,40),'mg2')
    stack(225,285,82,134,'mg2')
    for sg in (1,-1): vis(B(225,285,sg*84,sg*101),'cu',.30,1)
    endturn(207,225,86,118); endturn(285,303,86,118)
    stack(227,283,40,80.5,'mg2',2.2)
    for sg in (1,-1):
        for yy in (66,73): vis(B(228,282,sg*yy,sg*(yy+4.5)),'mg2',.6,.8)
    cut(R(224,227,40,80),'mg2'); cut(R(283,286,40,80),'mg2')
    # contralbero (rinvio 54/55, pignone 24)
    yc=-223.5
    vis(B(20,182,yc-18,yc+18),'fin',.25,1.2)
    bearing(14,24,18,34,yc); bearing(176,186,18,34,yc)
    cut(both(B(128,162,40,107.8),0).intersection(B(0,400,-1e3,1e3)) and affinity.translate(both(B(128,162,40,107.8)),0,yc).difference(B(140,150,yc-60,yc+60)).union(affinity.translate(both(B(140,150,18,107.8)),0,yc)),'fin')
    teeth(132,158,107.8,116.6,'fin',18,yc=yc,pitch=112.7,sign=-1)
    cut(affinity.translate(both(B(40,72,18,36.9)),0,yc),'fin')
    teeth(40,72,36.9,44.1,'fin',20,yc=yc,pitch=40.9)
    # differenziale (77)
    yd=yc-(40.9+131.1)
    dc=unary_union([B(18,102,-62,62),B(0,120,-30,30)]).difference(B(26,94,-52,52)).difference(B(-1,121,-13,13))
    dc=dc.union(B(44,68,62,127.1)).union(B(44,68,-127.1,-62))
    cut(affinity.translate(dc,0,yd),'fin')
    teeth(42,70,127.1,134.3,'fin',20,yc=yd,pitch=131.1,sign=-1)
    bearing(2,16,30,46,yd); bearing(104,118,30,46,yd)
    for sg in (1,-1):
        vis(Polygon([(48,yd+sg*48),(72,yd+sg*48),(66,yd+sg*26),(54,yd+sg*26)]),'fin',.28,1.1)
    vis(Polygon([(29,yd-40),(29,yd+40),(45,yd+25),(45,yd-25)]),'fin',.28,1.1)
    vis(Polygon([(91,yd-40),(91,yd+40),(75,yd+25),(75,yd-25)]),'fin',.28,1.1)
    cut(B(56,64,yd-50,yd+50),'steel')
    # semiassi e giunti
    vis(B(-900,44,yd-12,yd+12),'fin',.22,1.1); vis(B(76,900,yd-12,yd+12),'fin',.22,1.1)
    for x0,x1,dirn in ((-78,-22,-1),(140,196,1)):
        cut(B(x0,x1,yd-40,yd+40).buffer(-6).buffer(6).difference(B(x0+(5 if dirn<0 else -1),x1-(-1 if dirn<0 else 5),yd-30,yd+30)),'steel')
        vis(B(x0+12,x1-12,yd-26,yd+26),'steel',.25,1)
        bx0 = x0 if dirn<0 else x1
        pts=[(bx0,34)]
        for k in range(1,12):
            xx=bx0+dirn*6*k; rr=34-(34-14)*k/11+(4.5 if k%2 else 0)*(1-k/14)
            pts.append((xx,rr))
        pts.append((bx0+dirn*72,13))
        up=" ".join(f"{X(x):.1f},{Y(yd+r):.1f}" for x,r in pts); dn=" ".join(f"{X(x):.1f},{Y(yd-r):.1f}" for x,r in reversed(pts))
        out.append(f'<polygon points="{up} {dn}" fill="{COL["gnd"]}" fill-opacity=".22" stroke="{COL["gnd"]}" stroke-width="1.1"/>')
    # assi
    cl(-530,360,0); cl(-10,200,yc); cl(-900,900,yd)
else:

    # ===================== VOLANO, FRIZIONE, CAMBIO MANUALE =====================
    XG=52; A=74.5; yo=-A; AFd=137.3; yd=yo-AFd
    env=unary_union([B(-115,-40,-152,152),B(-40,336,-150,62),B(-40,140,yd-128,yo+10)]).buffer(6).buffer(-6)
    case=env.buffer(8).difference(env)
    case=case.union(B(-48,-40,22,62)).union(B(-48,-40,-62,-22))                       # parete campana
    case=case.union(B(328,336,-150,62))
    case=case.difference(B(-49,-39,-22,22))
    cut(case,'gnd',-45)
    # volano con corona d'avviamento
    cut(R(-106,-82,30,132).difference(R(-99,-89,60,120)),'steel')
    teeth(-104,-90,132,140,'steel',0)
    # disco frizione
    for sg in (1,-1):
        vis(B(-82,-79,sg*70,sg*105),'fin',.45,1); vis(B(-77,-74,sg*70,sg*105),'fin',.45,1)
    cut(R(-79.5,-76.5,22,70),'eng')
    for sg in (1,-1):
        out.append(f'<circle cx="{X(-78):.1f}" cy="{Y(sg*48):.1f}" r="{7*S:.1f}" fill="none" stroke="{COL["eng"]}" stroke-width="1"/>')
    cut(R(-91,-65,16,22),'eng')
    # spingidisco e coperchio
    cut(R(-74,-62,72,106),'steel')
    cov=unary_union([B(-82,-62,116,120),B(-62,-58,62,120)])
    cut(both(cov),'steel')
    for sg in (1,-1):
        out.append(f'<polyline points="{X(-60):.1f},{Y(sg*104):.1f} {X(-52):.1f},{Y(sg*70):.1f} {X(-44):.1f},{Y(sg*36):.1f}" fill="none" stroke="{COL["steel"]}" stroke-width="3"/>')
    # reggispinta e forcella
    cut(R(-44,-30,24,36),'steel'); vis(R(-48,-20,17,23),'gnd',.25,1)
    out.append(f'<polyline points="{X(-34):.1f},{Y(40):.1f} {X(-30):.1f},{Y(100):.1f} {X(-12):.1f},{Y(150):.1f}" fill="none" stroke="{COL["gnd"]}" stroke-width="4"/>')
    # albero primario
    vis(B(-91,332,-16,16),'eng',.30,1.3)
    bearing(-40,-28,16,30) if False else None
    bearing(-38,-26,16,30); bearing(316,328,16,30)
    # coppie di ingranaggi (modulo trasversale 2,76, interasse 74,5)
    mt=2.5/math.cos(math.radians(25))
    pairs={'4':(28,26,82),'3':(24,30,114),'2':(19,35,170),'1':(12,42,202),'5':(31,23,267)}
    W=18
    for n,(z1,z2,x) in pairs.items():
        r1=z1*mt/2; r2=z2*mt/2
        if r1-1.25*mt>18: cut(R(x-W/2,x+W/2,16,r1-1.25*mt),'eng')
        teeth(x-W/2,x+W/2,max(16,r1-1.25*mt),r1+mt,'eng',25,pitch=r1)
        # folle sul secondario (sopra e sotto l'asse del secondario)
        for sg in (1,-1):
            cut(B(x-W/2,x+W/2,yo+sg*24,yo+sg*(r2-1.25*mt)),'fin')
            for k in range(5): out.append(f'<circle cx="{X(x-7+3.5*k):.1f}" cy="{Y(yo+sg*22):.1f}" r="{1.2*S:.1f}" fill="{COL["steel"]}" fill-opacity=".6"/>')
        teeth(x-W/2,x+W/2,r2-1.25*mt,r2+mt,'fin',25,yc=yo,pitch=r2,sign=-1)
    # albero secondario
    vis(B(0,332,yo-20,yo+20),'fin',.28,1.2)
    bearing(6,18,20,34,yo); bearing(316,328,20,34,yo)
    # sincronizzatori: mozzi + manicotti (3ª inserita)
    SL={'34':(98,8),'12':(186,0),'5':(248,0)}
    for k,(x,dx) in SL.items():
        cut(B(x-6,x+6,yo+20,yo+30).union(B(x-6,x+6,yo-30,yo-20)),'steel')
        for sg in (1,-1):
            vis(B(x-8+dx,x+8+dx,yo+sg*30,yo+sg*40),'ring',.30,1.1)
            vis(B(x-12,x-9,yo+sg*28,yo+sg*36),'steel',.4,.8); vis(B(x+9,x+12,yo+sg*28,yo+sg*36),'steel',.4,.8)
        out.append(f'<polyline points="{X(x+dx):.1f},{Y(yo+40):.1f} {X(x+dx):.1f},{Y(yo+58):.1f}" stroke="{COL["gnd"]}" stroke-width="3"/>')
    # pignone e corona finale, differenziale
    zf1,zf2,mf=17,69,3.0/math.cos(math.radians(20))
    rf1,rf2=zf1*mf/2,zf2*mf/2
    cut(affinity.translate(both(B(27,57,20,rf1-1.25*mf)),0,yo),'fin')
    teeth(27,57,rf1-1.25*mf,rf1+mf,'fin',20,yc=yo,pitch=rf1)
    dc=unary_union([B(-2,96,-58,58),B(-22,116,-30,30)]).difference(B(8,86,-48,48)).difference(B(-23,117,-13,13))
    dc=dc.union(B(30,54,58,rf2-1.25*mf)).union(B(30,54,-(rf2-1.25*mf),-58))
    cut(affinity.translate(dc,0,yd),'fin')
    teeth(27,57,rf2-1.25*mf,rf2+mf,'fin',20,yc=yd,pitch=rf2,sign=-1)
    bearing(-20,-6,30,46,yd); bearing(100,114,30,46,yd)
    for sg in (1,-1): vis(Polygon([(30,yd+sg*44),(54,yd+sg*44),(48,yd+sg*24),(36,yd+sg*24)]),'fin',.28,1.1)
    vis(Polygon([(10,yd-38),(10,yd+38),(26,yd+24),(26,yd-24)]),'fin',.28,1.1)
    vis(Polygon([(84,yd-38),(84,yd+38),(68,yd+24),(68,yd-24)]),'fin',.28,1.1)
    cut(B(38,46,yd-48,yd+48),'steel')
    vis(B(-900,26,yd-12,yd+12),'fin',.22,1.1); vis(B(68,900,yd-12,yd+12),'fin',.22,1.1)
    cl(-530,345,0); cl(-10,345,yo); cl(-900,900,yd)
body="\n".join(out)
def pat(k,col,rot,op=.55,sp=5):
    return (f'<pattern id="h{k}{"b" if rot<0 else ""}" width="{sp}" height="{sp}" patternUnits="userSpaceOnUse" patternTransform="rotate({rot})">'
            f'<rect width="{sp}" height="{sp}" fill="#0A1830"/><rect width="{sp}" height="{sp}" fill="{col}" fill-opacity=".10"/>'
            f'<line x1="0" y1="0" x2="0" y2="{sp}" stroke="{col}" stroke-opacity="{op}" stroke-width="1"/></pattern>')
defs="".join(pat(k,c,r) for k,c in COL.items() for r in (45,-45))
defs+=f'<radialGradient id="burn" cx="50%" cy="10%" r="90%"><stop offset="0" stop-color="#E6F7FF"/><stop offset=".35" stop-color="#4FC3FF"/><stop offset="1" stop-color="#1A4C8C" stop-opacity="0"/></radialGradient>'
defs+='<filter id="glow" x="-5%" y="-5%" width="110%" height="110%"><feGaussianBlur stdDeviation="2.2" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
html=f"""<html><head><meta charset="utf-8"><style>body{{margin:0;width:1920px;height:1080px;overflow:hidden;background:#050C18;background-image:radial-gradient(ellipse at 52% 42%,#0C2140 0%,#050C18 72%)}}
.scan{{position:absolute;inset:0;background:repeating-linear-gradient(0deg,rgba(92,180,255,.03) 0 1px,transparent 1px 3px)}}
svg{{position:absolute;left:0;top:0}}</style></head><body>
<svg width="1920" height="1080" viewBox="0 0 1920 1080"><defs>{defs}</defs><g filter="url(#glow)">{body}</g></svg><div class="scan"></div></body></html>"""
open(OUT,"w").write(html); print("ok",len(out))
