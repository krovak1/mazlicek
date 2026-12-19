# pokoje: zaklad, pohyblive kusy a stavy
import sys; A=sys.argv
src=open('/home/claude/pet/veci.py').read(); sys.argv=['x','none','',"1","1",'/tmp/nic']
exec(src[:src.index("SZ={'bryle'")]); exec(open('/home/claude/pet/nove.py').read()); polstar0=None
OR,ROOMS,RES,SPP,OUT=A[1],A[2].split(','),int(A[3]),int(A[4]),A[5]
import json; from bpy_extras.object_utils import world_to_camera_view as wcv
PORT=OR=='p'; WW,HH=(RES,RES*2) if PORT else (RES,int(RES*.75)); META={}
DYN={'kuchyn':['miska','kytka'],'obyvak':['koberec0','koberec1','koberec2','koberec3','radio','kytka'],'koupelna':['kytka','kachna'],'loznice':[],'zahrada':[],'zahrada_zima':[]}
STAVY={'kuchyn':[('okno','vecer'),('okno','noc'),('okno','zima'),('lednice',1)],'obyvak':[('okno','vecer'),('okno','noc'),('okno','zima')],'loznice':[('okno','den'),('okno','vecer'),('okno','zima'),('lampa',0)]}
def build(n):
    bpy.ops.wm.read_factory_settings(use_empty=True); GRP.clear(); base=n.split('#')[0]; globals()[base]()
    S=scene(RES,SPP,WW,HH)
    if PORT:
        for o in bpy.data.objects:
            d=o.dimensions; x,y,z=o.location
            if o.type=='LIGHT': 
                if abs(x)>1.45: o.location.x=x-math.copysign(.85,x)
                continue
            if o.type=='CURVE' and abs(x)<.01:  # trubky maji souradnice v bodech
                bb=[Vector(c) for c in o.bound_box]; x=sum(c.x for c in bb)/8
                if abs(x)>1.45 and y<3: o.location.x-=math.copysign(.85,x)
                continue
            fixed=(max(d)>9 and o.type!='CURVE') or abs(d.x-.5)<.005 and d.z>9 or abs(d.x-.574)<.004 or abs(d.x-.79)<.004 or d.y>7 or (3.1<y<3.35) or y>5
            if abs(x)>1.45 and not fixed: o.location.x=x*.66 if (base=='loznice' and o.type=='CURVE') else x-math.copysign(.85,x)
    if base.startswith('zahrada'): world('#b4d3ee' if STAV['zima'] else '#a6dcfa',.8 if STAV['zima'] else 1.0); area((-6,-6,10),2200 if not STAV['zima'] else 1100,4,'#fff0d0',(0,2,0))
    elif base=='loznice':
        dn=STAV['okno']!='noc'; world('#b9b2f0' if dn else '#8f86d8',.7 if dn else .45); area((-3,-5,6),420 if dn else 260,4,'#e6e4ff' if dn else '#c9c6ff',(0,1,1))
    else: world('#fff6ea',.75); area((-3,-5,6),520,4,'#fff2de',(0,1,1))
    cam((0,-9,2.5),(0,0,2.45),lens=55) if PORT else cam((0,-9,2.5),(0,0,1.85),lens=50)
    bpy.context.view_layer.update(); return S
def bbox(objs,m=.012):
    S=bpy.context.scene; q=[wcv(S,S.camera,o.matrix_world@Vector(c)) for o in objs for c in o.bound_box]; return max(0,min(a.x for a in q)-m),min(1,max(a.x for a in q)+m),max(0,min(a.y for a in q)-m),min(1,max(a.y for a in q)+m)
def rend(S,name,bx=None,tr=False):
    R_=S.render; R_.film_transparent=tr; R_.use_border=bool(bx); R_.use_crop_to_border=bool(bx)
    if bx:
        x0,x1,y0,y1=math.floor(bx[0]*WW),math.ceil(bx[1]*WW),math.floor(bx[2]*HH),math.ceil(bx[3]*HH)
        if x1-x0<4 or y1-y0<4: return
        R_.border_min_x,R_.border_max_x,R_.border_min_y,R_.border_max_y=x0/WW+1e-5,x1/WW,y0/HH+1e-5,y1/HH; META[name]=[x0,HH-y1,x1-x0,y1-y0]
    R_.filepath=f'{OUT}/{OR}_{name}.png'; bpy.ops.render.render(write_still=True)
os.makedirs(OUT,exist_ok=True)
for room in ROOMS:
    n,_,t=room.partition('#'); STAV.update(okno='noc' if n=='loznice' else 'den',lampa=1,lednice=0,tapeta=int(t or 0),zima=0)
    S=build(n); dyn=DYN[n]
    for d in dyn:
        for o in GRP[d]: o.hide_render=True
    rend(S,n+(t and '_t'+t))
    if not t:
        for d in dyn:
            for k in dyn:
                for o in GRP[k]: o.hide_render=k!=d
            for o in bpy.data.objects:
                if o.type in('MESH','CURVE') and o not in GRP[d]: o.visible_camera=False
            for o in GRP[d]: o.visible_camera=True
            rend(S,f'{n}_{d}',bbox(GRP[d]),True)
        for k,v in STAVY.get(n,[]):
            z=STAV[k]; STAV[k]=v; S=build(n)
            for d in dyn:
                for o in GRP[d]: o.hide_render=True
            if n=='loznice' and k=='okno': rend(S,f'{n}_{k}_{v}')   # cely pokoj ve dne
            elif n=='loznice': rend(S,f'{n}_{k}_{v}')
            else: rend(S,f'{n}_{k}_{v}',bbox(GRP[k],.004 if k=='okno' else .03))
            STAV[k]=z
    json.dump(META,open(f'{OUT}/{OR}_{n}{t}.json','w'))
