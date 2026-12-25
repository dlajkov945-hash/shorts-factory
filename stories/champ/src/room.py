from props import *
class Ro: pass
def flute(mat,liq=None,fill=.0,lm=None,name='flute'):
    out=[(0,0),(.30,.0),(.33,.02),(.30,.05),(.10,.10),(.045,.2),(.04,.5),(.045,.85),(.07,1.0),(.14,1.2),(.22,1.55),(.25,2.0),(.245,2.5),(.23,2.9)]
    p=[(max(0,r),z) for r,z in crv(out,5)]
    top=p[-1]; inn=[(max(0,r-.018),z) for r,z in p if z>1.08][::-1]; pr=p+[(top[0]-.009,top[1]+.012)]+inn+[(0,inn[-1][1]-.01)]
    g=lathe(name,pr,48,mat)
    l=None
    if fill:
        q=[(max(0,r-.022),z) for r,z in p if z>1.1 and z<1.1+fill*1.7]; q=[(0,q[0][1]-.01)]+q+[(0,q[-1][1])]
        l=lathe(name+'_l',q,40,lm)
    return g,l
def olivier(loc,parent=None,n=620,bowlmat=None):
    rng=random.Random(11)
    e=empty('oliv',loc)
    gl=pbr('bowlp',(.86,.88,.90),.12,coat=.7,coatr=.03)
    lathe('bowl',[(max(0,r),z) for r,z in crv([(0,0),(.7,.0),(.75,.08),(.8,.12),(1.25,.45),(1.55,.95),(1.62,1.15),(1.56,1.15),(1.45,.9),(1.15,.5),(.7,.22),(0,.2)],5)],48,gl,parent=e)
    core=pbr('mayo',(.86,.80,.62),.45,sss=.1,sssr=(.3,.25,.1),sssc=.1); sphere('core',1.42,(0,0,.92),core,4,(1,1,.62),e)
    M=[pbr('potato',(.88,.74,.38),.45),pbr('carrot',(.85,.27,.04),.4),pbr('saus',(.84,.42,.36),.4),pbr('pickle',(.32,.42,.10),.35),pbr('egg',(.93,.90,.82),.4),pbr('yolk',(.92,.62,.12),.6)]
    base=[box('cb%d'%i,(.2,.2,.2),(0,0,-90),m,.025,2) for i,m in enumerate(M)]; pea=sphere('pea',.12,(0,0,-90),pbr('pea',(.17,.33,.04),.3),3)
    for k in range(n):
        a=rng.uniform(0,2*math.pi); u=math.sqrt(rng.random())*1.42; h=.92+.62*1.42*math.sqrt(max(0,1-(u/1.44)**2))+rng.uniform(-.05,.07)
        i=rng.choices(range(7),[5,2,3,2,2,1,3.2])[0]; b=pea if i==6 else base[i]
        inst(b,(u*math.cos(a),u*math.sin(a),h),(rng.uniform(0,3),rng.uniform(0,3),rng.uniform(0,3)),rng.uniform(.8,1.15),e)
    # веточка укропа
    g=pbr('dill',(.10,.30,.05),.5)
    for k in range(26):
        a=rng.uniform(0,6.28); L=rng.uniform(.15,.42); tube('dl',[(0,0,1.86),(.4*L*math.cos(a),.4*L*math.sin(a),1.95+rng.uniform(0,.06)),(L*math.cos(a),L*math.sin(a),1.93+rng.uniform(-.03,.1))],.008,g,e,1)
    return e
def shuba(loc):
    e=empty('shuba',loc); w=pbr('dish',(.92,.92,.90),.15,coat=.6)
    lathe('dish',[(max(0,r),z) for r,z in crv([(0,0),(1.2,0),(1.9,.12),(2.0,.2),(1.92,.2),(1.2,.08),(0,.08)],5)],64,w,parent=e)
    b=N('beet'); b.set(col=(.34,.012,.10),rough=.35,sss=.1,sssr=(.4,.05,.1),sssc=.1,coat=.3); b.bump(b.noise(11,4,.7),.8,.06)
    lathe('beet',[(max(0,r),z) for r,z in crv([(1.45,.1),(1.5,.3),(1.47,.62),(1.32,.72),(.8,.74),(0,.76)],5)],64,b.m,parent=e)
    w2=pbr('mayo2',(.95,.90,.78),.3,coat=.4)
    for i in range(-4,5):
        x=i*.3; L=math.sqrt(max(0,1.3**2-x*x))
        for q in(0,1):
            pts=[(x+.05*math.sin(t*7),t*L,.79) for t in np.linspace(-1,1,24)]; tube('mj',[(p[1],p[0],p[2]) if q else p for p in pts],.028,w2,e,2)
    return e
