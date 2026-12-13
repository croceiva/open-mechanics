window.SEQ=(()=>{
const F=FILM,E=FILM_EXTRA,P=F.parts,A=F.A;
const G={eng:[P.eng],damp:[P.damp,A.inShaft],mg1:[P.mg1],psd:[P.psd],comp:[P.comp],msr:[P.msr],mg2:[P.mg2],fin:[F.fin]};
const GREEN='#3EE29A',AZ='#2FB4FF',VI='#9B7BFF',HI='#7FD6FF';
const items=[['eng','Motore termico','1,8 L · ciclo Atkinson'],['damp','Smorzatore torsionale','al posto di volano e frizione'],['mg1','MG1','motore-generatore'],['psd','Ripartitore di potenza','rotismo epicicloidale'],['comp','Corona e ruota di rinvio','un pezzo unico'],['msr','Riduttore di MG2','portatreno fisso'],['mg2','MG2','motore di trazione'],['fin','Rinvio e coppia finale','verso le ruote']];
const ease=u=>{u=Math.min(1,Math.max(0,u));return u*u*(3-2*u);};
const lerp=(a,b,u)=>a+(b-a)*u;
const dot=c=>`<span class="dot" style="background:${c};box-shadow:0 0 12px ${c}"></span>`;
const grpE=[P.eng,P.damp,A.inShaft,A.carrier,...A.pins.map(p=>p.m)], grpS=[A.mg1,A.sun], grpR=[P.comp,A.sun2,A.mg2,F.fin];
const T_IT=6, D_IT=1.6, T_RE=T_IT+items.length*D_IT;        // 18.8
const T_L=T_RE+2.2;                                            // inizio collegamenti 21
// camera: [t, tx,ty,tz, r, h]
const K=[[0,-40,20,-90,1450,420],[6,-40,20,-90,1830,500],[T_RE,-40,20,-90,1830,500],[T_L,40,0,-40,1050,330],[T_L+12.5,40,0,-40,1000,300],[T_L+16,-40,20,-90,1500,420]];
function camAt(t){let i=0;while(i<K.length-2&&t>K[i+1][0])i++;const a=K[i],b=K[i+1];const u=ease((t-a[0])/(b[0]-a[0]));return a.map((v,j)=>lerp(v,b[j],u));}
F.fin.visible=true;
return (t)=>{
  let f, v=50, ne=1200;
  if(t<3)f=0; else if(t<6)f=ease((t-3)/3); else if(t<T_RE)f=1; else if(t<T_L)f=lerp(1,.55,ease((t-T_RE)/2.2)); else if(t<T_L+12.5)f=.55; else f=lerp(.55,0,ease((t-T_L-12.5)/3));
  F.st.block=t<3.2; F.expf(f);
  const c=camAt(t), ang=-0.8+0.018*t;
  F.view(c[1]+c[4]*Math.sin(ang),c[2]+c[5],c[3]+c[4]*Math.cos(ang),c[1],c[2],c[3],34);
  let capHtml='',capOp=0;
  if(t>=T_IT&&t<T_RE){
    const i=Math.floor((t-T_IT)/D_IT),lt=(t-T_IT)-i*D_IT,it=items[i];
    const fr=Math.min(ease(lt/0.3),1-ease((lt-(D_IT-0.25))/0.25));
    E.look('it'+i,[{objs:G[it[0]],col:HI,k:.55}],.85,fr);
    capHtml=`${dot(HI)}${it[1]}<small>${it[2]}</small>`;capOp=fr;
  } else if(t>=T_L){
    const spec=[{objs:grpE,col:GREEN,k:.45}];let key='g1',tc=T_L;
    capHtml=`${dot(GREEN)}Motore → portatreno<small>il motore muove i satelliti</small>`;
    if(t>=T_L+3){spec.push({objs:grpS,col:AZ,k:.45});key='g2';tc=T_L+3;capHtml=`${dot(AZ)}MG1 → sole<small>l'ingranaggio al centro</small>`;}
    if(t>=T_L+6){spec.push({objs:grpR,col:VI,k:.45});key='g3';tc=T_L+6;capHtml=`${dot(VI)}Corona → MG2 e ruote<small>l'anello esterno porta il moto alle ruote</small>`;}
    if(t>=T_L+9){tc=T_L+9;capHtml=`${dot(GREEN)}${dot(AZ)}${dot(VI)}Il regime del motore non dipende dalle ruote`;v=60;ne=1200+2000*ease((t-(T_L+9.5))/3.5);}
    E.look(key,spec,.85,Math.min(1,ease((t-T_L)/0.5)));
    capOp=ease((t-tc)/0.35);
    if(t>T_L+15.3)capOp=1-ease((t-T_L-15.3)/0.6);
  } else E.look('none',[],0,0);
  E.cap(capHtml,capOp);
  F.set(v,ne); F.step(1/30);
};})();
