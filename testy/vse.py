import sys; from lib import hra
w,h,z,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3],sys.argv[4]; cas=sys.argv[5] if len(sys.argv)>5 else '{h:12,m:5,d:5}'
n=[0]; chyba=[]
def ok(c,t): print(('OK   ' if c else 'VADA ')+t); (None if c else chyba.append(t))
with hra(w,h,cas) as g:
    def s(t): g.screenshot(path=f'{out}_{n[0]:02d}_{t}.png'); n[0]+=1
    e=g.evaluate; B=lambda k:e(f"(()=>{{const b=bod('{k}');return[b.x,b.y]}})()"); W8=g.wait_for_timeout
    nav=lambda k:(g.click(f'#nav [data-k={k}]'),W8(900))
    s('vyber'); g.click(f'.karta[data-k={z}]'); g.wait_for_function("rezim=='doma'&&A"); W8(2000); s('obyvak_ruka')
    ok(e("Zvuk.stav().stav")=='running','zvuk běží'); ok(e("Zvuk.stav().hudba")is not None and e("Zvuk.stav().hraje"),'hudba hraje')
    g.wait_for_function("!!dar",timeout=9000); W8(1200); s('darek'); hv=e("S.hv")
    for _ in range(3): x,y=e("[dar.x,dar.y]"); g.mouse.click(x,y); W8(350)
    W8(900); s('darek_otevren'); g.click('#vysledek .tlac'); ok(e("S.hv")>hv and e("S.darek==den()"),'denní dárek dá hvězdičky'); W8(300)
    # mazlení
    r=e("P().radost"); x,y=B('nos'); g.mouse.click(x,y-60*(h/800)); W8(250); g.mouse.click(*B('bricho')); W8(350); s('smich'); ok(e("M.klip")=='smich','lechtání spustí smích'); ok(e("P().radost")>r,'mazlení zvedá radost')
    W8(1600); x,y=B('nos'); g.mouse.click(x,y); W8(100); ok(e("M.klip")=='kych','nos = kýchnutí'); W8(1300)
    g.mouse.click(e("Q.x"),e("Q.y")-5); W8(380); ok(e("M.p.y")>.2,'nožky = skok'); W8(900)
    # rádio
    x=e("(()=>{const r=kusPozice('obyvak_radio');return r?[Math.min(r.x+r.w/2,W-8),r.y+r.h/2]:null})()")
    if x: g.mouse.click(*x); W8(1100); s('radio_tanec'); ok(e("S.radio&&Zvuk.stav().hudba=='h_hry'"),'rádio pustí hudbu a tanec'); g.mouse.click(*x); W8(300)
    # šatník
    e("S.hv=500"); g.click('#tac [data-i=rameno]'); W8(300)
    for k in('kovboj','bryle','motylek'): g.click(f'.obl[data-k={k}]'); W8(150)
    W8(1500); s('satnik'); ok(e("JSON.stringify(S.na[S.z])")==e("JSON.stringify({h:'kovboj',o:'bryle',k:'motylek'})"),'oblečení drží'); g.click('#satnik .kul')
    g.click('#tac [data-i=obrazek]'); W8(200)
    for k in('tapeta1','koberec1','obrazek','medvidek','balonky','girlanda','vlacek','akvarium'): g.click(f'.obl[data-k={k}]'); W8(120)
    W8(1500); s('pokojicek'); g.click('#satnik .kul'); W8(200); ok(e("S.tap==1&&S.kob==1"),'tapeta a koberec')
    # přesun medvídka
    x,y=e("[(S.hr.medvidek.x)*W,(S.hr.medvidek.y)*RH]"); g.mouse.move(x,y); g.mouse.down(); g.mouse.move(x+70,y+6,steps=6); g.mouse.up(); ok(e("S.hr.medvidek.x*W")>x+40,'hračku jde přesunout')
    # mluvení
    if e("S.nast.mik"):
        g.click('#bMik',force=True); g.wait_for_function("M.mluvi",timeout=9000); W8(250); s('mluvi'); ok(e("Zvuk.stav().hraje")==False,'při mluvení je hudba ztichlá'); g.click('#bMik',force=True); W8(700); ok(e("!M.mluvi&&Zvuk.stav().hraje"),'po vypnutí se hudba vrátí')
    # kuchyň
    nav('kuchyn'); e("P().jidlo=30"); W8(1300); s('kuchyn')
    b=g.locator('#tac .vec').nth(3).bounding_box(); x,y=b['x']+b['width']/2,b['y']+b['height']/2; g.mouse.move(x,y); g.mouse.down(); g.mouse.move(x,y-60,steps=4); m=B('pusa'); g.mouse.move(m[0]+50,m[1]+50,steps=6); g.mouse.move(*m,steps=3); g.mouse.up(); W8(650); s('jidlo'); ok(e("M.klip")=='jez','jí z tlapky'); W8(1700); ok(e("P().jidlo")>40,'jídlo se přičte')
    g.locator('#tac .vec').nth(0).click(); W8(2200); ok(e("P().jidlo")>60,'klepnutím taky krmí')
    x=e("(()=>{const r=kusPozice('kuchyn_lednice_1');return r&&[Math.max(12,r.x+r.w*.6),r.y+r.h*.5]})()")
    if x: g.mouse.click(*x); W8(500); s('lednice'); ok(e("OTEV")==1,'lednička se otevře')
    b=g.locator('#tac .vec').nth(2).bounding_box(); sl=e("$('#tac').scrollLeft"); g.mouse.move(b['x']+30,b['y']+30); g.mouse.down(); g.mouse.move(b['x']-120,b['y']+32,steps=8); g.mouse.up(); ok(e("$('#tac').scrollLeft")>sl or e("$('#tac').scrollWidth<=$('#tac').clientWidth+1"),'lišta s jídlem se posouvá')
    # koupelna
    nav('koupelna'); e("P().cistota=10;S.na[S.z]={}"); W8(600); s('spina')
    def chyt(i): b=g.locator(f'#tac [data-i={i}]').bounding_box(); g.mouse.move(b['x']+b['width']/2,b['y']+b['height']/2); g.mouse.down()
    T,F,u=B('temeno'),e("[Q.x,Q.y]"),e("U()"); chyt('mydlo')
    for r in range(9):
        yy=T[1]+(F[1]-T[1])*(r+.5)/9; g.mouse.move(T[0]-u*.7,yy,steps=5); g.mouse.move(T[0]+u*.7,yy,steps=8)
    s('mydlo'); g.mouse.up(); ok(e("pena.length")>40,'mýdlo pění')
    chyt('sprcha')
    for r in range(26):
        yy=T[1]-20+(r%9)*(F[1]-T[1])/9; g.mouse.move(T[0]-u*.8+62,yy,steps=3); g.mouse.move(T[0]+u*.8+62,yy,steps=9)
        if r==3: s('sprcha')
        if e("pena.length")==0: break
    g.mouse.up(); W8(300); ok(e("pena.length")==0 and e("P().cistota")>70,f"sprcha smyje pěnu ({e('Math.round(P().cistota)')} %)")
    W8(2300); hv=e("S.hv"); e("P().zuby='';S.vid.koupelna=1;0"); chyt('kartacek')
    for r in range(40):
        m=B('pusa'); g.mouse.move(m[0]-35,m[1]+(r%3)*5,steps=4); g.mouse.move(m[0]+35,m[1]+(r%3)*5,steps=4)
        if r==6: s('zoubky')
        if e("cistZ")<0: break
    g.mouse.up(); W8(500); s('zoubky_hotovo'); ok(e("S.hv")>hv,'vyčištěné zoubky dají hvězdičky')
    x=e("(()=>{const r=kusPozice('koupelna_kachna');return r&&[Math.min(W-6,r.x+r.w/2),r.y+r.h/2]})()"); g.mouse.click(*x); W8(150); ok(e("!!kyv.koupelna_kachna"),'kachnička zapíská')
    # ložnice
    nav('loznice'); e("P().energie=18"); W8(900); s('loznice_unava'); g.click('#tac [data-i=lampa]'); W8(2600); s('spanek'); ok(e("P().spi&&Zvuk.stav().hudba=='h_spanek'"),'spí s ukolébavkou'); en=e("P().energie"); W8(900); ok(e("P().energie")>en,'spánek dobíjí'); e("P().energie=70"); g.click('#tac [data-i=lampa]'); W8(1200); s('probuzeni'); ok(not e("P().spi"),'lampa vzbudí'); W8(1600)
    # zahrada
    nav('zahrada'); W8(800); s('zahrada'); g.click('#tac [data-i=micek]'); W8(1500); s('micek'); W8(1500)
    g.click('#tac [data-i=konev]'); W8(700)
    for k in('mrkev','jahoda','seminko'): g.click(f'#tac [data-i={k}]'); W8(150)
    W8(500); s('zahonek'); g.locator('#tac [data-i=konev]').click(); W8(200); ok(e("S.zah.every(z=>z&&z.v)"),'zasadit a zalít'); e("S.zah[0].t-=1e6;0"); W8(200); ok(e("S.zah[0].f")==1,'rostlina povyroste'); e("S.zah.forEach((z,i)=>{z.f=i==2?2:3;z.v=0});0"); W8(400); s('uroda'); m=e("zahM(0)"); g.mouse.click(m[0],m[1]-40); W8(500); ok(e("S.skl.mrkev")==3 and e("S.zah[0]")is None,'sklizeň'); W8(500); g.click('#bKonec'); W8(500)
    # vyrůstání
    e("P().bod=44;P().vekD='';0"); W8(200); g.mouse.click(*B('bricho')); W8(150); e("pece(5)"); W8(1500); s('vyrostl'); ok(e("P().vek")==1,'zvířátko vyroste'); g.click('#vysledek .tlac'); W8(300)
    g.click('#nav [data-k=hry]'); W8(400); s('herna'); g.click('#herna .zpt'); W8(200); ok(e("rezim")=='doma','zpět z herny')
    # rodiče
    g.click('#bDomu'); W8(200); g.click('#bRodic'); W8(100); t=e("$('#rodic').querySelectorAll('h2')[1].textContent"); import re; a,b=map(int,re.findall(r'\d+',t)); g.click(f'#rodic [data-v="{a*b+1}"]'); W8(100); ok(e("$('#rodic').hidden"),'špatný výsledek nepustí dál'); g.click('#bRodic'); t=e("$('#rodic').querySelectorAll('h2')[1].textContent"); a,b=map(int,re.findall(r'\d+',t)); g.click(f'#rodic [data-v="{a*b}"]'); W8(200); s('rodice')
    g.click('#rodic [data-n=hudba]'); g.click('#rodic [data-l="15"]'); g.click('#rodic [data-z]'); ok(e("S.nast.limit==15&&!S.nast.hudba"),'nastavení pro rodiče'); g.click(f'.karta[data-k={z}]'); g.wait_for_function("rezim=='doma'"); W8(600); ok(not e("Zvuk.stav().hraje"),'vypnutá hudba nehraje'); e("S.dnes.s=901"); W8(400); s('limit'); ok(not e("$('#stop').hidden"),'denní limit hru ukončí')
    # uložení
    e("uloz()"); st=e("[S.hv,S.obl.length]"); g.reload(); g.wait_for_function("$('#nacita').hidden"); ok(e("[S.hv,S.obl.length]")==st,'postup se po restartu zachová')
    ok(not g.chyby,'žádná chyba v konzoli'); print('VAD:',len(chyba),chyba)
