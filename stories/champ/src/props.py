from lib3d import *
OUT=[(0,.10),(.12,.09),(.24,.05),(.33,.0),(.40,.01),(.435,.06),(.44,.16),(.44,.5),(.44,.9),(.44,1.35),(.437,1.55),(.42,1.75),(.38,1.97),(.31,2.2),(.24,2.42),(.195,2.62),(.172,2.82),(.162,2.95),(.165,2.99),(.19,3.01),(.19,3.08),(.165,3.10),(.16,3.16)]
def prof(inner=0.):
    p=crv(OUT,6); 
    if not inner: return [(max(0,r),z) for r,z in p]
    o=[]
    for r,z in p:
        o.append((max(0,r-inner),z+inner*1.2 if z<.25 else z))
    return o
def rad(z,inner=0.):
    p=[q for q in crv(OUT,6)][24:]; zs=[q[1] for q in p]; rs=[q[0] for q in p]
    return float(np.interp(z,zs,rs))-inner
def frosttex(m,scale,proj,seed):
    t=m.n('ShaderNodeTexImage'); t.image=bpy.data.images.load(HERE+'/tex/frost.png',check_existing=True); t.image.colorspace_settings.name='Non-Color'
    t.projection=proj; t.projection_blend=.3 if proj=='BOX' else 0
    c=m.n('ShaderNodeTexCoord'); mp=m.n('ShaderNodeMapping'); m.l(c.outputs['Object'],mp.inputs[0])
    if proj=='TUBE': mp.inputs['Scale'].default_value=(1,1,.36*scale); mp.inputs['Location'].default_value=(0,0,seed*.37)
    else: mp.inputs['Scale'].default_value=(.36*scale,)*3; mp.inputs['Location'].default_value=(seed*.31,seed*.17,seed*.53)
    m.l(mp.outputs[0],t.inputs[0]); sp=m.n('ShaderNodeSeparateColor'); m.l(t.outputs[0],sp.inputs[0]); return sp.outputs
def frostify(m,surf,seed=0,scale=1.,name='frost',proj='BOX',bump=1.):
    "накладывает иней поверх шейдера surf; возвращает ноду значения 0..1"
    v=m.n('ShaderNodeValue'); v.name=name; v.outputs[0].default_value=0
    big,fine,ff=frosttex(m,scale,proj,seed)[:3]
    h=m.math('ADD',m.math('MULTIPLY',big,.62),m.math('MULTIPLY',fine,.38))
    th=m.math('SUBTRACT',1.02,m.math('MULTIPLY',v.outputs[0],1.0))
    f=m.math('MULTIPLY',m.math('SUBTRACT',h,th),5.,clamp=True)
    fr=m.n('ShaderNodeBsdfPrincipled'); fr.inputs['Base Color'].default_value=(.80,.89,.97,1); fr.inputs['Roughness'].default_value=.5
    b=m.n('ShaderNodeBump'); b.inputs['Strength'].default_value=.8*bump; b.inputs['Distance'].default_value=.035; m.l(ff,b.inputs['Height']); m.l(b.outputs[0],fr.inputs['Normal'])
    mx=m.n('ShaderNodeMixShader'); m.l(f,mx.inputs[0]); m.l(surf,mx.inputs[1]); m.l(fr.outputs[0],mx.inputs[2]); m.l(mx.outputs[0],m.o.inputs[0])
    return v
class Bottle: pass
def bottle(loc=(0,0,0),rot=(0,0,0),liquid=True,label=True,frost=True,a0=0,a1=360,seed=0,foil=True,opaque=False):
    B=Bottle(); e=B.e=empty('bottle',loc); e.rotation_euler=rot; B.fr=[]
    g=N('bglass')
    if opaque: g.set(col=(.012,.045,.022),rough=.06,coat=1.,coatr=.02,ior=1.5)
    else: g.set(col=(.10,.33,.13),rough=.0,trans=1.,ior=1.5)
    if frost: B.fr.append(frostify(g,g.b.outputs[0],seed,1.,'frost','TUBE'))
    B.glass=lathe('bottle_glass',prof(),96,g.m,a0,a1,e); B.gm=g
    if not opaque:
        lq=N('liq'); lq.set(col=(.55,.52,.16),rough=0,trans=1,ior=1.12)
        p=[q for q in prof(.045) if q[1]<2.35]; p=p+[(0,p[-1][1])]
        B.liq=lathe('bottle_liq',p,64,lq.m,a0,a1,e); B.lm=lq
    if foil:
        f=N('foil'); f.set(col=(.80,.55,.20),metal=1.,rough=.28); 
        w=f.n('ShaderNodeTexWave'); w.bands_direction='X'; 
        f.bump(f.math('ADD',f.noise(9,5,.6,f.co('Object',(1,1,.35)),1.5),f.math('MULTIPLY',f.noise(40,2,.6),.25)),.55,.03)
        if frost: B.fr.append(frostify(f,f.b.outputs[0],seed+2,1.,'frost','TUBE'))
        fp=crv([(rad(2.32)+.006,2.32),(rad(2.45)+.012,2.45),(rad(2.62)+.012,2.62),(.19,2.82),(.185,2.95),(.205,3.02),(.205,3.09),(.19,3.14),(.215,3.22),(.222,3.32),(.205,3.42),(.13,3.475),(0,3.485)],5)
        B.foil=lathe('bottle_foil',[(max(0,r),z) for r,z in fp],96,f.m,a0,a1,e); B.fm=f
        rb=N('band'); rb.set(col=(.02,.07,.04),rough=.35,metal=.3)
        if frost: B.fr.append(frostify(rb,rb.b.outputs[0],seed+2,1.,'frost','TUBE'))
        lathe('band',[(rad(2.28)+.012,2.28),(rad(2.29)+.02,2.29),(rad(2.40)+.02,2.40),(rad(2.41)+.012,2.41)],96,rb.m,a0,a1,e)
    if label:
        lm=N('label'); t=lm.n('ShaderNodeTexImage'); t.image=bpy.data.images.load(HERE+'/tex/label.png',check_existing=True); lm.l(t.outputs[0],lm.b.inputs['Base Color']); lm.set(rough=.5)
        lm.bump(lm.noise(60,3,.6),.06,.01)
        if frost: B.fr.append(frostify(lm,lm.b.outputs[0],seed+4,1.,'frost','TUBE')); B.lfr=B.fr[-1]
        B.label=arc_label('label',.446,.42,1.38,-90,72,lm.m,e); B.labm=lm
    return B
