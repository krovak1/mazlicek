'use strict';
// Přehrávání přibalených nahrávek (ZVUKY = base64). Nic se nestahuje.
const Zvuk=(()=>{let a,ven,hud,zap=true,hzap=true,buf={},cek={},smy={},hr=null,tise=false;
 const ctx=()=>{if(!a){a=new(window.AudioContext||webkitAudioContext)({latencyHint:'interactive'});ven=a.createGain();ven.gain.value=.95;const k=a.createDynamicsCompressor();k.threshold.value=-10;ven.connect(k);k.connect(a.destination);hud=a.createGain();hud.gain.value=.38;hud.connect(a.destination)}return a};
 const nacti=n=>buf[n]?Promise.resolve(buf[n]):cek[n]||(cek[n]=new Promise(r=>{const s=ZVUKY[n];if(!s)return r(null);const b=atob(s),u=new Uint8Array(b.length);for(let i=0;i<b.length;i++)u[i]=b.charCodeAt(i);ctx().decodeAudioData(u.buffer,x=>{buf[n]=x;r(x)},()=>r(null))}));
 const pust=(b,o,kam)=>{const s=a.createBufferSource(),g=a.createGain();s.buffer=b;s.playbackRate.value=o.r||1;g.gain.value=o.h??1;s.loop=!!o.l;s.connect(g);g.connect(kam);s.start(a.currentTime+(o.za||0));return{s,g}};
 const Z={
  hraj(n,o={}){if(!zap||!a||a.state!='running'&&a.state!='suspended')return;nacti(n).then(b=>b&&zap&&pust(b,o,ven))},
  jeden(z,k,o){const n=[...Array(k)].map((_,i)=>z+(i+1));Z.hraj(vyb(n),o)},
  zvire(z,r=1){Z.jeden(z,3,{r})},smich(r=1){Z.jeden('smich',3,{r})},
  smycka(n,on,h=1){if(!a)return;const m=smy[n];if(on&&zap){if(m){m.do=T+.25;return}const x=smy[n]={do:T+.25};nacti(n).then(b=>{if(b&&smy[n]==x)x.p=pust(b,{l:true,h},ven)})}else if(m&&!on)Z.konec(n)},
  konec(n){const m=smy[n];if(!m)return;delete smy[n];if(m.p){m.p.g.gain.setTargetAtTime(0,a.currentTime,.05);m.p.s.stop(a.currentTime+.3)}},
  tik(){for(const n in smy)if(T>smy[n].do)Z.konec(n)},
  hudba(n){if(hr&&hr.n==n)return;if(hr){const p=hr;hr=null;if(p.p){p.p.g.gain.setTargetAtTime(0,a.currentTime,.35);p.p.s.stop(a.currentTime+2)}}if(!n||!hzap||!a||tise)return hr=n?{n}:null;const x=hr={n};nacti(n).then(b=>{if(b&&hr==x&&hzap&&!tise){x.p=pust(b,{l:true,h:0},hud);x.p.g.gain.setTargetAtTime(1,a.currentTime,.5)}})},
  ticho(v){if(tise==v)return;tise=v;const n=hr&&hr.n;if(v){Z.hudba(null);hr=n?{n}:null}else{hr=null;Z.hudba(n)}},
  zapni(v){zap=v;if(!v)for(const n in smy)Z.konec(n)},zapniHudbu(v){hzap=v;const n=hr&&hr.n;Z.hudba(null);if(n){hr=null;Z.hudba(n)}},
  probud(){try{ctx();if(a.state=='suspended')a.resume();const n=hr&&!hr.p&&hr.n;if(n){hr=null;Z.hudba(n)}}catch(e){}},uspi(){if(a&&a.state=='running')a.suspend()},vzbud(){if(a&&a.state=='suspended')a.resume()},ctx,stav:()=>({hudba:hr&&hr.n,hraje:!!(hr&&hr.p),smycky:Object.keys(smy),buf:Object.keys(buf).length,stav:a&&a.state})};
 return Z})();
