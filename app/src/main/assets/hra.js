'use strict';
const $=q=>document.querySelector(q),IMG='img/',V=n=>IMG+'vec/'+n+'.webp',omez=(x,a,b)=>Math.max(a,Math.min(b,x)),nah=(a,b)=>a+Math.random()*(b-a),vyb=a=>a[Math.random()*a.length|0];
const ZV={
 pes:{j:'Bertík',ma:['kost','syr'],vyska:1.45,b:'#a9d98a',nota:392},
 kocka:{j:'Micka',ma:['ryba','mleko'],vyska:1.6,b:'#f7a9c0',nota:523},
 kralik:{j:'Ušák',ma:['mrkev','jahoda'],vyska:1.7,b:'#f8d873',nota:659},
 panda:{j:'Rézka',ma:['bambus','jablko'],vyska:1.5,b:'#8fd3c8',nota:330},
 krecek:{j:'Křupka',ma:['seminko','susenka'],vyska:1.85,b:'#9ccbf0',nota:784},
 dracek:{j:'Fíček',ma:['chilli','meloun'],vyska:1.3,b:'#b9a6ee',nota:262}};
const JIDLA=['kost','ryba','mrkev','bambus','seminko','chilli','jablko','banan','meloun','jahoda','mleko','syr','susenka'];
const OBL={masle:['h',0],narozeninova:['h',10],kulate:['o',10],motylek:['k',15],ksiltovka:['h',15],venecek:['h',20],bryle:['o',20],kulich:['h',25],kouzelnik:['h',35],koruna:['h',50]};
const POT={jidlo:['jablko','#ff8f6b',12],cistota:['mydlo','#4aa8e0',7],energie:['mesic','#f5b93a',9],radost:['srdce','#ff6f91',11]};
const POKOJE={kuchyn:'jablko',koupelna:'vana',obyvak:'mikrofon',loznice:'mesic',zahrada:'ovladac'};
// ---------- uložený stav ----------
const KLIC='mazlicek1';let S;
const novy=()=>({z:null,hv:5,obl:['masle'],na:{},st:{},nast:{limit:0,zvuk:true,mik:true},dnes:{d:'',s:0,plus:0}});
try{S=Object.assign(novy(),JSON.parse(localStorage.getItem(KLIC)||'{}'))}catch(e){S=novy()}
const uloz=()=>{if(S.z)S.st[S.z].t=Date.now();try{localStorage.setItem(KLIC,JSON.stringify(S))}catch(e){}};
const P=()=>S.st[S.z];
function dozen(){const p=P(),h=omez((Date.now()-p.t)/36e5,0,72);for(const k in POT)if(!(p.spi&&k=='energie'))p[k]=Math.max(Math.min(p[k],15),p[k]-POT[k][2]*h);if(p.spi){p.energie=Math.min(100,p.energie+h*400);if(p.energie>=100)p.spi=false}p.t=Date.now()}
// ---------- obrázky ----------
const cache={};const obr=u=>cache[u]||(cache[u]=new Promise(r=>{const i=new Image();i.onload=()=>r(i);i.onerror=()=>r(null);i.src=u}));
const vec={};for(const n of [...JIDLA,...Object.keys(OBL),'mydlo','sprcha','micek','srdce','hvezda','bublina','deka','polstar','mesic'])obr(V(n)).then(i=>vec[n]=i);
const rooms={};
let A=null; // načtené zvířátko
async function nacti(z){const m=DATA[z],o={m,z,e:{},p:{}};const L=async n=>obr(`${IMG}z/${z}_${n}.webp`);
 o.base=await L('idle_base');o.up=await L('up_base');
 await Promise.all(Object.keys(m.patch).map(async k=>{const i=await L('idle_'+k);if(!i)return;const c=document.createElement('canvas');c.width=i.width;c.height=i.height;const x=c.getContext('2d');x.drawImage(i,0,0);x.globalCompositeOperation='destination-in';const w=c.width,h=c.height,f=Math.min(w,h)*.09;
  for(const [x1,y1]of[[w,0],[0,h]]){const g=x.createLinearGradient(0,0,x1,y1),q=f/(x1||y1);g.addColorStop(0,'#0000');g.addColorStop(q,'#000');g.addColorStop(1-q,'#000');g.addColorStop(1,'#0000');x.fillStyle=g;x.fillRect(0,0,w,h)}
  o.p[k]=[c,...m.patch[k]]}));return o}