def arc_label(name,r,z0,z1,center,half,mat,parent=None,n=48):
    v=[];f=[]
    for k in range(n+1):
        a=R(center-half+2*half*k/n); v+= [(r*math.cos(a),r*math.sin(a),z0),(r*math.cos(a),r*math.sin(a),z1)]
    for k in range(n): f.append((2*k,2*k+2,2*k+3,2*k+1))
    o=mesh(name,v,f,mat,True,parent); uv=o.data.uv_layers.new()
    for p in o.data.polygons:
        for li in p.loop_indices:
            vi=o.data.loops[li].vertex_index; uv.data[li].uv=((vi//2)/n,vi%2)
    s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.004; s.offset=1
    return o
def frost(B,x):
    for v in B.fr: v.outputs[0].default_value=x*(.55 if v is getattr(B,'lfr',None) else 1)
# ---- пельмень: полукруг с защипом, свёрнутый в кольцо
def dumpling(name='pelmen',mat=None,seed=0):
    "ушко: пузатое тело, тонкий защип по кругу и сведённые уголки"
    rng=random.Random(seed); nu,nv=72,26; v=[];f=[]; ph=rng.uniform(0,6)
    for i in range(nu):
        a=2*math.pi*i/nu; g=.5+.5*math.cos(a)      # g=1 там, где сходятся уголки
        fat=1-.45*g**3
        for j in range(nv):
            t=2*math.pi*j/nv; c,sn=math.cos(t),math.sin(t)
            r0=.098; rr=.135*fat
            x=r0+rr*c; z=rr*1.02*sn
            fin=max(0,c)**7
            x+=fin*(.052+.006*math.sin(a*11+ph)+.004*math.sin(a*19+2*ph)+.03*g**4); z=z*(1-.5*fin)+fin*(.020*math.sin(a*5+ph)+.012*math.sin(a*13+ph)+.05*g**6)
            x=max(x,.0); v.append((x*math.cos(a)*1.08,x*math.sin(a)*.95,z))
    for i in range(nu):
        for j in range(nv):
            a=i*nv+j;b=((i+1)%nu)*nv+j;c=((i+1)%nu)*nv+(j+1)%nv;d=i*nv+(j+1)%nv; f.append((a,b,c,d))
    return mesh(name,v,f,mat,True)
def dough():
    m=N('dough'); m.set(col=(.86,.76,.60),rough=.6,sss=.12,sssr=(.3,.2,.1),sssc=.1); m.bump(m.noise(14,2,.6),.3,.02); v=frostify(m,m.b.outputs[0],5,1.6,bump=.6); v.outputs[0].default_value=.45; m.fv=v; return m
# ---- морозилка: камера внутри короба x∈[-W,W], y∈[0,D] (дверь на y=0), z∈[0,H]
class Fr: pass
def freezer(W=1.9,D=3.2,H=5.0,door=0.,light=1.,props=True):
    F=Fr(); F.W,F.D,F.H=W,D,H
    pl=N('plastic'); pl.set(col=(.80,.86,.92),rough=.32,coat=.3,coatr=.15); fv=frostify(pl,pl.b.outputs[0],7,.55); fv.outputs[0].default_value=.45; F.fv=fv
    # стенки с рёбрами
    t=.12
    box('back',(2*W+t,t,H),(0,D+t/2,H/2),pl.m,.02)
    for sx in(-1,1):
        box('side',(t,D,H),(sx*(W+t/2),D/2,H/2),pl.m,.02)
        for z in(1.1,2.2,3.3,4.4): box('rib',(.09,D*.9,.10),(sx*(W-.03),D/2+.1,z),pl.m,.03,4)
    box('top',(2*W+t,D,t),(0,D/2,H+t/2),pl.m,.02)
    # стеклянная полка с белой кромкой
    gl=glass('shelf',(.86,.95,.97),.03,1.45); box('shelf',(2*W-.04,D-.25,.05),(0,D/2+.1,-.03),gl,.01); box('shtrim',(2*W-.02,.12,.13),(0,.02,-.02),pl.m,.04,4)
    box('floor',(2*W,D,t),(0,D/2,-1.0),pl.m,.02)
    # шуба на потолке и задней стенке
    ic=N('snow'); ic.set(col=(.90,.95,1),rough=.6,sss=.25,sssr=(.4,.6,.9),sssc=.12); ic.bump(ic.noise(12,6,.7),.7,.05)
    rng=random.Random(4)
    for k in range(46):
        x=rng.uniform(-W,W); r=rng.uniform(.12,.34)
        side=k%3
        p=(x,D-rng.uniform(0,.05),H-rng.uniform(0,.5)**1.5) if side else (x,rng.uniform(.9,D),H)
        s=sphere('sn',r,p,ic.m,3,(1.5,.55,.7) if side else (1.4,1.4,.35)); 
        dm=s.modifiers.new('d','DISPLACE'); tx=bpy.data.textures.get('cl') or bpy.data.textures.new('cl','CLOUDS'); tx.noise_scale=.16; dm.texture=tx; dm.strength=.10; dm.texture_coords='GLOBAL'
    F.snow=ic
    # лампа морозилки
    lamp=emis('led',(.80,.90,1),9*light); F.led=lamp; box('led',(1.3,.08,.10),(0,.55,H-.06),lamp,.02)
    F.la=area((0,.7,H-.2),(0,1.6,0),1.5,75*light,(.78,.89,1),.5)
    if props:
        # пачка гороха, контейнер, лоток с пельменями
        F.peas=pack('peas',HERE+'/tex/peas.png',1.35,1.05,.42,(1.12,2.35,.0),-14)
        F.pelm=pack('pelm',HERE+'/tex/pelm.png',1.25,1.7,.5,(-1.15,2.45,.0),12)
        F.d=[]; dg=F.dough=dough(); base=[dumpling('pm%d'%k,dg.m,k) for k in range(3)]
        for b in base: b.location=(0,0,-50)
        for (x,y,z,a,b_) in [(-1.25,.62,.11,0,0),(-.86,.45,.11,40,1),(-.98,.92,.11,100,2),(-1.45,1.0,.11,20,1),(-1.12,.72,.31,70,2),(-1.35,.35,.11,10,2),(1.05,.55,.11,130,0),(1.40,.72,.11,60,1),(1.2,1.0,.11,15,2),(1.24,.76,.30,95,0),(.98,.98,.11,45,1)]:
            F.d.append(inst(base[b_],(x,y,z),(rng.uniform(-.12,.12),rng.uniform(-.12,.12),R(a))))
    return F
def pack(name,img,w,h,d,loc,rz=0):
    "мягкий пакет-подушка с картинкой"
    nx,nz=36,44; v=[];f=[];uvs=[]
    rng=np.random.default_rng(len(name)); ph=rng.uniform(0,6,8)
    for s in(-1,1):
        for j in range(nz+1):
            for i in range(nx+1):
                u=i/nx*2-1; q=j/nz*2-1; b=max(0,(1-abs(u)**3.5)*(1-abs(q)**4.5))**.55
                wr=.025*math.sin(u*9+ph[0]+q*4)*b+.02*math.sin(q*13+ph[1]-u*5)*b+.018*math.sin((u+q)*17+ph[2])*b
                y=s*(d/2*b+wr); pin=1-.05*(1-abs(q))*abs(u)
                v.append((u*w/2*pin,y,(q+1)*h/2)); uvs.append(((u+1)/2,(q+1)/2))
    n1=(nx+1)*(nz+1)
    for s in(0,1):
        for j in range(nz):
            for i in range(nx):
                a=s*n1+j*(nx+1)+i; q=(a,a+1,a+nx+2,a+nx+1); f.append(q if s==0 else q[::-1])
    m=N(name); t=m.n('ShaderNodeTexImage'); t.image=bpy.data.images.load(img,check_existing=True); m.l(t.outputs[0],m.b.inputs['Base Color']); m.set(rough=.28,coat=.4,coatr=.15); m.bump(m.noise(7,4,.6,None,1.),.25,.04); fv=frostify(m,m.b.outputs[0],3,1.); fv.outputs[0].default_value=.34
    o=mesh(name,v,f,m.m,True,None,loc); o.rotation_euler=(R(-6),0,R(rz)); uv=o.data.uv_layers.new()
    for p in o.data.polygons:
        for li in p.loop_indices: uv.data[li].uv=uvs[o.data.loops[li].vertex_index]
    return o
