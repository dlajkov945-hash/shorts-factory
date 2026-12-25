import sys; sys.path.insert(0,'/home/claude/champ')
from drv import *; from shards import *; from kitchen import icemat
A=sys.argv; which=A[1]; prev=[float(x) for x in A[2].split(',')] if len(A)>2 and A[2]!='go' else None
s=reset(16); s.cycles.diffuse_bounces=1; PC=int(A[3]) if len(A)>3 else 50; SP=int(A[4]) if len(A)>4 else (16 if prev else 32)
def crackmat():
    m=N('crk'); m.set(col=(.9,.97,1),rough=.2,em=(.75,.9,1),ems=.9); return m.m
def base(light=.45,snow=True): 
    F=freezer(light=light); world((.05,.10,.20),.25)
    F.a1=area((-1.3,-1.6,3.4),(0,1.1,1.6),.9,26,(.55,.76,1)); F.a2=area((1.75,.1,2.4),(0,1.15,1.6),.4,16,(1,.66,.36),2.4); return F
cam=camera(50)
def go(n,d,ap,step,**k): shot(n,d,ap,step,pct=PC if prev else 100,samples=SP,prev=prev,**k)
if which=='s1':
    F=base(); B=bottle((0,1.15,0),(0,0,R(6)),opaque=True); frost(B,.62); cr=cracks(crackmat(),B.e)
    def ap(t):
        k=smooth(t,-1.2,3.4); d=.28*smooth(t,.82,.95)+.22*smooth(t,1.55,1.66)+.42*smooth(t,2.35,2.6); grow(cr,d if t>.82 else -1)
        aim(cam,(.55-.5*k,-4.4+2.2*k,2.25-.25*k),(0,1.1,1.95-.22*k),-3+3*k,42,None,.9); cam.data.dof.focus_distance=(Vector(cam.location)-Vector((0,.72,1.7))).length
    go('s1',3.0,ap,4,keys=sorted(set(range(0,90,4))|{24,25,28,46,47,49,50,70,72,74,76,78,89}))