// ---------- plátno ----------
const cv=$('#c'),g=cv.getContext('2d');let W=0,H=0,D=1,RH=0,fy=0;
const tmp=document.createElement('canvas'),tg=tmp.getContext('2d');
function rozmer(){D=Math.min(devicePixelRatio||1,2);W=innerWidth;H=innerHeight;cv.width=W*D;cv.height=H*D;const p=$('#panel').hidden&&$('#satnik').hidden?0:(($('#panel').hidden?$('#satnik'):$('#panel')).offsetHeight-26);RH=H-p;fy=RH*.91}
addEventListener('resize',()=>{rozmer()});
// ---------- herní stav ----------
let pokoj='obyvak',rezim='vyber',hra=null,cast=[],pena=[],T=0;
const M={pust:'smile',pustDo:0,oci:'open',ociDo:0,poza:'idle',pozaDo:0,blik:2,kouk:0,vlna:0,vlnaV:0,skok:0,skokV:0,kolo:0,uroven:0,mluvi:false,slysi:false,zvyk:0,x:0,smer:0};
const tvar=(o,p,d)=>{if(o){M.oci=o;M.ociDo=T+d}if(p){M.pust=p;M.pustDo=T+d}};
const raduj=(d=1.2)=>{M.poza='up';M.pozaDo=T+d;M.vlnaV+=9};
const pricti=(k,v)=>{const p=P();p[k]=omez(p[k]+v,0,100);mery()};
const hvezdy=n=>{S.hv+=n;$('#hvezdy b').textContent=S.hv;uloz()};
function castice(n,x,y,k,o={}){for(let i=0;i<n;i++)cast.push({x:x+nah(-30,30),y:y+nah(-20,20),vx:nah(-60,60),vy:nah(-150,-60),r:nah(.6,1.2)*(o.r||26),k,t:0,z:nah(1,1.7)})}
// měřítko a poloha zvířátka
function geo(){const m=A.m,uz=Math.min(RH*(W>RH?.70:.60),W*1.02),s=uz/(m.h*.80)*(ZV[A.z].vyska/1.5)*(A.z=='krecek'?.92:1);return{s,x:W/2+M.x-m.feet[0]*s,y:fy-m.feet[1]*s-M.skok}}
const bod=k=>{const q=geo(),p=A.m[k];return{x:q.x+p[0]*q.s,y:q.y+p[1]*q.s}};
function slozZvire(){const m=A.m,nad=Math.round(m.h*.16);if(tmp.width!=m.w||tmp.height!=m.h+nad){tmp.width=m.w;tmp.height=m.h+nad}tg.setTransform(1,0,0,1,0,nad);tg.clearRect(0,-nad,m.w,m.h+nad);const p=P(),up=M.poza=='up';
 tg.drawImage(up?A.up:A.base,0,0,m.w,m.h);
 if(!up){const e=A.p['e_'+M.oci];if(e&&M.oci!='open')tg.drawImage(...e);const u=A.p['m_'+M.pust];if(u&&M.pust!='smile')tg.drawImage(...u)}
 // špína
 const sp=omez((62-p.cistota)/50,0,1);if(sp>0){tg.globalCompositeOperation='source-atop';const u=m.unit;[[-.45,.35,.17],[.35,.75,.15],[-.2,.95,.2],[.55,-.1,.13],[-.28,1.35,.14],[.22,1.2,.17],[-.62,-.15,.11]].forEach(([x,y,r],i)=>{if(i/7>sp)return;const X=m.nose[0]+x*u,Y=m.nose[1]+y*u,gr=tg.createRadialGradient(X,Y,0,X,Y,r*u);gr.addColorStop(0,'rgba(88,58,34,.62)');gr.addColorStop(.6,'rgba(98,66,40,.45)');gr.addColorStop(1,'rgba(98,66,40,0)');tg.fillStyle=gr;tg.beginPath();tg.ellipse(X,Y,r*u*1.25,r*u*.8,i,0,7);tg.fill()});tg.globalCompositeOperation='source-over'}
 // oblečky
 const na=S.na[A.z]||{};const u=m.unit;
 if(na.k&&vec[na.k]){const w=u*.86;tg.drawImage(vec[na.k],m.neck[0]-w/2,m.neck[1]-w/2+u*.03,w,w)}
 if(na.o&&vec[na.o]){const d=m.eyeR[0]-m.eyeL[0],w=d*2.3;tg.drawImage(vec[na.o],(m.eyeL[0]+m.eyeR[0])/2-w/2,(m.eyeL[1]+m.eyeR[1])/2-w/2,w,w)}
 if(na.h&&vec[na.h]){const w=u*(na.h=='ksiltovka'||na.h=='kulich'?2.25:na.h=='masle'?1.6:1.75);tg.drawImage(vec[na.h],m.top[0]-w/2,m.top[1]-w*.7+u*(na.h=='kulich'||na.h=='ksiltovka'?.16:.07),w,w)}
 for(const b of pena){const gr=tg.createRadialGradient(b.x-b.r*.3,b.y-b.r*.3,b.r*.1,b.x,b.y,b.r);gr.addColorStop(0,'#fff');gr.addColorStop(.75,'#f2fbff');gr.addColorStop(1,'#cfeaf6');tg.fillStyle=gr;tg.beginPath();tg.arc(b.x,b.y,b.r,0,7);tg.fill()}
 return nad}
function kresliZvire(){const nad=slozZvire(),m=A.m,q=geo(),spi=P().spi&&pokoj=='loznice'&&rezim=='doma';
 const d=Math.sin(T*2.1)*.008+M.kolo*.05,sy=1+d-Math.abs(M.skokV)*0,sx=1-d*.7;
 if(!spi){const st=1-omez(M.skok/(RH*.3),0,.6);g.fillStyle='rgba(50,35,60,.22)';g.beginPath();g.ellipse(W/2+M.x,fy+2,m.unit*q.s*.62*st,m.unit*q.s*.12*st,0,0,7);g.fill()}
 const N=46,vh=tmp.height/N,nohy=m.feet[1]+nad,X0=W/2+M.x;
 for(let i=0;i<N;i++){const yy=i*vh,v=omez((nohy-yy)/nohy,0,1),of=(M.vlna*v*v+Math.sin(T*1.3)*1.6*v)*q.s*2.2;
  const dy=fy-M.skok-(nohy-yy)*q.s*sy;g.drawImage(tmp,0,yy,m.w,Math.min(vh+.8,tmp.height-yy),X0-m.feet[0]*q.s*sx+of,dy,m.w*q.s*sx,(vh+.8)*q.s*sy)}}
