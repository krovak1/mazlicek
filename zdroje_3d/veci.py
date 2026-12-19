import bpy, sys, math, os
from mathutils import Vector
MODE=sys.argv[1]; NAMES=sys.argv[2].split(','); RES=int(sys.argv[3]); SPP=int(sys.argv[4]); OUT=sys.argv[5]; os.makedirs(OUT,exist_ok=True)
def hexc(h):
    h=h.lstrip('#'); v=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(((c+.055)/1.055)**2.4 if c>.04 else c/12.92 for c in v)
def mat(col,rough=.45,sss=0,coat=.15,emit=0,metal=0,alpha=1,trans=0):
    m=bpy.data.materials.new('m'); m.use_nodes=True; b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); c=hexc(col)
    for k,v in {'Base Color':(*c,1),'Roughness':rough,'Subsurface Weight':sss,'Subsurface Scale':.05,'Coat Weight':coat,'Coat Roughness':.2,'Metallic':metal,'Alpha':alpha,'Transmission Weight':trans}.items(): b.inputs[k].default_value=v
    if emit: b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=emit
    return m
def M(m): return mat(m) if isinstance(m,str) else m
R=lambda t:[math.radians(a) for a in t]
def ell(c,s,m,rot=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,location=c,rotation=R(rot)); o=bpy.context.object; o.scale=s if hasattr(s,'__len__') else (s,)*3; bpy.ops.object.shade_smooth(); o.data.materials.append(M(m)); return o
def box(c,s,m,rot=(0,0,0),bev=.06):
    bpy.ops.mesh.primitive_cube_add(size=2,location=c,rotation=R(rot)); o=bpy.context.object; o.scale=s; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    b=o.modifiers.new('b','BEVEL'); b.width=min(bev,min(s)*.95); b.segments=5; bpy.ops.object.shade_smooth(); o.data.materials.append(M(m)); return o
def cyl(c,r,h,m,rot=(0,0,0),r2=None,bev=.03,v=64):
    bpy.ops.mesh.primitive_cone_add(vertices=v,radius1=r,radius2=r if r2 is None else r2,depth=h,location=c,rotation=R(rot)); o=bpy.context.object
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=4; b.limit_method='ANGLE'; b.angle_limit=.8
    bpy.ops.object.shade_smooth(); o.data.materials.append(M(m)); return o
def tor(c,R1,r,m,rot=(0,0,0),s=(1,1,1)):
    bpy.ops.mesh.primitive_torus_add(location=c,rotation=R(rot),major_radius=R1,minor_radius=r,major_segments=72,minor_segments=20); o=bpy.context.object; o.scale=s; bpy.ops.object.shade_smooth(); o.data.materials.append(M(m)); return o
def tube(pts,r,m,tp=None):
    cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=8; cu.use_fill_caps=True; s=cu.splines.new('NURBS'); s.points.add(len(pts)-1); s.use_endpoint_u=True; s.order_u=min(4,len(pts))
    for i,p in enumerate(pts): s.points[i].co=(*p,1); s.points[i].radius=tp[i] if tp else 1
    o=bpy.data.objects.new('t',cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(M(m)); return o
def poly(pts,d,m,loc=(0,0,0),rot=(90,0,0),bev=.03):  # vytazeny 2D tvar
    cu=bpy.data.curves.new('p','CURVE'); cu.dimensions='2D'; cu.fill_mode='BOTH'; cu.extrude=d; cu.bevel_depth=bev; cu.bevel_resolution=4; s=cu.splines.new('POLY'); s.points.add(len(pts)-1); s.use_cyclic_u=True
    for i,p in enumerate(pts): s.points[i].co=(p[0],p[1],0,1)
    o=bpy.data.objects.new('p',cu); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=R(rot); cu.materials.append(M(m)); return o
def cut(o,z):
    import bmesh
    bpy.context.view_layer.update(); bm=bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,z),plane_no=(0,0,1),clear_inner=True); bm.to_mesh(o.data); bm.free(); o.matrix_world.identity(); return o
def star(r,r2,n=5): return [((r if i%2==0 else r2)*math.sin(i*math.pi/n),(r if i%2==0 else r2)*math.cos(i*math.pi/n)) for i in range(2*n)]
def heart(s): return [(s*.062*16*math.sin(t)**3,s*.062*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))) for t in [i/90*6.2832 for i in range(90)] if min(t,6.2832-t)>.22 and abs(t-3.1416)>.1]
W='#fff8ec'
# ---------- male veci (cca jednotkova velikost, kolem pocatku, kamera zepredu) ----------
def jablko():
    m=mat('#e23b35',.25,.15,.6); ell((-.22,0,0),(.62,.6,.68),m); ell((.22,0,0),(.62,.6,.68),m); tube([(0,0,.55),(.02,0,.75),(.1,0,.92)],.05,'#7a4a22'); ell((.3,-.02,.82),(.24,.06,.11),'#5fb548',(0,-25,0))