if which in('s2','s3'):
    # взгляд из глубины морозилки наружу, в тёплую кухню
    F=freezer(light=.9,props=True); 
    for o in(F.peas,F.pelm): o.location.y=1.75; o.rotation_euler[2]+=math.pi
    F.peas.location.x=-1.22; F.pelm.location.x=1.18; F.peas.location.y=2.0
    B=bottle((0,.55,0),(0,0,R(180)),opaque=True); frost(B,0)
    world((.55,.36,.2),.22)
    wl=pbr('kwall',(.50,.36,.24),.8); box('kw',(60,.3,40),(0,-22,6),wl,0); cab=pbr('kcab',(.15,.25,.19),.4); wd=wood('kwood'); 
    for x in range(-24,25,6): box('kc',(5.8,3.5,8),(x,-20,-7),cab,.1); box('kc2',(5.8,2.4,7),(x,-20.5,11),cab,.1) if abs(x)>5 else None
    box('ktop',(60,4,.5),(0,-20,-2.7),wd,.05); box('kfl',(80,50,.3),(0,-22,-11.5),wd,0)
    gb=emis('kg',(1,.50,.14),22); 
    from kitchen import garland; garland((-16,-19,9.5),(0,-19,9.5),18,2.2,gb,.22); garland((0,-19,9.5),(16,-19,9.5),18,2.2,gb,.22)
    rg=random.Random(4); cs=[emis('kb%d'%i,c,14) for i,c in enumerate([(1,.35,.08),(1,.62,.2),(.35,.6,1),(1,.15,.08)])]
    tm=pbr('ktree',(.02,.07,.03),.7); lathe('ktr',[(3.8,-9),(2.6,-4),(1.5,1),(0,6)],24,tm,loc=(-8.5,-16,0))
    for k in range(70):
        z=rg.uniform(-8.5,5.5); r=(6-z)/15*3.9+.15; a=rg.uniform(0,6.28); sphere('kbl',.17,(-8.5+r*math.cos(a),-16+r*math.sin(a),z),cs[k%4],1)
    area((6,-10,10),(0,1,1),6,1500,(1,.66,.36)); KA=bpy.context.object if False else [o for o in bpy.data.objects if o.type=='LIGHT'][-1]; area((-6,-4,6),(0,1,1.5),3,260,(1,.72,.45)); KB=[o for o in bpy.data.objects if o.type=='LIGHT'][-1]
    lm=emis('kl',(1,.70,.36),26); lathe('klamp',[(0,3.2),(.25,3.1),(1.5,1.2),(1.45,1.2),(.2,2.9),(0,3)],40,pbr('ksh',(.7,.62,.5),.5),loc=(5.5,-13,7)); sphere('kbulb',.55,(5.5,-13,8.3),lm,3)
    # дверца: петля справа (x=+W), открыта наружу
    W=F.W; dr=empty('door',(W+.16,-.04,0)); pl=pbr('dpl',(.80,.85,.90),.35,coat=.3)
    H=F.H; parts=[box('d',(2*W+.4,.45,H+1.4),(-(W+.16),-.32,H/2-.5),pl,.06,3,parent=dr), box('dseal',(2*W+.2,.10,H+1.2),(-(W+.16),-.05,H/2-.5),pbr('seal',(.55,.58,.62),.6),.03,2,parent=dr)]
    for z in(.7,2.4,4.0): parts.append(box('rk',(2*W-.5,.12,.5),(-(W+.16),.45,z),pl,.05,3,parent=dr)); parts.append(box('rk2',(2*W-.5,.5,.06),(-(W+.16),.2,z-.22),pl,.02,2,parent=dr))
    n=track([B.glass,B.foil,B.label]+[c for c in B.e.children if c.name.startswith('band')]); track(parts,n)
    p0,p1=Vector((.15,-4.6,2.2)),Vector((0,.55,0))
    if which=='s2':
        def ap(t):
            dr.rotation_euler=(0,0,R(118)*smooth(t,-.5,1.1)+R(4)); k=smooth(t,1.25,2.95); a=p0.lerp(p1,k); a.z=2.0*(1-k)**1.2+.28*math.sin(math.pi*k)*(1-k)
            hop=.0
            if t>2.95: q=t-2.95; hop=.05*abs(math.sin(q*9))*math.exp(-q*7)
            B.e.location=(a.x,a.y,a.z+hop); B.e.rotation_euler=(R(26)*(1-k)*smooth(t,1.0,1.6)+R(1.5)*math.sin((t-2.95)*22)*math.exp(-(t-2.95)*6) if t>2.95 else R(26)*(1-k),0,R(180)+R(50)*(1-k))
            aim(cam,(-.55+.12*t,2.95,1.75+.05*t),(.05,-1.0,1.75),0,23,None,1.6); cam.data.dof.focus_distance=max(1.2,(Vector(cam.location)-Vector((a.x,a.y,1.6))).length*.93)
        go('s2',4.6,ap,4)
    else:
        def ap(t):
            k=smooth(t,0,.78); B.e.location=(p1.x,p1.y,0); B.e.rotation_euler=(0,0,R(180)); dr.rotation_euler=(0,0,R(122)*(1-k**1.3))
            g=1-smooth(t,.45,.80); F.led.node_tree.nodes['Emission'].inputs[1].default_value=9*.9*(.25+.75*g) if 'Emission' in F.led.node_tree.nodes else 1
            for nd in F.led.node_tree.nodes:
                if nd.type=='EMISSION': nd.inputs[1].default_value=8*(.12+.88*g)
            F.la.data.energy=75*.9*(.16+.84*g); world((.55*g+.02,.36*g+.04,.2*g+.09),.22)
            T=t+4.6; aim(cam,(-.55+.12*T,2.95,1.75+.05*T),(.05,-1.0,1.75),0,23,None,1.6); cam.data.dof.focus_distance=max(1.2,(Vector(cam.location)-Vector((0,.55,1.6))).length*.93)
        go('s3',1.1,ap,2)
if which=='s5':
    F=base(); B=bottle((0,1.15,0),(0,0,R(6)),opaque=True)
    def ap(t):
        frost(B,.62*smooth(t,.25,3.5)); F.fv.outputs[0].default_value=.40+.06*smooth(t,0,3.7); k=t/3.7
        a=R(-90-26+44*k); r=5.1-.7*k; aim(cam,(r*math.cos(a)*.55,1.15+r*math.sin(a),2.7-.5*k),(0,1.1,1.95),0,40,None,1.0); cam.data.dof.focus_distance=(Vector(cam.location)-Vector((0,.75,1.7))).length
    go('s5',3.7,ap,5)
