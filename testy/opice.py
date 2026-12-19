import sys,random; from lib import hra
random.seed(int(sys.argv[3])); w,h=int(sys.argv[1]),int(sys.argv[2])
STARE='{"z":"pes","hv":7,"obl":["masle","koruna"],"na":{"pes":{"h":"koruna"}},"st":{"pes":{"jidlo":40,"cistota":30,"energie":60,"radost":50,"t":1797700000000,"spi":false}},"nast":{"limit":0,"zvuk":true,"mik":true},"dnes":{"d":"2026-12-18","s":100,"plus":0}}'
with hra(w,h,None,STARE) as g:
    e=g.evaluate; print('stary postup:',e("[S.z,S.hv,S.obl,S.dek,S.nast.hudba,rezim]"))
    rez={}
    for i in range(1500):
        r=random.random(); x,y=random.uniform(2,w-2),random.uniform(2,h-2)
        if r<.55: g.mouse.click(x,y)
        elif r<.75: g.mouse.move(x,y); g.mouse.down(); g.mouse.move(random.uniform(2,w-2),random.uniform(2,h-2),steps=5); g.mouse.up()
        elif r<.97:
            b=e("(()=>{const b=[...document.querySelectorAll('button')].filter(b=>{const r=b.getBoundingClientRect();if(!r.width||b.dataset.s||r.left<0||r.right>innerWidth||r.top<0||r.bottom>innerHeight)return 0;const t=document.elementFromPoint(r.left+r.width/2,r.top+r.height/2);return t&&b.contains(t)});if(!b.length)return null;const r=b[Math.random()*b.length|0].getBoundingClientRect();return[r.left+r.width/2,r.top+r.height/2]})()")
            if b: g.mouse.click(*b)
        elif r<.985: e("zpet()")
        else: e("if(hra&&hra.cas)hra.cas=.2;if(P())P().energie=80;S.hv+=20;0")
        rez[e("rezim+'/'+pokoj")]=rez.get(e("rezim+'/'+pokoj"),0)+1
        if g.chyby: print('PO KROKU',i,g.chyby[:2]); break
    z=e("(()=>{const p=P();return S.z?[p.jidlo,p.cistota,p.energie,p.radost].every(v=>v>=0&&v<=100)&&Number.isFinite(S.hv)&&S.hv>=0:true})()"); print('stavy v mezich:',z,'| mista:',len(rez),rez); print('chyb:',len(g.chyby))