def mrkev():
    m=mat('#f5812a',.45,.2); [ell((.45-.95*t,0,.35-.95*t),(.34*(1-t*.82),)*3,m) for t in [i/30 for i in range(31)]]; g=mat('#58b447'); [ell((.62+a*.22,0,.68-a*.22),(.11,.09,.32),g,(0,45+a*50,0)) for a in(-.6,0,.6)]
    [tor((.3-.95*t,0,.2-.95*t),.31*(1-t*.82),.018,'#d9661a',(0,45,0)) for t in(.1,.35,.6)]
def ryba():
    m=mat('#5fb4e8',.25,.1,.6); ell((-.1,0,0),(.72,.28,.44),m); poly([(0,0),(.5,.42),(.42,0),(.5,-.42)],.05,'#3b8fd0',(.48,0,0),bev=.06); poly([(-.3,0),(.1,.34),(.3,0)],.04,'#3b8fd0',(-.1,0,.36),bev=.05); ell((-.46,-.2,.1),.11,'#ffffff'); ell((-.49,-.29,.1),(.06,.04,.06),mat('#1c1c28',.1)); ell((-.1,-.2,-.16),(.5,.12,.22),'#d8f0fc')
def kost():
    m=mat('#fff3dc',.4,.2); o=cyl((0,0,0),.17,1.0,m,(0,50,0)); [ell((x,0,z),.25,m) for x,z in((-.52,-.22),(-.30,-.50),(.52,.22),(.30,.50))]
def seminko():
    ell((0,0,0),(.46,.28,.72),mat('#3b3330',.4)); m=mat('#efe6d6'); [tube([(q*.2,-.10,.66),(q*.8,-.27,.3),(q*.9,-.285,0),(q*.8,-.27,-.3),(q*.2,-.10,-.66)],.035,m) for q in(-.28,0,.28)]
def bambus():
    m=mat('#86c552',.35); [cyl((0,0,z),.17,.5,m,bev=.05) for z in(-.55,-.02,.5)]; [tor((0,0,z),.165,.04,'#6aa83e') for z in(-.28,.24)]; g=mat('#4da53f'); ell((.36,-.05,.42),(.34,.04,.11),g,(0,-35,0)); ell((-.34,-.05,.05),(.32,.04,.10),g,(0,40,0)); ell((.34,-.05,-.3),(.3,.04,.1),g,(0,-28,0))
def chilli():
    m=mat('#e8342c',.15,.1,.8); [ell((-.45+.95*t,0,.35-.75*t**2+.0),(.27*(1-t)**.6+.03,)*3,m) for t in [i/34 for i in range(35)]]; ell((-.52,0,.46),(.24,.24,.12),'#57ad45',(0,-40,0)); tube([(-.56,0,.5),(-.7,0,.66),(-.66,0,.85)],.055,'#57ad45')
def banan():
    m=mat('#ffd83d',.4,.15); n=40
    for i in range(n+1): a=-2.75+2.3*i/n; t=i/n; ell((.75*math.cos(a),0,.55+.85*math.sin(a)),(.24*math.sin(math.pi*(t*.86+.07))**.6,)*3,m)
    ell((-.72,0,.27),.085,'#6b4a1f'); ell((.70,0,.18),.07,'#6b4a1f')
def meloun():
    pts=[(.8*math.cos(a),.8*math.sin(a)) for a in [math.pi+i/40*math.pi for i in range(41)]]
    poly(pts,.15,mat('#3f9c3f',.35),(0,.02,.3)); poly([(x*.90,y*.90) for x,y in pts],.17,W,(0,.01,.32)); poly([(x*.82,y*.82) for x,y in pts],.19,mat('#f2485a',.4,.2),(0,0,.34)); [ell((x,-.235,z),(.045,.02,.07),'#2a1a1a') for x,z in((-.4,.18),(0,.16),(.4,.18),(-.2,-.1),(.2,-.1),(0,-.3))]
def susenka():
    m=mat('#d99a52',.75,.1,0); cyl((0,0,0),.72,.24,m,(90,0,0),bev=.11); [ell((x,-.13,z),(.1,.06,.09),mat('#4e2c18',.3)) for x,z in((-.35,.3),(.1,.45),(.42,.1),(-.05,.02),(-.42,-.15),(.2,-.38),(-.15,-.45))]
