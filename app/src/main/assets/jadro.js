'use strict';
// ---------- pomůcky ----------
const $=q=>document.querySelector(q),V=n=>'img/vec/'+n+'.webp',omez=(x,a,b)=>Math.max(a,Math.min(b,x)),nah=(a,b)=>a+Math.random()*(b-a),vyb=a=>a[Math.random()*a.length|0],mich=a=>{for(let i=a.length-1;i>0;i--){const j=Math.random()*(i+1)|0;[a[i],a[j]]=[a[j],a[i]]}return a};
const ZV={
 pes:{j:'Bertík',ma:['kost','syr'],b:'#a9d98a',hlas:1.35,hra:'kosti',ic:'kost'},
 kocka:{f:1,j:'Micka',ma:['ryba','mleko'],b:'#f7a9c0',hlas:1.7,hra:'mysky',ic:'mys'},
 kralik:{j:'Ušák',ma:['mrkev','jahoda'],b:'#f8d873',hlas:1.85,hra:'prekazky',ic:'spalek'},
 panda:{f:1,j:'Rézka',ma:['bambus','jablko'],b:'#8fd3c8',hlas:1.5,hra:'lezeni',ic:'bambus'},
 krecek:{f:1,j:'Křupka',ma:['seminko','susenka'],b:'#9ccbf0',hlas:2,hra:'bludiste',ic:'domek'},
 dracek:{j:'Fíček',ma:['chilli','meloun'],b:'#b9a6ee',hlas:.72,hra:'let',ic:'mracek'}};