function pozadi(n){const r=RH,por=W/r<.82,k=(por?'p':'l')+'/'+n;if(!rooms[k]){rooms[k]=1;obr(IMG+k+'.webp').then(i=>rooms[k]=i)}const i=rooms[k];if(!i||i===1){g.fillStyle='#ffe6c2';g.fillRect(0,0,W,H);return}const s=Math.max(W/i.width,r/i.height);g.drawImage(i,(W-i.width*s)/2,r-i.height*s,i.width*s,i.height*s);if(r<H){g.fillStyle='#fffaf2';g.fillRect(0,r,W,H-r)}}
function bublinaPrani(k){const b=bod('top'),r=Math.min(W,H)*.075,x=omez(b.x+r*3,r*1.3,W-r*1.3),y=Math.max(b.y-r*.7,r*2.6);g.fillStyle='#fff';g.beginPath();g.arc(x,y+Math.sin(T*2)*4,r*1.15,0,7);g.moveTo(x-r,y+r*1.1);g.arc(x-r*1.25,y+r*1.1,r*.26,0,7);g.moveTo(x-r*1.5,y+r*1.55);g.arc(x-r*1.65,y+r*1.55,r*.14,0,7);g.fill();const i=vec[k];if(i)g.drawImage(i,x-r*.8,y+Math.sin(T*2)*4-r*.8,r*1.6,r*1.6)}
// ---------- smyčka ----------
let minule=0,ulozeno=0,hlad=0;
function krok(ms){requestAnimationFrame(krok);const dt=Math.min(.05,(ms-minule)/1000||0);minule=ms;T+=dt;if(rezim=='vyber'||!A)return;
 const p=P();if(!document.hidden){casomira(dt);if(rezim=='doma')for(const k in POT)if(!(p.spi&&k=='energie'))p[k]=Math.max(Math.min(p[k],15),p[k]-POT[k][2]*dt/1200)}
 if(T-ulozeno>4){ulozeno=T;uloz();mery()}
 // pružina
 M.vlnaV+=(-M.vlna*190-M.vlnaV*5.5)*dt;M.vlna+=M.vlnaV*dt*6;M.vlna=omez(M.vlna,-26,26);if(M.skok>0||M.skokV>0){M.skokV-=1900*dt;M.skok+=M.skokV*dt;if(M.skok<=0){M.skok=0;M.skokV=0;M.kolo=-1.2}}M.kolo*=Math.pow(.002,dt);
 vyraz(dt);
 for(const c of cast){c.t+=dt;c.x+=c.vx*dt;c.y+=c.vy*dt;c.vy+=60*dt}cast=cast.filter(c=>c.t<c.z);
 g.setTransform(D,0,0,D,0,0);
 if(rezim=='hra'&&hra&&hra.kresli){hra.krok(dt);if(hra)hra.kresli()}else if(rezim=='hra'){pozadi('zahrada')}else domaKresli(dt);
 for(const c of cast){const i=vec[c.k];g.globalAlpha=omez((c.z-c.t)*2,0,1);if(c.txt){g.fillStyle='#fff6d8';g.font=`${c.r*1.4}px P`;g.fillText(c.txt,c.x,c.y)}else if(i)g.drawImage(i,c.x-c.r,c.y-c.r,c.r*2,c.r*2);g.globalAlpha=1}}
function vyraz(dt){const p=P(),spi=p.spi&&rezim=='doma';if(M.poza=='up'&&T>M.pozaDo)M.poza='idle';
 M.blik-=dt;if(M.blik<-.13)M.blik=nah(1.8,5);M.zvyk-=dt;if(M.zvyk<0){M.zvyk=nah(2,5);M.kouk=Math.random()<.55?0:vyb([-1,1])}
 if(T>M.ociDo)M.oci=spi?'closed':M.blik<0?'closed':p.energie<25?'half':M.kouk<0?'left':M.kouk>0?'right':'open';
 if(M.mluvi){M.pust=M.uroven>.45?'wide':M.uroven>.2?'open':M.uroven>.06?'mid':'smile'}
 else if(T>M.pustDo){const z=Math.min(p.jidlo,p.radost,p.cistota);M.pust=!spi&&z<22?'sad':'smile';if(!spi&&p.energie<25&&rezim=='doma'&&Math.random()<dt*.07){tvar('closed','wide',1.2);Zvuk.ziv()}}}
function domaKresli(dt){pozadi(pokoj);const p=P(),spi=p.spi&&pokoj=='loznice';
 if(spi){const n=bod('eyeL'),c=bod('nose'),u=A.m.unit*geo().s;if(vec.polstar)g.drawImage(vec.polstar,W/2-u*1.55,c.y-u*1.55,u*3.1,u*3.1)}
 kresliZvire();
 if(spi){const c=bod('neck'),u=A.m.unit*geo().s;if(vec.deka){const w=u*3.1;const y=c.y-w*.15;g.drawImage(vec.deka,W/2-w/2,y,w,Math.max(w*.9,RH-y+40))}g.fillStyle='rgba(25,20,70,.38)';g.fillRect(0,0,W,RH);
  p.energie=Math.min(100,p.energie+dt*1.6);if(Math.random()<dt*.9){const b=bod('top');cast.push({x:b.x+30,y:b.y+30,vx:18,vy:-45,r:nah(16,30),txt:'Z',t:0,z:2.4})}if(p.energie>=100){vzbud()}}
 else{const k=Object.keys(POT).sort((a,b)=>p[a]-p[b])[0];if(p[k]<38&&!M.mluvi&&!tah)bublinaPrani(k=='jidlo'?ZV[A.z].ma[0]:k=='radost'?'micek':POT[k][0])}
 if(mic)krokMice(dt);
 if(M.slysi&&!M.mluvi){const b=bod('top');g.strokeStyle='#9b6be0';g.lineWidth=7;g.lineCap='round';for(let i=0;i<7;i++){const h=8+Math.abs(Math.sin(T*5+i))*10+M.uroven*70*Math.abs(Math.sin(i*2.3+T*9));const x=W/2-48+i*16,y=Math.max(110,RH*.2);g.beginPath();g.moveTo(x,y-h/2);g.lineTo(x,y+h/2);g.stroke()}}
 if(pokoj=='koupelna'&&tah&&tah.k=='sprcha'){g.strokeStyle='#8fd8f5';g.lineWidth=4;g.lineCap='round';for(let i=0;i<12;i++){const x=tah.x-62+nah(-30,30),y=tah.y+20+((T*900+i*61)%220);g.beginPath();g.moveTo(x,y);g.lineTo(x,y+18);g.stroke()}}}
