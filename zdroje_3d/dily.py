import bpy, sys, math, random
from mathutils import Vector, Euler
from mathutils.noise import noise
WHO=sys.argv[1]; RES=int(sys.argv[2]); SPP=int(sys.argv[3]); OUT=sys.argv[4]; POSE='idle'; import json,os
G_={}
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; C=S.collection
def hexc(h):
    h=h.lstrip('#'); v=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(((c+.055)/1.055)**2.4 if c>.04 else c/12.92 for c in v)
def mat(name,col,rough=.4,sss=0,coat=0,emit=0,attr=False,metal=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree
    b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough
    b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Scale'].default_value=.06
    b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.05; b.inputs['Metallic'].default_value=metal
    if emit: b.inputs['Emission Color'].default_value=(*col,1); b.inputs['Emission Strength'].default_value=emit
    if attr:
        a=nt.nodes.new('ShaderNodeVertexColor'); a.layer_name='Col'; nt.links.new(a.outputs[0],b.inputs['Base Color'])
    return m
def ell(c,s,rot=(0,0,0),m=None,seg=48,smooth=True):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg//2,radius=1,location=c,rotation=[math.radians(a) for a in rot])
    o=bpy.context.object; o.scale=s if hasattr(s,'__len__') else (s,)*3
    if smooth: bpy.ops.object.shade_smooth()
    if m: o.data.materials.append(m)
    return o
def apply(o,mod):
    bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier=mod.name)
PARTS={}
def part_of(x,y,z,HZ):
    a=abs(x); sd='L' if x<0 else 'R'
    if WHO=='pes' and a>=.5 and z>HZ-.4: return 'ucho'+sd
    if z>HZ+.35 and a>.2: return 'ucho'+sd
    if (y>=.2 and z<HZ-.35) or (WHO=='dracek' and a>.84 and z<1.0): return 'ocas'
    if z>HZ-.3: return 'hlava'
    if z<.25 and a>.1: return 'noha'+sd
    if a>.3 and z>.4: return 'ruka'+sd
    return 'telo'
def fuse1(parts,vox,it):
    bpy.ops.object.select_all(action='DESELECT')
    for p in parts: p.select_set(True)
    bpy.context.view_layer.objects.active=parts[0]
    if len(parts)>1: bpy.ops.object.join()
    o=bpy.context.object
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=vox; apply(o,m)
    m=o.modifiers.new('s','SMOOTH'); m.factor=.5; m.iterations=it; apply(o,m)
    bpy.ops.object.shade_smooth(); return o
def fuse(parts,vox=.028,it=10):
    HZ=globals()['HZ']; g={}
    for p in parts: g.setdefault(part_of(*p.location,HZ),[]).append(p)
    for q,sd in((-1,'L'),(1,'R')): g['noha'+sd].append(ell((q*(.34 if WHO=='krecek' else .25),-.04,.27),(.15,.17,.19)))
    for k,v in g.items(): PARTS[k]=fuse1(v,vox,it)
    return PARTS['hlava']
def tube(pts,r,m,taper=None):
    cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=6; cu.use_fill_caps=True
    s=cu.splines.new('NURBS'); s.points.add(len(pts)-1); s.use_endpoint_u=True; s.order_u=4
    for i,p in enumerate(pts): s.points[i].co=(*p,1); s.points[i].radius=taper[i] if taper else 1
    o=bpy.data.objects.new('t',cu); C.objects.link(o); cu.materials.append(m); return o
def front(o,x,z):
    bpy.context.view_layer.update(); ok,p,n,_=o.ray_cast(Vector((x,-9,z)),Vector((0,1,0))); return p,n
def ss(a,b,x): t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
def mix(a,b,t): return tuple(p*(1-t)+q*t for p,q in zip(a,b))
def inell(p,c,s,soft=.12):  # 1 uvnitr
    d=math.sqrt(sum(((p[i]-c[i])/s[i])**2 for i in range(3))); return 1-ss(1-soft,1+soft,d)
def mouth(body,z,w,h,depth,y):
    G_['m']=(z,w,h,depth,y); body.data.materials.append(skin); G_['b']=body
def mouth_variant(kind):
    z,w,h,depth,y=G_['m']; B=G_['b']; before=set(bpy.data.objects)
    body=B.copy(); body.data=B.data.copy(); C.objects.link(body)
    dark=mat('mouth',hexc('#5a1420'),.4)
    if kind=='zuby':
        tw=mat('zub',hexc('#fffdf4'),.18,.1,coat=.9); gm=mat('spara',hexc('#b9a99c'),.6)
        ys=[]; 
        pts=[]
        for k in range(17):
            u=-1+k/8; p,n=front(B,u*w*.80,z+h*.05); pts.append((u,Vector(p)))
        for row in(0,1):
            for k in range(6):
                u=-.83+k*.332; p,n=front(B,u*w*.80,z+h*(.22 if row==0 else -.18)); ell(Vector(p)+Vector((0,.004,0)),(w*.138,.022,h*.215*(1-.25*abs(u)*(1 if row else .3))),m=tw,seg=24)
        ring=[]
        for k in range(25):
            t=k/24*2*math.pi; uu=math.cos(t)*w*.98; zz=z+h*.03+math.sin(t)*h*.52; p,n=front(B,uu,zz); ring.append(Vector(p)+Vector(n)*.004)
        tube(ring,.016,mat('line',hexc('#4a1a1c'),.5))
        bk=ell((0,0,0),1,m=mat('tma',hexc('#6b2a30'),.6)); p,_=front(B,0,z); bk.location=Vector(p)+Vector((0,.035,h*.03)); bk.scale=(w*.93,.05,h*.48)
    elif kind in('smile','sad','chew'):
        pts=[]
        for k in range(13):
            u=-1+k/6; zz={'smile':z+h*.10+h*.62*(u*u-.6),'sad':z-h*.05-h*.5*(u*u-.6),'chew':z+h*.12*math.sin(k*1.5)}[kind]
            p,n=front(B,u*w*(.82 if kind!='chew' else .5),zz); pts.append(Vector(p)+Vector(n)*.004)
        tube(pts,.017,mat('line',hexc('#4a1a1c'),.5),[.5]+[1]*11+[.5])
    else:
        W,H,dz={'mid':(w*.72,h*.62,h*.10),'open':(w,h,0),'wide':(w*.86,h*1.22,h*.05)}[kind]
        c=ell((0,y,z+dz),(W,depth,H)); k=ell((0,y-.2,z+dz+H*1.55),(W*1.7,depth*3,H*1.6))
        if kind=='wide': k.location.z+=H*.35
        m=c.modifiers.new('b','BOOLEAN'); m.operation='DIFFERENCE'; m.object=k; m.solver='EXACT'; apply(c,m); bpy.data.objects.remove(k)
        m=c.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=.01; apply(c,m)
        m=c.modifiers.new('s','SMOOTH'); m.iterations=6; apply(c,m)
        c.data.materials.clear(); c.data.materials.append(dark); body.data.materials.append(dark)
        m=body.modifiers.new('b','BOOLEAN'); m.operation='DIFFERENCE'; m.object=c; m.solver='EXACT'; m.material_mode='TRANSFER'; apply(body,m); bpy.data.objects.remove(c)
        for a in list(body.data.color_attributes): body.data.color_attributes.remove(a)
        colour(body,G_['f'])
        ell((0,y+.07,z+dz-H*.66),(W*.60,depth*.66,H*.40),(12,0,0),mat('tongue',hexc('#f0708a'),.35,.3,.4))
    return [o for o in bpy.data.objects if o not in before]