const JIDLA=['kost','ryba','mrkev','bambus','seminko','chilli','jablko','banan','meloun','jahoda','mleko','syr','susenka'];
const OBL={masle:['h',0],narozeninova:['h',10],kulate:['o',10],motylek:['k',15],ksiltovka:['h',15],sluchatka:['h',20],venecek:['h',20],bryle:['o',20],kulich:['h',25],kovboj:['h',30],kouzelnik:['h',35],koruna:['h',50],santa:['h',0]};
const DEK={tapeta0:['t',0,'#cfe8d8'],tapeta1:['t',10,'#ffc9d8'],tapeta2:['t',10,'#c2daf7'],tapeta3:['t',15,'#ffe4a6'],koberec0:['r',0,'#ff9d8a'],koberec1:['r',10,'#7d9bf2'],koberec2:['r',10,'#63bf8f'],koberec3:['r',15,'#b58cf0'],obrazek:['v',10],medvidek:['v',15],balonky:['v',15],girlanda:['v',20],vlacek:['v',20],akvarium:['v',30]};
const MISTA={obrazek:[.2,.3,.17],girlanda:[.5,.1,.5],medvidek:[.33,.93,.19],vlacek:[.86,.9,.2],balonky:[.88,.42,.24],akvarium:[.15,.6,.2],stromecek:[.87,.74,.4]};
const POT={jidlo:['jablko','#ff8f6b',10],cistota:['mydlo','#4aa8e0',6],energie:['mesic','#f5b93a',8],radost:['srdce','#ff6f91',9]};
const POKOJE={kuchyn:'jablko',koupelna:'vana',obyvak:'pohovka',loznice:'mesic',zahrada:'slunecnice',hry:'ovladac'};
const PLODY={mrkev:['mrkev',3],jahoda:['jahoda',4],seminko:['seminko',5],chilli:['chilli',3]};
const VEK=[[0,.80,1.17],[45,.91,1.07],[160,1,1]]; // body péče, velikost, hlava
// ---------- uložený stav ----------
const KLIC='mazlicek1';let S;
const novy=()=>({z:null,hv:5,obl:['masle'],na:{},st:{},nast:{limit:0,zvuk:true,hudba:true,mik:true},dnes:{d:'',s:0,plus:0},dek:['tapeta0','koberec0'],tap:0,kob:0,hr:{},zah:[null,null,null],skl:{},darek:'',radio:false,vid:{},lv:{}});
const nacist=o=>{const n=novy(),r=Object.assign(n,o);r.nast=Object.assign(novy().nast,o.nast||{});return r};
try{S=nacist(JSON.parse(localStorage.getItem(KLIC)||'{}'))}catch(e){S=novy()}
const uloz=()=>{if(S.z&&S.st[S.z])S.st[S.z].t=Date.now();try{localStorage.setItem(KLIC,JSON.stringify(S))}catch(e){}};
const P=()=>S.st[S.z];
const den=()=>new Date().toLocaleDateString('sv');
function dozen(){const p=P(),h=omez((Date.now()-p.t)/36e5,0,72);for(const k in POT)if(!(p.spi&&k=='energie'))p[k]=Math.max(Math.min(p[k],20),p[k]-POT[k][2]*h);if(p.spi){p.energie=Math.min(100,p.energie+h*400);if(p.energie>=100)p.spi=false}p.t=Date.now()}
// ---------- čas a roční období ----------
let CAS=null; // pro zkoušení: {h:20,m:11,d:24}
const ted=()=>{const d=new Date();return CAS?{h:CAS.h,m:CAS.m,d:CAS.d}:{h:d.getHours()+d.getMinutes()/60,m:d.getMonth(),d:d.getDate()}};
const zima=()=>[11,0,1].includes(ted().m),vanoce=()=>{const t=ted();return t.m==11||(t.m==0&&t.d<=6)};
const doba=()=>{const {h}=ted(),z=zima(),v=z?16:18.5,n=z?17.5:20.5;return h<6.5||h>=n?'noc':h>=v||h<(z?7.8:7)?'vecer':'den'};
// ---------- obrázky ----------
const cache={};const obr=u=>cache[u]||(cache[u]=new Promise(r=>{const i=new Image();i.onload=()=>r(i);i.onerror=()=>r(null);i.src=u}));
const vec={};const VSE=[...JIDLA,...Object.keys(OBL),...Object.keys(MISTA),'mydlo','sprcha','micek','srdce','hvezda','bublina','mesic','kartacek','konev','sazenicka','kerik','slunecnice','zahon','mys','klubicko','kopecek','dira','spalek','mracek','motyl','snehulak','darek','postel','perina','ruka','domek','polstar'];
const obrazkyHotove=Promise.all(VSE.map(n=>obr(V(n)).then(i=>vec[n]=i)));
// ---------- plátno ----------
const cv=$('#c'),g=cv.getContext('2d');let W=0,H=0,D=1,RH=0,fy=0,T=0;
function rozmer(){D=Math.min(devicePixelRatio||1,2);W=innerWidth;H=innerHeight;cv.width=W*D;cv.height=H*D;const dole=['#panel','#satnik'].map($).find(e=>!e.hidden);RH=H-(dole?dole.offsetHeight-26:0);fy=RH*.915}
addEventListener('resize',rozmer);
function vecK(n,x,y,v,o=0,sx=1){const i=vec[n];if(!i)return;g.save();g.translate(x,y);if(o)g.rotate(o);const h=v,w=v*i.width/i.height;g.drawImage(i,-w/2*sx,-h/2,w*sx,h);g.restore()}
// ---------- částice ----------
let cast=[];
function castice(n,x,y,k,o={}){for(let i=0;i<n;i++)cast.push({x:x+nah(-30,30),y:y+nah(-20,20),vx:nah(-60,60)*(o.v||1),vy:nah(-150,-60)*(o.v||1),r:nah(.6,1.2)*(o.r||26),k,t:0,z:nah(1,1.7),g:o.g??60,o:nah(-1,1)})}
const KF=['#ff6b6b','#ffd23f','#4cc3a5','#4aa8e0','#b58cf0','#ff8fb3'];
function konfety(n=70){for(let i=0;i<n;i++)cast.push({x:nah(0,W),y:nah(-H*.3,0),vx:nah(-40,40),vy:nah(60,200),r:nah(5,10),b:vyb(KF),t:0,z:nah(2,3.4),g:90,o:nah(0,6)});Zvuk.hraj('konfety')}
function kresliCastice(dt){for(const c of cast){c.t+=dt;c.x+=c.vx*dt;c.y+=c.vy*dt;c.vy+=c.g*dt}cast=cast.filter(c=>c.t<c.z);
 for(const c of cast){g.globalAlpha=omez((c.z-c.t)*2,0,1);if(c.txt){g.fillStyle='#fff6d8';g.font=`${c.r*1.4}px P,sans-serif`;g.fillText(c.txt,c.x,c.y)}else if(c.b){g.save();g.translate(c.x,c.y);g.rotate(c.o+c.t*4);g.fillStyle=c.b;g.fillRect(-c.r,-c.r*.5*Math.abs(Math.cos(c.t*5+c.o)),c.r*2,c.r*Math.abs(Math.cos(c.t*5+c.o))+1);g.restore()}else{const i=vec[c.k];if(i)g.drawImage(i,c.x-c.r,c.y-c.r,c.r*2,c.r*2)}g.globalAlpha=1}}