// ---------- ovládání ----------
function mery(){if(!S.z)return;const p=P();document.querySelectorAll('.mira').forEach(e=>{const v=p[e.dataset.k];e.style.setProperty('--v',v+'%');e.classList.toggle('malo',v<25)})}
$('#mery').innerHTML=Object.entries(POT).map(([k,[i,b]])=>`<div class="mira" data-k="${k}" style="--b:${b}"><span><img src="${V(i)}" alt=""></span></div>`).join('');
$('#nav').innerHTML=Object.entries(POKOJE).map(([k,i])=>`<button data-k="${k}" aria-label="${k}"><img src="${V(i)}" alt=""></button>`).join('');
$('#nav').onclick=e=>{const b=e.target.closest('button');if(b){Zvuk.klik();jdi(b.dataset.k)}};
function jdi(k){if(P().spi&&k!='loznice')vzbud(true);if(k!='obyvak')Hlas.stop();pokoj=k;mic=null;$('#satnik').hidden=true;$('#panel').hidden=false;document.querySelectorAll('#nav button').forEach(b=>b.classList.toggle('je',b.dataset.k==k));
 const t=$('#tac');t.innerHTML='';const pr=(i,f,tl=true)=>{const b=document.createElement('button');b.className='vec'+(tl?' tl':'');b.innerHTML=`<img src="${V(i)}" alt="${i}">`;b.dataset.i=i;if(tl)b.onclick=()=>{Zvuk.klik();f(b)};else tahat(b,i);t.append(b);return b};
 if(k=='kuchyn')[...ZV[S.z].ma,...JIDLA.filter(j=>!ZV[S.z].ma.includes(j))].forEach(j=>pr(j,0,false));
 if(k=='koupelna'){pr('mydlo',0,false);pr('sprcha',0,false)}
 if(k=='obyvak'){if(S.nast.mik)pr('mikrofon',b=>Hlas.prepni()).id='bMik';pr('rameno',satnik);pr('micek',hodMic)}
 if(k=='loznice')pr('lampa',()=>P().spi?vzbud():uspi());
 if(k=='zahrada'){pr('micek',hodMic);pr('jahoda',()=>hraj('chytani'));pr('bublina',()=>hraj('bubliny'));pr('srdce',()=>hraj('pexeso'));pr('mikrofon',()=>hraj('sbor'))}
 rozmer();mery();uloz()}
let tah=null;
function tahat(b,k){b.addEventListener('pointerdown',e=>{const x0=e.clientX,y0=e.clientY;let bezi=k=='mydlo'||k=='sprcha';const start=ev=>{bezi=true;tah={k,x:ev.clientX,y:ev.clientY,el:Object.assign(document.createElement('img'),{src:V(k),className:'tah'})};document.body.append(tah.el);posun(ev)};
  b.style.touchAction='none';const pohyb=ev=>{if(!tah&&(y0-ev.clientY>12||(bezi&&Math.hypot(ev.clientX-x0,ev.clientY-y0)>6)))start(ev);if(tah){ev.preventDefault();posun(ev)}else if(!bezi)$('#tac').scrollLeft-=ev.movementX||0};
  const konec=ev=>{removeEventListener('pointermove',pohyb);removeEventListener('pointerup',konec);removeEventListener('pointercancel',konec);if(tah){tah.el.remove();const t=tah;tah=null;pust(t)}else if(Math.hypot(ev.clientX-x0,ev.clientY-y0)<9&&!bezi)nakrm(k)};
  addEventListener('pointermove',pohyb);addEventListener('pointerup',konec);addEventListener('pointercancel',konec)})}
function posun(e){tah.x=e.clientX;tah.y=e.clientY;tah.el.style.left=tah.x+'px';tah.el.style.top=tah.y+'px';const q=geo(),m=A.m;
 if(JIDLA.includes(tah.k)){const u=bod('mouth');const d=Math.hypot(tah.x-u.x,tah.y-u.y);if(d<m.unit*q.s*1.5)tvar(null,d<m.unit*q.s*.9?'wide':'mid',.2);M.ociDo=T+.2;M.oci=tah.x<u.x-60?'left':tah.x>u.x+60?'right':'open'}
 else{const sx=tah.k=='sprcha'?tah.x-62:tah.x,X=(sx-q.x)/q.s,Y=(tah.y-q.y)/q.s;
  if(tah.k=='mydlo'&&X>m.w*.16&&X<m.w*.84&&Y>m.h*.14&&Y<m.h*.97&&pena.length<150){pena.push({x:X+nah(-30,30),y:Y+nah(-30,30),r:nah(14,36)});tvar('happy',null,.5);if(Math.random()<.4)Zvuk.mydlo();pricti('cistota',.12);if(pena.length%24==0){M.vlnaV+=5;Zvuk.smich(1.2)}}
  if(tah.k=='sprcha'){Zvuk.voda();const n=pena.length;pena=pena.filter(b=>!(Math.abs(b.x-X)<90&&b.y>Y-30&&b.y<Y+330&&Math.random()<.22));if(pena.length<5)pena=[];if(n>pena.length)pricti('cistota',(n-pena.length)*.65);tvar('closed',null,.3);if(n&&!pena.length){pricti('cistota',18);raduj(1.5);Zvuk[A.z]();const b=bod('nose');castice(9,b.x,b.y,'hvezda');hvezdy(1)}}}}
