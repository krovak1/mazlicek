'use strict';
// Živé pokoje: obrázek pozadí + samostatné kusy, na které se dá klepnout.
let pokoj='obyvak',OTEV=0,LAMPA=1,kyv={},lezi=0;
const bgc={};const bg=n=>{const k=(W/RH<.82?'p':'l')+'_'+n;if(!bgc[k]){bgc[k]={};obr('img/r/'+k+'.webp').then(i=>bgc[k]={i})}return bgc[k].i};
const RM={x:0,y:0,s:1,o:'p'};
function ramec(rez=RH){RM.o=W/RH<.82?'p':'l';const [w,h]=RM.o=='p'?[960,1920]:[1500,1125];RM.s=Math.max(W/w,rez/h);RM.x=(W-w*RM.s)/2;RM.y=rez-h*RM.s;return[w,h]}
function kusPozice(n){const m=POK[RM.o+'_'+n];return m&&{x:RM.x+m[0]*RM.s,y:RM.y+m[1]*RM.s,w:m[2]*RM.s,h:m[3]*RM.s}}
function kus(n,alfa=1){const r=kusPozice(n),i=r&&bg(n);if(!i)return;const k=kyv[n];g.globalAlpha=alfa;if(k){const a=Math.exp(-(T-k)*3.2);if(a<.02)delete kyv[n];g.save();g.translate(r.x+r.w/2,r.y+r.h);g.rotate(Math.sin((T-k)*16)*.13*a);const s=1+Math.sin((T-k)*13)*.10*a;g.scale(2-s,s);g.drawImage(i,-r.w/2,-r.h,r.w,r.h);g.restore()}else g.drawImage(i,r.x,r.y,r.w,r.h);g.globalAlpha=1}
function pozadi(n,o={}){const [w,h]=ramec(o.r||RH),i=bg(n)||bg(n.replace(/_(t\d|okno_\w+|lampa_0)$/,''));if(i)g.drawImage(i,RM.x,RM.y,w*RM.s,h*RM.s);else{g.fillStyle='#ffe6c2';g.fillRect(0,0,W,H)}if((o.r||RH)<H){g.fillStyle='#fffaf2';g.fillRect(0,o.r||RH,W,H)}}
const okno=()=>{const d=doba();return d=='den'?(zima()?'zima':null):d};
let vlocky=[];
function snih(dt){while(vlocky.length<70)vlocky.push({x:nah(0,W),y:nah(0,H),r:nah(1.6,4.6),f:nah(0,6)});g.fillStyle='rgba(255,255,255,.92)';g.beginPath();for(const v of vlocky){v.y+=(26+v.r*14)*dt;v.x+=Math.sin(T+v.f)*14*dt;if(v.y>RH+6){v.y=-6;v.x=nah(0,W)}g.moveTo(v.x+v.r,v.y);g.arc(v.x,v.y,v.r,0,7)}g.fill()}
function svetylka(y,pr){const N=Math.ceil(W/46);g.strokeStyle='#4a7a4f';g.lineWidth=3;g.beginPath();for(let i=0;i<=40;i++){const x=W*i/40,yy=y+pr*Math.sin(i/40*Math.PI*3)**2;i?g.lineTo(x,yy):g.moveTo(x,yy)}g.stroke();for(let i=0;i<=N;i++){const x=W*i/N,yy=y+pr*Math.sin(i/N*Math.PI*3)**2+9,z=.55+.45*Math.sin(T*3+i*2.1);g.globalAlpha=.25*z;g.fillStyle=KF[i%6];g.beginPath();g.arc(x,yy,15,0,7);g.fill();g.globalAlpha=.6+.4*z;g.beginPath();g.ellipse(x,yy,5.5,7.5,0,0,7);g.fill();g.globalAlpha=1}}
const motyl={x:.2,y:.4,cx:.7,cy:.35,t:0,sed:0};
function krokMotyla(dt){const m=motyl;if(m.sed>T){const n=bod('nos');m.x=n.x/W;m.y=(n.y-U()*.1)/RH;tvar('happy',null,.1);return}const dx=m.cx-m.x,dy=m.cy-m.y,d=Math.hypot(dx,dy);if(d<.04){m.cx=nah(.08,.92);m.cy=nah(.2,.62)}m.x+=dx/d*.16*dt;m.y+=dy/d*.13*dt+Math.sin(T*7)*.0012}
function kresliMotyla(){const m=motyl,v=Math.min(W,RH)*.125,k=.35+.65*Math.abs(Math.sin(T*(m.sed>T?4:13)));vecK('motyl',m.x*W,m.y*RH,v,Math.sin(T*3)*.2,k)}
// jablko padající ze stromu
let jab=null;
function dekorace(predni){const s=Math.min(W,RH*.8);for(const k in MISTA){const strom=k=='stromecek';if(strom?!vanoce():!(S.dek.includes(k)&&(S.hr[k]?.on??true)))continue;const [x0,y0,v]=MISTA[k],x=(S.hr[k]?.x??x0)*W,y=(S.hr[k]?.y??y0)*RH,pr=!strom&&y>RH*.80;if(!!predni!=pr)continue;const ky=kyv['d_'+k],a=ky?Math.exp(-(T-ky)*3):0;
  if(['medvidek','vlacek','stromecek'].includes(k)){g.fillStyle='rgba(60,40,50,.18)';g.beginPath();g.ellipse(x,y+v*s*.46,v*s*.36,v*s*.07,0,0,7);g.fill()}
  vecK(k,x+(k=='vlacek'&&a?Math.sin((T-ky)*6)*30*a:0),y-(a&&k!='vlacek'?Math.abs(Math.sin((T-ky)*10))*18*a:0)+(k=='balonky'?Math.sin(T*1.4)*5:0),v*s*(k=='girlanda'?1.6:1.15),a?Math.sin((T-ky)*14)*.16*a:k=='balonky'?Math.sin(T)*.04:0)}}