def tangerine(mat,leaf,r=.36):
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=40,v_segments=24,radius=r)
    for v in bm.verts:
        c=v.co; k=1+.03*math.cos(5*math.atan2(c.y,c.x))*(abs(c.z)/r)**2; c.x*=k;c.y*=k; c.z*=.82; 
        if c.z>0: c.z-=.10*r*math.exp(-((c.x**2+c.y**2)/(r*.25)**2))
    m=bpy.data.meshes.new('mand'); bm.to_mesh(m); bm.free(); o=bpy.data.objects.new('mand',m); return link(o,mat,True)
def tree(loc,H=19,Rm=6.8,nb=760,lights=230,balls=46,seed=2):
    rng=random.Random(seed); e=empty('tree',loc)
    gm=N('needle'); gm.set(col=(.035,.115,.04),rough=.45); gm=gm.m; bk=pbr('bark',(.10,.06,.035),.8)
    # ветка
    v=[];f=[]
    def needle(p,d,L,w=.012):
        d=Vector(d).normalized(); s=d.cross(Vector((0,0,1))); s=(s if s.length>.1 else d.cross(Vector((1,0,0)))).normalized()*w; i=len(v); p=Vector(p); q=p+d*L
        v.extend([p-s,p+s,q+s*.3,q-s*.3]); f.append((i,i+1,i+2,i+3))
    for t in np.linspace(.04,1,64):
        for k in range(5):
            a=rng.uniform(0,6.28); needle((t,0,-.10*t*t),(.62,math.cos(a),math.sin(a)*.8+.1),rng.uniform(.13,.19)*(1.1-.35*t))
    for sgn in(-1,1):
        for b0 in(.3,.5,.7):
            L=.42*(1.15-b0)
            for t in np.linspace(.05,1,24):
                p=(b0+t*L*.8,sgn*t*L*.75,-.10*b0*b0-.03*t)
                for k in range(4):
                    a=rng.uniform(0,6.28); needle(p,(.6,.6*sgn+math.cos(a)*.8,math.sin(a)),rng.uniform(.10,.15))
    br=mesh('branch',v,f,gm); br.location=(0,0,-90); tube('stem',[(0,0,0),(.5,0,-.03),(1,0,-.1)],.012,bk,br,1)
    lathe('trunk',[(.36,-1.5),(.30,0),(.05,H*.99)],16,bk,parent=e)
    P=[]
    for k in range(nb):
        u=(k+.5)/nb; h=H*(1-math.sqrt(1-u*.9995)); rr=Rm*(1-h/H)**.9+.42; a=k*2.39996+rng.uniform(-.2,.2)
        L=rr*rng.uniform(.82,1.08); inst(br,(0,0,h),(0,R(12+16*(1-h/H)+rng.uniform(-6,6)),a),(L,min(L,3.2)*.95,min(L,3.)*.9),e); P.append((h,a,L))
    cols=[(1,.62,.22)]*4+[(1,.25,.12),(.25,.6,1)]
    bulbs=[]
    for k in range(lights):
        h,a,L=rng.choice(P); q=rng.uniform(.80,1.02); c=rng.choice(cols[:4]); z=h-L*.33*q*(.8)
        bulbs.append((Vector(loc)+Vector((L*q*math.cos(a),L*q*math.sin(a),z+.12)),c))
    bm_=emis('bulb',(1,.50,.13),11); bm_.cycles.emission_sampling='NONE'
    b0=sphere('bulb',.085,(0,0,-90),bm_,2)
    for p,c in bulbs: inst(b0,p)
    bc=[((.55,.02,.03),.12),((.78,.50,.14),.18),((.75,.77,.8),.1),((.03,.13,.32),.12)]
    bs=[sphere('ball%d'%i,.55,(0,0,-90),pbr('ballm%d'%i,c,r,.85,coat=.6),4) for i,(c,r) in enumerate(bc)]
    cap=pbr('cap',(.8,.6,.25),.25,1)
    for k in range(balls):
        h,a,L=rng.choice(P[:int(nb*.86)]); q=.93; z=h-L*.36*q-.55; s=rng.uniform(.7,1.05)
        p=(loc[0]+L*q*math.cos(a),loc[1]+L*q*math.sin(a),loc[2]+z); inst(bs[rng.randrange(4)],p,(0,0,0),s); 
        lathe('cap',[(.0,.62),(.11,.60),(.12,.5)],16,cap,loc=p).scale=(s,)*3
    # звезда
    st=[];n=5
    for k in range(10):
        a=math.pi/2+k*math.pi/5; r=1.15 if k%2==0 else .48; st.append((r*math.cos(a),0,r*math.sin(a)))
    vv=st+[(0,-.28,0),(0,.28,0)]; ff=[(k,(k+1)%10,10) for k in range(10)]+[((k+1)%10,k,11) for k in range(10)]
    so=mesh('star',vv,ff,pbr('starm',(1,.62,.16),.2,1,em=(1,.55,.15),ems=1.2)); so.location=(loc[0],loc[1],loc[2]+H+.5)
    for z,r,en in((3,Rm+.6,160),(8,Rm*.7+.6,130),(13,Rm*.45+.4,80)):
        for k in range(3):
            a=k*2.09+z; point((loc[0]+r*math.cos(a),loc[1]+r*math.sin(a),loc[2]+z),en,(1,.60,.27),1.2)
    return e