function pust(t){if(!JIDLA.includes(t.k))return;const u=bod('mouth');if(Math.hypot(t.x-u.x,t.y-u.y)<A.m.unit*geo().s*1.15)nakrm(t.k)}
let ji=0;function nakrm(k){if(T<ji)return;const p=P();if(p.jidlo>=98){tvar('closed','sad',.9);M.vlnaV+=8;Zvuk.spatne();return}ji=T+1.1;const ma=ZV[A.z].ma.includes(k);Zvuk.mnam();let i=0;const zv=()=>{tvar('happy',i%2?'chew':'mid',.25);if(++i<6)setTimeout(zv,150);else{pricti('jidlo',ma?22:14);pricti('radost',ma?8:3);p.cistota=Math.max(0,p.cistota-2);const b=bod('mouth');if(ma){raduj();Zvuk[A.z]();castice(7,b.x,b.y-40,'srdce')}else castice(2,b.x,b.y-40,'srdce')}};
 const u=bod('mouth');cast.push({x:u.x,y:u.y,vx:0,vy:-26,r:34,k,t:0,z:.55});zv()}
function uspi(){P().spi=true;Hlas.stop();pena=[];Zvuk.ukolebavka();uloz()}
function vzbud(t){P().spi=false;if(!t){raduj(1.4);Zvuk[A.z]();hvezdy(1)}uloz()}
// dotyky
cv.addEventListener('pointerdown',e=>{Zvuk.probud();if(rezim=='hra'&&hra&&hra.dotyk)return hra.dotyk(e.clientX,e.clientY,true);if(rezim!='doma'||!A)return;const x=e.clientX,y=e.clientY;if(mic&&Math.hypot(x-mic.x,y-mic.y)<mic.r*1.8){mic.vy=-nah(620,820);mic.vx=(mic.x-x)*9+nah(-90,90);Zvuk.mic();return}
 if(P().spi&&pokoj=='loznice'){tvar('half',null,.8);return}const q=geo(),m=A.m,X=(x-q.x)/q.s,Y=(y-q.y)/q.s;if(X<m.w*.14||X>m.w*.86||Y<0||Y>m.h){M.ociDo=T+1;M.oci=x<W/2?'left':'right';return}hlad=0;
 const u=m.unit;if(Math.hypot(X-m.nose[0],Y-m.nose[1])<u*.16){tvar('closed','wide',.6);Zvuk.kych();M.vlnaV+=12;castice(3,x,y,'bublina',{r:16})}
 else if(Y<m.neck[1]){tvar('happy',null,1.1);Zvuk[A.z=='kocka'||A.z=='krecek'?'vrni':A.z]();castice(3,x,y-20,'srdce');pricti('radost',2.5);M.vlnaV+=(x<W/2?5:-5)}
 else if(Y<m.feet[1]-u*.28){raduj(1.1);Zvuk.smich(A.z=='dracek'?.7:1.15);M.vlnaV+=(x<W/2?13:-13);pricti('radost',3);castice(3,x,y-20,'srdce')}
 else{M.skokV=Math.sqrt(2*1900*RH*.17);Zvuk.hop();tvar('happy','open',.8);pricti('radost',2.5)}});
cv.addEventListener('pointermove',e=>{if(rezim=='hra'){if(hra&&hra.dotyk)hra.dotyk(e.clientX,e.clientY,false);return}if(rezim!='doma'||!e.buttons||!A||tah||P().spi)return;hlad+=Math.abs(e.movementX||2);if(hlad>90){hlad=0;tvar('happy','smile',.9);M.vlnaV+=nah(-4,4);pricti('radost',1);castice(1,e.clientX,e.clientY-20,'srdce')}});
// míček
let mic=null;function hodMic(){mic={x:W*.15,y:RH*.35,vx:210,vy:-260,r:Math.min(W,H)*.065,o:0,n:0};Zvuk.hop()}
function krokMice(dt){const b=mic;b.vy+=1300*dt;b.x+=b.vx*dt;b.y+=b.vy*dt;b.o+=b.vx*dt/b.r;if(b.x<b.r){b.x=b.r;b.vx=Math.abs(b.vx)}if(b.x>W-b.r){b.x=W-b.r;b.vx=-Math.abs(b.vx)}if(b.y>fy+14-b.r){b.y=fy+14-b.r;if(b.vy>90)Zvuk.mic();b.vy*=-.72;b.vx*=.96;if(Math.abs(b.vy)<60)b.vy=0}
 const n=bod('nose'),u=A.m.unit*geo().s;M.ociDo=T+.1;M.oci=b.x<n.x-u*.5?'left':b.x>n.x+u*.5?'right':'open';if(T>b.n&&Math.abs(b.x-n.x)<u*.6&&b.y>n.y-u*.9&&b.y<n.y+u*.5&&b.vy>0){b.n=T+.5;b.vy=-nah(700,880);b.vx=nah(-260,260);M.vlnaV+=b.vx>0?8:-8;M.kolo=-1;Zvuk.mic();raduj(.6);pricti('radost',3);pricti('energie',-.6);castice(1,n.x,n.y-u*.6,'srdce')}
 g.save();g.translate(b.x,b.y);g.rotate(b.o);if(vec.micek)g.drawImage(vec.micek,-b.r*1.35,-b.r*1.35,b.r*2.7,b.r*2.7);g.restore()}