def mleko():
    g=mat('#ffffff',.2,.1,.7); cyl((0,0,-.18),.38,.95,g,bev=.1); cyl((0,0,.42),.36,.3,g,r2=.2,bev=.02); cyl((0,0,.62),.2,.2,g); cyl((0,0,.75),.23,.12,'#4aa8e0'); ell((0,-.3,-.18),(.30,.10,.24),'#7cc6f0')
def syr():
    o=poly([(-.75,-.35),(.75,-.35),(.75,.25),(-.75,-.05)],.26,mat('#ffc83a',.45,.25),bev=.05); [ell((x,-.31,z),(r,.03,r),mat('#e5a21e',.6)) for x,z,r in((-.3,-.2,.09),(.1,-.1,.13),(.5,.02,.10),(.42,-.24,.06))]
def jahoda():
    m=mat('#ee3344',.22,.15,.7); [ell((0,0,.25-.75*t),(.52*(1-t**2.0*.8),)*2+(.3*(1-t*.5),),m) for t in [i/16 for i in range(17)]]; [ell((x,-math.sqrt(max(.01,(.56*(1-((.25-z)/.75)**2*.8))**2-x*x)),z),(.03,.02,.045),'#ffe27a') for x,z in((-.28,.2),(0,.25),(.28,.2),(-.15,-.02),(.15,-.02),(0,-.25),(-.36,0),(.36,0))]
    g=mat('#4fae45'); [ell((.28*math.cos(a),.28*math.sin(a),.55),(.26,.1,.05),g,(0,15,math.degrees(a))) for a in [i*1.047 for i in range(6)]]; tube([(0,0,.5),(.03,0,.8)],.05,g)
def mydlo():
    m=mat('#ff9dc4',.3,.35,.6); box((0,0,-.1),(.72,.35,.42),m,(0,-10,0),.28); ell((0,-.33,-.1),(.4,.06,.2),'#ffc3da',(0,-10,0)); b=mat('#e4f6ff',.08,0,1); [ell(p,r,b) for p,r in(((-.45,-.1,.45),.24),((-.1,-.1,.55),.3),((.3,0,.45),.2),((.55,-.1,.3),.13),((.1,-.2,.85),.13))]
def sprcha():
    m=mat('#e9eef4',.15,0,1,metal=.55); cyl((-.1,0,.1),.5,.2,m,(0,-25,0),r2=.24); cyl((-.145,0,0),.5,.07,'#5cc7e6',(0,-25,0)); tube([(-.05,0,.2),(.15,0,.6),(.55,0,.7),(.75,0,.3),(.75,0,-.8)],.11,m)
def micek():
    ell((0,0,0),.75,mat('#ff7f5c',.3,.1,.5),(0,0,0)); tor((0,0,0),.745,.045,W,(90,0,0)); tor((0,0,0),.745,.045,W,(20,60,0)); tor((0,0,0),.745,.045,W,(20,-60,0))
def hvezda(): poly(star(.8,.42),.12,mat('#ffc52e',.25,.1,.7),bev=.1)
def srdce(): poly(heart(.75),.1,mat('#ff5d7a',.25,.2,.7),(0,0,-.02),bev=.12)
def bublina():
    ell((0,0,0),.8,mat('#bfeaff',.05,0,1,alpha=.28)); ell((-.3,-.62,.35),(.16,.04,.1),mat('#ffffff',.2,emit=1.5),(0,35,0)); ell((.35,-.66,-.3),(.06,.03,.05),mat('#ffffff',.2,emit=1.5))
def lampa(): cyl((0,0,-.65),.36,.12,'#f2b25c'); cyl((0,0,-.25),.06,.8,'#f2b25c'); cyl((0,0,.35),.6,.65,mat('#ffe9a8',.6,emit=.35),r2=.32,bev=.02)
def mikrofon(): ell((0,0,.35),(.36,.36,.40),mat('#b9c1d4',.35,metal=.6)); cyl((0,0,.12),.37,.13,'#8a5bd6'); cyl((0,0,-.42),.16,.95,'#9b6be0',r2=.27)
def rameno(): # raminko - satnik
    tube([(0,0,.35),(0,0,.5),(.16,0,.6),(.12,0,.8),(-.1,0,.78),(-.12,0,.66)],.045,mat('#c8ced8',.2,metal=.7)); tube([(-.8,0,-.1),(-.4,0,.14),(0,0,.4),(.4,0,.14),(.8,0,-.1)],.085,'#d99150'); tube([(-.78,0,-.12),(.78,0,-.12)],.07,'#d99150'); poly([(-.5,-.6),(.5,-.6),(.42,-.02),(.2,.1),(0,0),(-.2,.1),(-.42,-.02)],.05,'#ff7fa8',(0,-.1,-.08),bev=.05)
