"город: панельки, деревья, машины, снег, дымка"
from lib3d import *
HAZE=(.50,.60,.78)
HD=15000.
def finish():
    "воздушная дымка на все материалы: по дальности от камеры"
    for m in bpy.data.materials:
        try: m.cycles.emission_sampling='NONE'
        except Exception: pass
        if not m.use_nodes or m.get('nohaze') or m.get('hz'): continue
        t=m.node_tree; o=[n for n in t.nodes if n.type=='OUTPUT_MATERIAL'][0]
        if not o.inputs[0].links: continue
        src=o.inputs[0].links[0].from_socket; n=t.nodes.new
        cd=n('ShaderNodeCameraData'); a=n('ShaderNodeMath'); a.operation='DIVIDE'; a.inputs[1].default_value=-HD
        e=n('ShaderNodeMath'); e.operation='EXPONENT'; s=n('ShaderNodeMath'); s.operation='SUBTRACT'; s.inputs[0].default_value=1
        lp=n('ShaderNodeLightPath'); k=n('ShaderNodeMath'); k.operation='MULTIPLY'; em=n('ShaderNodeEmission'); em.inputs[0].default_value=(*HAZE,1); em.inputs[1].default_value=1.
        mx=n('ShaderNodeMixShader'); L=t.links.new
        L(cd.outputs['View Distance'],a.inputs[0]); L(a.outputs[0],e.inputs[0]); L(e.outputs[0],s.inputs[1]); L(s.outputs[0],k.inputs[0]); L(lp.outputs['Is Camera Ray'],k.inputs[1])
        L(k.outputs[0],mx.inputs[0]); L(src,mx.inputs[1]); L(em.outputs[0],mx.inputs[2]); L(mx.outputs[0],o.inputs[0]); m['hz']=1
