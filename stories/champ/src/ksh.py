import sys; sys.path.insert(0,'/home/claude/champ')
from drv import *; from kitchen import *
A=sys.argv; which=A[1]; prev=[float(x) for x in A[2].split(',')] if len(A)>2 and A[2] not in('go','sim') else None
s=reset(16); s.cycles.diffuse_bounces=2; PC=int(A[3]) if len(A)>3 else 50; SP=int(A[4]) if len(A)>4 else (16 if prev else 32)
K=kitchen(); z0=K.tz; cam=camera(50); BX=(.0,.1,z0); im=icemat(cloud=.56); s.cycles.transmission_bounces=6
area((-.4,-.6,z0+8),(0,.1,z0),1.2,75,(.92,.96,1),spread=70)
def go(n,d,ap,step,**k): shot(n,d,ap,step,pct=PC if prev else 100,samples=SP,prev=prev,**k)
bparts=lambda B:[B.glass,B.foil,B.label]+[c for c in B.e.children if c.name.startswith('band')]
def allch(o): r=[]; [r.extend([c]+allch(c)) for c in o.children]; return r
q=[icecube('ic%d'%i,.50,i,im) for i in range(4)]
for o in q: o.location=(0,0,-70)
SIM=HERE+'/fr/ice.npz'; NI=84; FR=190
def sim():
    rng=np.random.default_rng(6); sc=bpy.context.scene; sc.frame_set(1); bpy.ops.rigidbody.world_add(); w=sc.rigidbody_world; w.substeps_per_frame=20; w.solver_iterations=25; sc.gravity=(0,0,-60); b=bucket((0,0,0)); b.o.hide_render=True
    def rb(o,typ,shape,**k):
        bpy.context.view_layer.objects.active=o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.rigidbody.object_add(type=typ); o.rigid_body.collision_shape=shape; o.rigid_body.use_margin=True; o.rigid_body.collision_margin=.004
        for a,c in k.items(): setattr(o.rigid_body,a,c)
    # стенки ведра из 24 досок, надёжнее сетки
    r=b.r
    for k in range(24):
        a=2*math.pi*k/24; o=box('w',(.3,.62,4.2),((r(1.4)+.10)*math.cos(a),(r(1.4)+.10)*math.sin(a),1.9),None,0); o.rotation_euler=(0,math.atan(.46/2.9),a); rb(o,'PASSIVE','BOX',friction=.2)
    o=box('d',(4,4,.3),(0,0,0),None,0); rb(o,'PASSIVE','BOX',friction=.4)
    O=[]
    for k in range(NI):
        a=rng.uniform(0,6.28); rr=.35*math.sqrt(rng.random()); o=inst(q[k%4],(rr*math.cos(a),rr*math.sin(a),4.2+k*.58),tuple(rng.uniform(0,6,3)),rng.uniform(.85,1.05)); rb(o,'ACTIVE','CONVEX_HULL',friction=.12,restitution=.25,mass=.1,linear_damping=.05,angular_damping=.1); O.append(o)
    w.point_cache.frame_end=FR; M=[]
    for f in range(1,FR+1):
        sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); M.append([np.array(o.evaluated_get(dg).matrix_world) for o in O])
    np.savez(SIM,M=np.array(M)); m=np.array(M)[-1]; print('лёд: высота верхнего',m[:,2,3].max().round(2),'внутри',int((np.hypot(m[:,0,3],m[:,1,3])<1.6).sum()),'из',NI)
if which=='sim': sim(); sys.exit()
def water(name,r,zf,mat,parent=None,n=64,m=26,amp=.02,seed=0):
    "поверхность воды с рябью (диск)"
    v=[];f=[]
    for j in range(m+1):
        for i in range(n): a=2*math.pi*i/n; v.append((r*j/m*math.cos(a),r*j/m*math.sin(a),zf))
    for j in range(m):
        for i in range(n): a=j*n+i; b=j*n+(i+1)%n; f.append((a,b,b+n,a+n))
    return mesh(name,v,f,mat,True,parent)
