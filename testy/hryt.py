import sys; from lib import hra
w,h,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; jen=sys.argv[4].split(',') if len(sys.argv)>4 else None
BOT={
'chytani':"const q=hra.p.filter(f=>f.y<bod('pusa').y+20).sort((a,b)=>b.y-a.y)[0];if(q)hra.dotyk(q.x,0,false)",
'bubliny':"if(F%14==0){const q=hra.p.find(b=>b.y<H-60);if(q)hra.dotyk(q.x,q.y,true)}",
'kosti':"if(F%50==0&&!hra.cekej){const n=hra.blizko();if(n)hra.dotyk(n.x,n.y,true)}",
'mysky':"if(F%12==0){const i=hra.p.findIndex(q=>q.od&&T>q.od+.3&&T<q.do-.1&&!q.hit);if(i>=0){const m=hra.mr(i);hra.dotyk(m.x,m.y-m.w*.25,true)}}",
'prekazky':"const q=hra.p.find(q=>q.k=='spalek'&&!q.ok&&q.x>W*.3&&q.x-W*.3<hra.v*.22+Math.min(W,H)*.06);if(q)hra.dotyk(0,0,true)",
'lezeni':"const py=H*.62;let best=0,bs=-9;for(let d=0;d<3;d++){let s=-Math.abs(d-hra.d)*.1;for(const q of hra.p)if(q.d==d&&q.y<py+10&&q.y>py-H*.35)s+=q.k=='spalek'?-5:1;if(s>bs){bs=s;best=d}}hra.dotyk(hra.lx(best),0,true)",
'bludiste':"if(F%6==0&&!hra.cek&&!hra.cesta.length){const od={[hra.c]:-1},fr=[hra.c],w=hra.w;let cil=w*hra.h-1;let blz=null;while(fr.length){const n=fr.shift();if(hra.sem.has(n)&&blz==null)blz=n;const X=n%w,Y=n/w|0;[[0,-1],[1,0],[0,1],[-1,0]].forEach(([p,q],i)=>{const m=(Y+q)*w+X+p;if(!hra.z[n][i]&&!(m in od)){od[m]=n;fr.push(m)}})}let n=blz??cil;while(od[n]!=hra.c&&od[n]!=-1)n=od[n];const m=hra.mr();hra.dotyk(m.x0+(n%w+.5)*m.c,m.y0+((n/w|0)+.5)*m.c)}",
'let':"const q=hra.p.filter(q=>q.x>W*.3&&q.x<W*.95).sort((a,b)=>a.x-b.x)[0];let c=q?(q.k=='mracek'?(q.y>.5?q.y-.28:q.y+.28):q.y):.5;hra.nah=hra.y+hra.v*.25>c",
}
for cas in(['{h:12,m:5,d:5}']):
  with hra(w,h,cas) as g:
    e=g.evaluate
    for z,ks in(('pes',['kosti','chytani','bubliny','pexeso','sbor']),('kocka',['mysky']),('kralik',['prekazky']),('panda',['lezeni']),('krecek',['bludiste']),('dracek',['let'])):
        ks=[k for k in ks if not jen or k in jen]
        if not ks: continue
        e("S.darek=den();0"); g.click(f'.karta[data-k={z}]'); g.wait_for_function("rezim=='doma'&&A&&A.z=='%s'"%z); g.wait_for_timeout(500)
        for k in ks:
            e("P().energie=90"); g.click('#nav [data-k=hry]'); g.wait_for_timeout(250); g.click(f'#herna [data-k={k}]'); g.wait_for_timeout(1500); g.screenshot(path=f'{out}_{k}_0.png')
            if k in BOT:
                e("window._raf=window._raf||requestAnimationFrame;window.requestAnimationFrame=()=>0;window.F=0;0")
                res=e("""async([bot])=>{const f=new Function(bot);let lim=0,shot=0;while(hra&&lim++<9000){F++;f();if(!hra)break;krok(minule+16);if(lim%25==0)await new Promise(r=>setTimeout(r,0));if(hra&&(!window.STOP||lim==window.STOP)){}if(lim==1000){return'pul'}}return 'konec '+lim}""",[BOT[k]])
                if res=='pul':
                    g.screenshot(path=f'{out}_{k}_1.png'); res=e("async([bot])=>{const f=new Function(bot);let lim=0;while(hra&&lim++<60000){F++;f();if(!hra)break;krok(minule+16);if(lim%10==0)await new Promise(r=>setTimeout(r,1));}return 'konec '+lim}",[BOT[k]])
                e("window.requestAnimationFrame=_raf;requestAnimationFrame(t=>{minule=t;krok(t)});0")
            elif k=='pexeso':
                for zz in e("[...new Set([...document.querySelectorAll('#pexeso button')].map(b=>b.dataset.z))]"):
                    for b in g.query_selector_all(f'#pexeso button[data-z={zz}]'): b.click()
                    g.wait_for_timeout(100)
                g.screenshot(path=f'{out}_{k}_1.png'); res='konec'
            else:
                e("window.Z0=[];const o=Zvuk.hraj;Zvuk.hraj=(n,q)=>{if(/^ton/.test(n)&&!window.MY)Z0.push(+n[3]-1);o(n,q)};0")
                g.click('#bKonec'); g.wait_for_timeout(200); g.click(f'#herna [data-k={k}]')
                for kolo in range(1,9):
                    try: g.wait_for_function(f"Z0.length>={kolo}||!hra",timeout=12000)
                    except Exception as x: break
                    if not e("!!hra"): break
                    g.wait_for_timeout(950); seq=e("window.MY=1,Z0.slice()"); 
                    if kolo==3: g.screenshot(path=f'{out}_{k}_1.png')
                    for q in seq: g.locator('#sbor button').nth(q).dispatch_event('pointerdown'); g.wait_for_timeout(120)
                    e("window.MY=0;Z0.length=0;0")
                g.wait_for_timeout(1200); res='konec'
            try: g.wait_for_function("!$('#vysledek').hidden",timeout=8000); sk=e("$('#skore b').textContent"); zi=e("$('#vysledek .zisk').textContent"); print('OK  ' if not g.chyby else 'VADA',k,res,'body',sk,'hvezdy',zi,'uroven',e(f"S.lv['{k}']||0"))
            except Exception as x: print('VADA',k,'neskoncila',res); g.screenshot(path=f'{out}_{k}_X.png'); 
            g.wait_for_timeout(300); g.click('#vysledek .tlac'); g.wait_for_timeout(250); g.click('#herna .zpt')
        e("if(!$('#vysledek').hidden)$('#vysledek button').click();0"); g.click('#bDomu')
    print('chyby',g.chyby)