def ovladac(): box((0,0,0),(.82,.2,.42),mat('#8a6be0',.3,.1,.5),bev=.2); ell((-.42,-.05,-.22),(.36,.2,.38),'#8a6be0'); ell((.42,-.05,-.22),(.36,.2,.38),'#8a6be0'); box((-.42,-.24,.05),(.2,.05,.065),W); box((-.42,-.24,.05),(.065,.05,.2),W); [ell((.42+x,-.24,.05+z),.08,c) for x,z,c in((.14,0,'#ff6b6b'),(-.14,0,'#4cc3a5'),(0,.14,'#ffd23f'),(0,-.14,'#4aa8e0'))]
def domek(): box((0,0,-.25),(.5,.3,.42),'#ffd9a0'); poly([(-.78,0),(.78,0),(0,.68)],.32,'#f2705c',(0,0,.14),bev=.05); box((0,-.3,-.38),(.15,.04,.28),'#a8693c'); 
def vana():
    m=mat('#ffffff',.15,.1,.8); o=box((0,0,-.25),(.78,.4,.36),m,bev=.3); tor((0,0,.08),.6,.09,m,s=(1.28,.75,1)); b=mat('#dff4ff',.1,0,1); [ell((x,-.1,.25+z),r,b) for x,z,r in((-.45,0,.24),(-.1,.06,.3),(.3,.02,.26),(.55,-.04,.17))]; [ell((x,-.1,-.65),.1,'#f5bb35') for x in(-.5,.5)]
def mesic(): 
    n=40; m=mat('#ffd75e',.4,.1,.3); 
    for i in range(n+1): a=.9+4.5*i/n; ell((.62*math.cos(a)+.1,0,.62*math.sin(a)),(.04+.2*math.sin(math.pi*i/n),)*3,m,)
def polstar():
    m=mat('#fffaf0',.8,.2,0); box((0,0,0),(.86,.25,.66),m,bev=.25); [ell((x,-.02,z),(.16,.16,.16),m) for x in(-.80,.80) for z in(-.60,.60)]; ell((0,-.1,0),(.78,.28,.58),m)
def deka():
    cs=['#7d9bf2','#ff9db8','#ffd66b','#7fd3bd']; import random
    for i in range(5):
        for j in range(4): box((-.8+i*.4,0,.30-j*.4),(.215,.14,.215),mat(cs[(i+j*3)%4],.9,.1,0),bev=.10)
    box((0,-.06,.60),(1.04,.16,.15),mat('#fffaf0',.8,.2,0),bev=.14)
# ---------- oblecky: souradnice v "jednotkach hlavy": x sirka, z vyska, pocatek = temeno ----------
def narozeninova(): 
    cyl((0,0,.42),.36,.9,'#ff6fa3',r2=.03); [tor((0,0,z),r,.035,'#ffe066') for z,r in((.12,.325),(.4,.215),(.64,.12))]; ell((0,0,.9),.12,'#ffe066')
def koruna(): 
    g=mat('#ffc531',.18,0,.6,metal=.6); cyl((0,0,.1),.46,.22,g); [ (cyl((.43*math.sin(a),-.43*math.cos(a),.34),.15,.36,g,r2=.02,v=24),ell((.43*math.sin(a),-.43*math.cos(a),.54),.06,g)) for a in [i*math.pi/4 for i in range(8)]]; [ell((.46*math.sin(a),-.46*math.cos(a),.11),.065,c) for a,c in((-.75,'#4aa8e0'),(0,'#f0455e'),(.75,'#4cc37a'))]
def ksiltovka(): 
    m=mat('#3f8fe8',.7,0,0); cut(ell((0,.05,.0),(.64,.56,.54),m),0); ell((0,-.50,.0),(.50,.46,.05),'#2f6fc4',(20,0,0)); ell((0,.05,.54),.06,'#ffd23f'); poly(star(.17,.08),.02,'#ffd23f',(0,-.49,.26),(75,0,0),.02)
def masle(): 
    m=mat('#ff4f7d',.5,.1); ell((-.34,0,.1),(.34,.13,.25),m,(0,18,0)); ell((.34,0,.1),(.34,.13,.25),m,(0,-18,0)); ell((0,-.08,.1),(.13,.12,.15),'#e03266'); [ell((x,-.12,.1+z),.035,W) for x,z in((-.42,.08),(-.28,-.02),(-.46,-.08),(.42,.08),(.28,-.02),(.46,-.08))]
