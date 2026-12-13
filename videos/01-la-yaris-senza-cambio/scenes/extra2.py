import sys, math, numpy as np
sys.path.insert(0,'.')
from viz import *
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
open("x_pv.html","w").write(page(s))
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
open("x_arch2.html","w").write(page(s))
# ---------- linea del tempo dalla TRW in poi
ev=[(1971,"TRW","brevetto US 3.566.717"),(1994,"Toyota G21","obiettivo: ibrida"),(1997,"Prius","THS, primo ibrido di serie"),(2004,"THS-II","tensione più alta"),(2009,"Prius 3","riduttore per MG2"),(2012,"Yaris Hybrid","la prima utilitaria full hybrid in Europa")]
s=f'<line x1="140" y1="560" x2="1780" y2="560" stroke="#4FC3FF" stroke-opacity=".5" stroke-width="2"/>'
for i,(yr,name,sub) in enumerate(ev):
    x=230+i*292; up=i%2==0; y=420 if up else 700
    s+=f'<line x1="{x}" y1="560" x2="{x}" y2="{y+(44 if up else -44)}" stroke="#4FC3FF" stroke-opacity=".4"/>'
    s+=f'<circle cx="{x}" cy="560" r="11" fill="#050C18" stroke="#4FC3FF" stroke-width="3" filter="url(#gl)"/>'
    s+=T(x,y-34,48,str(yr),'#E6F2FF','middle','SG')+T(x,y+6,24,name,'#4FC3FF','middle','JB')+T(x,y+38,18,sub,'#8FA5BE','middle','JB')
open("x_timeline2.html","w").write(page(s))
print("ok")