class MB:
    "сборщик меша с материалами"
    def __init__(s): s.v=[];s.f=[];s.m=[];s.n=0
    def quad(s,a,b,c,d,m): s.v+= [a,b,c,d]; s.f.append((s.n,s.n+1,s.n+2,s.n+3)); s.m.append(m); s.n+=4
    def box(s,x0,y0,z0,x1,y1,z1,m,skip=''):
        p=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
        F=dict(b=(0,3,2,1),t=(4,5,6,7),s=(0,1,5,4),e=(1,2,6,5),n=(2,3,7,6),w=(3,0,4,7)); mm=m if isinstance(m,dict) else {}
        for k,q in F.items():
            if k in skip: continue
            s.quad(*[p[i] for i in q],mm.get(k,mm.get('*',0)) if mm else m)
    def build(s,name,mats,smooth=False):
        me=bpy.data.meshes.new(name); me.from_pydata(s.v,[],s.f); 
        for m in mats: me.materials.append(m)
        me.polygons.foreach_set('material_index',s.m); me.update(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
        if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
        return o
M={}
def snowmat(name='snow',sc=1.,col=(.86,.89,.95)):
    m=N(name); v=m.co('Object'); big=m.noise(.05*sc,4,.55,v); mid=m.noise(1.3*sc,5,.6,v); fin=m.noise(22*sc,3,.7,v)
    c=m.ramp(big,[(.3,tuple(x*.9 for x in col)),(.7,col)]); m.set(col=c,rough=.62,sss=.0,spec=.35)
    h=m.math('ADD',m.math('MULTIPLY',mid,.75),m.math('MULTIPLY',fin,.12)); m.bump(h,.55,.16); return m.m
def mats():
    M['snow']=snowmat('snow',1.,(.80,.83,.90)); M['gsnow']=snowmat('gsnow',.25,(.60,.64,.73))
    m=N('panel'); oi=m.n('ShaderNodeObjectInfo'); c=m.ramp(oi.outputs['Random'],[(0,(.56,.52,.45)),(.22,(.62,.60,.56)),(.42,(.50,.53,.55)),(.6,(.66,.56,.42)),(.8,(.58,.60,.64)),(1,(.68,.63,.52))],'CONSTANT')
    n=m.noise(.35,6,.65,m.co('Object',(1,1,.35))); dirt=m.ramp(n,[(.3,(.68,.66,.64)),(.62,(1,1,1))]); mx=m.n('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=.8; m.l(c,mx.inputs[6]); m.l(dirt,mx.inputs[7]); m.set(col=mx.outputs[2],rough=.9); M['panel']=m.m
    M['seam']=pbr('seam',(.20,.19,.18),.95); M['trim']=pbr('trim',(.72,.72,.70),.7); M['frame']=pbr('frame',(.85,.86,.86),.45)
    # окна: часть горит тёплым
    m=N('win'); oi=m.n('ShaderNodeObjectInfo'); g=m.n('ShaderNodeNewGeometry'); r=m.math('FRACT',m.math('ADD',g.outputs['Random Per Island'],oi.outputs['Random']))
    lit=m.math('GREATER_THAN',r,.70); wc=m.ramp(m.math('FRACT',m.math('MULTIPLY',r,37.)),[(0,(1,.55,.22)),(.5,(1,.68,.36)),(.8,(1,.80,.55)),(.93,(.55,.7,1))],'CONSTANT')
    m.set(col=(.035,.045,.06),rough=.08,spec=.8,em=wc,ems=m.math('MULTIPLY',lit,1.9)); M['win']=m.m
    M['balA']=pbr('balA',(.30,.42,.50),.7); M['balB']=pbr('balB',(.62,.42,.28),.7); M['door']=pbr('door',(.16,.10,.07),.6); M['roofs']=snowmat('roofs',.5,(.74,.77,.82))
    m=N('road'); n=m.noise(.25,5,.6,m.co('Object',(1,1,1))); m.set(col=m.ramp(n,[(.3,(.045,.045,.05)),(.7,(.15,.15,.165))]),rough=.75); M['road']=m.m
    M['mark']=pbr('mark',(.72,.73,.76),.8); M['bark']=pbr('bark',(.16,.125,.10),.9); M['birch']=pbr('birch',(.66,.64,.60),.8,var=(3,.75)); M['twig']=pbr('twig',(.30,.25,.24),.9)
    m=N('car'); oi=m.n('ShaderNodeObjectInfo'); m.set(col=m.ramp(oi.outputs['Random'],[(0,(.6,.61,.62)),(.25,(.05,.05,.06)),(.42,(.35,.03,.03)),(.56,(.05,.10,.28)),(.7,(.75,.75,.74)),(.85,(.16,.20,.17))],'CONSTANT'),rough=.25,metal=.3,coat=.6); M['car']=m.m
    M['glassd']=pbr('glassd',(.02,.025,.03),.06,spec=.8); M['tyre']=pbr('tyre',(.02,.02,.02),.9); M['fir']=pbr('fir',(.035,.075,.045),.85,var=(2,.5)); M['iron']=pbr('iron',(.14,.15,.17),.55,metal=.6)
    for k,c in dict(red=(.62,.05,.04),blue=(.04,.16,.50),yel=(.85,.52,.04),grn=(.06,.34,.14)).items(): M[k]=pbr('p'+k,c,.45,bump=(14,.08),var=(3,.35))
    M['brick']=pbr('brick',(.38,.20,.15),.9,var=(1,.4)); M['garl']=emis('garl',(1,.72,.38),14)
def house(name,nx,fl,depth=12.,loggia=(2,3),detail=True):
    "панелька: nx окон по фасаду, fl этажей. фасад по X, центр в нуле"
    b=MB(); P,SE,T,F,W,BA,BB,D,SN=range(9); dx=3.2;dz=2.8;z0=1.4; L=nx*dx; x0=-L/2; H=z0+fl*dz; rng=random.Random(name)
    for side in (-1,1):
        y=side*depth/2; o=side
        def q(a,c,z,zz,off,m):
            p=[(a,y+o*off,z),(c,y+o*off,z),(c,y+o*off,zz),(a,y+o*off,zz)]; b.quad(*(p if side<0 else p[::-1]),m)
        q(x0,x0+L,0,z0,.04,SE)
        for i in range(nx):
            for j in range(fl):
                a=x0+i*dx; z=z0+j*dz; en=(i%6==2 and side>0)
                lg=(i%6 in loggia) if side<0 else (i%6 in (4,5)); ww=1.7 if (i%2) else 1.3; wa=a+(dx-ww)/2; wz=z+.85; wh=1.45
                if en: wz+=.9; wh=.9
                # панель вокруг окна
                e=.02
                q(a+e,a+dx-e,z+e,wz,0,P);q(a+e,a+dx-e,wz+wh,z+dz-e,0,P);q(a+e,wa,wz,wz+wh,0,P);q(wa+ww,a+dx-e,wz,wz+wh,0,P)
                if detail: # швы
                    q(a-e,a+e,z,z+dz,-.03,SE); q(a,a+dx,z-e,z+e,-.03,SE)
                # рама и стекло
                r=.16
                for s0,s1 in ((wa,wa+ww*.5-.03),(wa+ww*.5+.03,wa+ww)): q(s0+.05,s1-.05,wz+.05,wz+wh-.05,-r,W)
                q(wa,wa+ww,wz,wz+wh,-r-.01,F)
                for (ax,c0,c1) in ((wa,wz,wz+wh),(wa+ww,wz,wz+wh)): 
                    p=[(ax,y,c0),(ax,y-o*r,c0),(ax,y-o*r,c1),(ax,y,c1)]; b.quad(*p,T)
                b.quad((wa,y,wz),(wa+ww,y,wz),(wa+ww,y-o*r,wz),(wa,y-o*r,wz),SN)
                if lg and detail:
                    yy=sorted((y,y+o*1.15)); col=BA if (i//6+j*(rng.random()<.25))%2 else BB; b.box(a+.05,yy[0],z-.02,a+dx-.05,yy[1],z+.12,T); 
                    ya,yb=(yy[0],yy[0]+.06) if side<0 else (yy[1]-.06,yy[1]); b.box(a+.05,ya,z+.12,a+dx-.05,yb,z+1.1,col)
                    b.box(a+.05,yy[0],z+.12,a+.11,yy[1],z+1.1,col); b.box(a+dx-.11,yy[0],z+.12,a+dx-.05,yy[1],z+1.1,col); b.box(a+.04,ya-.05,z+1.1,a+dx-.04,yb+.05,z+1.17,SN)
                    if rng.random()<.55:
                        n=4
                        for k in range(n): c0=a+.1+k*(dx-.2)/n; b.box(c0+.03,ya+.01,z+1.2,c0+(dx-.2)/n-.03,yb-.01,z+2.55,W)
                        b.box(a+.05,ya,z+2.55,a+dx-.05,yb,z+2.72,F)
            if i%6==2 and side>0:
                a=x0+i*dx; b.box(a+.5,y,0,a+2.7,y+1.9,.35,SE); b.box(a+.3,y,2.75,a+2.9,y+2.0,2.95,T); b.box(a+.3,y,2.95,a+2.9,y+2.0,3.25,SN); b.box(a+1.0,y+.01,.35,a+2.2,y+.1,2.5,D); b.box(a+.35,y+1.75,.3,a+.5,y+1.9,2.75,T); b.box(a+2.7,y+1.75,.3,a+2.85,y+1.9,2.75,T)
    for sx in (-1,1):
        x=sx*L/2
        for j in range(fl):
            for k in range(2):
                y0=-depth/2+k*depth/2; p=[(x,y0+.02,z0+j*dz+.02),(x,y0+depth/2-.02,z0+j*dz+.02),(x,y0+depth/2-.02,z0+j*dz+dz-.02),(x,y0+.02,z0+j*dz+dz-.02)]; b.quad(*(p if sx>0 else p[::-1]),P)
        xx=x-sx*.03; p=[(xx,-depth/2,0),(xx,depth/2,0),(xx,depth/2,H),(xx,-depth/2,H)]; b.quad(*(p if sx>0 else p[::-1]),SE)
    b.box(x0-.1,-depth/2-.1,H,x0+L+.1,depth/2+.1,H+.55,T,'b'); b.box(x0+.25,-depth/2+.25,H+.3,x0+L-.25,depth/2-.25,H+.72,SN,'b')
    for i in range(nx//6): a=x0+(i*6+3)*dx; b.box(a-1.6,-1.6,H+.6,a+1.6,1.6,H+2.6,P); b.box(a-1.8,-1.8,H+2.6,a+1.8,1.8,H+2.95,SN); b.box(a+4,-.4,H+.6,a+5.2,.4,H+1.9,P); b.box(a+3.95,-.45,H+1.9,a+5.25,.45,H+2.15,SN)
    return b.build(name,[M[k] for k in ('panel','seam','trim','frame','win','balA','balB','door','roofs')])
def tree(name,seed,h=9,birch=False,lev=4):
    "голое дерево со снегом на ветках"
    r=random.Random(seed); b=MB()
    def seg(p,q,ra,rb,m,k):
        d=(q-p).normalized(); u=d.orthogonal().normalized(); w=d.cross(u); a=[p+ra*(math.cos(2*math.pi*i/k)*u+math.sin(2*math.pi*i/k)*w) for i in range(k)]; c=[q+rb*(math.cos(2*math.pi*i/k)*u+math.sin(2*math.pi*i/k)*w) for i in range(k)]
        for i in range(k): b.quad(tuple(a[i]),tuple(a[(i+1)%k]),tuple(c[(i+1)%k]),tuple(c[i]),m)
        if abs(d.z)<.85 and ra>.012: 
            o=Vector((0,0,ra*.9)); s=d.cross(Vector((0,0,1))).normalized()*ra*.9; b.quad(tuple(p-s+o*.5),tuple(p+s+o*.5),tuple(q+s*.7+o*.5),tuple(q-s*.7+o*.5),2); 
    def grow(p,d,l,ra,lv):
        n=3 if lv<lev else 2; q=p
        for i in range(n):
            d=(d+Vector((r.gauss(0,.13),r.gauss(0,.13),.06 if lv else .02))).normalized(); q2=q+d*l/n; rb=ra*(1-.22*(i+1)/n); seg(q,q2,ra*(1-.22*i/n),rb,(1 if birch else 0) if lv<2 else 3,6 if lv<2 else 3)
            q=q2
            if lv<lev and (i>0 or lv>0):
                for _ in range(2 if lv<3 else 3):
                    a=r.uniform(0,6.28); u=d.orthogonal().normalized(); w=d.cross(u); nd=(d*r.uniform(.5,.9)+(math.cos(a)*u+math.sin(a)*w)*r.uniform(.6,1)).normalized(); grow(q,nd,l*r.uniform(.45,.68),rb*.55,lv+1)
        if lv<lev: grow(q,d,l*.62,ra*.7,lv+1)
    grow(Vector((0,0,-.2)),Vector((0,0,1)),h*.42,h*.016,0); return b.build(name,[M['bark'],M['birch'],M['snow'],M['twig']])
def car(name,suv=False):
    "машина: гладкий профиль, сверху снег"
    b=bmesh.new(); k=1.12 if suv else 1
    prof=[(-2.15,.42),(-2.2,.75),(-2.05,.98),(-1.55,1.02),(-1.0,1.42*k),(.35,1.45*k),(1.05,1.02),(1.95,.90),(2.15,.68),(2.12,.40)]; rows=[]
    for y,s,dz in ((-.86,.97,0),(-.80,1,.02),(0,1.01,.05),(.80,1,.02),(.86,.97,0)):
        rows.append([b.verts.new((x*s,y*(.84 if z>1.1 else 1),z+(dz if z>.9 else 0))) for x,z in prof])
    for a,c in zip(rows,rows[1:]):
        for i in range(len(prof)-1): b.faces.new((a[i],a[i+1],c[i+1],c[i]))
    b.faces.new(rows[0][::-1]); b.faces.new(rows[-1]); bmesh.ops.recalc_face_normals(b,faces=b.faces)
    me=bpy.data.meshes.new(name); b.to_mesh(me); b.free(); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    for m in ('car','glassd','tyre','snow'): me.materials.append(M[m])
    q=MB(); hz=1.38*k
    for s in (-1,1):
        y=s*.80; p=[(-1.35,y*1.03,1.05),(.85,y*1.03,1.05),(.28,y*.87,hz),(-.95,y*.87,hz)]; q.quad(*(p if s<0 else p[::-1]),1)
        for wx in (-1.35,1.35):
            n=14
            for i in range(n):
                a0=2*math.pi*i/n;a1=2*math.pi*(i+1)/n; c=(wx,s*.885,.33); q.quad(c,(wx+.33*math.cos(a0),s*.885,.33+.33*math.sin(a0)),(wx+.33*math.cos(a1),s*.885,.33+.33*math.sin(a1)),c,2)
    q.quad((1.02,-.70,1.06),(1.02,.70,1.06),(.40,.62,hz+.02),(.40,-.62,hz+.02),1); q.quad((-1.52,.70,1.06),(-1.52,-.70,1.06),(-1.03,-.62,hz+.02),(-1.03,.62,hz+.02),1)
    q.box(-.98,-.64,hz+.05,.32,.64,hz+.19,3); q.box(1.12,-.68,.97,1.95,.68,1.05,3); q.box(-2.0,-.66,1.0,-1.58,.66,1.10,3)
    w=q.build(name+'w',[M[x] for x in ('car','glassd','tyre','snow')]); bpy.ops.object.select_all(action='DESELECT'); w.select_set(True); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.join(); return o
def fir(name,h=10,seed=1,lay=16):
    r=random.Random(seed); b=MB(); b.box(-.14,-.14,0,.14,.14,h*.3,0)
    for i in range(lay):
        t=i/lay; z=h*(.10+.88*t); rad=h*.27*(1-t)**.85+.08; n=max(7,int(26*(1-t)+6))
        for k in range(n):
            a=2*math.pi*(k+r.random()*.7)/n; R_=rad*r.uniform(.8,1.1); dz=-R_*.34; w=.36*R_/math.sqrt(n/8); c,s=math.cos(a),math.sin(a); u=(-s*w,c*w)
            p0=(0,0,z+.25); e=(c*R_,s*R_,z+dz); m1=(c*R_*.6+u[0],s*R_*.6+u[1],z+dz*.62); m2=(c*R_*.6-u[0],s*R_*.6-u[1],z+dz*.62); b.quad(p0,m2,e,m1,1)
            if r.random()<.8: g=.05; b.quad((c*R_*.25,s*R_*.25,z+.2),(m2[0]*.85,m2[1]*.85,m2[2]+g+.05),(e[0]*.93,e[1]*.93,e[2]+g+.03),(m1[0]*.85,m1[1]*.85,m1[2]+g+.05),2)
    return b.build(name,[M['bark'],M['fir'],M['snow']])
_gn={}
def scatter(src,pts,rots,scs,name):
    "много копий одного предмета через узлы геометрии"
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in pts],[],[]); a=me.attributes.new('rz','FLOAT','POINT'); a.data.foreach_set('value',np.array(rots,np.float32)); a=me.attributes.new('sc','FLOAT','POINT'); a.data.foreach_set('value',np.array(scs,np.float32))
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); src.hide_render=True; src.location=(0,0,-9000)
    g=bpy.data.node_groups.new(name,'GeometryNodeTree'); g.interface.new_socket('G',in_out='INPUT',socket_type='NodeSocketGeometry'); g.interface.new_socket('G',in_out='OUTPUT',socket_type='NodeSocketGeometry'); n=g.nodes.new; L=g.links.new
    i=n('NodeGroupInput'); ou=n('NodeGroupOutput'); io=n('GeometryNodeInstanceOnPoints'); ob=n('GeometryNodeObjectInfo'); ob.inputs['Object'].default_value=src; ob.inputs['As Instance'].default_value=True; ob.transform_space='ORIGINAL'
    r=n('GeometryNodeInputNamedAttribute'); r.data_type='FLOAT'; r.inputs[0].default_value='rz'; c=n('ShaderNodeCombineXYZ'); s=n('GeometryNodeInputNamedAttribute'); s.data_type='FLOAT'; s.inputs[0].default_value='sc'
    L(i.outputs[0],io.inputs['Points']); L(ob.outputs['Geometry'],io.inputs['Instance']); L(r.outputs['Attribute'],c.inputs[2]); L(c.outputs[0],io.inputs['Rotation']); L(s.outputs['Attribute'],io.inputs['Scale']); L(io.outputs[0],ou.inputs[0])
    md=o.modifiers.new('g','NODES'); md.node_group=g; return o
def sky(el=11,az=-65,st=.28):
    "низкое зимнее солнце. az: угол от +Y по часовой"
    w=bpy.context.scene.world.node_tree; t=w.nodes.new('ShaderNodeTexSky'); 
    try: t.sky_type='MULTIPLE_SCATTERING'
    except Exception: t.sky_type='NISHITA'
    t.sun_disc=False; t.sun_elevation=R(el); t.sun_rotation=R(az); 
    for k,v in (('air_density',1.),('dust_density',1.6),('aerosol_density',1.6),('ozone_density',2.2)):
        if hasattr(t,k): setattr(t,k,v)
    b=w.nodes['Background']; w.links.new(t.outputs[0],b.inputs[0]); b.inputs[1].default_value=st
    l=bpy.data.lights.new('sun','SUN'); l.energy=5.2; l.color=(1,.70,.42); l.angle=R(.7); o=bpy.data.objects.new('sun',l); d=Vector((math.sin(R(az))*math.cos(R(el)),math.cos(R(az))*math.cos(R(el)),math.sin(R(el)))); o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); bpy.context.scene.collection.objects.link(o); return o