def kouzelnik(): 
    m=mat('#5b45b8',.7,0,0); cyl((0,0,.0),.66,.06,m,bev=.025); cyl((0,0,.5),.42,1.0,m,r2=.03); tor((0,0,.07),.41,.045,'#ffc531'); [poly(star(.1,.045),.01,mat('#ffd95a',.3,emit=.2),(x,-.43+z*.42,z),(68,0,0),.012) for x,z in((-.14,.3),(.12,.45),(-.02,.68))]
def venecek(): 
    tor((0,0,.02),.52,.05,'#5cab4a',s=(1,.8,1)); 
    for i,a in enumerate([k*math.pi/5 for k in range(10)]):
        c=Vector((.54*math.sin(a),-.44*math.cos(a),.06)); q=['#ff8fb3','#ffffff','#ffd23f','#b58cf0','#ff9d6b'][i%5]; mm=mat(q,.6,.2); [ell(c+Vector((.085*math.cos(t),-.02,.085*math.sin(t))),(.07,.04,.07),mm) for t in [j*1.2566 for j in range(5)]]; ell(c+Vector((0,-.05,0)),.045,'#ffbf2e' if q!='#ffd23f' else '#e87f2a')
def kulich(): 
    m=mat('#e8483f',.95,0,0); cut(ell((0,.03,.06),(.64,.56,.54),m),0); tor((0,.0,.02),.56,.12,mat(W,.95,0,0),s=(1.05,.95,1)); ell((0,.03,.66),.17,mat(W,1,0,0)); [tor((0,.03,z),r,.03,W,s=(1.1,1,1)) for z,r in((.3,.51),(.42,.40))]
def bryle(): # pocatek = stred mezi ocima, oci na x=+-.5
    g=mat('#ff5d8f',.25,0,.7); l=mat('#33295c',.06,0,1); [(poly(heart(.52),.04,g,(x,0,.02),bev=.06),poly(heart(.43),.05,l,(x,-.06,.02),bev=.02)) for x in(-.5,.5)]; tube([(-.14,-.02,.1),(0,-.06,.16),(.14,-.02,.1)],.05,g)
def kulate(): 
    g=mat('#2d2640',.2,0,.7); [(tor((x,0,0),.40,.055,g,(90,0,0)),ell((x,.02,0),(.37,.02,.37),mat('#cfeeff',.05,0,1,alpha=.22))) for x in(-.5,.5)]; tube([(-.11,-.02,.05),(0,-.05,.12),(.11,-.02,.05)],.05,g)
def motylek(): 
    m=mat('#3aa3e8',.55); [poly([(0,-.07),(q*.5,-.28),(q*.5,.28),(0,.07)] if q>0 else [(0,.07),(q*.5,.28),(q*.5,-.28),(0,-.07)],.06,m,bev=.06) for q in(-1,1)]; ell((0,-.06,0),(.12,.12,.14),'#2478c0'); [ell((x,-.13,z),.05,W) for x,z in((-.4,.12),(-.28,-.08),(.4,.12),(.28,-.08))]
def scene(res,spp,w,h):
    S=bpy.context.scene; S.render.engine='CYCLES'; S.cycles.samples=spp; S.cycles.use_denoising=True; S.render.resolution_x=w; S.render.resolution_y=h; S.view_settings.view_transform='Standard'; S.cycles.max_bounces=6; return S
def world(col,st):
    S=bpy.context.scene; w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear(); b=nt.nodes.new('ShaderNodeBackground'); o=nt.nodes.new('ShaderNodeOutputWorld'); b.inputs[0].default_value=(*hexc(col),1); b.inputs[1].default_value=st; nt.links.new(b.outputs[0],o.inputs[0])
def area(loc,e,size,col='#fff2de',tgt=(0,0,0)):
    l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=size; l.color=hexc(col); o=bpy.data.objects.new('l',l); bpy.context.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def cam(loc,tgt,lens=None,ortho=None):
    cd=bpy.data.cameras.new('c'); 
    if ortho: cd.type='ORTHO'; cd.ortho_scale=ortho
    else: cd.lens=lens
    c=bpy.data.objects.new('c',cd); bpy.context.scene.collection.objects.link(c); bpy.context.scene.camera=c; c.location=loc; c.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