def eyes(body,x,z,r,iris,rim): G_['e']=(body,x,z,r,iris,rim)
def eye_variant(kind):
    before=set(bpy.data.objects); body,x,z,r,iris,rim=G_['e']; sink=.45; look={'left':(-.34,0),'right':(.34,0)}.get(kind,(0,0))
    _eyes(body,x,z,r,iris,rim,look,sink,kind)
    return [o for o in bpy.data.objects if o not in before]
def _eyes(body,x,z,r,iris,rim,look,sink,kind):
    for sx in(-1,1):
        p,n=front(body,sx*x,z); c=Vector(p)+Vector((0,r*sink,0))
        m=bpy.data.materials.new('eye'); m.use_nodes=True; nt=m.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
        b.inputs['Roughness'].default_value=.08; b.inputs['Coat Weight'].default_value=1; b.inputs['Coat Roughness'].default_value=.02
        tc=nt.nodes.new('ShaderNodeTexCoord'); vm=nt.nodes.new('ShaderNodeVectorMath'); vm.operation='DISTANCE'
        d=Vector((sx*.22+look[0]-sx*.28,-1,look[1])).normalized(); vm.inputs[1].default_value=d
        rp=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Object'],vm.inputs[0]); nt.links.new(vm.outputs['Value'],rp.inputs[0]); nt.links.new(rp.outputs[0],b.inputs['Base Color'])
        e=rp.color_ramp.elements; e[0].position=.40; e[0].color=(.004,.003,.004,1); e[1].position=.44; e[1].color=(*mix(iris,(0,0,0),.35),1)
        for q,cc in((.66,iris),(.74,mix(iris,(0,0,0),.75)),(.78,(.9,.9,.92))): 
            k=e.new(q); k.color=(*cc,1)
        ell(c,(r,r*.9,r*1.1),m=m,seg=64)
        hi=mat('hi',(1,1,1),.2,emit=2.2)
        if kind in('closed','happy'): bpy.data.objects.remove(bpy.context.object)
        def on(dx,dz,rr):
            v=Vector((dx,-math.sqrt(1-dx*dx-dz*dz),dz)); q=c+Vector((v.x*r,v.y*r*.9,v.z*r*1.1)); o=ell(q,(rr,rr*.35,rr)); o.data.materials.append(hi)
        if kind not in('closed','happy'):
            if kind!='half': on(-.26,.36,r*.17)
            on(.22,-.3,r*.08)
        if kind in('closed','happy','half'):
            cc=G_['f'](Vector((p.x+sx*.02,p.y,z+r*1.12))); cc=hexc('#c9531f') if WHO=='panda' else cc; lm=mat('lid',tuple(min(1,q*1.02) for q in cc),.75,.1)
            F=(1.13,1.04,1.19); L=ell(c,(r*F[0],r*F[1],r*F[2]),m=lm,seg=64)
            if kind=='half':
                import bmesh
                bm=bmesh.new(); bm.from_mesh(L.data); bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,-1,.24),plane_no=(sx*.25,0,1),clear_inner=True); bm.to_mesh(L.data); bm.free()
            pts=[]
            for k in range(13):
                u=(-1+k/6)*(.80 if kind!='half' else .97); v={'closed':-.42+.42*u*u,'happy':.26-.62*u*u,'half':.24-.25*sx*u}[kind]
                yy=-math.sqrt(max(0,1-u*u-v*v)); 
                pass
                pts.append(c+Vector((u*r*F[0],yy*r*F[1],v*r*F[2]))*1.0)
            tube(pts,.021,rim,[.4]+[1]*11+[.4])
            if kind!='half': continue
            else: continue
        # horni vicko
        lid=ell(c+Vector((0,.012,.012)),(r*1.09,r*.98,r*1.19),m=rim,seg=64)
        k=ell(c,(9,9,9)); bpy.data.objects.remove(k)
        import bmesh
        bm=bmesh.new(); bm.from_mesh(lid.data)
        bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,-.1,.60),plane_no=(sx*.10,.55,1),clear_inner=True); bm.to_mesh(lid.data); bm.free()
def colour(o,f):
    if 'f' not in G_:
        f0=f; zc={'kralik':1.05,'krecek':.5}.get(WHO,1.17)
        fh=lambda p: f0(Vector((p.x,p.y,max(p.z,zc))))
        G_['f']=fh
        for k,q in PARTS.items():
            if q is not o: q.data.materials.append(skin); colour(q,f0)
        f=fh
    a=o.data.color_attributes.new('Col','FLOAT_COLOR','CORNER'); vc=[f(v.co) for v in o.data.vertices]
    for l in o.data.loops: a.data[l.index].color=(*vc[l.vertex_index],1)
    o.data.color_attributes.active_color=a
