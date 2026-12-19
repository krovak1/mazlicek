import numpy as np,json,re,base64,subprocess,os,io
from scipy.io import wavfile
from scipy.signal import resample_poly,butter,sosfilt,fftconvolve
R=44100; meta=json.load(open('meta.json')); ZDR={}; OUT={}
def dec(path=None,data=None):
    p=subprocess.run(['ffmpeg','-v','error','-i',path or 'pipe:0','-f','f32le','-ac','1','-ar',str(R),'pipe:1'],input=data,capture_output=True); return np.frombuffer(p.stdout,'f4').astype(float).copy()
def esc(k,a,d,pre=.015,post=.06):
    f=next(f for f in meta if f.startswith(k+'-')); ZDR[meta[f][1]]=(meta[f][2],meta[f][4],meta[f][3]); x=dec('raw/'+f); i=max(0,int((a-pre)*R)); y=x[i:int((a+d+post)*R)].copy(); return fade(y,.006,post)
def sfx(n,):
    import glob; return dec(glob.glob(f'sfx/package/sounds/*/{n}.flac')[0])
def fade(y,a,b):
    n,m=int(a*R),int(b*R); n=min(n,len(y)//2);m=min(m,len(y)//2); y[:n]*=np.linspace(0,1,n); y[-m:]*=np.linspace(1,0,m)**1.5; return y
def pit(y,p):
    n=int(len(y)/p); return np.interp(np.arange(n)*p,np.arange(len(y)),sosfilt(butter(6,min(.95,.95/p),output='sos'),y) if p>1 else y)
def hp(y,f=110): return sosfilt(butter(3,f/(R/2),'high',output='sos'),y)
def lp(y,f): return sosfilt(butter(3,f/(R/2),output='sos'),y)
def cat(*a):
    out=[]; 
    for q in a: out.append(np.zeros(int(q*R)) if isinstance(q,(int,float)) else q)
    return np.concatenate(out)
def room(y,w=.10,t=.22):
    rng=np.random.default_rng(1); n=int(t*R); ir=rng.normal(size=n)*np.exp(-np.arange(n)/n*6); ir=lp(ir,5000); ir/=np.sqrt((ir**2).sum()); return np.concatenate([y,np.zeros(n-1)])+w*fftconvolve(y,ir)
def loop(y,x=.35):
    n=int(x*R); t=np.linspace(0,1,n); a=y[:-n].copy(); a[:n]=a[:n]*np.sqrt(t)+y[-n:]*np.sqrt(1-t); return a
def uloz(n,y,lev=.16,pk=.9,q=3):
    e=np.abs(y); act=y[e>e.max()*.05]; y=y*(lev/np.sqrt((act**2).mean()+1e-12)); m=np.abs(y).max(); y=np.tanh(y/pk*1.0)*pk if m>pk else y; wavfile.write('/tmp/o.wav',R,(np.clip(y,-1,1)*32000).astype('i2'))
    subprocess.run(['ffmpeg','-v','error','-y','-i','/tmp/o.wav','-c:a','libvorbis','-q:a',str(q),f'ogg/{n}.ogg'],check=True); OUT[n]=len(y)/R
os.makedirs('ogg',exist_ok=True)
# --- zvířátka
b=lambda i:esc('2-114587-A',*[(.35,.10),(.66,.11),(.98,.11),(1.57,.11)][i],post=.10)
uloz('pes1',room(hp(cat(b(1),.10,b(2)))),.2); uloz('pes2',room(hp(b(3))),.2); uloz('pes3',room(hp(cat(pit(b(0),1.1),.05,pit(b(1),1.18),.05,pit(b(2),1.1)))),.2)
k1=esc('5-214759-A',.03,.69); k2=esc('5-214759-B',.15,.56); k3=esc('5-256452-A',.01,.8); k4=esc('5-214759-B',2.45,.66)
uloz('kocka1',room(hp(pit(k1,1.12),200))); uloz('kocka2',room(hp(pit(k2,1.15),200))); uloz('kocka3',room(hp(pit(k3,1.1),200)))
m=lambda i:esc('5-9032-A',*[(.06,.12),(.81,.09),(2.14,.10)][i],post=.05)
uloz('kralik1',room(hp(cat(pit(m(0),1.7),.07,pit(m(1),1.95)),400)),.12); uloz('kralik2',room(hp(pit(m(2),1.8),400)),.12); uloz('kralik3',room(hp(cat(pit(m(1),2.1),.04,pit(m(1),2.3),.04,pit(m(0),1.9)),400)),.12)
uloz('panda1',room(hp(cat(pit(k2,2.0),.04,pit(k2,2.3)),300)),.14); uloz('panda2',room(hp(pit(k4,1.9),300)),.14); uloz('panda3',room(hp(cat(pit(k1,2.4),.02,pit(k1,2.1),.02,pit(k1,2.5)),300)),.14)
c=esc('2-122616-A',2.54,.26,post=.04); d=esc('3-181132-A',1.07,.2,post=.04)
uloz('krecek1',room(hp(cat(pit(d,1.25),.05,pit(d,1.4),.05,pit(d,1.3)),900)),.10); uloz('krecek2',room(hp(pit(d,1.5),900)),.10); uloz('krecek3',room(hp(cat(pit(c,1.15),.03,pit(d,1.5)),900)),.10)
fire=sfx('whoosh-medium-soft')
def mixa(a,b,off=0,g=1):
    n=max(len(a),len(b)+int(off*R)); o=np.zeros(n); o[:len(a)]+=a; i=int(off*R); o[i:i+len(b)]+=b*g; return o
nrm=lambda y:y/np.abs(y).max()
uloz('dracek1',room(mixa(nrm(pit(k3,.62)),nrm(fire),.25,.35),.14)); uloz('dracek2',room(nrm(pit(k2,.7)),.14)); uloz('dracek3',room(mixa(nrm(pit(k1,.66)),nrm(fire),.1,.5),.14))
# --- smích dítěte
s1=esc('4-164243-A',.15,1.35,post=.18); s2=esc('4-164243-A',1.6,1.3,post=.2); s3=esc('4-164243-A',2.95,1.2,post=.2)
for i,s in enumerate((s1,s2,s3)): uloz(f'smich{i+1}',room(hp(pit(s,1.28),250),.06),.14)
uloz('kych',room(hp(cat(pit(esc('2-54961-A',0,.33),1.5)*.6,.08,pit(esc('5-221593-A',.4,.32,post=.15),1.35)*1.0),250)),.16)
uloz('chrap',lp(pit(esc('3-151557-B',1.47,1.53,pre=.1,post=.2),1.25),3500),.06)
uloz('ziv',room(lp(hp(pit(esc('2-54962-A',.08,2.17,post=.2),1.45),250),5000)),.12)
g=lambda i,p:pit(esc('4-218304-A',*[(1.25,.15),(2.0,.08),(2.63,.12)][i],post=.04),p)
uloz('kousnuti1',room(hp(g(0,1.15),250),.03),.2); uloz('kousnuti2',room(hp(g(2,1.1),250),.03),.2); uloz('kousnuti3',room(hp(g(1,.95),250),.03),.2)
uloz('lok',cat(esc('1-56270-A',.21,.09),.22,esc('1-56270-A',1.0,.22),.18,esc('1-56270-A',1.59,.23)),.16)
uloz('kartacek',loop(hp(esc('4-144468-B',.1,2.3),900),.3),.07)
uloz('sprcha',loop(hp(esc('5-205589-B',.5,3.2),300),.5),.06)
uloz('cvrcci',loop(hp(esc('4-202749-A',.5,4.2),1500),.8),.02); uloz('ptak1',room(esc('2-122616-A',.02,.75,post=.2),.3,.5),.05); uloz('ptak2',room(esc('2-122616-A',3.09,1.12,post=.2),.3,.5),.05)
uloz('krok1',lp(esc('4-198962-A',.92,.12),2500),.07); uloz('krok2',lp(esc('4-198962-A',1.69,.12),2500),.07)
# vrnění: modulovaný šum
t=np.arange(int(2.4*R))/R; rng=np.random.default_rng(2); nz=lp(rng.normal(size=len(t)),420); ph=np.sin(2*np.pi*.42*t); am=np.clip(np.sin(2*np.pi*(25+2*np.sign(ph))*t),-.2,1)**2*(.6+.4*ph); uloz('vrni',loop(hp(nz*am,50),.3),.11)
# --- efekty
for n,f,l in [('klik','click-tap-soft',.10),('pop1','pop-small-bubble',.14),('pop2','pop-medium-bubble',.14),('pop3','pop-small-out',.14),('cink','notification-success-sparkle',.12),('hvezda','tone-ding-high',.10),('fanfara','notification-success-fanfare',.16),('kouzlo','shimmer-medium-sparkle',.10),('svist','swish-soft',.10),('skok','move-bounce',.14),('mic','impact-light-soft',.16),('konfety','celebration-confetti',.14),('potlesk','celebration-applause-small',.12),('splach','props-splash',.16),('kap','props-drip',.14),('chyba','notification-error-soft',.10),('dvirka','mechanical-latch-light',.12),('lampa','mechanical-switch-light',.14),('zvonek','props-shop-bell',.10),('roste','transform-grow',.14),('karta','foley-card-touch',.14),('zip','props-zip',.10),('kopat','foley-wood-slide',.14),('foto','mechanical-shutter-light',.14),('krabice','props-box-open',.12),('nafouk','transform-inflate',.12),('pruzina','move-spring',.12)]: uloz(n,hp(sfx(f),60),l)
kb=hp(pit(esc('5-9032-A',.81,.09,post=.05),2.6),900); uloz('kachna',cat(pit(kb,.8),pit(kb[::-1],.9)*.6),.12)
# ---------- hudba ----------
SF={}
N={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def mid(s): m=re.match(r'([A-G])([#b]?)(-?\d)',s); return 12*(int(m[3])+1)+N[m[1]]+{'#':1,'b':-1,'':0}[m[2]]
def smp(ins,m):
    if ins not in SF: SF[ins]=dict(re.findall(r'"([A-G]b?\d)": "data:audio/mp3;base64,([^"]+)"',open(f'sf_{ins}.js').read())); SF[ins+'_c']={}
    c=SF[ins+'_c']
    if m not in c:
        nm=['C','Db','D','Eb','E','F','Gb','G','Ab','A','Bb','B'][m%12]+str(m//12-1); c[m]=dec(data=base64.b64decode(SF[ins][nm]))
    return c[m]
def song(name,bpm,beats,tracks,wet=.12,q=2,lev=.085):
    b=60/bpm; L=int(beats*b*R); out=np.zeros(L+6*R)
    rng=np.random.default_rng(5)
    for ins,vol,notes in tracks:
        for st,m,du,v in notes:
            s=smp(ins,m); n=min(len(s),int((du*b+.35)*R)); y=s[:n].copy(); r=min(int(.3*R),n//2); y[-r:]*=np.linspace(1,0,r)**1.5
            i=int(st*b*R+rng.uniform(0,.006)*R); out[i:i+n]+=y*vol*v*rng.uniform(.9,1.05)
    n=int(1.1*R); ir=rng.normal(size=n)*np.exp(-np.arange(n)/n*6.5); ir=lp(hp(ir,250),5500); ir/=np.sqrt((ir**2).sum()); w=fftconvolve(out,ir)[:len(out)]; out=out+wet*w
    ring=out[L:]; out=out[:L].copy(); out[:len(ring)]+=ring[:L]  # dozvuk přeteče na začátek smyčky
    uloz(name,lp(out,9000),lev,.85,q)
def mel(s,step=.5,v=1,oct=0):
    o=[]; t=0
    for tok in s.replace('|',' ').split():
        if tok=='.': t+=step; continue
        if tok=='-':
            if o: o[-1][2]+=step
            t+=step; continue
        o.append([t,mid(tok)+12*oct,step,v]); t+=step
    return o
CH={'C':'C E G','G':'G B D','Am':'A C E','F':'F A C','Dm':'D F A','Em':'E G B','D':'D F# A','A':'A C# E','Bm':'B D F#','E7':'E G# D','G7':'G B F','D7':'D F# C','A7':'A C# G','Bb':'Bb D F'}
def chords(seq,pat,per=4,octv=3):
    o=[]
    for i,c in enumerate(seq.split()):
        ns=[mid(x+str(octv)) for x in CH[c].split()]; ns=[ns[0]]+[n+12 if n<ns[0] else n for n in ns[1:]]
        for t,k,d,v in pat: o.append([i*per+t,ns[k%3]+12*(k//3),d,v])
    return o
def bass(seq,per=4,pat=((0,0,1),(2,7,1)),octv=2):
    o=[]
    for i,c in enumerate(seq.split()):
        r=mid(CH[c].split()[0]+str(octv))
        for t,iv,d in pat: o.append([i*per+t,r+iv,d,1])
    return o
arp=[(0,0,.5,.8),(.5,2,.5,.6),(1,1,.5,.7),(1.5,2,.5,.6),(2,0,.5,.8),(2.5,2,.5,.6),(3,1,.5,.7),(3.5,2,.5,.6)]; oom=[(1,1,.4,.7),(1,2,.4,.7),(3,1,.4,.7),(3,2,.4,.7)]
sq='C G Am F C G G7 C F C Dm G7 F C G7 C'
m1='E5 - G5 C6 - G5 E5 - | D5 - G5 B5 - G5 D5 - | C5 - E5 A5 - E5 C5 - | F5 - A5 G5 - F5 E5 D5 | E5 - G5 C6 - E6 D6 C6 | B5 - D6 G5 - - - - | A5 G5 F5 D5 B4 D5 F5 E5 | C5 - E5 - C5 - . . | A5 - - C6 A5 - F5 - | G5 - - E5 G5 - - - | F5 - A5 - G5 F5 E5 D5 | G5 - - - . . . . | A5 - C6 - F6 - E6 D6 | C6 - G5 - E5 - G5 - | F5 E5 D5 F5 B4 C5 D5 B4 | C5 - - - . . . .'
song('h_domov',104,64,[('marimba',.75,mel(m1)),('pizzicato_strings',.55,chords(sq,oom,octv=4)),('pizzicato_strings',.8,bass(sq)),('glockenspiel',.14,[n for n in mel(m1,oct=1) if n[0]>=32])])
sz='G Em C D7 G Em Am D7 G C G D7 C G D7 G'
m2='G5 - - B5 D6 - B5 - | E5 - G5 - B5 - - - | C6 - B5 A5 G5 - E5 - | F#5 - A5 - D5 - - - | G5 - - B5 D6 - G6 - | F#6 - E6 - B5 - - - | C6 - A5 - E5 - A5 - | A5 - G5 F#5 D5 - - - | B5 - B5 D6 B5 - G5 - | C6 - C6 E6 C6 - G5 - | B5 - D6 - B5 - G5 - | A5 - - - . . . . | E6 - D6 C6 G5 - C6 - | D6 - B5 - G5 - B5 - | A5 - C6 - F#5 - A5 - | G5 - - - . . . .'
song('h_zahrada',96,64,[('flute',.42,mel(m2)),('acoustic_guitar_nylon',.62,chords(sz,arp)),('acoustic_guitar_nylon',.7,bass(sz,pat=((0,0,2),(2,7,2))))])
sh='D G A7 D Bm G A7 D G D G A7 D G A7 D'
m3='D5 F#5 A5 D6 A5 F#5 D5 . | G5 B5 D6 B5 G5 . G5 . | A5 C#6 E6 C#6 A5 G5 E5 . | F#5 A5 D6 . D6 . . . | B5 B5 F#5 B5 D6 . B5 . | B5 A5 G5 A5 B5 . G5 . | A5 G5 E5 G5 C#6 . A5 . | D6 . A5 . D5 . . . | G5 . B5 D6 G6 . D6 . | F#6 . D6 A5 F#5 . A5 . | B5 A5 G5 B5 D6 B5 G5 B5 | A5 . C#6 . E6 . . . | D6 A5 F#5 A5 D6 . F#6 . | G6 F#6 E6 D6 B5 . G5 . | A5 B5 C#6 D6 E6 . C#6 . | D6 . D6 . D6 . . .'
song('h_hry',138,64,[('xylophone',.62,mel(m3)),('pizzicato_strings',.6,chords(sh,[(.5,1,.3,.7),(.5,2,.3,.7),(1.5,1,.3,.7),(1.5,2,.3,.7),(2.5,1,.3,.7),(2.5,2,.3,.7),(3.5,1,.3,.7),(3.5,2,.3,.7)],octv=4)),('pizzicato_strings',.9,bass(sh,pat=((0,0,.5),(1,7,.5),(2,0,.5),(3,7,.5)))),('marimba',.35,bass(sh,octv=3))])
# Brahms: Ukolébavka (1868), 3/4, F dur
br='A4 A4|C5 - - A4 - A4|C5 - - - A4 C5|F5 - E5 - - D5|D5 - C5 - G4 A4|Bb4 - G4 - G4 A4|Bb4 - - - G4 Bb4|E5 D5 C5 - E5 -|F5 - - - F4 F4|F5 - - - D5 Bb4|C5 - - - A4 F4|Bb4 - C5 - D5 -|C5 - - - F4 F4|F5 - - - D5 Bb4|C5 - - - A4 F4|Bb4 - A4 - G4 -|F4 - - -'
sb='F F F F C C C F Bb F Bb F Bb F C F'.replace('C','C')
wal=[(0,0,3,.8),(1,1,1.5,.5),(1,2,1.5,.5),(2,1,1,.45),(2,2,1,.45)]
shift=lambda n,d:[[a+d,b,c,v] for a,b,c,v in n]
song('h_spanek',66,51,[('music_box',.75,mel(br,oct=1)),('celesta',.32,shift(chords(sb,wal,per=3,octv=3),1)),('acoustic_guitar_nylon',.35,shift(bass(sb,per=3,pat=((0,0,3),)),1))],.2,lev=.06)
# Jingle Bells (1857) + Tichá noc (1818)
jb='E5 - E5 - E5 - - -|E5 - E5 - E5 - - -|E5 - G5 - C5 - - D5|E5 - - - - - - -|F5 - F5 - F5 - - F5|F5 - E5 - E5 - E5 E5|E5 - D5 - D5 - E5 -|D5 - - - G5 - - -|E5 - E5 - E5 - - -|E5 - E5 - E5 - - -|E5 - G5 - C5 - - D5|E5 - - - - - - -|F5 - F5 - F5 - - F5|F5 - E5 - E5 - E5 E5|G5 - G5 - F5 - D5 -|C5 - - - - - - -'
sj='C C C C F C D7 G7 C C C C F C G7 C'
song('h_vanoce',150,64,[('celesta',.7,mel(jb,oct=1)),('glockenspiel',.22,mel(jb,oct=1)),('pizzicato_strings',.6,chords(sj,oom,octv=4)),('pizzicato_strings',.8,bass(sj)),('music_box',.12,[[i+.0,mid('G6'),.3,.8 if i%2 else .5] for i in range(64)])],.16)
# tóny pro hudební hru
for i,n in enumerate(['C5','E5','G5','C6']): y=smp('marimba',mid(n))[:int(1.1*R)].copy(); uloz(f'ton{i+1}',fade(y,.001,.5),.16)
json.dump(ZDR,open('zdroje.json','w'),ensure_ascii=False); json.dump(OUT,open('delky.json','w'))
print(len(OUT),sum(os.path.getsize(f'ogg/{n}.ogg') for n in OUT)//1024,'kB',len(ZDR)); print({k:round(v,1) for k,v in OUT.items() if v>3})