# ---------- pokoje: podlaha z=0, stena y=2.6, postava stoji v (0,0,0) ----------
def prouzky(a,b,n=40,w=.5):
    box((0,2.75,3),(12,.1,5),a,bev=0.01); mb=mat(b,.9,0,0); [box((i*w*2-n*w/2*1.0-5,2.645,3),(w/2,.01,5),mb,bev=.004) for i in range(n)]
def podlaha(a,b,w=.55):
    ma,mb=mat(a,.5),mat(b,.5); [box((i*w-11,0,-.05),(w/2-.006,4,.05),ma if i%2 else mb,bev=.012) for i in range(42)]
def koberec(c1,c2,c3): cyl((0,.1,.02),1.75,.05,mat(c1,1,0,0),bev=.02); cyl((0,.1,.035),1.45,.05,mat(c2,1,0,0),bev=.01); cyl((0,.1,.05),1.05,.05,mat(c3,1,0,0),bev=.01)
def okno(x,z,sky='#a6defa',noc=False):
    f=mat(W,.4); box((x,2.6,z),(.95,.09,1.12),f); box((x,2.52,z),(.80,.04,.97),mat(sky,.5,0,0,emit=.75 if not noc else .5))
    if not noc: ell((x+.35,2.47,z+.45),(.2,.03,.2),mat('#ffe066',.5,emit=.8)); ell((x-.32,2.46,z-.82),(.44,.03,.30),mat('#86cf7a',.8,emit=.35)); ell((x+.38,2.47,z-.86),(.40,.03,.24),mat('#6fbd66',.8,emit=.35)); box((x,2.44,z-1.13),(1.05,.16,.07),f)
    else: ell((x+.25,2.47,z+.35),(.24,.03,.24),mat('#fff0b0',.5,emit=1.3)); [ell((x+a,2.47,z+b),(.03,.02,.03),mat('#ffffff',.5,emit=2)) for a,b in((-.5,.6),(-.3,.1),(-.6,-.3),(.1,-.4),(.5,-.2),(-.15,.75))]; box((x,2.44,z-1.13),(1.05,.16,.07),f)
    box((x,2.47,z),(.045,.05,.98),f); box((x,2.47,z),(.82,.05,.045),f)
def lista(): box((0,2.6,.14),(12,.07,.14),W)
def kytka(x,y,s=1,p='#ff8f6b'):
    cyl((x,y,.28*s),.24*s,.55*s,p,r2=.34*s); g=mat('#4fae5a',.5); [ell((x+.3*s*math.cos(a)*k,y+.3*s*math.sin(a)*k,(.95+.35*(1-k))*s),(.12*s,.05*s,.42*s),g,(0,math.degrees(math.cos(a))*.55*k,0)) for a,k in [(i*.9,.5+.5*(i%2)) for i in range(8)]]
def kuchyn():
    prouzky('#ffe6c2','#ffdcae'); podlaha('#d99a63','#e0a56f'); lista(); okno(0,3.1); koberec('#5cc7bb','#86ddd2','#b4efe6')
    f=mat('#7fd0e0',.25,0,.6); box((-2.35,2.1,1.35),(.72,.5,1.35),f,bev=.18); box((-2.35,1.58,1.72),(.64,.04,.02),'#5fb6c8'); [box((-1.82,1.52,z),(.04,.05,.25),W) for z in(2.15,1.2)]; poly(heart(.14),.02,'#ff6b81',(-2.6,1.57,2.2),bev=.02); poly(star(.15,.07),.02,'#ffd23f',(-2.3,1.57,2.35),bev=.02)
    box((2.45,2.1,.55),(.95,.5,.55),'#ffb08a',bev=.08); box((2.45,2.05,1.14),(1.02,.58,.06),W); [box((x,1.57,.55),(.4,.04,.42),'#ffc2a3') for x in(2.02,2.88)]; [ell((x,1.5,.8),.05,'#e88a5c') for x in(2.3,2.6)]
    ell((2.2,1.9,1.33),(.36,.3,.16),'#9b8cf0'); [ell((2.2+a,1.8,1.5),.15,c) for a,c in((-.18,'#e8483f'),(.05,'#ffd23f'),(.22,'#7cc35a'))]; kytka(-4.0,2.0); box((2.6,2.5,2.9),(.9,.2,.05),'#e0a56f'); [cyl((x,2.4,3.12),.14,.36,c) for x,c in((2.1,'#ff8f6b'),(2.5,'#4cc3a5'),(2.9,'#ffd23f'))]