def ripple(o,r0,r1,zf,t,amp,n=64,m=26,src=((.2,.1),),k=16.,w=14.):
    v=np.empty((len(o.data.vertices),3),np.float32); o.data.vertices.foreach_get('co',v.ravel()); a=np.arctan2(v[:,1],v[:,0]); j=np.repeat(np.arange(m+1),n)/m; x=r1*j*np.cos(a); y=r1*j*np.sin(a); h=np.zeros(len(v))
    aa=np.tile(2*np.pi*np.arange(n)/n,m+1); x=r1*j*np.cos(aa); y=r1*j*np.sin(aa)
    for (sx,sy) in src: d=np.hypot(x-sx,y-sy); h+=np.sin(d*k-t*w)*np.exp(-d*1.3)
    h+=.35*np.sin(x*9+t*5)*np.sin(y*8-t*4); v[:,0]=x; v[:,1]=y; v[:,2]=zf+amp*h; o.data.vertices.foreach_set('co',v.ravel()); o.data.update()
wat=glass('wat',(.80,.93,.97),0,1.33)
if which=='s12':
    B=bottle((-1.0,-.1,z0),(0,0,R(6)),opaque=True); frost(B,0); b=bucket((1.35,.25,z0)); b.h.rotation_euler=(R(-74),0,0)
    n=track([b.o]+allch(b.e)); n=track(bparts(B),n); H=[o for o in allch(b.h)]
    def ap(t):
        # 3.45 «обычное ведро»
        q_=max(0,min(1,(t-2.55)/.62)); y=(1-q_)**2*5.2; bz=0
        if t>3.17: d=t-3.17; bz=.10*abs(math.sin(d*11))*math.exp(-d*5.5)
        b.e.location=(1.35+.55*(1-q_),.25,z0+y+bz) if t>2.5 else (1.35,.25,z0+14); b.e.rotation_euler=(R(5)*math.sin(max(0,t-3.17)*17)*math.exp(-max(0,t-3.17)*4) if t>3.17 else R(-7)*(1-q_),R(-10)*(1-q_),R(20)); b.h.rotation_euler=(R(-74)+R(22)*math.exp(-max(0,t-3.17)*4.5)*abs(math.cos(max(0,t-3.17)*13)) if t>3.17 else R(-52),0,0)
        k=smooth(t,1.6,3.6); c=t/4.7; aim(cam,(lerp(-1.9,.1,k)+.35*c,lerp(-6.0,-9.4,k)+.5*c,z0+lerp(2.6,3.2,k)),(lerp(-1.0,.28,k),.0,z0+lerp(1.95,1.95,k)),0,46,None,1.1); cam.data.dof.focus_distance=(Vector(cam.location)-Vector((lerp(-1.0,-.2,k),-.35,z0+1.7))).length
    go('s12',4.7,ap,4,keys=sorted(set(range(0,72,4))|set(range(74,104,2))|set(range(104,141,4))|{140}))