def build(rad=3600,seed=4):
    mats(); rng=random.Random(seed); g=np.random.default_rng(seed)
    H9=house('h9',24,9); H5=house('h5',24,5); H16=house('h16',6,16,15.,(2,3)); H9s=house('h9s',12,9)
    T=[tree('t1',1,10),tree('t2',5,8),tree('t3',9,11,True),tree('t4',12,9,True)]; C=[car('c1'),car('c2',True)]; FR=fir('f1',11,3)
    hp={k:([],[],[]) for k in('h9','h5','h16','h9s')}; tp=[([],[],[]) for _ in T]; cp=[([],[],[]) for _ in C]; fp=([],[],[])
    add=lambda d,x,y,r,s=1,z=0:(d[0].append((x,y,z)),d[1].append(r),d[2].append(s))
    B=230.; n=int(rad/B)+1; roads=MB(); hw=8.
    def river(x): return 1250+260*math.sin(x/900.)
    for i in range(-n,n+1):
        c=i*B+B/2; 
        big=(i%3==0); w=11 if big else 6.5
        roads.quad((c-w,-rad,.05),(c+w,-rad,.05),(c+w,rad,.05),(c-w,rad,.05),0); roads.quad((-rad,c-w,.06),(rad,c-w,.06),(rad,c+w,.06),(-rad,c+w,.06),0)
        for k in range(-int(rad/9),int(rad/9)): 
            if abs(k*9)<1500: roads.quad((c-.12,k*9,.075),(c+.12,k*9,.075),(c+.12,k*9+4,.075),(c-.12,k*9+4,.075),1); roads.quad((k*9,c-.12,.085),(k*9+4,c-.12,.085),(k*9+4,c+.12,.085),(k*9,c+.12,.085),1)
        for k in range(int(2*rad/26)):
            for s in (-1,1):
                if rng.random()<.5: u=-rad+k*26+rng.random()*14; add(cp[rng.random()<.35],c+s*w*.45,u,R(90*s)+.0,1,.06)
                if rng.random()<.5: u=-rad+k*26+rng.random()*14; add(cp[rng.random()<.35],u,c+s*w*.45,R(0 if s<0 else 180),1,.07)
    for i in range(-n,n+1):
        for j in range(-n,n+1):
            cx,cy=i*B,j*B; d=math.hypot(cx,cy)
            if d>rad or abs(cy-river(cx))<170: continue
            if i==0 and j==0: continue
            t=rng.random(); far=d>2300
            if t<.15: # парк
                for _ in range(90): add(tp[rng.randrange(4)],cx+rng.uniform(-95,95),cy+rng.uniform(-95,95),rng.random()*6,rng.uniform(.8,1.3))
                for _ in range(170): add(fp,cx+rng.uniform(-95,95),cy+rng.uniform(-95,95),rng.random()*6,rng.uniform(.6,1.2))
                continue
            k='h9' if t<.6 else 'h5'
            add(hp[k],cx,cy-84,0); add(hp[k if rng.random()<.7 else 'h5'],cx,cy+84,R(180)); add(hp['h9s' if rng.random()<.6 else k],cx-84,cy,R(90))
            if rng.random()<.75: add(hp[rng.choice(['h9s','h16','h5'])],cx+84,cy+rng.uniform(-8,8),R(-90))
            if rng.random()<.35: add(hp['h16'],cx+rng.uniform(-20,20),cy+rng.uniform(-20,20),R(rng.choice([0,90])))
            for _ in range(26 if far else 46): add(tp[rng.randrange(4)],cx+rng.uniform(-70,70),cy+rng.uniform(-68,68),rng.random()*6,rng.uniform(.7,1.25))
            for _ in range(3 if far else 8): add(cp[rng.random()<.35],cx+rng.uniform(-40,40),cy+rng.choice([-66,66]),R(90)+rng.uniform(-.05,.05),1,.03)
    # свой двор
    add(hp['h9'],0,84,R(180)); add(hp['h9'],-84,8,R(90)); add(hp['h9'],84,8,R(-90)); add(hp['h5'],0,-96,0)
    for x,y,s in [(-34,30,1),(-27,44,1.1),(30,38,1.05),(40,20,.95),(-42,8,1),(36,-14,1.1),(-30,-22,1),(44,48,1),(-46,52,1.1),(24,55,.9),(-15,58,1),(-52,-30,1.1),(50,-40,1)]: add(tp[rng.randrange(4)],x,y,rng.random()*6,s)
    for k in range(13): add(cp[k%3==0],-44+k*6.4+rng.uniform(-.4,.4),67,R(90)+rng.uniform(-.06,.06),1,.05)
    for nm,o in (('h9',H9),('h5',H5),('h16',H16),('h9s',H9s)): scatter(o,*hp[nm],'I'+nm)
    for o,d in zip(T,tp): scatter(o,*d,'I'+o.name)
    for o,d in zip(C,cp): scatter(o,*d,'I'+o.name)
    # лес вдали
    a=g.uniform(0,2*np.pi,9000); r=rad+150+5200*g.random(9000)**1.3; m=(np.sin(r/700+a*3)+np.sin(a*9))>-.3
    for x,y,s in zip((r*np.cos(a))[m],(r*np.sin(a))[m],g.uniform(1.2,2.6,m.sum())): add(fp,x,y,0,s)
    scatter(FR,*fp,'Ifir'); roads.build('roads',[M['road'],M['mark']])
    X=np.sign(np.linspace(-1,1,61))*(np.abs(np.linspace(-1,1,61))**3*70000+np.abs(np.linspace(-1,1,61))*6000); v=[(x,y,0) for y in X for x in X]; f=[(i*61+j,i*61+j+1,(i+1)*61+j+1,(i+1)*61+j) for i in range(60) for j in range(60)]; gr=mesh('ground',v,f,M['gsnow'])
    xs=np.linspace(-9000,9000,140); rv=MB(); mi=N('ice_r'); nn=mi.noise(.01,5,.6,mi.co('Object')); mi.set(col=mi.ramp(nn,[(.35,(.42,.52,.62)),(.6,(.80,.85,.92))]),rough=.3)
    for p,q in zip(xs,xs[1:]): rv.quad((p,river(p)-120,.12),(q,river(q)-120,.12),(q,river(q)+120,.12),(p,river(p)+120,.12),0)
    rv.build('river',[mi.m])
    # трубы с паром
    sm=pbr('steam',(.95,.95,.97),1.); 
    for x,y in ((-700,1750),(-610,1790),(900,2100)):
        for k in range(6): lathe('ch',[(7-k*.55,k*30),(7-(k+1)*.55,(k+1)*30)],24,M['red'] if k%2 else M['trim'],loc=(x,y,0))
        for k in range(46):
            t=k/46; s=sphere('st',8+46*t**.8,(x+t*420+rng.gauss(0,8+14*t),y+t*120+rng.gauss(0,8+10*t),186+t*190+rng.gauss(0,6+14*t)),sm,2)
    return dict(firs=FR)
