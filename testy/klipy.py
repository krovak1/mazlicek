import sys; sys.path.insert(0,'/home/claude/t'); from lib import hra
z=sys.argv[1]; from PIL import Image
K=sys.argv[2].split(',') if len(sys.argv)>2 else None
with hra(360,640,'{h:12,m:5,d:5}') as g:
    g.click(f'.karta[data-k={z}]'); g.wait_for_function("rezim=='doma'&&A"); g.evaluate("S.darek=den();S.vid={obyvak:1};NAP=null;0"); g.wait_for_timeout(700)
    ks=K or g.evaluate("Object.keys(KLIPY)"); rows=[]
    for k in ks:
        d=g.evaluate(f"KLIPY['{k}'][0]"); r=[]
        # ruční krokování
        g.evaluate(f"window._r=window._r||requestAnimationFrame;window.requestAnimationFrame=()=>0;M.klip=null;for(let i=0;i<40;i++)krok(minule+16);zahraj('{k}');M.zvyk=99;M.blik=9;0")
        n=int(d*1000/16); f=[int(n*q) for q in(.14,.34,.56,.8)]; last=0
        for x in f:
            g.evaluate(f"for(let i=0;i<{x-last};i++){{krok(minule+16);M.zvyk=99}}0"); last=x
            g.screenshot(path='/tmp/s.png',clip={'x':20,'y':120,'width':320,'height':400}); r.append(Image.open('/tmp/s.png').convert('RGB').resize((176,220)))
        rows.append((k,r))
    W=4*176; n=len(rows); cols=3; im=Image.new('RGB',(W*cols+20,((n+cols-1)//cols)*236),'white'); from PIL import ImageDraw; dr=ImageDraw.Draw(im)
    for i,(k,r) in enumerate(rows):
        X=(i%cols)*(W+8); Y=(i//cols)*236; dr.text((X+4,Y+1),k,fill='black'); [im.paste(a,(X+j*176,Y+14)) for j,a in enumerate(r)]
    im.save('/home/claude/t/klipy.png')