if which in('s13a','s13b','s13c'):
    b=bucket(BX); b.h.rotation_euler=(R(-76),0,0); M=np.load(SIM)['M']; O=[inst(q[k%4],(0,0,-70)) for k in range(NI)]; T0=Matrix.Translation(BX)
    def ice(f,lift=0):
        f=max(0,min(FR-1,f)); i=int(f); u=f-i; j=min(FR-1,i+1)
        for k,o in enumerate(O):
            m=M[i,k]*(1-u)+M[j,k]*u; m=m.copy(); 
            Q,_=np.linalg.qr(m[:3,:3]); 
            S=np.linalg.norm(M[i,k][:3,:3],axis=0); q0=Matrix((M[i,k][:3,:3]/S).tolist()).to_quaternion(); q1=Matrix((M[j,k][:3,:3]/S).tolist()).to_quaternion(); qq=q0.slerp(q1,u); mm=Matrix.LocRotScale(Vector(m[:3,3]),qq,Vector(S.tolist())); mm.translation.z+=lift*(.6+.4*math.sin(k*3)); o.matrix_world=T0@mm
    if which=='s13a':
        n=track([b.o]+allch(b.e)); n=track(O,n)
        def ap(t):
            ice(12+t*FPS*2.6); j=.012*math.exp(-abs(t-.45)*6)*math.sin(t*70); b.e.location=(BX[0]+j,BX[1],BX[2]); k=t/.8; aim(cam,(.9-.2*k,-4.3+.2*k,z0+5.9-.15*k),(.0,.0,z0+2.05),-6,44,None,1.8); cam.data.dof.focus_distance=(Vector(cam.location)-Vector((0,-.2,z0+2.4))).length
        go('s13a',.75,ap,2)
    if which=='s13b':
        s.cycles.max_bounces=10
        W=water('w',1.4,0,wat); ST=lathe('st',[(.13,0),(.13,1)],40,wat); n=track(O)
        ice(FR-1); st_n=40
        def ap(t):
            lv=lerp(1.0,2.42,smooth(t,-.2,1.25)); ice(FR-1,.10*smooth(t,.4,1.2)); r1=b.r(lv)-.05; W.location=(0,.1,z0); ripple(W,0,r1,lv,t,.035,src=((.35,-.25),),k=18,w=26)
            # струя
            zz=np.linspace(0,1,34); v=[];
            for q_ in zz:
                zc=lv+q_*(6.2-lv); r=.10+.055*q_+.012*math.sin(zc*7+t*42)+.008*math.sin(zc*15+t*63); 
                for i in range(40): a=2*math.pi*i/40; v.append((.35+.05*math.sin(zc*2+t*9)+r*(1+.10*math.sin(3*a+zc*4+t*30))*math.cos(a),-.25+r*math.sin(a),zc))
            if len(ST.data.vertices)!=len(v): 
                me=bpy.data.meshes.new('st'); f=[(j*40+i,j*40+(i+1)%40,(j+1)*40+(i+1)%40,(j+1)*40+i) for j in range(33) for i in range(40)]; me.from_pydata(v,[],f); me.materials.append(wat); me.polygons.foreach_set('use_smooth',[True]*len(f)); ST.data=me
            else: ST.data.vertices.foreach_set('co',np.array(v,np.float32).ravel()); ST.data.update()
            ST.location=(0,.1,z0); k=t/1.1; aim(cam,(.55+.25*k,-3.7+.2*k,z0+5.5-.2*k),(.05,.0,z0+2.1),-4+4*k,46,None,1.8); cam.data.dof.focus_distance=(Vector(cam.location)-Vector((.2,-.3,z0+2.3))).length
        go('s13b',1.1,ap,2)
    if which=='s13c':
        s.cycles.max_bounces=10
        W=water('w',1.4,0,wat); ice(FR-1,.10); rng=np.random.default_rng(2)
        sm=pbr('salt',(.93,.94,.96),.25,coat=.3,sss=.2,sssr=(.5,.5,.5),sssc=.02); g0=box('gr',(1,1,1),(0,0,-70),sm,0); G=[]
        # деревянный совок с солью
        wd=wood('sc',(.52,.30,.14),(.28,.13,.05),1.6,.45,0); SC=empty('scoop',(0,0,0)); 
        sb=lathe('sb',[(max(0,r),z) for r,z in crv([(0,-.62),(.35,-.52),(.56,-.2),(.62,.05),(.56,.05),(.50,-.17),(.3,-.42),(0,-.5)],5)],48,wd,parent=SC); tube('sh',[(-.55,0,-.05),(-1.0,0,.08),(-2.4,0,.22)],.12,wd,SC,4)
        hp=sphere('hp',.5,(0,0,-.10),sm,4,(1.02,1.02,.42),SC); 
        for k in range(700): a=rng.uniform(0,6.28); q_=.5*math.sqrt(rng.random()); inst(g0,(q_*math.cos(a),q_*math.sin(a),-.10+.21*math.sqrt(max(0,1-(q_/.51)**2))+rng.uniform(-.01,.02)),tuple(rng.uniform(0,3,3)),rng.uniform(.018,.034),SC)
        for k in range(3000): G.append((inst(g0,(0,0,-70),tuple(rng.uniform(0,3,3)),rng.uniform(.016,.034)),rng.uniform(-.55,1.5),rng.normal(0,1,3)))
        track([o for o in allch(SC)])
        LV=2.42
        def ap(t):
            r1=b.r(LV)-.05; W.location=(0,.1,z0); ripple(W,0,r1,LV,t,.018,src=((.25,-.15),),k=20,w=16)
            tl=R(58)*smooth(t,-.3,.35)+R(3)*math.sin(t*22); SC.location=(-.42,-.05,z0+4.25); SC.rotation_euler=(0,tl,R(8)); hp.scale=(1.02,1.02,.42*(1-.55*smooth(t,.1,1.5)))
            lip=Vector((-.42+.60*math.cos(tl),-.05,z0+4.25-.60*math.sin(tl)+.02))
            for o,tb,rn in G:
                a=t-tb
                if a<0: o.location=(0,0,-70); continue
                p=lip+Vector((.62*a+.10*rn[0]*(.35+a),.16*rn[1]*(.5+a),-.5*22*a*a-.5*a+.05*rn[2])); zl=z0+LV
                if p.z<zl:
                    # на льдинках и в воде: медленно тонет и гаснет
                    a0=(-.5+math.sqrt(.25+2*22*max(.01,lip.z-zl)))/22; p=lip+Vector((.62*a0+.10*rn[0]*(.35+a0),.16*rn[1]*(.5+a0),0)); p.z=zl-.9*(a-a0)+.02
                    if a-a0>.75: p.z=-70
                o.location=p
            k=t/1.5; aim(cam,(.95-.35*k,-3.5+.15*k,z0+4.9-.1*k),(.0,.0,z0+2.95),4-5*k,46,None,1.4); cam.data.dof.focus_distance=(Vector(cam.location)-Vector((.05,-.1,z0+3.2))).length
        go('s13c',1.5,ap,2)
