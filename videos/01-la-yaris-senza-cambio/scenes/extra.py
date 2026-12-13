import sys, math, numpy as np
sys.path.insert(0,'.')
from viz import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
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
open("x_bsfc.html","w").write(page(svg))
# ---------- tre architetture
def node(x,y,w,h,lab,col):
    return f'<rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" rx="10" fill="{col}" fill-opacity=".10" stroke="{col}" stroke-width="2" filter="url(#gl)"/>'+T(x,y+8,22,lab,col,'middle','JB')
def flow(pts,col,w=4):
    d="M"+" L".join(f"{a},{b}" for a,b in pts)
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-dasharray="14 10" marker-end="url(#ah)" filter="url(#gl)"/>'
E,Gc,Bc,Mc,Wc,Rc='#8AA6C6','#4FC3FF','#7CF2B8','#8F9BFF','#E6F2FF','#B8C7D6'
s=''
cols=[320,960,1600]
for i,cx in enumerate(cols):
    s+=f'<rect x="{cx-280}" y="140" width="560" height="800" rx="18" fill="#081428" fill-opacity=".55" stroke="#4FC3FF" stroke-opacity=".18"/>'
# serie
cx=320; s+=node(cx,250,220,70,"MOTORE",E)+node(cx,410,220,70,"GENERATORE",Gc)+node(cx-120,580,170,70,"BATTERIA",Bc)+node(cx+80,580,200,70,"MOT. ELETTR.",Mc)+node(cx+80,780,200,70,"RUOTE",Wc)
s+=flow([(cx,285),(cx,370)],E)+flow([(cx,445),(cx,500),(cx+80,500),(cx+80,540)],Gc)+flow([(cx+80,615),(cx+80,740)],Mc)+flow([(cx,500),(cx-120,500),(cx-120,540)],Gc,3)
# parallelo
cx=960; s+=node(cx-130,250,200,70,"MOTORE",E)+node(cx+130,250,200,70,"MOT. ELETTR.",Mc)+node(cx,470,260,70,"CAMBIO",Rc)+node(cx,780,200,70,"RUOTE",Wc)+node(cx+130,90+270+0,0,0,"",Mc)
s+=flow([(cx-130,285),(cx-130,380),(cx-40,380),(cx-40,430)],E)+flow([(cx+130,285),(cx+130,380),(cx+40,380),(cx+40,430)],Mc)+flow([(cx,505),(cx,740)],Rc)
# a ripartizione di potenza
cx=1600; s+=node(cx,250,200,70,"MOTORE",E)+node(cx,430,260,70,"RIPARTITORE",'#E6F2FF')+node(cx-150,610,150,70,"MG1",Gc)+node(cx+150,610,150,70,"MG2",Mc)+node(cx+150,790,200,70,"RUOTE",Wc)+node(cx-150,790,170,70,"BATTERIA",Bc)
s+=flow([(cx,285),(cx,390)],E)+flow([(cx-60,465),(cx-150,540),(cx-150,570)],E,3)+flow([(cx+60,465),(cx+230,560),(cx+230,750)],E,5)
s+=flow([(cx-75,610),(cx+70,610)],Gc,3)+flow([(cx+150,645),(cx+150,750)],Mc,3)+flow([(cx-150,645),(cx-150,750)],Gc,2)
open("x_arch.html","w").write(page(s))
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
open("x_timeline.html","w").write(page(s))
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
open("x_miller.html","w").write(page(s))
print("ok")