FUR={}
def fur(o,lenf,n,kids,L,down=.35,rad=.0034):
    A={k:sum(p.area for p in q.data.polygons) for k,q in PARTS.items()}; t=sum(A.values())
    for k,q in PARTS.items(): FUR[k]=fur1(q,(lambda p: lenf(Vector((p.x,p.y,max(p.z,{'kralik':1.05,'krecek':.5}.get(WHO,1.17)))))) if k=='hlava' else lenf,int(n*1.25*A[k]/t),kids,L,down,rad)
def fur1(o,lenf,n,kids,L,down,rad):
    import numpy as np
    rng=np.random.default_rng(3); me=o.data; me.calc_loop_triangles()
    V=np.array([v.co[:] for v in me.vertices]); N=np.array([v.normal[:] for v in me.vertices])
    q=np.array([lenf(v.co) for v in me.vertices]); col=np.zeros((len(V),3))
    ca=me.color_attributes['Col'].data
    for l in me.loops: col[l.vertex_index]=ca[l.index].color[:3]
    T=np.array([t.vertices[:] for t in me.loop_triangles])
    ar=np.linalg.norm(np.cross(V[T[:,1]]-V[T[:,0]],V[T[:,2]]-V[T[:,0]]),axis=1)*(q[T].min(1)>.02)
    M=n*kids; t=T[rng.choice(len(T),M,p=ar/ar.sum())]
    u=rng.random((M,2)); f=u.sum(1)>1; u[f]=1-u[f]; w=np.stack([1-u.sum(1),u[:,0],u[:,1]],1)[:,:,None]
    P=(V[t]*w).sum(1); Nn=(N[t]*w).sum(1); Nn/=np.linalg.norm(Nn,axis=1)[:,None]; ql=(q[t][:,:,None]*w).sum(1)[:,0]; cl=(col[t]*w).sum(1)
    # smer cesani: dolu po povrchu + jemne pramínky
    g=np.array([0,.15,-1.]); tg=g-Nn*(Nn@g)[:,None]
    fr=9.; wob=np.stack([np.sin(P[:,1]*fr+P[:,2]*fr*1.3),np.sin(P[:,2]*fr+P[:,0]*fr*1.1+1),np.sin(P[:,0]*fr*1.2+P[:,1]*fr+2)],1)
    tuft=V[rng.choice(len(V),5000)]
    from mathutils.kdtree import KDTree
    kd=KDTree(len(tuft)); [kd.insert(Vector(p),i) for i,p in enumerate(tuft)]; kd.balance()
    near=np.array([kd.find(Vector(p))[0][:] for p in P])
    ln=(L*ql*rng.uniform(.65,1.1,M))[:,None]
    d=Nn+tg*down*2+wob*.16+rng.normal(0,.10,(M,3)); d/=np.linalg.norm(d,axis=1)[:,None]
    K=5; pts=np.zeros((M,K,3)); 
    for k in range(K):
        s_=k/(K-1); p=P+d*ln*s_+tg*ln*.35*s_**2; pts[:,k]=p+(near-P)*(.45*s_**1.5)*np.minimum(1,ql*1.6)[:,None]
    hc=bpy.data.hair_curves.new('fur'); hc.add_curves([K]*M)
    hc.attributes['position'].data.foreach_set('vector',pts.astype('f').ravel())
    r=hc.attributes.get('radius') or hc.attributes.new('radius','FLOAT','POINT')
    r.data.foreach_set('value',np.tile(rad*np.array([1,.95,.8,.5,.12]),M).astype('f'))
    c=hc.attributes.new('hcol','FLOAT_COLOR','CURVE'); v=rng.uniform(.82,1.12,(M,1)); cc=np.clip(cl*v,0,.95); c.data.foreach_set('color',np.concatenate([cc,np.ones((M,1))],1).astype('f').ravel())
    ob=bpy.data.objects.new('fur',hc); C.objects.link(ob)
    h=bpy.data.materials.new('hair'); h.use_nodes=True; nt=h.node_tree; nt.nodes.clear()
    out=nt.nodes.new('ShaderNodeOutputMaterial'); hb=nt.nodes.new('ShaderNodeBsdfHairPrincipled'); hb.parametrization='COLOR'
    hb.inputs['Roughness'].default_value=.4; hb.inputs['Radial Roughness'].default_value=.7; hb.inputs['Random Roughness'].default_value=.2
    a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name='hcol'
    nt.links.new(a.outputs['Color'],hb.inputs['Color']); nt.links.new(hb.outputs[0],out.inputs[0]); hc.materials.append(h); return ob
skin=mat('skin',(1,1,1),.6,.15,attr=True)
UP=POSE=='up'
def arms(zs=0,w=.14,hand=.15,dn=(.49,-.12,.72)):
    o=[]
    for q in(-1,1):
        if UP: o+=[ell((q*.60,-.14,1.0+zs),(w,.15,.34),(0,q*130,0)),ell((q*.79,-.18,1.18+zs),hand)]
        else: o+=[ell((q*dn[0],dn[1],dn[2]),(w,.16,.32),(0,-q*33,0))]
    return o
def onarm(p,zs=0):
    if not UP or p.y>.15: return False
    a=Vector((.42,-.12,.84+zs)); b=Vector((.84,-.19,1.24+zs)); q=Vector((abs(p.x),p.y,p.z)); t=max(0,min(1,(q-a).dot(b-a)/(b-a).length_squared)); return (a+(b-a)*t-q).length<.185
def scarf(col,z,r,stripe=None):
    m=mat('scarf',col,.85)
    bpy.ops.mesh.primitive_torus_add(location=(0,-.02,z),major_radius=r,minor_radius=.1,major_segments=96,minor_segments=24); t=bpy.context.object; t.scale=(1,.88,.95); t.rotation_euler=(math.radians(8),0,0); bpy.ops.object.shade_smooth(); t.data.materials.append(m)
    return m

