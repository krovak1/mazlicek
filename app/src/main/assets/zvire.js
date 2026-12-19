'use strict';
// Zvířátko složené z částí s klouby. Každý pohyb jen nastaví cílové úhly, zbytek dopočítá setrvačnost.
let A=null;
const KL=['x','y','rot','sx','sy','by','tr','hr','hx','hy','hs','aL','aR','lL','lR','oc','eL','eR','kr'];
const nulova=()=>({x:0,y:0,rot:0,sx:1,sy:1,by:0,tr:0,hr:0,hx:0,hy:0,hs:1,aL:0,aR:0,lL:0,lR:0,oc:0,eL:0,eR:0,kr:0});
const M={p:nulova(),klip:null,k0:0,kd:0,oci:'open',ociDo:0,pust:'smile',pustDo:0,blik:2,kouk:0,zvyk:3,uroven:0,mluvi:false,slysi:false,uE:[0,0],vE:[0,0],lx:0,vx:0,x:0,cil:0,drzi:null,vpredu:false,mrk:0,pena:0};
async function nacti(z){const m=DATA[z],o={m,z,d:{},p:{},s:{}},L=n=>obr(`img/z/${z}_${n}.webp`);
 await Promise.all([...Object.keys(m.d).map(async k=>{const i=await L(k);if(i)o.d[k]=[i,...m.d[k]]}),...Object.keys(m.p).map(async k=>{const i=await L(k);if(!i)return;const c=document.createElement('canvas'),w=c.width=i.width,h=c.height=i.height,x=c.getContext('2d');x.drawImage(i,0,0);x.globalCompositeOperation='destination-in';const f=Math.min(w,h)*.09;
  for(const [x1,y1]of[[w,0],[0,h]]){const gr=x.createLinearGradient(0,0,x1,y1),q=f/(x1||y1);gr.addColorStop(0,'#0000');gr.addColorStop(q,'#000');gr.addColorStop(1-q,'#000');gr.addColorStop(1,'#0000');x.fillStyle=gr;x.fillRect(0,0,w,h)}o.p[k]=[c,...m.p[k]]})]);
 // vrstva špíny oříznutá podle dílu
 const u=m.u;for(const k of['hlava','telo','rukaL','rukaR','nohaL','nohaR']){if(!o.d[k])continue;const [i,x0,y0]=o.d[k],c=document.createElement('canvas');c.width=i.width;c.height=i.height;const x=c.getContext('2d'),n=k=='hlava'?5:k=='telo'?4:2;let r=7;const R=()=>(r=(r*16807)%2147483647)/2147483647;for(let j=0;j<n;j++){const X=i.width*(.18+.64*R()),Y=i.height*(k=='hlava'?[.2,.28,.72,.62,.15][j]:.35+.45*R()),q=u*(.10+.09*R()),gr=x.createRadialGradient(X,Y,0,X,Y,q);gr.addColorStop(0,'rgba(88,58,34,.75)');gr.addColorStop(.6,'rgba(98,66,40,.5)');gr.addColorStop(1,'rgba(98,66,40,0)');x.fillStyle=gr;x.beginPath();x.ellipse(X,Y,q*1.25,q*.85,j,0,7);x.fill()}x.globalCompositeOperation='destination-in';x.drawImage(i,0,0);o.s[k]=c}
 return o}