def obyvak():
    prouzky('#d9efe0','#cbe8d5'); podlaha('#c98c5a','#d39a68'); lista(); okno(0,3.1); koberec('#ff9d8a','#ffbcab','#ffdccf')
    s=mat('#7d8ff0',.8,.1,0); box((-2.7,2.0,.5),(.95,.5,.32),s,bev=.18); box((-2.7,2.3,1.0),(.95,.22,.62),s,bev=.2); [box((x,1.95,.72),(.18,.52,.42),s,bev=.16) for x in(-3.65,-1.8)]; box((-2.4,1.75,.98),(.28,.1,.28),'#ffd23f',(-18,10,0),.1)
    box((2.5,2.2,1.35),(.8,.35,1.35),'#e8b07a',bev=.06); [box((2.5,2.0,z),(.70,.2,.36),'#c98a52',bev=.03) for z in(.5,1.35,2.2)]; cs=['#ff6b6b','#4aa8e0','#ffd23f','#4cc3a5','#b58cf0','#ff9d6b']
    [box((1.95+i*.15,1.85,1.25+.02*(i%3)),(.06,.15,.26+.02*(i%3)),cs[i%6],bev=.015) for i in range(6)]; ell((2.2,1.75,2.05),.2,'#ff7f5c'); box((2.75,1.8,2.0),(.17,.12,.17),'#4cc3a5'); [box((2.25+i*.28,1.75,.27),(.13,.13,.13),cs[i+1]) for i in range(3)]; box((2.4,1.75,.53),(.13,.13,.13),cs[0]); kytka(3.9,1.9,1.2,'#7d8ff0')
def koupelna():
    box((0,2.75,3),(12,.1,5),'#bfe3f0',bev=.01); a,b=mat('#b9e6f3',.15,0,.8),mat('#d5f1f8',.15,0,.8)
    [box((-5.1+i*.6,2.62,.3+j*.6),(.287,.03,.287),a if (i+j)%2 else b,bev=.03) for i in range(18) for j in range(4)]; box((0,2.58,2.5),(12,.06,.06),'#5cc7e6')
    f1,f2=mat('#f4fbff',.2,0,.6),mat('#9ad6ea',.2,0,.6); [box((-6+i*.8,-2.6+j*.8,-.05),(.395,.395,.05),f1 if (i+j)%2 else f2,bev=.015) for i in range(16) for j in range(7)]
    cyl((0,2.56,3.6),.72,.08,'#ffc65c',(90,0,0)); cyl((0,2.5,3.6),.62,.05,mat('#d9f3ff',.05,0,1,metal=.6),(90,0,0))
    cyl((2.6,2.0,.6),.2,1.2,W); ell((2.6,1.95,1.25),(.66,.5,.26),mat('#ffffff',.15,0,.9)); tube([(2.6,2.35,1.4),(2.6,2.35,1.8),(2.6,2.0,1.85),(2.6,1.95,1.7)],.06,mat('#cfd8e2',.15,metal=.8)); box((-2.7,2.45,2.0),(.65,.06,.05),'#cfd8e2'); box((-2.7,2.38,1.5),(.5,.05,.55),mat('#ff9dc4',1,0,0)); kytka(-3.9,2.0,1,'#5cc7e6')
    ell((2.35,1.7,1.5),(.13,.13,.11),'#ffd23f'); ell((2.35,1.65,1.64),.075,'#ffd23f'); ell((2.35,1.57,1.63),(.05,.05,.02),'#ff8a3c')
def loznice():
    prouzky('#8f86d8','#887ed2'); podlaha('#7f6ab8','#8772c0'); lista(); okno(0,3.5,'#2f3a86',True); koberec('#6f9be8','#8fb4f2','#b4cdf8')
    [poly(star(.16,.07),.01,mat('#ffe59a',.5,emit=.5),(x,2.6,z),bev=.02) for x,z in((-1.9,4.3),(-2.8,3.5),(2.0,4.4),(3.0,3.7),(-1.6,2.6),(1.7,2.9))]
    box((2.8,2.1,.5),(.5,.4,.5),'#c9a0e8'); cyl((2.8,2.0,1.35),.36,.42,mat('#ffe2a0',.6,emit=1.2),r2=.2); cyl((2.8,2.0,1.08),.05,.2,W); box((-2.9,2.2,1.1),(.7,.35,1.1),'#b58ce0',bev=.08); [box((-2.9,1.83,z),(.58,.03,.28),'#c9a6ec') for z in(.45,1.1,1.75)]; [ell((-2.9,1.76,z),.06,'#ffd23f') for z in(.45,1.1,1.75)]
    area((2.8,1.4,1.7),25,.4,'#ffd48a',(1.5,0,.5))