if WHO=='panda':
    R,W,D=hexc('#d9622b'),hexc('#fff3e2'),hexc('#3a2018')
    HZ=1.62
    P=[ell((0,0,HZ),(.80,.68,.66)),ell((0,-.52,HZ-.2),(.34,.26,.23)),
       ell((-.42,-.22,HZ-.2),(.36,.36,.32)),ell((.42,-.22,HZ-.2),(.36,.36,.32)),
       ell((0,.02,.62),(.46,.40,.56)),
       ell((-.24,-.10,.14),(.19,.27,.15)),ell((.24,-.10,.14),(.19,.27,.15)),
       *arms()]
    for s in(-1,1): P+=[ell((s*.60,.02,HZ+.56),(.25,.13,.29),(0,s*28,0))]
    tp=[(.2,.38,.30),(.62,.55,.22),(.98,.55,.30),(1.22,.5,.56),(1.28,.46,.86)]
    for i in range(22):
        t=i/21*(len(tp)-1); k=min(int(t),len(tp)-2); q=Vector(tp[k]).lerp(Vector(tp[k+1]),t-k); P.append(ell(q,.15+.09*math.sin(i/21*3.0)))
    b=fuse(P)
    mouth(b,HZ-.31,.17,.13,.2,-.74)
    def col(p):
        n=noise(p*5)*.04; c=R; x=abs(p.x)
        if p.z<1.05+n:
            lim=max(inell(p,(0,-.0,.1),(.6,.5,.24)),1 if x>.40+.12*ss(.9,.6,p.z) and p.y<.25 else 0)
            c=mix(c,D,lim); c=mix(c,D,inell(p,(0,-.42,.58),(.30,.3,.42))*.9)
        if p.y>.18 and p.x>.25 and p.z<1.35:   # ocas
            t=min(range(41),key=lambda i:(Vector(tp[min(int(i/10),3)]).lerp(Vector(tp[min(int(i/10),3)+1]),i/10-min(int(i/10),3))-p).length)
            c=mix(R,hexc('#8a3416') if t<36 else D,1 if (t//5)%2 or t>=36 else 0); 
            if (t//5)%2==0 and t<36: c=hexc('#f2a05c')
        if p.z>1.08:
            c=mix(c,W,inell((x,p.y,p.z),(0,-.62,HZ-.24),(.38,.5,.25)))
            c=mix(c,W,inell((x,p.y,p.z),(.60,-.40,HZ-.16),(.20,.6,.24))); c=mix(c,W,inell((x,p.y,p.z),(.34,-.6,HZ-.12),(.2,.5,.14)))
            c=mix(c,W,inell((x,p.y,p.z),(.30,-.6,HZ+.335),(.15,.5,.085),.25))
            if p.z>HZ+.44 and x>.35: c=mix(c,W,inell((x,p.y,p.z),(.60,-.12,HZ+.57),(.17,.10,.2),.2)); 
        if onarm(p): c=D
        return c
    colour(b,col)
    ey=(.33,HZ+.06,.185)
    def L(p):
        x=abs(p.x); 
        if p.z>1.08 and p.y<-.2:
            if inell((x,p.y,p.z),(ey[0],-.6,ey[1]),(.172,.5,.19),.02)>.5: return 0
            if inell((x,p.y,p.z),(0,-.8,HZ-.34),(.20,.25,.125),.02)>.5: return 0
            return .28+.5*ss(.35,.8,x)+.1*ss(-.6,-.2,p.y)
        if p.y>.18 and p.x>.3 and p.z<1.35: return 1
        return .62
    fur(b,L,14000,14,.15)
    eyes(b,*ey,hexc('#7a3d14'),mat('rim',hexc('#2a1410'),.5))
    p,_=front(b,0,HZ-.10); ell(p+Vector((0,.0,0)),(.095,.07,.066),m=mat('nose',hexc('#2a1412'),.25,coat=.8))
    scarf(hexc('#1fa39a'),1.10,.40)
    m=bpy.data.materials['scarf']; ell((-.17,-.44,1.02),(.09,.07,.09),m=m); ell((-.20,-.47,.82),(.085,.04,.19),(0,8,0),m=m); ell((-.08,-.47,.85),(.075,.04,.16),(0,-14,0),m=m)

if WHO=='krecek':
    O,W,K=hexc('#f0a848'),hexc('#fff6e8'),hexc('#f7a8a0')
    HZ=1.28
    P=[ell((0,0,HZ),(.80,.70,.64)),ell((0,-.02,.66),(.76,.66,.64)),ell((-.42,-.3,HZ-.2),(.40,.38,.32)),ell((.42,-.3,HZ-.2),(.40,.38,.32)),
       ell((0,-.60,HZ-.10),(.24,.2,.17)),ell((-.32,-.36,.10),(.18,.28,.10)),ell((.32,-.36,.10),(.18,.28,.10)),
       *[ell((q*.66,-.30,.74),(.13,.15,.27),(0,-q*30,0)) for q in(-1,1)]]
    for s in(-1,1): P.append(ell((s*.54,.04,HZ+.58),(.23,.10,.24),(0,s*25,0)))
    b=fuse(P)
    mouth(b,HZ-.25,.13,.11,.2,-.80)
    def col(p):
        x=abs(p.x); c=O
        c=mix(c,hexc('#c9742a'),inell((x,p.y,p.z),(0,0,HZ+.62),(.13,1.2,.34),.4)*.9)
        c=mix(c,W,inell((x,p.y,p.z),(.30,-.75,HZ-.22),(.50,.62,.25),.15))
        c=mix(c,W,inell((x,p.y,p.z),(0,-.6,HZ+.05),(.10,.5,.36),.3))
        c=mix(c,W,inell(p,(0,-.62,.60),(.52,.6,.56),.12))
        if p.z<.2 and p.y<-.35: c=K
        if p.z>HZ+.42 and x>.35: c=mix(c,K,inell((x,p.y,p.z),(.54,-.10,HZ+.58),(.15,.09,.16),.2))
        if x>.6 and p.z<.62: c=mix(c,W,ss(.62,.54,p.z))
        return c
    colour(b,col); ey=(.31,HZ+.10,.17)
    def L(p):
        x=abs(p.x)
        if inell((x,p.y,p.z),(ey[0],-.65,ey[1]),(.185,.5,.2),.02)>.5: return 0
        if inell((x,p.y,p.z),(0,-.85,HZ-.28),(.16,.25,.11),.02)>.5: return 0
        if p.z<.2 and p.y<-.35: return 0.03
        if inell((x,p.y,p.z),(.25,-.84,.76),(.14,.15,.13),.1)>.5: return .05
        if p.z>HZ+.42 and x>.38: return .25
        return .34+.4*ss(.3,.8,x)
    fur(b,L,16000,12,.12)
    eyes(b,*ey,hexc('#3a1c10'),mat('rim',hexc('#5a2c14'),.5))
    p,_=front(b,0,HZ-.02); ell(p,(.07,.05,.05),m=mat('nose',hexc('#f0788a'),.25,.3,coat=.8))
    # slunecnicove seminko

if WHO=='dracek':
    G,Y,T=hexc('#4cc3a5'),hexc('#ffe9a8'),hexc('#2a8f88')
    HZ=1.60
    P=[ell((0,0,HZ),(.74,.66,.64)),ell((0,-.46,HZ-.2),(.48,.34,.28)),ell((-.36,-.2,HZ-.18),(.34,.34,.3)),ell((.36,-.2,HZ-.18),(.34,.34,.3)),
       ell((0,.02,.62),(.50,.44,.56)),ell((-.30,-.14,.15),(.2,.3,.16)),ell((.30,-.14,.15),(.2,.3,.16)),
       *(arms(.02,.12,.13) if UP else [ell((-.55,-.16,.80),(.12,.13,.28),(0,50,0)),ell((.55,-.16,.80),(.12,.13,.28),(0,-50,0)),ell((-.72,-.2,.66),.13),ell((.72,-.2,.66),.13)])]
    tp=[(0,.3,.3),(.4,.6,.2),(.85,.5,.18),(1.1,.25,.32),(1.12,.1,.6)]
    for i in range(30):
        t=i/29*4; k=min(int(t),3); P.append(ell(Vector(tp[k]).lerp(Vector(tp[k+1]),t-k),.26*(1-i/29)+.06))
    b=fuse(P,.024,14)
    mouth(b,HZ-.30,.25,.16,.24,-.76)
    spots=[(.45,-.3,HZ+.46,.11),(-.5,-.2,HZ+.42,.13),(-.3,-.35,HZ+.52,.07),(.62,-.2,HZ+.22,.08),(.2,-.3,HZ+.58,.06),(-.66,-.2,HZ+.14,.07)]
    def col(p):
        x=abs(p.x); c=mix(G,T,ss(.1,.6,p.y)*.5)
        for s in spots: c=mix(c,T,1-ss(s[3]*.8,s[3],math.hypot(p.x-s[0],p.z-s[2])) if p.y<.3 else 0)
        if p.z<1.15: c=mix(c,Y,inell(p,(0,-.5,.60),(.36,.5,.50),.06)); c=mix(c,mix(Y,hexc('#e0b860'),.6),(ss(.36,.5,abs((p.z*6)%1-.5)))*inell(p,(0,-.5,.60),(.34,.5,.48),.06))
        c=mix(c,mix(G,Y,.45),inell((x,p.y,p.z),(0,-.8,HZ-.26),(.5,.42,.26),.35)*.8) if p.z>1.1 else c
        c=mix(c,hexc('#ff9d8a'),(1-ss(.05,.17,math.hypot(x-.53,p.z-HZ+.15)))*.75 if p.y<0 else 0)
        return c
    colour(b,col); sk=bpy.data.materials['skin']; bs=next(n for n in sk.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); bs.inputs['Roughness'].default_value=.38; bs.inputs['Subsurface Weight'].default_value=.3; bs.inputs['Coat Weight'].default_value=.25; bs.inputs['Coat Roughness'].default_value=.3
    eyes(b,.29,HZ+.12,.2,hexc('#e88a1a'),mat('rim',hexc('#2a8f88'),.4))
    nm=mat('no',hexc('#1d5f5c'),.5)
    for s in(-1,1):
        p,_=front(b,s*.10,HZ-.07); ell(p,(.028,.02,.022),m=nm)
        h=mat('horn',hexc('#fff0c9'),.35,.3)
        tube([(s*.36,.0,HZ+.48),(s*.42,.02,HZ+.64),(s*.50,.04,HZ+.74),(s*.50,.02,HZ+.84)],.12,h,[1,.95,.75,.4]); ell((s*.50,.02,HZ+.84),.049,m=h)
        # usi-ploutvicky
        ell((s*.82,.08,HZ+.12),(.22,.05,.13),(0,-s*28,s*12),mat('fin',hexc('#ff8f6b'),.4,.4))
        ell((s*.74,.07,HZ+.11),(.2,.07,.10),(0,-s*28,s*12),mat('fin2',G,.4,.3))
        wm=mat('wing',hexc('#ff8f6b'),.4,.4)
        for a,l in((62,.42),(30,.40),(-2,.34)):
            r=math.radians(a); ell((s*(.46+math.cos(r)*l*.75),.42,.92+math.sin(r)*l*.75),(l*.8,.045,.15),(0,-s*a,0),wm)
    sp=mat('spike',hexc('#ff8f6b'),.4,.4)
    for i,(y,z,r) in enumerate([(-.36,HZ+.60,.09),(-.14,HZ+.68,.12),(.12,HZ+.68,.12)]): ell((0,y,z),(.05,r,r*1.35),(-20+i*18,0,0),sp)
    ell((1.13,.07,.72),(.13,.05,.16),(0,0,0),sp)

def chain(tp,n,rf,flat=None):
    out=[]
    for i in range(n):
        t=i/(n-1)*(len(tp)-1); k=min(int(t),len(tp)-2); q=Vector(tp[k]).lerp(Vector(tp[k+1]),t-k); r=rf(i/(n-1)); out.append(ell(q,r))
    return out
def M3(p,s=1): return (p.x*s,p.y,p.z)
def base(HZ,arms=True):
    P=[ell((0,0,HZ),(.76,.66,.64)),ell((-.36,-.24,HZ-.2),(.36,.34,.30)),ell((.36,-.24,HZ-.2),(.36,.34,.30)),
       ell((0,.02,.62),(.46,.40,.56)),ell((-.25,-.16,.13),(.2,.29,.145)),ell((.25,-.16,.13),(.2,.29,.145))]
    return P
def bald(p,ey,r,mz,mw,mh):
    q=(abs(p.x),p.y,p.z)
    return inell(q,(ey[0],-.62,ey[1]),(r*.93,.5,r*1.03),.02)>.5 or inell(q,(0,-.85,mz),(mw,.3,mh),.02)>.5

if WHO=='pes':
    B,W,D=hexc('#c98245'),hexc('#fff5e6'),hexc('#6e3d20'); HZ=1.60
    P=base(HZ)+[ell((0,-.54,HZ-.19),(.35,.32,.24)),*arms()]
    ear=[(.50,.02,HZ+.50),(.76,-.02,HZ+.42),(.90,-.06,HZ+.12),(.92,-.10,HZ-.18),(.90,-.12,HZ-.34)]
    for s_ in(-1,1):
        for i in range(22):
            t=i/21*4; k=min(int(t),3); q=Vector(ear[k]).lerp(Vector(ear[k+1]),t-k); P.append(ell((q.x*s_,q.y,q.z),(.10,.15+.08*math.sin(i/21*3.1),.13)))
    tl=[(.2,.4,.35),(.55,.5,.5),(.78,.46,.78),(.80,.4,1.0)]
    P+=chain(tl,20,lambda t:.15-.05*t)
    b=fuse(P); mouth(b,HZ-.34,.20,.15,.22,-.83)
    def col(p):
        x=abs(p.x); q=(x,p.y,p.z); c=B; n=noise(p*4)*.05
        if p.z>1.08 and x<.80:
            c=mix(c,W,inell(q,(0,-.7,HZ-.22),(.46,.55,.28),.14))
            c=mix(c,W,1-ss(.09,.15,x+n+(p.z-HZ)*.04) if p.y<.2 else 0)
            if p.x>0: c=mix(c,D,inell(q,(.36,-.6,HZ+.12),(.29,.6,.33),.12))
        if p.z<1.12 and x<.8:
            c=mix(c,W,inell(p,(0,-.45,.62),(.34,.42,.60),.12)); 
            if p.z<.34+n: c=mix(c,W,ss(.36,.28,p.z) if p.y<.3 else 0)
            if x>.40: c=mix(c,W,ss(.62,.54,p.z) if p.y<.2 else 0)
        if onarm(p): c=W if x>.74 else B
        elif x>.66 and p.z>1.05: c=mix(c,D,ss(.68,.77,x) if p.y<.28 else 0)
        if p.y>.28 and p.x>.3 and p.z<1.25 and p.z>.88: c=W
        return c
    colour(b,col); ey=(.31,HZ+.08)
    def L(p):
        if bald(p,ey,.185,HZ-.37,.21,.135) and p.y<-.2 and p.z>1.1: return 0
        x=abs(p.x)
        if x>.74 and p.z>1.1: return .55
        if p.z>1.1 and p.y<-.2: return .26+.35*ss(.35,.75,x)
        return .5
    fur(b,L,15000,12,.13,.5)
    eyes(b,*ey,.185,hexc('#6b3a16'),mat('rim',hexc('#3a2013'),.5))
    p,_=front(b,0,HZ-.07); ell(p+Vector((0,.01,0)),(.12,.085,.083),m=mat('nose',hexc('#241613'),.22,coat=.9))
    scarf(hexc('#e2453c'),1.10,.41)
    g=mat('tag',hexc('#f3b52f'),.25,metal=.9); ell((0,-.50,.93),(.10,.03,.10),m=g)

if WHO=='kocka':
    W,O,D=hexc('#fff7ec'),hexc('#f29a45'),hexc('#51423f'); HZ=1.58
    P=base(HZ)+[ell((0,-.54,HZ-.2),(.25,.18,.17)),*arms(0,.13,.145)]
    for s_ in(-1,1):
        for i in range(16):
            t=i/15; P.append(ell((s_*(.44+.14*t),.02,HZ+.42+.50*t),(.27*(1-t)+.045,.11*(1-t)+.04,.10)))
    tl=[(-.15,.4,.3),(-.6,.55,.22),(-.95,.5,.42),(-1.02,.45,.80),(-.84,.42,1.10)]
    P+=chain(tl,26,lambda t:.125-.02*t)
    b=fuse(P,.026,8); mouth(b,HZ-.31,.13,.11,.2,-.74)
    def col(p):
        x=abs(p.x); q=(x,p.y,p.z); c=W; n=noise(p*3.5)*.10
        if p.z>1.10:
            if p.x<0: c=mix(c,O,ss(.10,.17,x+n*.6-(HZ+.15-p.z)*.5)*ss(HZ-.17,HZ-.07,p.z+n*.5))
            else: c=mix(c,D,ss(.12,.19,x+n*.6-(HZ+.15-p.z)*.5)*ss(HZ-.12,HZ-.02,p.z+n*.5))
            if onarm(p): c=W
            for k in(0,1,2):
                if p.x<-.05 and p.z>HZ+.25: c=mix(c,hexc('#c96a24'),(1-ss(.025,.05,abs(x-.16-k*.13)))*ss(HZ+.28,HZ+.36,p.z)*(1 if p.z<HZ+.58 and x<.5 else 0)*.8)
            if p.z>HZ+.40 and p.y<-.0: 
                h=(p.z-HZ-.46)/.34; 
                if 0<h<1: c=mix(c,hexc('#f7b0a8'),1-ss(.10,.16,abs(x-.45-.09*h)+h*.12))
        else:
            if math.hypot(p.x+.40,p.z-.80+n)<.24 and p.y>-.36: c=O
            if p.x>.2 and p.z<.62+n and p.z>.28 and p.y>-.34: c=D
        if p.y>.28 and p.x<-.42 and p.z<1.35:
            c=O if int(p.z*6+p.x*2+9)%2 else hexc('#c96a24')
            if p.z>1.0: c=W
        return c
    colour(b,col); ey=(.33,HZ+.05)
    def L(p):
        if bald(p,ey,.20,HZ-.34,.15,.11) and p.y<-.2 and p.z>1.1: return 0
        x=abs(p.x)
        if p.z>HZ+.5: return .28
        if p.z>1.1 and p.y<-.2: return .26+.5*ss(.35,.75,x)
        return .5
    fur(b,L,15000,12,.135)
    eyes(b,*ey,.20,hexc('#4fae4a'),mat('rim',hexc('#3a2a28'),.5))
    p,_=front(b,0,HZ-.12); ell(p,(.065,.045,.045),m=mat('nose',hexc('#ee7f8c'),.25,.3,coat=.8))
    wh=mat('wh',hexc('#ffffff'),.4)
    for s_ in(-1,1):
        for k,dz in enumerate((.07,0,-.07)):
            p,_=front(b,s_*.30,HZ-.22+dz*.5); p=Vector(p); tube([p,p+Vector((s_*.18,-.12,dz*.8+.02)),p+Vector((s_*.40,-.10,dz*1.8)),p+Vector((s_*.56,-.02,dz*2.4-.03))],.0075,wh,[1,1,.8,.2])
    scarf(hexc('#e85d9a'),1.09,.40)
    g=mat('bell',hexc('#f5bb35'),.22,metal=.9); ell((0,-.50,.97),.095,m=g); ell((0,-.588,.95),(.018,.012,.018),m=mat('bk',hexc('#3a2410'))); ell((0,-.575,.915),(.008,.02,.035),m=bpy.data.materials['bk'])

if WHO=='kralik':
    G,W,K=hexc('#b9aec0'),hexc('#fffaf5'),hexc('#f9b4b8'); HZ=1.46
    P=base(HZ)+[ell((0,-.54,HZ-.17),(.28,.2,.19)),ell((0,0,.56),(.52,.44,.50)),ell((-.30,-.32,.12),(.19,.40,.13)),ell((.30,-.32,.12),(.19,.40,.13)),
       *(arms(-.12,.13,.14) if UP else arms(-.12,.12,.14,(.47,-.18,.66))),ell((.42,.46,.42),.21)]
    def er(pts,sg):
        for i in range(26):
            t=i/25*(len(pts)-1); k=min(int(t),len(pts)-2); q=Vector(pts[k]).lerp(Vector(pts[k+1]),t-k); r=.115+.075*math.sin(min(1,i/25*1.05)*2.9); P.append(ell(q,(r,.085,.11)))
    e1=[(-.28,.04,HZ+.48),(-.33,.05,HZ+.80),(-.38,.06,HZ+1.10),(-.40,.04,HZ+1.34)]
    e2=[(.28,.04,HZ+.48),(.36,.05,HZ+.80),(.46,.04,HZ+1.02),(.70,-.04,HZ+1.10),(.88,-.10,HZ+.92)]
    er(e1,-1); er(e2,1)
    b=fuse(P,.028,8); mouth(b,HZ-.30,.15,.12,.2,-.76)
    def dist(p,pts): return min((Vector(pts[min(int(i/8),len(pts)-2)]).lerp(Vector(pts[min(int(i/8),len(pts)-2)+1]),i/8-min(int(i/8),len(pts)-2))-Vector((p.x,pts[0][1],p.z))).length for i in range(3,8*(len(pts)-1)-2))
    def col(p):
        x=abs(p.x); q=(x,p.y,p.z); c=G
        if p.z>1.0 and p.z<HZ+.62:
            c=mix(c,W,inell(q,(.14,-.7,HZ-.22),(.40,.5,.24),.14)); c=mix(c,W,inell(q,(0,-.6,HZ+.22),(.085,.5,.28),.3))
            c=mix(c,hexc('#ffa9b4'),(1-ss(.05,.16,math.hypot(x-.53,p.z-HZ+.17)))*.7 if p.y<0 else 0)
        if p.z<1.02:
            c=mix(c,W,inell(p,(0,-.5,.55),(.36,.46,.46),.12))
            if p.z<.28 and p.y<-.42: c=W
            if p.y>.34 and p.x>.25: c=W
            if x>.42 and p.z<.55 and p.y<.2: c=W
        if p.z>HZ+.56 and p.y<.0: c=mix(c,K,1-ss(.075,.115,dist(p,e1 if p.x<0 else e2)))
        return c
    colour(b,col); ey=(.32,HZ+.09)
    def L(p):
        if bald(p,ey,.185,HZ-.33,.17,.12) and p.y<-.2 and p.z>1.0: return 0
        x=abs(p.x)
        if p.z>HZ+.56: return .22 if p.y<0 else .4
        if p.y>.34 and p.x>.25 and p.z<.7: return .9
        if p.z>1.0 and p.y<-.2: return .28+.45*ss(.35,.75,x)
        return .55
    fur(b,L,16000,12,.13)
    eyes(b,*ey,.185,hexc('#4a78c9'),mat('rim',hexc('#4a3f55'),.5))
    p,_=front(b,0,HZ-.07); ell(p,(.07,.05,.048),m=mat('nose',hexc('#f07f93'),.25,.3,coat=.8))
    tm=mat('tooth',hexc('#fffdf6'),.25,.1,coat=.5)
    for s_ in(-1,1): ell((s_*.036,-.735,HZ-.235),(.038,.025,.062),m=tm)

# scena
import os
bg={'panda':'#bfe6df','krecek':'#ffe0b8','dracek':'#dcd2f7','pes':'#cfe8b8','kocka':'#ffd3df','kralik':'#fdeab0'}[WHO]
fm=mat('floor',hexc(bg),.9)
bpy.ops.mesh.primitive_plane_add(size=40); f=bpy.context.object; f.data.materials.append(fm); f.visible_camera=False; S.render.film_transparent=True
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; wb=w.node_tree.nodes.get('Background') or w.node_tree.nodes.new('ShaderNodeBackground'); wb.inputs[0].default_value=(*mix(hexc(bg),(1,1,1),.5),1); wb.inputs[1].default_value=.85
wo=next((n for n in w.node_tree.nodes if n.type=='OUTPUT_WORLD'),None) or w.node_tree.nodes.new('ShaderNodeOutputWorld'); w.node_tree.links.new(wb.outputs[0],wo.inputs[0])
def area(loc,e,size,col,tgt=(0,0,1)):
    l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=size; l.color=col; o=bpy.data.objects.new('l',l); C.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
area((-3,-4,4.5),260,2.5,(1,.95,.87)); area((4,-3,2),70,3,(.85,.92,1)); area((1.5,3.5,4),330,2,(1,.93,.85))
cd=bpy.data.cameras.new('c'); cd.lens=70; cam=bpy.data.objects.new('c',cd); C.objects.link(cam); S.camera=cam
tz={'krecek':1.0,'kralik':1.36}.get(WHO,1.2)
cam.location=(-.35,-8.3 if WHO=='kralik' else -7.4,tz+.55); cam.rotation_euler=(Vector((.08,0,tz))-cam.location).to_track_quat('-Z','Y').to_euler()
S.render.engine='CYCLES'; cy=S.cycles; cy.samples=SPP; cy.use_denoising=True; S.render.use_persistent_data=True; cy.max_bounces=8; cy.device='CPU'; S.render.threads_mode='AUTO'
S.cycles_curves.shape='RIBBONS'
S.render.resolution_x=RES; S.render.resolution_y=int(RES*1.15); S.view_settings.view_transform='Standard'


from bpy_extras.object_utils import world_to_camera_view as wcv
import numpy as np
W_,H_=S.render.resolution_x,S.render.resolution_y
def px(v): q=wcv(S,cam,Vector(v)); return (q.x,q.y)
b=G_['b']; _,ex,ez,er,_,_=G_['e']; mz,mw,mh,md,my=G_['m']; bpy.context.view_layer.update()
known=set(PARTS.values())|set(FUR.values()); SK={k:[q] for k,q in PARTS.items()}
for k,q in FUR.items(): SK[k].append(q)
def wbox(o): return [o.matrix_world@Vector(c) for c in o.bound_box]
for o in list(bpy.data.objects):
    if o in known or o.type not in('MESH','CURVE') or o is f: continue
    bb=wbox(o); c=sum(bb,Vector())/8
    if WHO=='dracek' and c.y>.36 and abs(c.x)<.95 and c.z<1.5: k='kridlo'+('L' if c.x<0 else 'R')
    elif WHO=='dracek' and c.x>1: k='ocas'
    else: k='hlava' if c.z>HZ-.47 else 'telo'
    SK.setdefault(k,[]).append(o)
EK=['open','left','right','half','closed','happy']; MK=['smile','sad','chew','mid','open','wide','zuby']
ev={k:eye_variant(k) for k in EK}; mv={k:mouth_variant(k) for k in MK}; VAR=[o for d in(ev,mv) for v in d.values() for o in v]
ALL=[o for v in SK.values() for o in v]+VAR
def vis(k,e='open',m='smile'):
    for o in ALL: o.hide_render=True; o.visible_camera=True
    for o in SK[k]: o.hide_render=False
    if k=='hlava':
        b.hide_render=True
        for o in ev[e]+mv[m]: o.hide_render=False
os.makedirs(OUT,exist_ok=True); meta={'w':W_,'h':H_,'d':{},'p':{}}
def rend(name,bx,where):
    R=S.render; R.use_border=True; R.use_crop_to_border=True
    x0,x1=max(0,math.floor(bx[0]*W_)),min(W_,math.ceil(bx[1]*W_)); y0,y1=max(0,math.floor(bx[2]*H_)),min(H_,math.ceil(bx[3]*H_))
    R.border_min_x,R.border_max_x,R.border_min_y,R.border_max_y=x0/W_+1e-5,x1/W_,y0/H_+1e-5,y1/H_
    where[name]=[x0,H_-y1]; R.filepath=f'{OUT}/{WHO}_{name}.png'; bpy.ops.render.render(write_still=True)
def pbox(objs,m=.13):
    q=[px(c) for o in objs for c in wbox(o)]; return (min(a[0] for a in q)-m/8,max(a[0] for a in q)+m/8,min(a[1] for a in q)-m/8,max(a[1] for a in q)+m/8)
JEN=os.environ.get('JEN')
if JEN: json_=json.load(open(f'{OUT}/{WHO}.json'))
for k in ([] if JEN else SK): vis(k); rend(k,pbox(SK[k]),meta['d'])
def box(x,z0,z1,y): a=px((-x,y,z0)); c=px((x,y,z1)); return (a[0],c[0],a[1],c[1])
eb=box(ex+er*1.45,ez-er*1.5,ez+er*1.55,-.75); mb=box(mw*1.5,mz-mh*1.75,mz+mh*1.25,-.85)
for k in ([q for q in EK if q in JEN.split(',')] if JEN else EK[1:]): vis('hlava',e=k); rend('e_'+k,eb,meta['p'])
if JEN: sys.exit()
for k in MK[1:]: vis('hlava',m=k); rend('m_'+k,mb,meta['p'])
def P_(v): q=px(v); return [round(q[0]*W_,1),round((1-q[1])*H_,1)]
hv=[v.co for v in b.data.vertices]; hx=max((v.z for v in hv if abs(v.x)<.12),default=2)
armz={'kralik':.82,'krecek':.95}.get(WHO,.93); armx={'krecek':.58,'kralik':.34,'dracek':.40}.get(WHO,.35)
earb={'pes':(.56,HZ+.44),'kralik':(.28,HZ+.5),'panda':(.52,HZ+.44),'krecek':(.48,HZ+.46),'kocka':(.46,HZ+.44)}.get(WHO)
tb={'pes':(.25,.4,.35),'kocka':(-.2,.4,.3),'kralik':(.35,.4,.42),'panda':(.25,.4,.3),'krecek':(0,.4,.3),'dracek':(.1,.3,.3)}[WHO]
A={'krk':P_((0,-.1,HZ-.52)),'nos':P_((0,-.8,HZ-.08)),'okoL':P_((-ex,-.7,ez)),'okoR':P_((ex,-.7,ez)),'pusa':P_((0,-.8,mz)),'temeno':P_((0,-.1,hx)),'pas':P_((0,-.1,.28)),'bricho':P_((0,-.5,.6)),'nohy':P_((0,-.3,0)),'obojek':P_((0,-.45,HZ-.52)),'ocas':P_(tb)}
for q,sd in((-1,'L'),(1,'R')):
    A['ruka'+sd]=P_((q*armx,-.12,armz)); A['noha'+sd]=P_((q*.26,-.1,.34)); A['tlapka'+sd]=P_((q*(armx+.28),-.2,armz-.48))
    if earb: A['ucho'+sd]=P_((q*earb[0],0,earb[1]))
    A['kridlo'+sd]=P_((q*.40,.42,.9))
meta['a']=A; meta['u']=round(W_*(px((1,-.4,1))[0]-px((0,-.4,1))[0]),1); meta['er']=round(er*W_*(px((1,-.7,1))[0]-px((0,-.7,1))[0]),1)
json.dump(meta,open(f'{OUT}/{WHO}.json','w'))