const mistoDek=(x,y)=>{const s=Math.min(W,RH*.8);let n=null;for(const k in MISTA){const strom=k=='stromecek';if(strom?!vanoce():!(S.dek.includes(k)&&(S.hr[k]?.on??true)))continue;const [x0,y0,v]=MISTA[k];if(Math.hypot(x-(S.hr[k]?.x??x0)*W,y-(S.hr[k]?.y??y0)*RH)<v*s*.5)n=k}return n};
function sero(po){const d=doba();if(pokoj=='zahrada'){if(d=='noc'){g.fillStyle=`rgba(24,24,84,${po?.16:.50})`;g.fillRect(0,0,W,RH);if(po)return;g.fillStyle='#fff6c8';for(let i=0;i<26;i++){g.globalAlpha=.5+.5*Math.sin(T*1.5+i);g.fillRect((i*97.3)%W,(i*53.7)%(RH*.42),2.6,2.6)}g.globalAlpha=1;vecK('mesic',W*.82,RH*.16,Math.min(W,RH)*.15)}else if(d=='vecer'){const q=g.createLinearGradient(0,0,0,RH*.6);q.addColorStop(0,po?'rgba(255,140,90,.10)':'rgba(255,122,92,.78)');q.addColorStop(.75,po?'rgba(255,170,90,.12)':'rgba(255,196,110,.55)');q.addColorStop(1,'rgba(255,170,90,.14)');g.fillStyle=q;g.fillRect(0,0,W,RH)}}
 else if(pokoj!='loznice'&&d!='den'&&po){const q=g.createRadialGradient(W/2,RH*.55,RH*.2,W/2,RH*.5,RH*.85);q.addColorStop(0,d=='noc'?'rgba(255,190,100,.05)':'rgba(255,170,90,.04)');q.addColorStop(1,d=='noc'?'rgba(34,24,84,.50)':'rgba(170,70,70,.22)');g.fillStyle=q;g.fillRect(0,0,W,RH)}}