// ---------- šatník ----------
function satnik(){Hlas.stop();const el=$('#satnik');const kresli=()=>{const na=S.na[S.z]||(S.na[S.z]={});el.innerHTML=`<button class="kul" data-x="1" aria-label="Zpět"><svg viewBox="0 0 24 24" width="30"><path d="M15 4 7 12l8 8" fill="none" stroke="#3b2f4a" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/></svg></button>`+Object.entries(OBL).map(([k,[d,c]])=>{const m=S.obl.includes(k);return`<button class="obl ${na[d]==k?'ma':''} ${m?'':'zam'}" data-k="${k}"><img src="${V(k)}" alt="${k}">${m?'':`<span class="c"><img src="${V('hvezda')}" alt="">${c}</span>`}</button>`}).join('')};kresli();
 el.onclick=e=>{const b=e.target.closest('button');if(!b)return;if(b.dataset.x){el.hidden=true;$('#panel').hidden=false;return rozmer()}const k=b.dataset.k,[d,c]=OBL[k],na=S.na[S.z];if(!S.obl.includes(k)){if(S.hv<c){Zvuk.spatne();tvar('open','sad',.8);return}hvezdy(-c);S.obl.push(k);Zvuk.fanfara()}else Zvuk.klik();na[d]=na[d]==k?null:k;if(na[d]){raduj(1);const t=bod('top');castice(5,t.x,t.y,'hvezda')}uloz();const s=el.scrollLeft;kresli();el.scrollLeft=s};
 $('#panel').hidden=true;el.hidden=false;rozmer()}
// ---------- mluvení ----------
const Hlas={bezi:false,prepni(){this.bezi?this.stop():this.start()},start(){const v={pes:1.35,kocka:1.7,kralik:1.85,panda:1.5,krecek:2,dracek:.72}[S.z];this.bezi=true;M.slysi=true;if(window.Android)Android.poslouchej(v);else webHlas.start(v);this.znak()},stop(){if(!this.bezi)return;this.bezi=false;M.slysi=M.mluvi=false;M.uroven=0;if(window.Android)Android.prestan();else webHlas.stop();this.znak()},znak(){const b=$('#bMik');if(b)b.classList.toggle('zap',this.bezi)}};
window.onHlas=(co,u)=>{if(co=='uroven'){M.uroven=u;return}if(co=='nelze'){Hlas.stop();return}M.mluvi=co=='mluvi';M.uroven=0;if(M.mluvi){pricti('radost',3);M.vlnaV+=5}};
const webHlas={async start(v){const b=this;b.v=v;b.on=true;try{b.s=await navigator.mediaDevices.getUserMedia({audio:true})}catch(e){return onHlas('nelze',0)}if(!b.on)return b.stop();const c=Zvuk.ctx(),z=c.createMediaStreamSource(b.s),n=b.n=c.createScriptProcessor(2048,1,1);let buf=[],pre=[],ticho=0,rec=false,hraje=false,sumk=.01;z.connect(n);n.connect(c.destination);
  n.onaudioprocess=e=>{if(hraje||!b.on)return;const d=new Float32Array(e.inputBuffer.getChannelData(0));let r=0;for(const x of d)r+=x*x;r=Math.sqrt(r/d.length);onHlas('uroven',Math.min(1,r*6));if(!rec){pre.push(d);if(pre.length>7)pre.shift();if(r>Math.max(.025,sumk*3)){rec=true;buf=[...pre];ticho=0}else sumk=sumk*.95+r*.05;return}buf.push(d);ticho=r<Math.max(.018,sumk*2)?ticho+1:0;const sec=buf.length*2048/c.sampleRate;if(ticho*2048/c.sampleRate>.6||sec>8){rec=false;hraje=true;const ab=c.createBuffer(1,buf.length*2048,c.sampleRate),ch=ab.getChannelData(0);buf.forEach((q,i)=>ch.set(q,i*2048));buf=[];pre=[];const p=b.p=c.createBufferSource();p.buffer=ab;p.playbackRate.value=b.v;p.connect(c.destination);p.start();const t0=c.currentTime;onHlas('mluvi',0);const tik=setInterval(()=>{const i=((c.currentTime-t0)*b.v*c.sampleRate)|0;let m=0;for(let k=i;k<i+900;k++)m+=Math.abs(ch[k]||0);onHlas('uroven',Math.min(1,m/900*8))},50);p.onended=()=>{clearInterval(tik);hraje=false;onHlas('konec',0)}}}},
 stop(){this.on=false;if(this.n)this.n.disconnect();if(this.p)try{this.p.stop()}catch(e){}if(this.s)this.s.getTracks().forEach(t=>t.stop());this.n=this.s=this.p=null}};