def zahrada():
    g=mat('#8fd46f',.9,0,0); ell((0,0,-40),(60,40,40),g); ell((-7,16,-2.5),(9,6,5.2),'#7cc865'); ell((6,18,-2.5),(10,6,6.2),'#94d982'); ell((0,24,-2),(14,6,7.0),'#a9e296')
    c=mat('#ffffff',1,.2,0,emit=.25); [ell((x+dx,30,z+dz),r,c) for x,z in((-5,11.5),(5.5,13.5)) for dx,dz,r in((-1.3,0,.9),(0,.35,1.3),(1.3,0,.95),(.6,-.2,.9))]; ell((6.5,32,17),1.6,mat('#ffe066',.6,emit=1.2))
    w=mat('#fff6e8',.6); [ (box((-6+i*.62,3.2,.48),(.2,.05,.55),w,bev=.05),cyl((-6+i*.62,3.2,1.08),.2,.2,w,r2=.0,v=4,rot=(0,0,45),bev=0)) for i in range(20)]; [box((0,3.28,z),(7,.04,.07),w) for z in(.35,.8)]
    cyl((-2.9,4.6,1.2),.3,2.6,'#a8703f',r2=.2); l=mat('#5fba58',.9); [ell(p,r,l) for p,r in(((-2.9,4.6,3.2),1.2),((-3.8,4.6,2.8),.85),((-2.0,4.6,2.8),.85),((-2.9,4.4,4.0),.8))]; [ell(p,.14,'#e8483f') for p in((-3.3,3.5,3.4),(-2.5,3.45,2.9),(-2.1,3.75,3.3),(-3.8,3.95,2.7))]
    import random; random.seed(4); cs=['#ff8fb3','#ffffff','#ffd23f','#b58cf0','#ff9d6b']
    for i in range(26):
        x=random.uniform(-4,4); y=random.uniform(-1.6,2.9)
        if abs(x)<1.5 and y<1.2: continue
        q=mat(cs[i%5],.7,.2); cyl((x,y,.1),.018,.26,'#4fa04a',bev=0); [ell((x+.07*math.cos(t),y-.02,.25+.07*math.sin(t)),(.055,.03,.055),q) for t in [j*1.2566 for j in range(5)]]; ell((x,y-.05,.25),.04,'#ffbf2e')
exec(open('/home/claude/pet/nove.py').read())
SZ={'bryle':2.3,'kulate':2.3}
HATS=('santa','kovboj','narozeninova','koruna','ksiltovka','masle','kouzelnik','venecek','kulich')
for n in NAMES:
    bpy.ops.wm.read_factory_settings(use_empty=True); globals()[n]()
    if MODE=='vec':
        S=scene(RES,SPP,RES,RES); S.render.film_transparent=True; world('#ffffff',.8); area((-3,-4,4.5),330,2.5); area((4,-3,1),90,3,'#dcecff'); area((1,3.5,4),260,2)
        if n in HATS: cam((0,-6,1.1),(0,0,.4),ortho=2.0)
        elif n in SZ: cam((0,-6,.4),(0,0,0),ortho=SZ[n])
        elif n in('postel','perina','girlanda'): cam((0,-6,.7),(0,0,-.2 if n!='girlanda' else 0),ortho=2.4)
        elif n=='motylek': cam((0,-6,.4),(0,0,0),ortho=1.3)
        else: cam((0,-6,.9),(0,0,0),ortho=2.1)
    else:
        PORT=MODE=='portret'; S=scene(RES,SPP,*((RES,RES*2) if PORT else (RES,int(RES*.75))))
        if PORT:
            for o in bpy.data.objects:
                d=o.dimensions; x,y,z=o.location
                fixed=(max(d)>9 and o.type!='CURVE') or abs(d.x-.5)<.005 and d.z>9 or abs(d.x-.574)<.004 or abs(d.x-.79)<.004 or d.y>7 or (3.1<y<3.35) or y>5
                if abs(x)>1.45 and not fixed: o.location.x=x*.66 if (n=='loznice' and o.type=='CURVE') else x-math.copysign(.85,x)
        if n=='zahrada': world('#a6dcfa',1.0); area((-6,-6,10),2200,4,'#fff0d0',(0,2,0)); 
        elif n=='loznice': world('#8f86d8',.45); area((-3,-5,6),260,4,'#c9c6ff',(0,1,1))
        else: world('#fff6ea',.75); area((-3,-5,6),520,4,'#fff2de',(0,1,1))
        cam((0,-9,2.5),(0,0,2.45),lens=55) if PORT else cam((0,-9,2.5),(0,0,1.85),lens=50)
    S.render.filepath=f'{OUT}/{n}.png'; bpy.ops.render.render(write_still=True)
