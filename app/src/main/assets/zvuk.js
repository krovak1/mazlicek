// Všechny zvuky se počítají přímo v apce, žádné nahrávky.
const Zvuk=(()=>{let a,ven,zap=true;
 const ctx=()=>{if(!a){a=new(window.AudioContext||webkitAudioContext)();ven=a.createGain();ven.gain.value=.5;const k=a.createDynamicsCompressor();ven.connect(k);k.connect(a.destination)}if(a.state=='suspended')a.resume();return a};
 const ton=(f,d,o={})=>{if(!zap)return;const c=ctx(),t=c.currentTime+(o.za||0),s=c.createOscillator(),g=c.createGain();s.type=o.typ||'sine';s.frequency.setValueAtTime(f,t);(o.kam||[]).forEach(([q,x])=>s.frequency.exponentialRampToValueAtTime(q,t+x));
  const v=o.h||.3;g.gain.setValueAtTime(.0001,t);g.gain.exponentialRampToValueAtTime(v,t+(o.nab||.012));g.gain.exponentialRampToValueAtTime(.0001,t+d);let z=s;
  if(o.filtr){const fl=c.createBiquadFilter();fl.type='bandpass';fl.Q.value=o.q||3;fl.frequency.setValueAtTime(o.filtr[0],t);for(const [q,x] of o.filtr[1]||[])fl.frequency.linearRampToValueAtTime(q,t+x);s.connect(fl);z=fl}
  if(o.vib){const l=c.createOscillator(),lg=c.createGain();l.frequency.value=o.vib[0];lg.gain.value=o.vib[1];l.connect(lg);lg.connect(s.frequency);l.start(t);l.stop(t+d)}
  z.connect(g);g.connect(ven);s.start(t);s.stop(t+d+.05)};
 const sum=(d,f,o={})=>{if(!zap)return;const c=ctx(),t=c.currentTime+(o.za||0),n=c.createBufferSource(),b=c.createBuffer(1,Math.ceil(c.sampleRate*d),c.sampleRate),x=b.getChannelData(0);for(let i=0;i<x.length;i++)x[i]=Math.random()*2-1;n.buffer=b;const fl=c.createBiquadFilter(),g=c.createGain();fl.type=o.typ||'bandpass';fl.frequency.value=f;fl.Q.value=o.q||1;g.gain.setValueAtTime(o.h||.2,t);g.gain.exponentialRampToValueAtTime(.0001,t+d);n.connect(fl);fl.connect(g);g.connect(ven);n.start(t)};
 const Z={
  klik(){ton(620,.09,{kam:[[900,.06]],h:.18})},
  bublina(){ton(420+Math.random()*350,.13,{kam:[[1500,.1]],h:.22})},
  mnam(){for(let i=0;i<4;i++){sum(.09,900+i*80,{za:i*.2,h:.3});ton(190,.09,{za:i*.2,typ:'triangle',kam:[[120,.08]],h:.2})}},
  hvezda(){[1047,1319,1568].forEach((f,i)=>ton(f,.3,{za:i*.07,h:.16,typ:'triangle'}))},
  fanfara(){[523,659,784,1047,784,1047].forEach((f,i)=>ton(f,.34,{za:i*.13,h:.2,typ:'triangle'}))},
  smich(p=1){for(let i=0;i<5;i++)ton((620-i*28)*p,.12,{za:i*.12,typ:'sawtooth',kam:[[430*p,.1]],filtr:[1300*p],q:2,h:.4})},
  vrni(){for(let i=0;i<14;i++)ton(62,.07,{za:i*.07,typ:'sawtooth',filtr:[300],q:1,h:.35})},
  hop(){ton(240,.25,{kam:[[720,.2]],h:.22})},
  kych(){sum(.12,2200,{h:.12});sum(.28,3200,{za:.22,h:.35,q:.6})},
  ziv(){ton(330,1.1,{kam:[[520,.4],[200,1]],typ:'sawtooth',filtr:[700,[[1200,.4],[500,1]]],nab:.2,h:.35})},
  mydlo(){sum(.09,2600+Math.random()*900,{h:.07});if(Math.random()<.3)Z.bublina()},
  voda(){sum(.16,3400,{h:.10,q:.4})},
  spatne(){ton(260,.2,{typ:'triangle',kam:[[200,.18]],h:.2})},
  mic(){ton(180,.16,{kam:[[90,.14]],h:.4})},
  ukolebavka(){[[392,0],[392,.5],[466,1],[392,2],[392,2.5],[466,3],[392,4],[466,4.5],[622,5],[587,6],[523,7],[523,7.5],[466,8]].forEach(([f,t])=>ton(f*2,1.1,{za:t*.55,h:.12}))},
  ton(f){ton(f,.45,{typ:'triangle',h:.3});ton(f*2,.3,{h:.06})},
  pes(p=1){[0,.26].forEach(z=>{ton(330*p,.16,{za:z,typ:'sawtooth',kam:[[520*p,.04],[190*p,.15]],filtr:[900,[[1500,.05],[600,.15]]],q:1.4,h:.8});sum(.07,1200,{za:z,h:.16})})},
  kocka(p=1){ton(520*p,.75,{typ:'sawtooth',kam:[[820*p,.22],[430*p,.7]],filtr:[900,[[2400,.25],[800,.7]]],q:3,nab:.06,h:.8,vib:[7,9]})},
  kralik(p=1){[0,.14,.28].forEach(z=>ton(1150*p,.09,{za:z,kam:[[1600*p,.07]],h:.16,typ:'triangle'}))},
  panda(p=1){[0,.2,.4].forEach((z,i)=>ton(760*p+i*70,.16,{za:z,kam:[[1080*p,.07],[700*p,.15]],h:.2,typ:'triangle'}))},
  krecek(p=1){[0,.1,.2,.36].forEach(z=>ton(1900*p,.07,{za:z,kam:[[2500*p,.05]],h:.11}))},
  dracek(p=1){ton(170*p,.8,{typ:'sawtooth',kam:[[260*p,.25],[130*p,.75]],filtr:[500,[[1100,.3],[400,.75]]],q:1.5,nab:.08,h:.8,vib:[24,16]});sum(.5,700,{za:.15,h:.10})}
 };
 return Object.assign(Z,{zapni(v){zap=v},probud(){try{ctx()}catch(e){}},ctx})})();