// ---------- minihry ----------
function hraj(k){if(P().energie<12){tvar('half','wide',1.2);Zvuk.ziv();return}uloz();mic=null;rezim='hra';$('#hud').hidden=$('#panel').hidden=true;$('#hraHud').hidden=false;$('#skore b').textContent=0;$('#cas').style.visibility=k=='chytani'||k=='bubliny'?'visible':'hidden';rozmer();cast=[];pena=[];hra=HRY[k]()}
function konecHry(body,zpet){hra=null;M.x=0;$('#pexeso').hidden=$('#sbor').hidden=$('#hraHud').hidden=true;const doma=()=>{$('#vysledek').hidden=true;$('#hud').hidden=$('#panel').hidden=false;rezim='doma';jdi('zahrada')};if(zpet)return doma();pricti('radost',20);pricti('energie',-8);pricti('jidlo',-4);const v=$('#vysledek');v.innerHTML=`<div class="okno"><h2>Výborně!</h2><img src="${IMG}k/${S.z}.webp" alt="" style="width:52%;border-radius:30px"><div class="zisk"><img src="${V('hvezda')}" alt="">+${body}</div><button class="tlac">Dál</button></div>`;v.hidden=false;hvezdy(body);Zvuk.fanfara();v.querySelector('button').onclick=()=>{Zvuk.klik();doma()}}
$('#bKonec').onclick=()=>{Zvuk.klik();clearTimeout(sborT);konecHry(0,true)};let sborT=0;
const HRY={
 chytani(){const J=JIDLA,o={cas:45,t:0,p:[],b:0,cil:W/2,krok(dt){o.cas-=dt;$('#cas i').style.width=o.cas/45*100+'%';if(o.cas<=0)return konecHry(Math.max(1,Math.round(o.b/4)));o.t-=dt;if(o.t<0){o.t=nah(.55,.95);const u=Math.random();o.p.push({x:nah(40,W-40),y:-40,v:nah(.22,.34)*H,k:u<.14?'hvezda':vyb(J),r:Math.min(W,H)*.075,o:nah(0,6)})}
   const c=omez(o.cil,50,W-50)-W/2,d=c-M.x;M.x+=d*Math.min(1,dt*9);M.vlna=omez(-d*.05,-14,14);const u=bod('mouth');let bl=false;
   o.p=o.p.filter(f=>{f.y+=f.v*dt;f.o+=dt;if(Math.abs(f.x-u.x)<W*.16+30&&f.y>u.y-H*.16)bl=true;if(Math.abs(f.x-u.x)<A.m.unit*geo().s*.75&&Math.abs(f.y-u.y)<f.r*1.3){const n=f.k=='hvezda'?3:1;o.b+=n;$('#skore b').textContent=o.b;f.k=='hvezda'?Zvuk.hvezda():Zvuk.bublina();castice(n,f.x,f.y,n>1?'hvezda':'srdce');tvar('happy','chew',.25);return false}return f.y<H+60});if(bl&&T>M.pustDo)tvar(null,'wide',.12)},
   kresli(){pozadi('zahrada');kresliZvire();for(const f of o.p){g.save();g.translate(f.x,f.y);g.rotate(Math.sin(f.o*2)*.3);const i=vec[f.k];if(i)g.drawImage(i,-f.r,-f.r,f.r*2,f.r*2);g.restore()}},dotyk(x){o.cil=x}};return o},
 bubliny(){const o={cas:40,t:0,p:[],b:0,krok(dt){o.cas-=dt;$('#cas i').style.width=o.cas/40*100+'%';if(o.cas<=0)return konecHry(Math.max(1,Math.round(o.b/5)));o.t-=dt;if(o.t<0){o.t=nah(.3,.65);const r=Math.min(W,H)*nah(.075,.13);o.p.push({x:nah(r,W-r),y:H+r,r,v:nah(.11,.2)*H,f:nah(0,6),k:Math.random()<.16?'hvezda':Math.random()<.6?vyb(JIDLA):null})}for(const b of o.p){b.y-=b.v*dt;b.x+=Math.sin(T*2+b.f)*24*dt}o.p=o.p.filter(b=>b.y>-b.r)},
   kresli(){pozadi('koupelna');for(const b of o.p){const s=1+Math.sin(T*4+b.f)*.03;if(b.k&&vec[b.k])g.drawImage(vec[b.k],b.x-b.r*.6,b.y-b.r*.6,b.r*1.2,b.r*1.2);g.fillStyle='rgba(160,220,250,.28)';g.beginPath();g.arc(b.x,b.y,b.r*s*.96,0,7);g.fill();g.strokeStyle='rgba(70,160,215,.75)';g.lineWidth=3;g.stroke();g.fillStyle='rgba(255,255,255,.9)';g.beginPath();g.ellipse(b.x-b.r*.4,b.y-b.r*.45,b.r*.2,b.r*.11,-.7,0,7);g.fill()}},
   dotyk(x,y,d){for(let i=o.p.length-1;i>=0;i--){const b=o.p[i];if(Math.hypot(x-b.x,y-b.y)<b.r*1.12){o.p.splice(i,1);o.b+=b.k=='hvezda'?3:1;$('#skore b').textContent=o.b;b.k=='hvezda'?Zvuk.hvezda():Zvuk.bublina();castice(3,b.x,b.y,b.k||'bublina',{r:15});break}}}};return o},
 pexeso(){const el=$('#pexeso'),k=[...Object.keys(ZV),...Object.keys(ZV)].sort(()=>Math.random()-.5);el.innerHTML=k.map(z=>`<button data-z="${z}"><img src="${IMG}k/${z}.webp" alt=""></button>`).join('');el.hidden=false;let a=null,zam=false,n=0,tahu=0;
  el.onclick=e=>{const b=e.target.closest('button');if(!b||zam||b.classList.contains('lic'))return;b.classList.add('lic');Zvuk.klik();if(!a){a=b;return}tahu++;if(a.dataset.z==b.dataset.z){a.classList.add('hot');b.classList.add('hot');Zvuk[b.dataset.z]();a=null;$('#skore b').textContent=++n;if(n==6){zam=true;setTimeout(()=>hra&&konecHry(tahu<10?8:tahu<15?6:4),1100)}}else{zam=true;const c=a;a=null;setTimeout(()=>{c.classList.remove('lic');b.classList.remove('lic');zam=false},850)}};return{}},
 sbor(){const el=$('#sbor'),z=['dracek','pes','kocka','kralik'];el.innerHTML=z.map(k=>`<button data-k="${k}" style="background:${ZV[k].b}"><img src="${IMG}k/${k}.webp" alt="${ZV[k].j}"></button>`).join('');el.hidden=false;const r=[];let i=0,hraje=true,n=0,chyb=0;const b=[...el.children];
  const zazni=q=>{b[q].classList.add('zni');Zvuk.ton(ZV[z[q]].nota);setTimeout(()=>b[q].classList.remove('zni'),330)};
  const prehraj=()=>{hraje=true;let j=0;const dal=()=>{if(!hra)return;if(j<r.length){zazni(r[j++]);sborT=setTimeout(dal,560)}else{hraje=false;i=0}};sborT=setTimeout(dal,750)};
  const kolo=()=>{r.push(Math.random()*4|0);prehraj()};
  el.onpointerdown=e=>{const x=e.target.closest('button');if(!x||hraje)return;const q=b.indexOf(x);zazni(q);if(q==r[i]){if(++i==r.length){$('#skore b').textContent=++n;hraje=true;if(n>=8)sborT=setTimeout(()=>hra&&konecHry(10),800);else sborT=setTimeout(kolo,500)}}else{hraje=true;Zvuk.spatne();if(++chyb>=3)sborT=setTimeout(()=>hra&&konecHry(Math.max(1,n)),700);else sborT=setTimeout(prehraj,600)}};kolo();return{}}};