const tvar=(o,p,d)=>{if(o){M.oci=o;M.ociDo=T+d}if(p){M.pust=p;M.pustDo=T+d}};
const S0=Math.sin,hopS=(t,f)=>Math.abs(S0(t*f));
// pohyby: (t = sekundy od začátku, q = 0..1 průběh, o = cílová póza)
const KLIPY={
 mavej:[1.9,(t,q,o)=>{o.aR=2.35+.38*S0(t*15);o.hr=.07;o.tr=-.03;tvar('happy','open',.1)}],
 radost:[1.5,(t,q,o)=>{o.aL=2.4+.2*S0(t*18);o.aR=2.4-.2*S0(t*18);o.y=hopS(t,8.4)*.22;o.kr=S0(t*22)*.5;o.oc=S0(t*20)*.3;o.lL=o.lR=o.y*.25;tvar('happy','open',.1)}],
 skok:[.95,(t,q,o)=>{if(q<.16){o.sy=.84;o.sx=1.1}else if(q<.78){const k=(q-.16)/.62;o.y=4*k*(1-k)*.75;o.sy=1.06;o.sx=.96;o.aL=o.aR=1.9;o.lL=o.lR=.12;o.kr=S0(t*30)*.6}else{o.sy=.88;o.sx=1.08}tvar('happy','open',.1)}],
 tanec:[4.6,(t,q,o)=>{const b=t*7.2;if(q<.34){o.rot=S0(b)*.10;o.x=S0(b)*.16;o.aL=1.2+S0(b)*1.1;o.aR=1.2-S0(b)*1.1;o.lL=Math.max(0,S0(b))*.16;o.lR=Math.max(0,-S0(b))*.16;o.hr=-S0(b)*.12}else if(q<.67){o.y=hopS(b,.5)*.10;o.aL=2.2+.3*S0(b);o.aR=-.9+.5*S0(b);o.tr=S0(b*.5)*.12;o.hr=-S0(b*.5)*.16;o.hx=S0(b*.5)*.05}else{o.sy=1-.06*hopS(b,1);o.sx=1+.04*hopS(b,1);o.aL=-.6+.7*S0(b);o.aR=-.6-.7*S0(b);o.rot=S0(b*.5)*.07;o.hr=S0(b*.5)*.10}o.oc=S0(b)*.35;o.kr=S0(b*2)*.4;tvar('happy',S0(b*.5)>0?'open':'smile',.1)}],
 tleskej:[1.5,(t,q,o)=>{const s=S0(t*17);o.aL=-.75-.28*s;o.aR=-.75-.28*s;o.y=hopS(t,8.5)*.05;M.vpredu=true;tvar('happy','open',.1)}],
 ziv:[2.5,(t,q,o)=>{const k=S0(Math.min(1,q*1.25)*Math.PI);o.aL=2.5*k;o.aR=2.3*k;o.sy=1+.05*k;o.hr=-.10*k;o.hy=-.03*k;o.oc=.2*k;o.kr=.5*k;if(q>.12&&q<.75)tvar('closed','wide',.1);else tvar('half',null,.1)}],
 kych:[1.25,(t,q,o)=>{if(q<.5){const k=q/.5;o.hr=-.12*k;o.hy=-.05*k;o.sy=1+.04*k;o.aL=o.aR=.5*k;tvar('closed','mid',.1)}else if(q<.66){o.hy=.10;o.hr=.10;o.sy=.88;o.sx=1.07;tvar('closed','wide',.1)}else tvar('half','smile',.1)}],
 smich:[1.7,(t,q,o)=>{const s=S0(t*26);o.by=s*.014;o.rot=S0(t*9)*.05;o.aL=-.5+.25*s;o.aR=-.5-.25*s;o.hr=S0(t*9)*.10;o.hy=s*.012;o.lL=Math.max(0,S0(t*13))*.10;o.lR=Math.max(0,-S0(t*13))*.10;M.vpredu=true;tvar('happy','open',.1)}],
 jez:[1.7,(t,q,o)=>{const k=omez(q*5,0,1)*omez((1-q)*6,0,1);o.aR=-2.25*k;o.hr=.05*k+S0(t*22)*.015;o.hy=S0(t*22)*.008;o.oc=S0(t*10)*.2;M.vpredu=true;if(q>.18)tvar('happy',S0(t*22)>0?'chew':'mid',.1);else tvar(null,'open',.1)}],
 pij:[1.9,(t,q,o)=>{const k=omez(q*5,0,1)*omez((1-q)*6,0,1);o.aR=-2.2*k;o.aL=-2.2*k;o.hr=0;o.hy=-.04*k;M.vpredu=true;tvar(q>.2?'closed':null,q>.85?'smile':'mid',.1)}],
 fuj:[1.0,(t,q,o)=>{o.hr=S0(t*16)*.13;o.aL=o.aR=.5;tvar('closed','sad',.1)}],
 drbani:[1.8,(t,q,o)=>{o.aR=2.35+.16*S0(t*34);o.hr=.14;tvar('closed','smile',.1)}],
 podupavani:[2.2,(t,q,o)=>{o.lR=Math.max(0,S0(t*10))*.10;o.hr=S0(t*5)*.05;o.aL=o.aR=-.15;o.oc=S0(t*5)*.2}],
 protazeni:[1.9,(t,q,o)=>{const k=S0(q*Math.PI);o.tr=-.13*k;o.aL=2.5*k;o.hr=.10*k;tvar('closed','smile',.1)}],
 rozhled:[2.6,(t,q,o)=>{const l=q<.5?-1:1;o.hr=l*.06;o.hx=l*.03;tvar(l<0?'left':'right',null,.1)}],
 pusinka:[1.3,(t,q,o)=>{o.aR=q<.4?-2.2:1.1;o.hr=.06;M.vpredu=q<.4;tvar('happy',q<.4?'mid':'smile',.1)}],
 prekvapeni:[.9,(t,q,o)=>{o.y=q<.4?S0(q/.4*Math.PI)*.12:0;o.aL=o.aR=1.3;o.hs=1.04;tvar('open','mid',.1)}],
 smutek:[2.0,(t,q,o)=>{o.hr=.07*S0(t*2);o.hy=.035;o.aL=o.aR=-.12;tvar('half','sad',.1)}],
 zubky:[.3,(t,q,o)=>{o.aR=-2.1+.12*S0(T*26);o.hr=S0(T*26)*.015;M.vpredu=true;tvar('happy','zuby',.1)}],
 klopyt:[.8,(t,q,o)=>{o.rot=.22*S0(q*Math.PI);o.aL=o.aR=2;tvar('closed','mid',.1)}],
 otres:[1.0,(t,q,o)=>{const s=S0(t*44)*(1-q);o.rot=s*.07;o.hr=-s*.10;o.aL=.5+s*.3;o.aR=.5-s*.3;o.oc=s*.4;tvar('closed','smile',.1)}]
};
function zahraj(n,silou=true){if(!A||M.klip&&!silou)return;M.klip=n;M.k0=T;M.kd=KLIPY[n][0];M.vpredu=false}
const raduj=()=>zahraj('radost');
function vekZ(z=S.z){const p=S.st[z];if(!p)return 0;return omez(p.vek||0,0,2)}
// krok kostry
function krokZvire(dt,rezim2){const o=nulova(),p=P(),spi=p.spi&&pokoj=='loznice'&&rezim=='doma';M.vpredu=false;
 // dýchání
 const d=S0(T*(spi?1.4:2.1));o.sy=1+d*.010;o.sx=1-d*.005;o.hy=d*.006;o.aL=.04+d*.03;o.aR=.04-d*.03;o.oc=S0(T*1.7)*.10;o.kr=S0(T*2.3)*.12;o.hr=S0(T*.9)*.018;
 // nálada
 if(!spi&&!M.klip&&rezim=='doma'){const z=Math.min(p.jidlo,p.radost,p.cistota);if(z<22){o.hy+=.03;o.hr+=.03;o.aL-=.1;o.aR-=.1}if(p.energie<25){o.hy+=.025;o.hr+=S0(T*.8)*.05}}
 if(M.klip){const t=T-M.k0;if(t>M.kd)M.klip=null;else KLIPY[M.klip][1](t,t/M.kd,o)}
 if(M.mluvi){o.hy-=M.uroven*.05;o.hr+=S0(T*6)*.05*M.uroven;o.aL+=.35*M.uroven+.2*S0(T*5);o.aR+=.35*M.uroven-.2*S0(T*5);o.by-=M.uroven*.012}
 else if(M.slysi){o.hr+=.09;o.hx+=.02;o.aR=Math.max(o.aR,1.95)}
 // chůze k cíli
 const dx=M.cil-M.x;if(Math.abs(dx)>2&&!rezim2){const v=Math.sign(dx)*Math.min(Math.abs(dx)*6,W*.5);M.x+=v*dt;const b=T*13;o.rot+=S0(b)*.06;o.y+=hopS(b,1)*.03;o.lL=Math.max(0,S0(b))*.14;o.lR=Math.max(0,-S0(b))*.14;o.aL+=S0(b)*.5;o.aR-=S0(b)*.5;M.ociDo=T+.1;M.oci=dx<0?'left':'right'}
 if(rezim2)rezim2(o);
 const r=1-Math.exp(-dt*17),rr=1-Math.exp(-dt*34);for(const k of KL)M.p[k]+=(o[k]-M.p[k])*(k=='y'||k=='sy'||k=='sx'?rr:r);
 // uši a ocas dobíhají za hlavou
 const hx=(M.p.hr+M.p.rot+M.p.tr)*1.0+M.p.x*.6+M.x/400,hy=M.p.y+M.p.hy;M.vx=(hx-M.lx)/Math.max(dt,.004);const vy=(hy-(M.ly||0))/Math.max(dt,.004);M.lx=hx;M.ly=hy;const vis=A.z=='pes'?1:.55;
 for(const i of[0,1]){const s=i?1:-1,c=omez(-M.vx*.16*vis,-.5,.5)+s*omez(-vy*.09*vis,-.55,.35);M.vE[i]+=((c-M.uE[i])*170-M.vE[i]*11)*dt;M.uE[i]+=M.vE[i]*dt}
 vyraz(dt,spi)}