if which in('s14a','s14b'):
    M=np.load(SIM)['M'][-1]; LV=2.45; B=bottle((0,.1,z0+.16),(0,0,R(4)),opaque=True); half=which=='s14a'
    b=bucket(BX,0,180) if half else bucket(BX); T0=Matrix.Translation(BX); rng=np.random.default_rng(8)
    if not half: b.h.rotation_euler=(R(-76),0,0)
    O=[]
    # льдинки вокруг бутылки: раздвигаем те, что попали в неё
    for k in range(NI):
        m=Matrix(M[k].tolist()); p=m.translation; r=math.hypot(p.x,p.y); a=math.atan2(p.y,p.x); need=.44+.33
        if r<need: r=need+rng.uniform(0,.12)
        lim=b.r(min(2.7,p.z))-.34; r=min(max(r,need),max(lim,need)); m.translation=Vector((r*math.cos(a),r*math.sin(a),p.z+.10)); 
        if half and m.translation.y<.12: 
            m.translation.y=abs(m.translation.y)*.9+.10
        O.append((inst(q[k%4],(0,0,0)),T0@m))
    keep=[]
    for o,m in O:   # убираем слипшиеся
        if any((m.translation-w.translation).length<.36 for _,w in keep): o.hide_render=True; o.location=(0,0,-70)
        else: keep.append((o,m)); o.matrix_world=m
    if half:
        s.cycles.max_bounces=12; s.cycles.transmission_bounces=10
        # вода в разрезе: полуцилиндр
        wm=N('wcut'); wm.set(col=(.62,.86,.95),rough=.0,trans=1,ior=1.10); P=[(0,.17)]+[(b.r(zz)-.05,zz) for zz in np.linspace(.17,LV,20)]+[(0,LV)]; lathe('wh',P,96,wm.m,0,180,b.e); 
        v=[];f=[]
        for i,zz in enumerate(np.linspace(.17,LV,30)):
            for sx in np.linspace(-1,1,60): v.append((sx*(b.r(zz)-.05),-.002,zz))
        for i in range(29):
            for j in range(59): a=i*60+j; f.append((a,a+1,a+61,a+60))
        mesh('wf',v,f,wm.m,True,b.e)
        # торец ведра
        em=pbr('rimcut',(.80,.84,.88),.3,1)
        for sx in(-1,1): tube('rc',[(sx*(b.r(zz)-.01),-.005,zz) for zz in np.linspace(.05,2.9,20)],.035,em,b.e,2)
        # соль: крупинки тонут, лёд вокруг светится холодом
        sm=pbr('salt',(.95,.97,1),.3,em=(.7,.9,1),ems=.35); g0=box('gr',(1,1,1),(0,0,-70),sm,0); G=[(inst(g0,(0,0,-70),tuple(rng.uniform(0,3,3)),rng.uniform(.014,.030)),rng.uniform(-1.3,1.3),rng.uniform(.03,.9),rng.random(),rng.uniform(.22,.5),rng.uniform(0,6)) for _ in range(420)]
        cl=area((0,-2.2,z0+1.0),(0,.2,z0+1.2),2.2,70,(.55,.82,1)); track([g[0] for g in G])
        def ap(t):
            frost(B,.10+.30*smooth(t,.4,3.3))
            for o,x,y,ph,sp,w in G:
                u=(ph+t*sp*.55)%1.; zz=LV-.03-u*(LV-.25); lim=b.r(zz)-.12; xx=max(-lim,min(lim,x+.05*math.sin(w+t*2.2))); 
                if abs(xx)<.5 and y>-.0: yy=-.03 if abs(xx)>.46 else -.40+.0*y
                else: yy=y*.4
                o.location=(BX[0]+xx,BX[1]+yy-.02,z0+zz) if (abs(xx)>.47) else (0,0,-70)
            k=t/3.55; aim(cam,(-.9+1.3*k,-6.6+1.2*k,z0+2.1+.1*k),(0,.1,z0+1.72),0,46,None,2.0); cam.data.dof.focus_distance=(Vector(cam.location)-Vector((0,-.2,z0+1.6))).length
        go('s14a',3.55,ap,4)
    else:
        s.cycles.max_bounces=10; W=water('w',1.4,0,wat); C2=B.e
        # капли конденсата
        dm=pbr('drop',(.50,.66,.58),.05,trans=.55,coat=1.,coatr=.02,ior=1.33); d0=sphere('dr',.5,(0,0,-70),dm,2); dr=[]
        for k in range(460):
            a=rng.uniform(-math.pi,0) if k%5 else rng.uniform(0,math.pi); zz=rng.uniform(1.42,2.27); r=rad(zz)+.002; sz=.012+.045*rng.random()**2.6; o=inst(d0,(r*math.cos(a),r*math.sin(a),zz),(0,0,a),(sz*.55,sz,sz*1.15),B.e); dr.append((o,rng.uniform(0,2.6)))
        for k in range(160):
            a=rng.uniform(-math.pi,0); zz=rng.uniform(.45,1.36); sz=.012+.03*rng.random()**2.6; inst(d0,(.449*math.cos(a),.449*math.sin(a),zz),(0,0,a),(sz*.5,sz,sz*1.1),B.e)
        n=track(bparts(B)+[o for o,_ in dr]+[c for c in B.e.children if c.name.startswith('dr_i')])
        # игристые искры на «целая»
        def ap(t):
            up=smooth(t,1.35,2.5); B.e.location=(0,.1,z0+.16+1.95*up); B.e.rotation_euler=(R(-3)*up,R(4)*up,R(4)); frost(B,.16)
            r1=b.r(LV)-.05; W.location=(0,.1,z0); ripple(W,0,r1,LV-.10*up,t,.010+.022*smooth(t,1.35,1.8)*(1-smooth(t,2.5,3.6)),src=((0,0),),k=16,w=12)
            k=t/3.75; aim(cam,(1.5-1.6*k,-6.6+.7*k,z0+4.3-.1*k),(0,.0,z0+2.35+1.15*up),0,46,None,1.2); cam.data.dof.focus_distance=(Vector(cam.location)-Vector((0,-.35,z0+2.6+1.2*up))).length
        go('s14b',3.75,ap,4)