// ---------- výběr, rodiče, limit ----------
$('#seznam').innerHTML=Object.entries(ZV).map(([k,z])=>`<button class="karta" data-k="${k}" style="--b:${z.b}"><img src="${IMG}k/${k}.webp" alt=""><b>${z.j}</b></button>`).join('');
$('#seznam').onclick=async e=>{const b=e.target.closest('button');if(!b)return;Zvuk.probud();Zvuk[b.dataset.k]();await vyberZ(b.dataset.k)};
async function vyberZ(k){S.z=k;if(!S.st[k])S.st[k]={jidlo:55,cistota:70,energie:85,radost:60,t:Date.now(),spi:false};dozen();A=await nacti(k);pena=[];cast=[];M.x=0;$('#vyber').hidden=true;$('#hud').hidden=$('#panel').hidden=false;$('#hvezdy b').textContent=S.hv;rezim='doma';jdi(P().spi?'loznice':'obyvak');if(!P().spi){raduj(1.3);tvar('happy','open',1.3)}}
$('#bDomu').onclick=()=>{Zvuk.klik();Hlas.stop();uloz();rezim='vyber';$('#satnik').hidden=$('#hud').hidden=$('#panel').hidden=true;$('#vyber').hidden=false};
function overit(ok,zpet){const a=nah(6,10)|0,b=nah(3,10)|0,v=[a*b,a*b+a,a*b-b,a*b+1].sort(()=>Math.random()-.5),el=$('#rodic');el.innerHTML=`<h2>Jen pro dospělé</h2><h2>${a} × ${b} = ?</h2><div class="rada">${v.map(x=>`<button class="tlac b" data-v="${x}">${x}</button>`).join('')}</div><button class="tlac" data-v="zpet">Zpět</button>`;el.hidden=false;el.onclick=e=>{const x=e.target.dataset.v;if(!x)return;el.hidden=true;+x==a*b?ok():zpet&&zpet()}}
function rodice(){const el=$('#rodic'),L=[0,15,30,45,60,90];const kr=()=>{el.innerHTML=`<h2>Pro rodiče</h2><p>Hraní za den (dnes ${Math.round(S.dnes.s/60)} min)</p><div class="rada">${L.map(l=>`<button class="tlac b ${S.nast.limit==l?'vyb':''}" data-l="${l}">${l?l+' min':'Bez limitu'}</button>`).join('')}</div><div class="rada"><button class="tlac b ${S.nast.zvuk?'vyb':''}" data-n="zvuk">Zvuky ${S.nast.zvuk?'zapnuté':'vypnuté'}</button><button class="tlac b ${S.nast.mik?'vyb':''}" data-n="mik">Mluvení ${S.nast.mik?'zapnuté':'vypnuté'}</button></div><p>Bez reklam, bez nákupů, bez sledování. Apka nemá přístup k internetu. Hlas se nikam neukládá, po přehrání se hned zahodí.</p><button class="tlac cer" data-s="1">Smazat všechno a začít znovu</button><button class="tlac" data-z="1">Hotovo</button>`};kr();el.hidden=false;let jistota=false;
 el.onclick=e=>{const d=e.target.dataset;if(d.l!=null){S.nast.limit=+d.l;S.dnes.plus=0;kr()}if(d.n){S.nast[d.n]=!S.nast[d.n];Zvuk.zapni(S.nast.zvuk);kr()}if(d.z){uloz();el.hidden=true}if(d.s){if(!jistota){jistota=true;e.target.textContent='Opravdu smazat? Klepněte znovu';return}S=novy();localStorage.removeItem(KLIC);A=null;el.hidden=true}}}
$('#bRodic').onclick=()=>overit(rodice);
const den=()=>new Date().toLocaleDateString('sv');
function casomira(dt){if(S.dnes.d!=den())S.dnes={d:den(),s:0,plus:0};S.dnes.s+=dt;if(S.nast.limit&&S.dnes.s>S.nast.limit*60+S.dnes.plus&&$('#stop').hidden)zastav()}
function zastav(){Hlas.stop();if(rezim=='hra'){clearTimeout(sborT);konecHry(0,true)}uloz();rezim='vyber';$('#hud').hidden=$('#panel').hidden=$('#satnik').hidden=true;const el=$('#stop');el.innerHTML=`<img src="${IMG}k/${S.z}.webp" alt=""><h2>${ZV[S.z].j} už jde spinkat.<br>Zítra si zase pohrajeme!</h2><button class="tlac b">Rodič: přidat 15 minut</button>`;el.hidden=false;Zvuk.ukolebavka();el.querySelector('button').onclick=()=>overit(()=>{S.dnes.plus=S.dnes.s-S.nast.limit*60+900;el.hidden=true;vyberZ(S.z)})}
document.addEventListener('visibilitychange',()=>{if(document.hidden){Hlas.stop();uloz()}else if(A&&S.z&&rezim=='doma'){dozen();mery()}});
window.zpet=()=>{if(!$('#rodic').hidden){$('#rodic').hidden=true;return true}if(!$('#stop').hidden)return false;if(!$('#satnik').hidden){$('#satnik').hidden=true;$('#panel').hidden=false;rozmer();return true}if(rezim=='hra'){if(hra)$('#bKonec').click();else $('#vysledek button').click();return true}if(rezim=='doma'){$('#bDomu').click();return true}return false};
Zvuk.zapni(S.nast.zvuk);rozmer();requestAnimationFrame(krok);if(S.z&&S.st[S.z])vyberZ(S.z);else $('#vyber').hidden=false;