def clock(loc,rz,r=2.0):
    C=Ro(); e=C.e=empty('clock',loc); e.rotation_euler=(R(90),0,R(rz))
    fm=imgmat('face',HERE+'/tex/clock.png',.4,coat=.0); d=mesh('face',[(0,0,0)]+[(r*math.cos(a),r*math.sin(a),0) for a in np.linspace(0,2*math.pi,65)[:-1]],[(0,k+1,(k+1)%64+1) for k in range(64)],fm,False,e)
    uv=d.data.uv_layers.new()
    for p in d.data.polygons:
        for li in p.loop_indices: c=d.data.vertices[d.data.loops[li].vertex_index].co; uv.data[li].uv=(.5+c.x/r*.47,.5+c.y/r*.47)
    lathe('rim',[(r-.08,.02),(r-.06,.22),(r+.06,.30),(r+.20,.22),(r+.22,-.1)],96,pbr('brass',(.72,.46,.18),.22,1),parent=e)
    k=pbr('hand',(.03,.025,.02),.35)
    C.h=empty('hh',(0,0,.07),e); box('h1',(.16,r*.55,.03),(0,r*.24,0),k,.012,2,parent=C.h); C.m=empty('mh',(0,0,.11),e); box('h2',(.10,r*.84,.03),(0,r*.37,0),k,.012,2,parent=C.m); lathe('hub',[(.13,.06),(.13,.17),(0,.18)],24,pbr('hub',(.72,.46,.18),.2,1),parent=e)
    def setm(mn): C.m.rotation_euler=(0,0,-2*math.pi*(mn%60)/60); C.h.rotation_euler=(0,0,-2*math.pi*(mn/720%1))
    C.set=setm; return C
def curtain(x0,x1,y,z0,z1,mat,folds=7,amp=.35):
    n=folds*14; m=10; v=[];f=[]
    for j in range(m+1):
        q=j/m
        for i in range(n+1):
            u=i/n; v.append((x0+(x1-x0)*u,y+amp*(.7+.3*q)*math.sin(u*folds*2*math.pi+.6*math.sin(q*3))+.12*math.sin(u*23),z1+(z0-z1)*q))
    for j in range(m):
        for i in range(n): a=j*(n+1)+i; f.append((a,a+1,a+n+2,a+n+1))
    return mesh('curtain',v,f,mat,True)
