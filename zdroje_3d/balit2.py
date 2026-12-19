from PIL import Image; import os,json,glob,base64
P='/home/claude/pet/'; A='/home/claude/v2/'; I=A+'img/'
for d in('z','vec','k','r'): os.makedirs(I+d,exist_ok=True)
D={};R={}
def nov(src,dst): return not os.path.exists(dst) or os.path.getmtime(dst)<os.path.getmtime(src)
for j in glob.glob(P+'d/*.json'): z=os.path.basename(j)[:-5]; D[z]=json.load(open(j))
for z in D:
    for k in list(D[z]['d'])+list(D[z]['p']):
        s=f'{P}d/{z}_{k}.png'; t=f'{I}z/{z}_{k}.webp'
        im=Image.open(s).convert('RGBA')
        if k in D[z]['d']:
            bb=im.getchannel('A').point(lambda v:255 if v>6 else 0).getbbox(); x,y=json.load(open(f'{P}d/{z}.json'))['d'][k]; D[z]['d'][k]=[x+bb[0],y+bb[1]]; im=im.crop(bb)
            if k=='telo':   # jemný stín pod hlavou
                px=im.load(); h=int(im.height*.30)
                for yy in range(h):
                    f=1-.34*(1-yy/h)**1.2
                    for xx in range(im.width): r,g,b,a=px[xx,yy]; px[xx,yy]=(int(r*f),int(g*f),int(b*f),a)
        if nov(s,t) or k=='telo': im.save(t,quality=90,method=4)
for s in glob.glob(P+'out/vec/*.png'):
    n=os.path.basename(s)[:-4]; t=f'{I}vec/{n}.webp'
    if nov(s,t): Image.open(s).convert('RGBA').save(t,quality=88)
for s in glob.glob(P+'r/*.png'):
    n=os.path.basename(s)[:-4]; t=f'{I}r/{n}.webp'
    if nov(s,t): im=Image.open(s); (im.convert('RGBA') if im.mode=='RGBA' and im.getchannel('A').getextrema()[0]<255 else im.convert('RGB')).save(t,quality=86,method=5)
for j in glob.glob(P+'r/*.json'):
    o=os.path.basename(j)[0]
    for k,v in json.load(open(j)).items(): R[o+'_'+k]=v
for f in glob.glob('/home/claude/mazlicek/app/src/main/assets/img/k/*.webp'): open(I+'k/'+os.path.basename(f),'wb').write(open(f,'rb').read())
z=json.load(open('/home/claude/zv/zdroje.json')); au=sorted({v[1] for v in z.values()})
aut='Zvuky: volné dílo (CC0) od autorů z Freesound: '+', '.join(au)+' a SFX Kit by Wyzowl. Nástroje v hudbě: zvuková banka FluidR3 GM (Frank Wen). Písmo Poppins (SIL OFL).'
open(A+'data.js','w').write('const DATA='+json.dumps(D,separators=(',',':'))+';\nconst POK='+json.dumps(R,separators=(',',':'))+';\nconst AUTORI='+json.dumps(aut,ensure_ascii=False)+';\n')
Z={os.path.basename(f)[:-4]:base64.b64encode(open(f,'rb').read()).decode() for f in sorted(glob.glob('/home/claude/zv/ogg/*.ogg'))}
open(A+'zvuky.js','w').write('const ZVUKY={\n'+',\n'.join(f'{k}:"{v}"' for k,v in Z.items())+'};\n')