function vyraz(dt,spi){const p=P();M.blik-=dt;if(M.blik<-.13)M.blik=nah(1.8,5);M.zvyk-=dt;
 if(M.zvyk<0){M.zvyk=nah(3,7);M.kouk=Math.random()<.5?0:vyb([-1,1]);if(!spi&&!M.klip&&rezim=='doma'&&!M.slysi&&!M.mluvi&&!tah){const z=Math.min(p.jidlo,p.radost,p.cistota);if(p.energie<25){if(Math.random()<.5){zahraj('ziv');Zvuk.hraj('ziv')}}else if(z<22){if(Math.random()<.5)zahraj('smutek')}else if(S.radio&&pokoj=='obyvak')zahraj('tanec');else if(Math.random()<.55)zahraj(vyb(['drbani','podupavani','protazeni','rozhled','rozhled','mavej','pusinka']))}}
 if(T>M.ociDo)M.oci=spi?'closed':M.blik<0?'closed':p.energie<25?'half':M.kouk<0?'left':M.kouk>0?'right':'open';
 if(M.mluvi)M.pust=M.uroven>.45?'wide':M.uroven>.2?'open':M.uroven>.06?'mid':'smile';else if(T>M.pustDo)M.pust=!spi&&rezim=='doma'&&Math.min(p.jidlo,p.radost,p.cistota)<22?'sad':'smile'}