if which=='s8':
    F=base(.4); B=bottle((0,1.15,0),(0,0,R(6)),opaque=True); frost(B,.66); cr=cracks(crackmat(),B.e)
    b=track([B.glass,B.foil,B.label]+[c for c in B.e.children if c.name.startswith('band')])
    for c_ in cr: c_[0].pass_index=B.glass.pass_index   # трещины едут вместе со стеклом
    def ap(t):
        d=.40+.10*smooth(t,.55,.62)+.22*smooth(t,1.0,1.12)+.12*smooth(t,1.55,1.62)+.35*smooth(t,2.05,2.25)+.3*smooth(t,2.9,3.0)+.5*smooth(t,3.6,4.2); grow(cr,d)
        j=0
        for h in(.55,1.0,1.55,2.05,2.9,3.6): 
            if t>=h: j+=math.exp(-(t-h)*13)*math.sin((t-h)*95)
        j+=.55*smooth(t,3.2,4.2)*math.sin(t*88); B.e.location=(.012*j,1.15,0); B.e.rotation_euler=(0,R(.5)*j,R(6))
        k=t/4.25; aim(cam,(.95-1.25*k,-2.6+.9*k,2.35-.25*k),(.0,.9,1.62+.1*k),4-6*k,58,None,.8); cam.data.dof.focus_distance=(Vector(cam.location)-Vector((.12,.75,1.6))).length
    go('s8',4.25,ap,3,keys=sorted(set(range(0,127,5))|{16,18,30,33,46,48,61,64,67,86,89,107,126}))