def room(full_flutes=False,bott=None,empties=True):
    Q=Ro(); W,D,H=24,22,27   # x∈[-W,W], задняя стена y=D
    wall=N('wall'); wall.set(col=wall.ramp(wall.noise(3,5,.6),[(.3,(.50,.36,.24)),(.7,(.60,.45,.31))]),rough=.8); wall.bump(wall.noise(30,3,.6),.12,.02)
    box('bw',(2*W,.4,H),(0,D+.2,H/2),wall.m,0); box('lw',(.4,60,H),(-W-.2,0,H/2),wall.m,0); box('rw',(.4,60,H),(W+.2,0,H/2),wall.m,0)
    wh=pbr('trim',(.82,.78,.70),.4); box('pl',(2*W,.25,1.1),(0,D-.1,.55),wh,.06); box('ceil',(2*W,60,.4),(0,0,H+.2),pbr('ceil',(.75,.68,.60),.8),0); box('corn',(2*W,.8,.8),(0,D-.3,H-.4),wh,.2,4)
    fl=wood('parq',(.34,.17,.075),(.16,.07,.03),.35,.28,1); 
    for k in range(-16,17):
        for j in range(5): box('pk',(1.46,11.9,.1),(k*1.5,-22+j*12+(k%2)*6,-.05),fl,.02,1)
    # окно
    nm=N('night'); nm.set(col=(0,0,0),em=nm.ramp(nm.n('ShaderNodeSeparateXYZ').outputs[2],[(0,(.10,.13,.22)),(1,(.02,.045,.13))]),ems=.9,rough=.1); wx=-9; _x=[q for q in nm.t.nodes if q.bl_idname=='ShaderNodeSeparateXYZ'][0]; nm.l(nm.n('ShaderNodeTexCoord').outputs['Generated'],_x.inputs[0])
    box('wn',(9.2,.1,12.6),(wx,D-.02,14.5),nm.m,0)
    for dx in(-4.7,0,4.7): box('wf',(.42,.4,13.2),(wx+dx,D-.15,14.5),wh,.05)
    for z in(8.1,16.5,20.9): box('wf',(9.8,.4,.42),(wx,D-.15,z),wh,.05)
    box('sill',(11,1.6,.3),(wx,D-.8,7.8),wh,.08)
    sn=emis('flake',(.75,.85,1),1.6); sn.cycles.emission_sampling='NONE'; b=sphere('fl',.06,(0,0,-90),sn,1); rr=random.Random(8)
    for k in range(90): inst(b,(wx+rr.uniform(-4.4,4.4),D-.1,rr.uniform(8.4,20.6)),(0,0,0),rr.uniform(.5,1.5))
    cu=N('cur'); cu.set(col=(.36,.07,.06),rough=.75,sheen=.5); curtain(wx-7.6,wx-4.2,D-1.2,.6,22.6,cu.m); curtain(wx+4.2,wx+7.6,D-1.2,.6,22.6,cu.m)
    br=pbr('brass2',(.65,.42,.17),.25,1); tube('rod',[(wx-8.6,D-1.2,22.8),(wx+8.6,D-1.2,22.8)],.16,br)
    # гирлянда по карнизу
    gb=emis('gb',(1,.52,.15),10); gb.cycles.emission_sampling='NONE'; g0=sphere('gb',.10,(0,0,-90),gb,2)
    for k in range(26):
        x=wx-8.2+k*16.4/25; inst(g0,(x,D-1.7,22.2-1.1*abs(math.sin(k*math.pi/5))))
    Q.clock=clock((3.4,D-.05,17.5),0,2.1)
    Q.tree=tree((13.2,14.6,1.4))
    pot=pbr('pot',(.45,.05,.05),.5); lathe('pot',[(0,0),(1.6,0),(1.9,1.8),(1.7,1.8),(1.6,1.6),(0,1.6)],48,pot,loc=(13.2,14.6,0))
    gc=[((.62,.05,.05),(.85,.7,.35)),((.08,.22,.16),(.85,.2,.15)),((.80,.72,.55),(.55,.05,.05)),((.10,.15,.36),(.8,.8,.8))]
    for i,(x,y,s,a) in enumerate([(8.6,10.6,2.6,12),(11.4,8.9,2.0,-20),(15.3,8.6,2.9,8),(18.2,10.2,2.1,30)]):
        c,rb=gc[i]; pm=pbr('gift%d'%i,c,.35,coat=.3); rm=pbr('rib%d'%i,rb,.25,coat=.5); e=empty('g',(x,y,0)); e.rotation_euler=(0,0,R(a)); h=s*.75
        box('g',(s,s,h),(0,0,h/2),pm,.05,parent=e); box('r',(s+.04,.34,h+.04),(0,0,h/2),rm,.05,parent=e); box('r',(.34,s+.04,h+.04),(0,0,h/2),rm,.05,parent=e)
        for k in range(6):
            t=k*math.pi/3; pts=[(.0,0,h),(.45*math.cos(t),.45*math.sin(t),h+.42),(.75*math.cos(t+.25),.75*math.sin(t+.25),h+.22),(.0,0,h+.03)]; tube('bow',crv(pts,6),.09,rm,e,2)
    # стол
    tx,ty,tz=0,1.5,7.5; Q.tz=tz; TL,TW=17,8.6
    cl=N('cloth'); cl.set(col=(.86,.84,.80),rough=.8,sheen=.3); cl.bump(cl.noise(3,5,.6),.25,.06)
    n=220; v=[];f=[]; 
    def rr_(k,ox=0):
        a=2*math.pi*k/n; c,s=math.cos(a),math.sin(a); p=14; r=(abs(c)**p+abs(s)**p)**(-1/p); return c*r,s*r,a
    rows=[(0.0,0,0),(.6,0,0),(.96,0,0),(1.0,-.05,0),(1.006,-.25,.02),(1.012,-1.0,.10),(1.02,-2.2,.22),(1.03,-3.0,.30)]
    for q,dz,w in rows:
        for k in range(n):
            c,s,a=rr_(k); x=c*TL/2*q; y=s*TW/2*q; o=w*math.sin(k*2*math.pi*26/n+.7*math.sin(k*.09)); L=math.hypot(c,s); v.append((tx+x+c/L*o,ty+y+s/L*o,tz+dz))
    for j in range(len(rows)-1):
        for k in range(n): f.append((j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k))
    mesh('cloth',v,f,cl.m,True)
    wd=wood('chair',(.25,.12,.055),(.10,.04,.02),1.2,.35,2)
    for x in(-5,0,5):
        for y in(-1,):
            box('leg',(.45,.45,13),(x-1.8,ty+TW/2+3.6,6.5),wd,.08); box('leg',(.45,.45,13),(x+1.8,ty+TW/2+3.6,6.5),wd,.08)
            for z in(9.4,10.9,12.4): box('sl',(3.4,.3,.75),(x,ty+TW/2+3.6,z),wd,.1)
            box('seat',(4.2,4.0,.5),(x,ty+TW/2+1.9,4.7),wd,.15)
    lathe('bband',[(1.50,.80),(1.585,.95),(1.63,1.10)],64,pbr('bb',(.05,.12,.32),.15,coat=.8),loc=(-1.7,ty+.1,tz)).scale=(1.012,1.012,1)
    pw=pbr('plate',(.90,.89,.86),.12,coat=.7,coatr=.03); gdm=pbr('gold',(.80,.52,.18),.2,1)
    plate=lathe('plate',[(max(0,r),z) for r,z in crv([(0,.0),(.8,.0),(.85,.05),(1.3,.14),(1.42,.2),(1.40,.23),(1.25,.17),(.82,.09),(0,.07)],5)],64,pw); plate.location=(0,0,-90)
    rim=lathe('prim',[(1.375,.232),(1.40,.242),(1.425,.215)],64,gdm); rim.location=(0,0,-90)
    st=pbr('steel',(.72,.72,.74),.18,1)
    gl=glass('fluteg',(1,1,1),0,1.45); lm=N('champ'); lm.set(col=(.98,.80,.36),rough=0,trans=1,ior=1.33); clearshadow(lm,lm.b.outputs[0],.8); 
    fg,fl_=flute(gl,fill=1. if full_flutes else 0,lm=lm.m); fg.location=(0,0,-90); 
    if fl_: fl_.location=(0,0,-90)
    Q.fl=[]
    def cut(x,y,a):
        e=empty('c',(x,y,tz+.05)); e.rotation_euler=(0,0,a)
        box('kn',(.14,1.5,.03),(0,.35,0),st,.012,2,parent=e); box('kh',(.17,.9,.06),(0,-.8,.01),st,.025,2,parent=e)
    for i,x in enumerate((-5.6,-1.9,1.9,5.6)):
        for sy in(-1,1):
            if full_flutes and sy<0 and abs(x)<2: continue
            y=ty+sy*3.0; inst(plate,(x,y,tz)); inst(rim,(x,y,tz)); inst(plate,(x,y,tz+.13),(0,0,0),.72); cut(x+1.75,y,0 if sy<0 else math.pi)
            fx,fy=x+1.25,y-sy*1.75; inst(fg,(fx,fy,tz)); Q.fl.append((fx,fy))
            if fl_: inst(fl_,(fx,fy,tz))
    Q.oliv=olivier((-1.7,ty+.1,tz)); shuba((-6.0,ty+.05,tz))
    tm=N('tang'); tm.set(col=(.90,.26,.015),rough=.35,sss=.15,sssr=(.4,.15,.02),sssc=.1,coat=.2); tm.bump(tm.noise(26,2,.5),.25,.02); lf=pbr('leaf',(.05,.18,.03),.35,coat=.3)
    tg=tangerine(tm.m,lf); tg.location=(0,0,-90)
    bw=lathe('fb',[(max(0,r),z) for r,z in crv([(0,.05),(.7,.05),(1.2,.35),(1.55,.75),(1.5,.78),(1.1,.42),(.6,.16),(0,.16)],5)],64,pbr('bw',(.10,.22,.30),.18,coat=.8),loc=(5.6,ty+.0,tz))
    rg=random.Random(5)
    for (x,y,z) in [(-.5,.3,.62),(.35,.45,.62),(.55,-.35,.62),(-.25,-.5,.62),(-.95,-.15,.78),(.98,.1,.78),(0,.95,.82),(0,0,1.12),(.5,.1,1.22),(-.1,-.62,1.18),(.1,.1,1.72)]:
        inst(tg,(5.6+x,ty+y,tz+z),(rg.uniform(-.4,.4),rg.uniform(-.4,.4),rg.uniform(0,6)))
    for (x,y) in [(3.3,-.9),(3.9,.4),(-3.6,-.6)]: inst(tg,(x,ty+y,tz+.30),(rg.uniform(-.3,.3),.2,rg.uniform(0,6)))
    # свечи
    wax=pbr('wax',(.90,.82,.66),.5,sss=.4,sssr=(.6,.35,.15),sssc=.3); fm=emis('flame',(1,.52,.14),14); fm.cycles.emission_sampling='NONE'; Q.fm=fm
    for (x,y,h) in [(1.35,.7,1.9),(1.95,1.0,1.35),(-3.75,.9,1.6)]:
        lathe('cn',[(0,0),(.55,0),(.58,.08),(.3,.14),(.26,.3),(0,.3)],40,gdm,loc=(x,ty+y,tz)); lathe('wx',[(0,.25),(.19,.25),(.19,h),(.15,h+.03),(0,h-.04)],32,wax,loc=(x,ty+y,tz))
        lathe('fl',[(max(0,r),z) for r,z in crv([(0,0),(.045,.07),(.055,.14),(.03,.27),(0,.42)],5)],16,fm,loc=(x,ty+y,tz+h+.06)); point((x,ty+y,tz+h+.3),14,(1,.55,.2),.12)
    # свет
    area((0,-3,H-1),(0,2,7),9,1500,(1,.74,.48),6); area((-20,-10,18),(0,3,8),6,700,(1,.70,.45)); area((wx,D-1.5,14.5),(0,0,6),8,260,(.45,.62,1),11)
    world((.5,.36,.24),.16)
    return Q
if __name__=='__main__':
    s=reset(16); s.render.resolution_percentage=50; s.cycles.diffuse_bounces=2
    Q=room(); Q.clock.set(18*60+20); cam=camera(35)
    aim(cam,(-3.5,-20,14.5),(1.5,6,10.2),0,32,20,2.0); still(HERE+'/pv/r1.png')
    aim(cam,(-3.2,-3.6,12.2),(-1.6,2.2,8.6),0,45,None,1.1); still(HERE+'/pv/r2.png')
    aim(cam,(9,-4.5,11.5),(12.6,14,12.5),0,40,14.5,1.0); still(HERE+'/pv/r3.png')