// měřítko: všechna zvířátka mají stejně vysokou postavu
function meritko(){const a=A.m.a,h=a.nohy[1]-a.temeno[1],[,vel]=VEK[vekZ()];return Math.min(RH*(W>RH?.58:.50)/h,W*.80/(2.25*A.m.u))*vel}
// poloha: kam se zvířátko kreslí (nohy) a jak velké
const Q={x:0,y:0,s:1};
function umisti(x,y,s){Q.x=x;Q.y=y;Q.s=s}
// přepočet bodu hlavy/těla na obrazovku (zjednodušeně bez drobných pohybů)
function bod(k){const a=A.m.a,u=A.m.u,hl=['nos','okoL','okoR','pusa','temeno'].includes(k),[, ,hs]=VEK[vekZ()];let x=a[k][0],y=a[k][1];if(hl){x=a.krk[0]+(x-a.krk[0])*hs;y=a.krk[1]+(y-a.krk[1])*hs-(hs-1)*.5*u}return{x:Q.x+(x-a.nohy[0]+M.p.x*u)*Q.s,y:Q.y+(y-a.nohy[1]-M.p.y*u)*Q.s}}
const U=()=>A.m.u*Q.s;
function dil(c,k,e=1){const d=A.d[k];if(!d)return;c.drawImage(d[0],d[1],d[2]);const sp=SPINA;if(sp>0&&A.s[k]){c.globalAlpha=sp;c.drawImage(A.s[k],d[1],d[2]);c.globalAlpha=1}}
let SPINA=0;
// zvednutá tlapka jde vedle hlavy, ne přes obličej
function rukaT(s){const v=s=='L'?M.p.aL:M.p.aR,q=s=='L'?1:-1,k=omez(v/2.2,0,1),u=A.m.u;return{u:q*(v>0?v*.76:v),x:-q*.16*k*u,y:.02*k*u,s:1+.30*k}}
function kloub(c,k,uhel,fn,dy=0){const [x,y]=A.m.a[k];c.save();c.translate(x,y+dy);c.rotate(uhel);c.translate(-x,-y);fn();c.restore()}
function kresliZvire(o={}){if(!A)return;const m=A.m,a=m.a,u=m.u,p=M.p,c=g,[, ,hs]=VEK[vekZ()],na=o.na||S.na[A.z]||{};SPINA=o.cista?0:omez((62-P().cistota)/50,0,1);
 if(!o.bezStinu){const st=1-omez(p.y*.9,0,.65);c.fillStyle='rgba(50,35,60,.24)';c.beginPath();c.ellipse(Q.x+p.x*U(),Q.y+(o.stinY||0),U()*.60*st,U()*.115*st,0,0,7);c.fill()}
 c.save();c.translate(Q.x+p.x*U(),Q.y-p.y*U());c.rotate(p.rot);c.scale(Q.s*p.sx,Q.s*p.sy);c.translate(-a.nohy[0],-a.nohy[1]);
 const telo=fn=>{c.save();c.translate(0,p.by*u);kloub(c,'pas',p.tr,fn);c.restore()};
 telo(()=>{if(A.d.ocas)kloub(c,'ocas',p.oc+M.uE[0]*.3,()=>dil(c,'ocas'));for(const [s,q]of[['L',1],['R',-1]])if(A.d['kridlo'+s]){const [x,y]=a['kridlo'+s];c.save();c.translate(x,y);c.rotate(q*(p.kr*.9+.05));c.scale(1-Math.abs(p.kr)*.18,1);c.translate(-x,-y);dil(c,'kridlo'+s);c.restore()}});
 for(const [s,l]of[['L',p.lL],['R',p.lR]])kloub(c,'noha'+s,(s=='L'?1:-1)*l*1.6,()=>dil(c,'noha'+s),-l*u);
 const ruka=s=>{const [x,y]=a['ruka'+s],r=rukaT(s);c.save();c.translate(x+r.x,y+r.y);c.rotate(r.u);c.scale(r.s,r.s);c.translate(-x,-y);dil(c,'ruka'+s);c.restore()},vp=s=>{const v=s=='L'?p.aL:p.aR;return M.vpredu||v>.9||v<-.35};
 telo(()=>{dil(c,'telo');if(na.k&&vec[na.k]){const w=u*.82;c.drawImage(vec[na.k],a.obojek[0]-w/2,a.obojek[1]-w/2+u*.05,w,w)}for(const s of['L','R'])if(!vp(s))ruka(s);
  // hlava
  const [kx,ky]=a.krk;c.save();c.translate(kx+p.hx*u,ky+p.hy*u-(hs-1)*.5*u);c.rotate(p.hr);c.scale(hs*(2-p.hs),hs*p.hs);c.translate(-kx,-ky);
  const ucho=(s,i)=>A.d['ucho'+s]&&kloub(c,'ucho'+s,M.uE[i]+(p['e'+s]||0),()=>dil(c,'ucho'+s));
  if(A.z!='pes'){ucho('L',0);ucho('R',1)}
  dil(c,'hlava');const e=A.p['e_'+M.oci];if(e)c.drawImage(...e);const q=A.p['m_'+M.pust];if(q)c.drawImage(...q);
  if(SPINA>0&&A.s.hlava&&(e||q)){c.globalAlpha=SPINA;c.drawImage(A.s.hlava,A.d.hlava[1],A.d.hlava[2]);c.globalAlpha=1}
  if(M.pena>0){c.fillStyle='rgba(255,255,255,.95)';for(let i=0;i<M.pena;i++){const t=i*2.4,r=u*(.045+.03*((i*7)%5)/5);c.beginPath();c.arc(a.pusa[0]+Math.cos(t)*u*(.10+.012*i),a.pusa[1]+u*.06+Math.sin(t)*u*.09,r,0,7);c.fill()}}
  if(A.z=='pes'){ucho('L',0);ucho('R',1)}
  if(na.o&&vec[na.o]){const w=(a.okoR[0]-a.okoL[0])*2.3;c.drawImage(vec[na.o],(a.okoL[0]+a.okoR[0])/2-w/2,(a.okoL[1]+a.okoR[1])/2-w/2,w,w)}
  if(na.h&&vec[na.h]){const n=na.h,[vw,vy]=n=='sluchatka'?[2.1,-.5]:['ksiltovka','kulich','santa'].includes(n)?[2.25,.16-.2*2.25]:n=='kovboj'?[2.0,.12-.4]:n=='masle'?[1.6,.07-.32]:[1.75,.07-.35],w=u*vw;c.drawImage(vec[n],a.temeno[0]-w/2,a.temeno[1]+(n=='sluchatka'?u*.55:vy*u)-w/2,w,w)}
  c.restore();
  for(const s of['L','R'])if(vp(s))ruka(s);
  if(M.drzi&&vec[M.drzi.k]){const r=rukaT('R'),[sx,sy]=a.rukaR,[tx,ty]=a.tlapkaR,co=Math.cos(r.u)*r.s,si=Math.sin(r.u)*r.s,X=r.x+sx+(tx-sx)*co-(ty-sy)*si,Y=r.y+sy+(tx-sx)*si+(ty-sy)*co,w=u*(M.drzi.v||.5);c.save();c.translate(X,Y);c.rotate(M.drzi.o||0);c.drawImage(vec[M.drzi.k],-w/2,-w/2,w,w);c.restore()}});
 c.restore()}