// postel: zadní díl, zvířátko, peřina
function postelMiry(){const u=A.m.u*meritko()/VEK[vekZ()][1],w=Math.min(u*3.3,W*1.02);return{w,y:fy-w*.02}}
function kresliPostel(predni){const {w,y}=postelMiry(),x=W/2,dy=Math.sin(T*1.4)*w*.006*lezi;
 if(!predni){const i=vec.postel;if(i)g.drawImage(i,x-w*.60,y-w*1.06,w*1.2,w*1.2);const q=vec.polstar;if(q)g.drawImage(q,x-w*.44,y-w*.98,w*.88,w*.88)}
 else{const i=vec.perina;if(i)g.drawImage(i,x-w*.545,y-w*.565-dy-w*.02*lezi,w*1.09,w*1.09+dy)}}
function domaKresli(dt){const p=P(),spi=p.spi&&pokoj=='loznice',ok=okno();let n=pokoj;
 if(pokoj=='loznice')n=spi?'loznice_lampa_0':ok=='noc'?(LAMPA?'loznice':'loznice_lampa_0'):'loznice_okno_'+(ok||'den');
 if(pokoj=='obyvak'&&S.tap)n='obyvak_t'+S.tap;if(pokoj=='zahrada'&&zima())n='zahrada_zima';
 pozadi(n);
 if(pokoj=='kuchyn'){if(OTEV)kus('kuchyn_lednice_1');if(ok)kus('kuchyn_okno_'+ok);kus('kuchyn_miska');kus('kuchyn_kytka')}
 if(pokoj=='obyvak'){if(ok)kus('obyvak_okno_'+ok);kus('obyvak_koberec'+S.kob);kus('obyvak_radio');if(S.radio&&Math.random()<dt*1.6){const r=kusPozice('obyvak_radio');r&&cast.push({x:r.x+r.w/2,y:r.y,vx:nah(-20,20),vy:-50,r:nah(13,20),txt:vyb(['♪','♫']),t:0,z:1.8,g:-10,o:0})}kus('obyvak_kytka');if(vanoce())svetylka(Math.max(74,RH*.13),20);dekorace(false)}
 if(pokoj=='koupelna'){kus('koupelna_kytka');kus('koupelna_kachna')}
 if(pokoj=='zahrada'){if(zima()){const v=Math.min(W,RH)*.34;vecK('snehulak',W*(W<RH?.87:.80),fy-v*.62,v,kyv.snehulak?Math.sin((T-kyv.snehulak)*14)*.12*Math.exp(-(T-kyv.snehulak)*3):0)}else{krokMotyla(dt)}}
 if(pokoj=='zahrada')sero(false);
 // zvířátko
 lezi+=((spi?1:0)-lezi)*(1-Math.exp(-dt*5));const s=meritko();
 if(pokoj=='loznice'){kresliPostel(false);const {w,y}=postelMiry(),u=A.m.u*s,a=A.m.a,vy=(a.nohy[1]-a.krk[1])*s,ly=y-w*.50+vy;
  if(spi||lezi>.5){umisti(W/2,fy+(ly-fy)*lezi,s);kresliZvire({bezStinu:true});kresliPostel(true)}else{kresliPostel(true);umisti(W/2,fy+RH*.035+(ly-fy)*lezi,s);kresliZvire()}
 }else{umisti(W/2+M.x,fy,s);kresliZvire()}
 if(pokoj=='obyvak')dekorace(true);
 if(pokoj=='zahrada'){if(zima())snih(dt);else kresliMotyla();if(jab){jab.v+=1500*dt;jab.y+=jab.v*dt;if(jab.y>fy-14){jab.y=fy-14;if(jab.v>120){Zvuk.hraj('mic',{r:1.3});jab.v*=-.45}else jab.v=0}vecK('jablko',jab.x,jab.y,Math.min(W,RH)*.095,jab.y*.01)}}
 sero(true);
 if(spi){g.fillStyle=`rgba(22,18,66,${.30*lezi})`;g.fillRect(0,0,W,RH);p.energie=Math.min(100,p.energie+dt*1.5);if(Math.random()<dt*.8&&lezi>.9){const b=bod('temeno');cast.push({x:b.x+30,y:b.y+30,vx:18,vy:-45,r:nah(16,30),txt:'Z',t:0,z:2.4,g:0,o:0})}if(!domaKresli.ch||T>domaKresli.ch){domaKresli.ch=T+4.2;if(lezi>.9)Zvuk.hraj('chrap',{h:.7})}if(p.energie>=100)vzbud()}
}
// klepnutí na věci v pokoji; vrací true, když se něco stalo
function klepVec(x,y){const v=(n,r=.1)=>{const q=kusPozice(n);return q&&x>q.x-q.w*r&&x<q.x+q.w*(1+r)&&y>q.y-q.h*r&&y<q.y+q.h*(1+r)},ky=n=>kyv[n]=T;
 if(pokoj=='kuchyn'){if(v('kuchyn_miska')){ky('kuchyn_miska');Zvuk.hraj('pop1');return true}if(v('kuchyn_kytka',0)){ky('kuchyn_kytka');Zvuk.hraj('svist');return true}
  if(v('kuchyn_lednice_1',-.08)){OTEV=OTEV?0:1;Zvuk.hraj('dvirka',{r:OTEV?1:.85});if(OTEV){const r=kusPozice('kuchyn_lednice_1');castice(4,omez(r.x+r.w/2,40,W),r.y+r.h*.4,vyb(JIDLA),{r:20});M.ociDo=T+1.4;M.oci='left'}return true}}
 if(pokoj=='obyvak'){if(v('obyvak_radio',.25)){S.radio=!S.radio;ky('obyvak_radio');Zvuk.hraj('lampa');hudbaPokoje();if(S.radio)zahraj('tanec');return true}if(v('obyvak_kytka',0)){ky('obyvak_kytka');Zvuk.hraj('svist');return true}}
 if(pokoj=='koupelna'){if(v('koupelna_kachna',.5)){ky('koupelna_kachna');Zvuk.hraj('kachna');zahraj('prekvapeni');return true}if(v('koupelna_kytka',0)){ky('koupelna_kytka');Zvuk.hraj('svist');return true}}
 if(pokoj=='loznice'){const [w,h]=ramec(),lx=RM.o=='p'?.97:.846,ly=RM.o=='p'?.65:.58;if(Math.hypot(x-(RM.x+w*lx*RM.s),y-(RM.y+h*ly*RM.s))<w*RM.s*.09){lampaKlik();return true}}
 if(pokoj=='zahrada'){if(zima()){const q=Math.min(W,RH)*.34;if(Math.hypot(x-W*(W<RH?.87:.80),y-(fy-q*.62))<q*.45){kyv.snehulak=T;Zvuk.hraj('krok1',{r:.8});castice(8,x,y,'mracek',{r:9});return true}}
   else if(Math.hypot(x-motyl.x*W,y-motyl.y*RH)<50){motyl.sed=T+4;Zvuk.hraj('cink');return true}
  const [w,h]=ramec(),tx=RM.x+w*RM.s*(RM.o=='p'?.07:.2),ty=RM.y+h*RM.s*(RM.o=='p'?.38:.26);if(Math.hypot(x-tx,y-ty)<w*RM.s*(RM.o=='p'?.32:.17)){Zvuk.hraj('svist');if(zima()){castice(14,x,y,'mracek',{r:8,g:300});Zvuk.hraj('krok2')}else if(!jab){jab={x:omez(x,40,W-40),y,v:0};M.cil=omez(jab.x-W/2,-W*.28,W*.28);setTimeout(()=>{if(jab&&rezim=='doma'&&pokoj=='zahrada'){jab=null;nakrm('jablko');M.cil=0}else jab=null},1700)}return true}}
 const ow=pokoj!='zahrada'&&pokoj!='koupelna'&&kusPozice((pokoj=='loznice'?'obyvak':pokoj)+'_okno_noc');if(ow&&x>ow.x&&x<ow.x+ow.w&&y>ow.y&&y<ow.y+ow.h){if(doba()=='noc'){Zvuk.hraj('cink');castice(5,x,y,'hvezda',{r:14})}else{Zvuk.jeden('ptak',2);castice(1,x,y,'motyl',{r:20,g:-60})}M.ociDo=T+1;M.oci=x<W/2?'left':'right';return true}
 return false}