if which in('s9','s10'):
    F=base(.6 if which=='s9' else .55); 
    gm=N('sg'); gm.set(col=(.20,.50,.24),rough=.02,trans=1,ior=1.5); 
    # иней по развёртке
    def uvfrost(m,x,amt):
        t=m.n('ShaderNodeTexImage'); t.image=bpy.data.images.load(HERE+'/tex/frost.png',check_existing=True); t.image.colorspace_settings.name='Non-Color'; sp=m.n('ShaderNodeSeparateColor'); m.l(t.outputs[0],sp.inputs[0])
        h=m.math('ADD',m.math('MULTIPLY',sp.outputs[0],.62),m.math('MULTIPLY',sp.outputs[1],.38)); f=m.math('MULTIPLY',m.math('SUBTRACT',h,1.02-amt),5.,clamp=True)
        d=m.n('ShaderNodeBsdfPrincipled'); d.inputs['Base Color'].default_value=(.8,.89,.97,1); d.inputs['Roughness'].default_value=.5; q=m.n('ShaderNodeMixShader'); m.l(f,q.inputs[0]); m.l(m.b.outputs[0],q.inputs[1]); m.l(d.outputs[0],q.inputs[2]); m.l(q.outputs[0],m.o.inputs[0])
    uvfrost(gm,0,.60); ge=N('se'); ge.set(col=(.35,.75,.45),rough=.05,trans=1,ior=1.5)
    pm=imgmat('paper',HERE+'/tex/label.png',.6); ice=icemat('chice',(.97,.95,.80),.45,.06)
    if which=='s9':
        E=empty('E',(0,1.15,0)); E.rotation_euler=(0,0,R(6)); SH=shardmeshes([gm.m,ge.m,pm],parent=E); IC=icechunks(ice,64,parent=E)
        T=bottle((0,1.15,0),(0,0,R(6)),opaque=True,label=False); frost(T,.62); T.glass.hide_render=True; top=T.foil; bands=[c for c in T.e.children if c.name.startswith('band')]
        rng=np.random.default_rng(9); imp=np.array([.40*math.cos(IMP[0]),.40*math.sin(IMP[0]),1.35])
        def mk(o,c,sp,sz):
            d=c-np.array([0,0,1.25]); d[2]*=.75; d=d/np.linalg.norm(d+1e-6); w=c-imp; 
            v=(d*[1,1,.9]*rng.uniform(.75,1.35)+rng.normal(0,.13,3)+np.array([0,-.35,.18]))*sp; return dict(o=o,c=np.array(c,float),v=v,w=Vector(rng.normal(0,1,3)).normalized(),s=rng.uniform(1.5,6)*sz)
        X=[mk(o,c,3.2,1) for o,c in SH]+[mk(o,c,2.2,.7) for o,c in IC]
        # ледяная крошка и брызги пены
        tb=[]
        for k in range(4):
            bm=bmesh.new(); vs=[bm.verts.new(tuple(rng.normal(0,.5,3))) for _ in range(9)]; bmesh.ops.convex_hull(bm,input=vs); me=bpy.data.meshes.new('cr%d'%k); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('cr%d'%k,me); link(o,pbr('crm%d'%k,(.88,.94,1),.25,coat=.3) if k%2 else ice); o.location=(0,0,-60); tb.append(o)
        fo=glass('foam',(.98,.90,.62),.03,1.33); fb=sphere('fo',.5,(0,0,-60),fo,2)
        for k in range(1500):
            r=rng.uniform(.012,.05) if k%9 else rng.uniform(.05,.11); r=abs(r)*.5+.008; a=rng.uniform(0,2*math.pi); q=math.sqrt(rng.random())*.38; c=np.array([q*math.cos(a),q*math.sin(a),rng.uniform(.15,2.2)]); o=inst(tb[k%4],c,(0,0,0),r*1.7,E); e=mk(o,c,rng.uniform(1.6,6.2),2.); X.append(e)
        for k in range(620):
            r=.007+.030*rng.random()**4; a=rng.uniform(0,2*math.pi); q=math.sqrt(rng.random())*.36; c=np.array([q*math.cos(a),q*math.sin(a),rng.uniform(.3,2.3)]); o=inst(fb,c,(0,0,0),(r*2,r*2,r*2),E); X.append(mk(o,c,rng.uniform(1.6,5.4),.5))
        n=track([e['o'] for e in X]); n=track([top]+bands,n)
        pel=[(o,Vector(o.location),Vector(o.rotation_euler)) for o in F.d]; n=track(F.d+[F.peas,F.pelm],n); kids=[]
        for o,_ in SH:
            for c in o.children: c.pass_index=o.pass_index   # бумага едет со своим осколком
        # номер кадра-якоря: бумагу учитываем по осколку
        P0=[(o,Vector(o.location),Vector(o.rotation_euler)) for o in(F.peas,F.pelm)]
        fl=point((0,.6,1.4),0,(.8,.9,1),.5)
        def tau(t):  # быстро в начале, потом почти замирает
            t=max(0,t-.06); return .085*(1-math.exp(-t/.10))+.058*t+.012*t*t
        def ap(t):
            q=tau(t)*4.2; dk=1.25; m=(1-math.exp(-dk*q))/dk
            for e in X:
                p=e['c']+e['v']*m; p=p+np.array([0,0,-.9*q*q]); e['o'].location=tuple(p); e['o'].rotation_mode='QUATERNION'; from mathutils import Quaternion as Q_; e['o'].rotation_quaternion=Q_(e['w'],e['s']*m*1.6)
            top.location=(.05*q,-.18*q,1.9*m+.02); top.rotation_euler=(R(26)*m,R(-20)*m,0)
            for b in bands: b.location=top.location; b.rotation_euler=top.rotation_euler
            for i,(o,l,r) in enumerate(pel):
                d=Vector((l.x,l.y-1.15,0)).normalized(); o.location=l+d*(.55*m)+Vector((0,0,(1.0+.5*math.sin(i*7))*m-.9*q*q if m>.0 else 0)); o.location.z=max(o.location.z,l.z); o.rotation_euler=Vector((r.x+1.4*m*math.sin(i*3),r.y+1.2*m*math.cos(i*5),r.z+.8*m))
            for i,(o,l,r) in enumerate(P0): sx=1 if l.x>0 else -1; o.location=l+Vector((sx*.10*m,.25*m,0)); o.rotation_euler=Vector((r.x-R(14)*m,r.y,r.z+R(9)*m*sx))
            fl.data.energy=900*math.exp(-max(0,t-.06)*14) if t>=.06 else 0
            k=t/3.1; j=math.exp(-max(0,t-.06)*7)*(1 if t>.06 else 0); aim(cam,(.35-.5*k+.05*j*math.sin(t*70),-3.7+.55*k,1.95-.1*k+.05*j*math.cos(t*83)),(0,1.05,1.65),2-4*k,38,None,2.2); cam.data.dof.focus_distance=3.9-.4*k
        go('s9',3.1,ap,3,keys=sorted(set(range(0,93,3))|{1,2,3,4,5,6,7,8,10,12,14,92}))

    else:
        # обломки улеглись: честная физика падения
        import json
        sc=bpy.context.scene; f_=HERE+'/fr/fall.npz'; os.makedirs(HERE+'/fr',exist_ok=True)
        SH=shardmeshes([gm.m,ge.m,pm]); IC=icechunks(ice,64); rng=np.random.default_rng(5)
        for o,_ in SH[::3]+IC[:36]: 
            for c in o.children: c.hide_render=True
            o.hide_render=True
        B0=[o for k,(o,_) in enumerate(SH) if k%3]+[o for o,_ in IC[36:]]
        # поднос с пельменями
        ty=pbr('tray',(.10,.24,.42),.3,coat=.5); box('tray',(3.0,1.75,.07),(-.05,1.02,.035),ty,.03); 
        for (a,b,c,d) in((3.0,.07,0,-.86),(3.0,.07,0,.86),(.07,1.75,-1.47,0),(.07,1.75,1.47,0)): box('tr',(a,b,.20),(-.05+c,1.02+d,.10),ty,.03)
        for o in F.d: o.location.z-=60
        F.d2=[]; bs_=[dumpling('pq%d'%k,F.dough.m,k+7) for k in range(3)]
        for b in bs_: b.location=(0,0,-50)
        for i in range(5):
            for j in range(3): F.d2.append(inst(bs_[(i+j)%3],(-1.18+i*.56+rng.uniform(-.05,.05),.50+j*.52+rng.uniform(-.05,.05),.185),(rng.uniform(-.1,.1),rng.uniform(-.1,.1),rng.uniform(0,6)),1.02))
        F.d2.append(inst(bs_[1],(-.35,.80,.37),(.25,.1,1.))); F.d=F.d2
        T=bottle((0,1.15,0),(0,0,0),opaque=True,label=False); frost(T,.62); T.glass.hide_render=True
        for c in T.e.children: c.location=(0,0,-2.35)
        T.e.location=(.55,1.30,.52); T.e.rotation_euler=(R(84),R(12),R(128))
        if not os.path.exists(f_):
            sc.frame_set(1); bpy.ops.rigidbody.world_add(); w=sc.rigidbody_world; w.substeps_per_frame=12; w.solver_iterations=20; sc.gravity=(0,0,-60)
            def rb(o,typ,shape,**k):
                bpy.context.view_layer.objects.active=o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.rigidbody.object_add(type=typ); o.rigid_body.collision_shape=shape
                o.rigid_body.use_margin=True; o.rigid_body.collision_margin=.004
                for a,b in k.items(): setattr(o.rigid_body,a,b)
            st=[box('c0',(4.2,4,.4),(0,1.5,-.205),None,0),box('c1',(.4,4,8),(-2.1,1.5,3),None,0),box('c2',(.4,4,8),(2.1,1.5,3),None,0),box('c3',(4.4,.4,8),(0,3.4,3),None,0),box('c4',(4.4,.4,8),(0,-.35,3),None,0)]
            for o in st: rb(o,'PASSIVE','BOX',friction=.6); o.hide_render=True
            for o in F.d+[F.peas,F.pelm]: rb(o,'PASSIVE','CONVEX_HULL',friction=.8)
            for o in B0:
                rb(o,'ACTIVE','CONVEX_HULL',friction=.55,restitution=.12,mass=.05,linear_damping=.12,angular_damping=.25)
                l=o.location.copy(); d=Vector((l.x,l.y,0)); o.location=Vector((l.x*2.6+rng.uniform(-.5,.5),1.15+l.y*1.9+rng.uniform(-.3,.3),l.z*1.3+.9)); o.rotation_euler=tuple(rng.uniform(0,6,3))
            w.point_cache.frame_end=140
            for f in range(1,141): sc.frame_set(f)
            dg=bpy.context.evaluated_depsgraph_get(); np.savez(f_,M=np.array([np.array(o.evaluated_get(dg).matrix_world) for o in B0]))
            print('физика посчитана',flush=True); sys.exit()
        M=np.load(f_)['M']
        for o,m in zip(B0,M): o.matrix_world=Matrix(m.tolist())
        # лужица и крошка
        lq=glass('pud',(.98,.88,.52),.02,1.33); sphere('pud',1,(.1,.95,.07),lq,5,(1.15,.70,.05))
        cr=[]
        for k in range(4):
            bm=bmesh.new(); vs=[bm.verts.new(tuple(rng.normal(0,.5,3))) for _ in range(9)]; bmesh.ops.convex_hull(bm,input=vs); me=bpy.data.meshes.new('cr%d'%k); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('cr%d'%k,me); link(o,pbr('crm%d'%k,(.88,.94,1),.25,coat=.3) if k%2 else ice); o.location=(0,0,-60); cr.append(o)
        for k in range(1500):
            x=rng.normal(0,.85); y=1.0+rng.normal(0,.5); 
            if abs(x)>1.8 or y<.05 or y>3: continue
            r=.010+.035*rng.random()**3; inst(cr[k%4],(x,y,r*.6+(.07 if abs(x)<1.4 and .2<y<1.85 else 0)),tuple(rng.uniform(0,6,3)),r*1.6)
        area((-1.4,-1.2,3.6),(-.2,.9,0),1.0,70,(.80,.90,1)); area((1.6,-.6,1.2),(0,.9,.2),.5,18,(1,.70,.42))
        def ap(t):
            k=smooth(t,-.8,2.6); aim(cam,(.40-.6*k,-2.35+.45*k,3.0-.35*k),(-.08-.1*k,1.15,.42),-4+6*k,46,None,1.8); cam.data.dof.focus_distance=(Vector(cam.location)-Vector((-.1,.8,.3))).length
        go('s10',2.2,ap,4)
