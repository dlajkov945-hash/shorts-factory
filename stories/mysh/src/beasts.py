"лапы мыши, кот, мышата, гнездо"
from kit import *
def paws(cam,cheese_in=True):
    "две передние лапы и усы в системе камеры: X вправо, Y вверх, -Z вперёд"
    sk=N('kozha'); n=sk.noise(5,5,.65,sk.co('Object')); sk.set(col=sk.ramp(n,[(.3,(.60,.30,.25)),(.7,(.76,.47,.40))]),rough=.42,sss=.5,sssr=(1,.35,.22),sssc=.10,spec=.45); sk.bump(sk.noise(34,5,.75,sk.co('Object')),.55,.016); claw=pbr('kogot',(.88,.80,.72),.22,sss=.3,sssr=(.8,.5,.3),sssc=.05)
    under=pbr('podsh',(.07,.045,.03),.9); hm=hairmat('shub',(.075,.046,.027),(.26,.165,.10),.38); hw=hairmat('shubB',(.30,.23,.17),(.46,.38,.30),.4)
    A=[]
    for s in (-1,1):
        e=empty('lapa%d'%s,(s*1.12,-1.95,-.15),cam); hand=empty('kist%d'%s,(-s*.16,.02,-2.35),e); hand.scale=(1.22,1.22,1.22)
        arm=sweep('pred',[(s*.10,-.55,.9),(s*.06,-.18,.0),(0,.02,-.9),(-s*.10,.06,-1.75),(-s*.16,.03,-2.32)],[.58,.47,.33,.20,.125],under,22,1,.0,3+s,e,.92,8); vg=arm.vertex_groups.new(name='g'); vg.add(list(range(len(arm.data.vertices)-22*2)),1,'REPLACE')
        fuzz(arm,hm,30000,.30,.0050,3+s,.5,0,(0,0,-1.0),0,'g'); fuzz(arm,hw,1500,.36,.0035,13+s,.6,0,(0,0,-1.0),0,'g')
        pb=[((0,0,-.10),.125,(1.05,.70,1.7)),((0,-.01,-.34),.155,(1.25,.50,.95)),((0,.01,.12),.115,(1,.85,1.5)),((-.10,-.05,-.40),.07,(1,.7,1)),((.10,-.05,-.40),.07,(1,.7,1)),((0,-.06,-.30),.075,(1,.7,1))]
        tips=[]
        for k,a in enumerate((-40,-13,12,37)):
            a=R(a); L=(.52,.74,.76,.56)[k]; bx=math.sin(a)*.17
            for j in range(15):
                t=j/14; x=bx+math.sin(a)*L*t*(1-.10*t); z=-.42-math.cos(a)*L*t; y=.0+.10*math.sin(t*math.pi*.85)-.13*t**2.4; kn=math.exp(-((t-.42)/.07)**2)+math.exp(-((t-.74)/.06)**2); tip=math.exp(-((t-.95)/.09)**2); pb.append(((x,y,z),(.047-.016*t)*(1+.16*kn+.42*tip),(1,.92,1)))
            tips.append((bx+math.sin(a)*L*.91,-.045,-.42-math.cos(a)*L*1.0,a))
        h=blob('kist',pb,sk.m,.020,hand); q=h.modifiers.new('s','SUBSURF'); q.levels=q.render_levels=1
        for x,y,z,a in tips: sweep('kog',[(x,y,z),(x+math.sin(a)*.06,y+.008,z-.065*math.cos(a)),(x+math.sin(a)*.115,y-.045,z-.125*math.cos(a))],[.024,.018,.002],claw,8,1,parent=hand)
        fuzz(h,hw,1600,.055,.0010,23+s,.4,0,(0,0,-.8)); A.append((e,hand))
    wm=pbr('us',(.05,.04,.035),.3); us=empty('usy',(0,0,0),cam)
    for s in (-1,1):
        for k,(y,sp,up) in enumerate(((-1.5,2.0,.5),(-1.62,2.5,-.1),(-1.8,2.1,-.75),(-1.45,1.5,1.0))):
            P=[(s*(.50+sp*t*1.25),y+up*t+.55*t*t-.0*k,-1.05-1.1*t+.55*t*t) for t in np.linspace(0,1,10)]; o=sweep('us',P,[.011,.008,.0015],wm,5,0,parent=us)
    return A,us
def furcolor(m,hi):
    "рыжий полосатый: цвет по UV корня волоса"
    u=m.n('ShaderNodeUVMap'); s=m.n('ShaderNodeSeparateXYZ'); m.l(u.outputs[0],s.inputs[0]); n=m.noise(1.1,3,.6,u.outputs[0]); st=m.math('SINE',m.math('ADD',m.math('MULTIPLY',s.outputs[0],1.9),m.math('MULTIPLY',n,7.))); a=m.ramp(m.math('ADD',m.math('MULTIPLY',st,.5),.5),[(.25,(.56,.24,.075)),(.60,(.40,.135,.030)),(.82,(.17,.045,.010))]); w=m.ramp(s.outputs[1],[(.0,(1,1,1)),(1,(0,0,0))]); mx=m.n('ShaderNodeMix'); mx.data_type='RGBA'; lo=m.ramp(m.math('ADD',m.math('MULTIPLY',s.outputs[1],.2),m.math('MULTIPLY',n,.3)),[(.33,1),(.47,0)]); m.l(lo,mx.inputs[0]); m.l(a,mx.inputs[6]); mx.inputs[7].default_value=(.66,.52,.38,1)
    hs=m.n('ShaderNodeHueSaturation'); m.l(mx.outputs[2],hs.inputs['Color']); m.l(m.math('ADD',.78,m.math('MULTIPLY',hi.outputs['Random'],.5)),hs.inputs['Value']); return hs.outputs[0]
def uvxz(o,fx,fy):
    uv=o.data.uv_layers.new(name='UVMap'); n=len(o.data.loops); idx=np.empty(n,int); o.data.loops.foreach_get('vertex_index',idx); co=np.empty(len(o.data.vertices)*3,np.float32); o.data.vertices.foreach_get('co',co); co=co.reshape(-1,3); q=np.stack([fx(co),fy(co)],1)[idx]; uv.data.foreach_set('uv',q.astype(np.float32).ravel())
def cat(loc,rz,sc=1.):
    "спящий кот калачиком; морда к +X(-Y). возвращает корень, веко, глаз"
    e=empty('kot',loc); e.rotation_euler=(0,0,rz); e.scale=(sc,)*3; und=pbr('kotU',(.30,.15,.06),.9); hm=hairmat('kotH',0,0,.38,furcolor)
    B=[]
    for k in range(13): a=R(-35+k*21); rr=(5.4,6.4,7.2,7.6,7.8,7.8,7.6,7.4,7.1,6.6,5.8,5.0,4.2)[k]; B.append(((10.2*math.cos(a),8.2*math.sin(a)+1,rr*.93),rr,(1,1,.95)))
    B+= [((0,2,6.4),7.2,(1.15,1,.9))]; body=blob('kotT',B,und,1.1,e); uvxz(body,lambda c:np.arctan2(c[:,1],c[:,0])*4.2,lambda c:c[:,2]*.33)
    for k in range(2): pass
    fuzz(body,hm,110000,1.7,.016,1,.5,.9,(.0,0,-.3),0)
    tl=sweep('hvost',[(-6,-8,2.2),(0,-11.2,2.1),(7,-11.4,2.),(13,-8.6,1.9),(16,-3.4,1.8)],[2.4,2.1,1.9,1.7,1.1],und,18,1,0,2,e); uvxz(tl,lambda c:c[:,0]*.8,lambda c:c[:,2]*.1+.9); fuzz(tl,hm,20000,1.5,.014,2,.5,.8,None)
    # голова лежит на лапах: центр (11,-9,5), смотрит в сторону -Y
    h=empty('golova',(9.2,-9.6,5.2),e); h.rotation_euler=(R(6),R(-7),R(12))
    H=[((0,0,0),4.5,(1.05,1,.92)),((-2.2,-1.9,-1.1),2.5,(1,1,.9)),((2.2,-1.9,-1.1),2.5,(1,1,.9)),((-.95,-4.0,-1.35),1.55,(1,1,.85)),((.95,-4.0,-1.35),1.55,(1,1,.85)),((0,-3.5,-.2),1.35,(1,1.2,1)),((0,-3.9,-2.3),1.1,(1.1,1,.8)),((0,-1.8,1.9),2.6,(1.2,1,.8))]
    for s in (-1,1): H+=[((s*(2.5+.35*t),.1,3.1+2.5*t),1.55-1.15*t,(1,.55,1)) for t in np.linspace(0,1,6)]
    hd=blob('kotG',H,und,.34,h); uvxz(hd,lambda c:c[:,0]*1.25+3*np.exp(-((c[:,1]+4)/2)**2),lambda c:(c[:,2]+2.9)*.42+np.maximum(0,c[:,1]+2.6)*.3); g=hd.vertex_groups.new(name='g')
    ex=[(-1.95,-3.62,.70),(1.95,-3.62,.70)]; nose=Vector((0,-5.15,-.45))
    for v in hd.data.vertices:
        d=min((v.co-Vector(q)).length for q in ex); dn=(v.co-nose).length; w=max(0,min(1,(d-1.12)/.45))*max(0,min(1,(dn-.5)/.5)); 
        if v.co.z>3.6 and v.co.y<-.35: w*=.12
        g.add([v.index],w,'REPLACE')
    fuzz(hd,hm,120000,.95,.010,4,.5,.0,(0,.30,.10),0,'g')
    pk=pbr('kotN',(.62,.24,.20),.38,sss=.3,sssr=(1,.3,.2),sssc=.2,bump=(5,.3)); blob('nos',[((0,-5.25,-.42),.42,(1.35,.7,.8)),((0,-5.28,-.78),.26,(.8,.7,1.1))],pk,.09,h)
    dk=pbr('kotL',(.10,.035,.02),.5); tube('rot',[(-1.5,-4.9,-1.75),(-.8,-5.35,-1.95),(0,-5.42,-1.25),(.8,-5.35,-1.95),(1.5,-4.9,-1.75)],.05,dk,h)
    # глаза
    ir=N('glaz'); c=ir.co('Object'); sp=ir.n('ShaderNodeSeparateXYZ'); ir.l(c,sp.inputs[0]); X,Z=sp.outputs[0],sp.outputs[2]; rr=ir.math('SQRT',ir.math('ADD',ir.math('MULTIPLY',X,X),ir.math('MULTIPLY',Z,Z))); an=ir.math('ARCTAN2',X,Z); cb=ir.n('ShaderNodeCombineXYZ'); ir.l(ir.math('MULTIPLY',an,5.),cb.inputs[0]); ir.l(ir.math('MULTIPLY',rr,.9),cb.inputs[1]); fb=ir.noise(2.2,5,.65,cb.outputs[0])
    base=ir.ramp(ir.math('ADD',ir.math('MULTIPLY',rr,.55),ir.math('MULTIPLY',ir.math('SUBTRACT',fb,.5),.55)),[(.08,(.62,.36,.03)),(.30,(.36,.34,.04)),(.50,(.15,.19,.025)),(.66,(.015,.015,.008))]); pu=ir.math('ADD',ir.math('POWER',ir.math('DIVIDE',ir.math('ABSOLUTE',X),.30),2),ir.math('POWER',ir.math('DIVIDE',ir.math('ABSOLUTE',Z),.92),2)); mx=ir.n('ShaderNodeMix'); mx.data_type='RGBA'; ir.l(ir.ramp(pu,[(.85,0),(1,1)]),mx.inputs[0]); mx.inputs[6].default_value=(.004,.004,.004,1); ir.l(base,mx.inputs[7]); ir.set(col=mx.outputs[2],rough=.03,coat=1.,coatr=.01,spec=.7,em=mx.outputs[2],ems=.05)
    lids=[];eyes=[]
    lm=pbr('veko',(.40,.19,.08),.7,bump=(3,.3))
    for k,q in enumerate(ex):
        ey=sphere('glaz',1.12,q,ir.m,4,parent=h); ey.rotation_euler=(R(-4),0,R((-1 if k==0 else 1)*14)); eyes.append(ey)
        for up in (1,-1):
            lp=empty('vekoP',q,h); lp.rotation_euler=(0,0,R((-1 if k==0 else 1)*14)); v=[];f=[]; n=20
            for i in range(n+1):
                for j in range(n+1): a=math.pi*i/n; b=(math.pi*.52)*j/n; r=1.17; v.append((-r*math.cos(a),-r*math.sin(a)*math.cos(b),up*r*math.sin(a)*math.sin(b)))
            for i in range(n):
                for j in range(n): f.append((i*(n+1)+j,i*(n+1)+j+1,(i+1)*(n+1)+j+1,(i+1)*(n+1)+j))
            o=mesh('veko',v,f,lm,True,lp); s_=o.modifiers.new('t','SOLIDIFY'); s_.thickness=.09; uvxz(o,lambda c:c[:,0]*1.25,lambda c:c[:,2]*0+2); fuzz(o,hm,2200,.28,.006,30+k+up,.3,0,(0,.2,up*.9)); tube('kr',[(-1.19*math.cos(a),-1.19*math.sin(a),0) for a in np.linspace(.12,math.pi-.12,16)],.045,dk,o); lids.append((lp,up))
    w=pbr('usk',(.85,.82,.76),.3)
    for s in (-1,1):
        for k in range(7): a=R(-28+k*9); L=6.5-abs(k-3)*.5; sweep('usk',[(s*1.2,-4.8,-1.2+.12*(k-3)),(s*(1.2+L*.5),-5.2-.2*k,-1.2+L*.5*math.sin(a)),(s*(1.2+L),-4.4,-1.6+L*math.sin(a)*.9)],[.028,.018,.003],w,5,0,parent=h,k=5)
    for x in (4.5,9.5): 
        pw=blob('lapaK',[((x,-15.0+t*5,1.5),1.75-.1*t,(1,1,.85)) for t in np.linspace(0,1,4)]+[((x-.9+.6*k,-15.9,1.2),.72,(1,1,1)) for k in range(4)],und,.5,e); uvxz(pw,lambda c:c[:,1]*.8,lambda c:c[:,2]*.05); fuzz(pw,hm,14000,.6,.009,50+int(x),.5,0,(0,.25,-.05))
    return dict(root=e,head=h,lids=lids,eyes=eyes,body=body)
def eye_open(c,k,only=None):
    for i,(lp,up) in enumerate(c['lids']):
        q=k if (only is None or i//2==only) else 0; z=lp.rotation_euler[2]; lp.rotation_euler=(R(-up*(8+56*q) if up>0 else 40*q),0,z)
def pup(loc,rz,roll,seed,sc=1.):
    "мышонок спит на животе, подбородок на лапках, морда к -Y"
    r=random.Random(seed); e=empty('pup',loc); e.rotation_euler=(0,roll,rz); e.scale=(sc,)*3
    if not bpy.data.materials.get('pupK'):
        m=N('pupK'); m.set(col=m.ramp(m.noise(2.2,5,.6,m.co('Object')),[(.3,(.62,.25,.21)),(.7,(.78,.42,.35))]),rough=.45,sss=.5,sssr=(1,.3,.18),sssc=.15,spec=.35); m.bump(m.noise(9,5,.7,m.co('Object')),.25,.02); hairmat('pupH',(.085,.062,.048),(.50,.39,.31),.42); hairmat('pupW',(.50,.42,.34),(.72,.64,.55),.42); pbr('pupT',(.05,.022,.018),.5); pbr('pupU',(.26,.17,.13),.85)
    g_=bpy.data.materials; sk,H,Wh,T,U=[g_[k] for k in('pupK','pupH','pupW','pupT','pupU')]
    cv=r.uniform(-.35,.35)
    b=blob('pupB',[((cv*(t**2)*1.1,.05+2.35*t,.62+.26*math.sin(math.pi*min(1,t*1.15))),.60+.36*math.sin(math.pi*min(1,.12+t*.80))-.10*(t>.95),(1.08,1,.95)) for t in np.linspace(0,1,8)],U,.13,e); fuzz(b,H,24000,.42,.0052,seed,.8,0,(0,.8,.0))
    h=empty('pupG',(0,-.30,.66),e); tx=r.uniform(-.16,.16); h.rotation_euler=(R(-9+r.uniform(-4,4)),tx,tx*1.4); h.scale=(1.12,)*3
    hb=blob('pupGo',[((0,0,.06),.60,(1.04,1,.96)),((0,-.30,.02),.52,(1.02,1,.95)),((0,-.58,-.09),.37,(1,1,.92)),((0,-.79,-.15),.25,(1,1,.9)),((0,-.94,-.18),.165,(1,1,.9)),((-.20,-.56,-.16),.27,(1,1,.9)),((.20,-.56,-.16),.27,(1,1,.9))],U,.06,h); v1=hb.vertex_groups.new(name='g'); v2=hb.vertex_groups.new(name='w')
    EY=[]
    for q in (-1,1):
        L_=[]
        for a_ in np.linspace(0,math.pi,11):
            o_=Vector((q*(.34+.15*math.cos(a_)),-.60+.10*math.cos(a_)*.6,.24-.065*math.sin(a_))); ok,co_,no_,_i=hb.closest_point_on_mesh(o_*1.3); L_.append(co_+no_*.016)
        EY.append(L_)
    for v in hb.data.vertices:
        d=min((v.co-p_).length for L_ in EY for p_ in L_); w=max(0,min(1,(d-.035)/.05))*(1 if v.co.y>-.99 else 0); lo=max(0,min(1,(-.10-v.co.z)/.16)); v1.add([v.index],w*(1-lo*.8),'REPLACE'); v2.add([v.index],w*lo,'REPLACE')
    fuzz(hb,H,26000,.22,.0038,seed+40,.55,0,(0,.33,.10),0,'g'); fuzz(hb,Wh,7000,.20,.0034,seed+80,.5,0,(0,.33,0),0,'w')
    blob('pn',[((0,-1.085,-.15),.080,(1.25,.8,.85)),((0,-1.09,-.215),.045,(.8,.8,1.2))],sk,.022,h)
    for s in (-1,1):
        ea=lathe('ush',[(0,-.10),(.17,-.085),(.33,-.02),(.405,.06),(.42,.10),(.395,.10),(.31,.02),(.16,-.045),(0,-.06)],32,sk,parent=h,loc=(s*.47,-.06,.60)); ea.rotation_euler=(R(70),R(s*26),R(s*20)); ea.scale=(1.08,1.28,1); fuzz(ea,H,500,.05,.0018,seed+9,.4)
        tube('gz',[tuple(p_) for p_ in EY[0 if s<0 else 1]],.015,T,h)
        for k in range(5): sweep('pu',[(s*.15,-.98,-.16),(s*.50,-1.10+.05*k,-.16+.13*(k-2)),(s*.95,-.98+.12*k,-.14+.22*(k-2))],[.0038,.0028,.0008],T,4,0,parent=h,k=4)
        pb=[((0,.16*k,.05*k),.105-.0*k,(1,1,.8)) for k in range(3)]+[((-.085+.057*k,-.11-.015*(k in(1,2)),-.02),.036,(1,1.6,1)) for k in range(4)]+[((-.085+.057*k,-.18-.02*(k in(1,2)),-.03),.030,(1,1.5,1)) for k in range(4)]; lp=blob('pl',pb,sk,.020,e); lp.location=(s*.30,-1.38,.14); lp.rotation_euler=(0,0,R(-s*12))
        zp=blob('zl',[((s*.9,1.45+.16*k,.13),.11,(1,1.4,.8)) for k in range(4)]+[((s*.9-.08+.055*k,1.28,.10),.035,(1,1.8,1)) for k in range(4)],sk,.025,e)
    sweep('pht',[(cv,2.75,.5),(cv+.5,3.3,.22),(cv+1.5,3.3,.16),(cv+2.0,2.5,.14),(cv+1.7,1.6,.14)],[.15,.11,.08,.05,.018],sk,10,1,.02,seed,e)
    return e,b,h
NX,NY=-15.5,-13.   # гнездо
def burrow():
    "ход за плинтусом и гнездо"
    r=random.Random(7); M_=M
    # пол, балки, дранка, штукатурка
    plane('ppol',80,40,(-10,-21.5,.02),(0,0,0),M_['brusX']); box('zad',(90,1.5,40),(-5,-27,20),M_['shtuk'],.2); sh=mesh('shz',*grid(lambda u,v:(-50+90*u,-25.9+.9*math.sin(u*37+v*5)*.4+1.0*(r.random()-.5)*.35,28*v),60,20),M_['shtuk'],True)
    for z in range(0,30,4): box('dran',(90,.5,2.6),(-5,-25.0+r.uniform(-.2,.2),z+2+r.uniform(-.2,.2)),M_['brusX'],.12,rot=(0,R(r.uniform(-.8,.8)),0))
    for x in (11,-31): box('balka',(6,26,40),(x,-14.5,20),M_['brus'],.35)
    box('verh',(90,26,3),(-5,-15.2,15.5),M_['brusX'],.3); box('per',(90,.6,40),(-5,-1.9,26.4),M_['brus'],.05)
    for i in range(7): box('dr2',(20 if i%2 else 13,.5,2.2),(-15.5+r.uniform(-.5,.5),-2.0,1.2+i*2.35),M_['brusX'],.1)
    for i in range(7): box('dr3',(7,.5,2.2),(7.3+r.uniform(-.3,.3),-2.0,1.2+i*2.35),M_['brusX'],.1)
    for k in range(260): x,y=r.uniform(-28,8),r.uniform(-24,-2); d=math.hypot(x-NX,y-NY); sphere('kam',r.uniform(.05,.22),(x,y,.05),M_['shtuk'] if k%3 else M_['brus'],1,(1,1.2,.6)) if d>6 else None
    for k in range(70): x,y=r.uniform(-27,7),r.uniform(-24,-2); L=r.uniform(1,3.2); a=r.random()*6.3; tube('sol',[(x,y,.1),(x+L*.5*math.cos(a),y+L*.5*math.sin(a),.25),(x+L*math.cos(a+.2),y+L*math.sin(a+.2),.1)],.022,M_['solom'],res=1)
def grid(fn,nu,nv):
    v=[fn(i/(nu-1),j/(nv-1)) for j in range(nv) for i in range(nu)]; return v,[(j*nu+i,j*nu+i+1,(j+1)*nu+i+1,(j+1)*nu+i) for j in range(nv-1) for i in range(nu-1)]
def nest():
    r=random.Random(5); q=MB(); S=MB()
    # чаша из полосок бумаги и сухой травы
    def strip(b,p0,a,L,w,curl,lift,m):
        n=9; p=Vector(p0); P=[]
        for i in range(n): P.append(p.copy()); a+=curl; p=p+Vector((math.cos(a),math.sin(a),lift+.35*math.sin(i*1.3+a)))*L/n
        for i in range(n-1):
            d=(P[i+1]-P[i]).normalized(); s=Vector((-d.y,d.x,r.uniform(-.5,.5))).normalized()*w; s2=Vector((-d.y,d.x,.2*math.sin(i))).normalized()*w; b.quad(tuple(P[i]-s),tuple(P[i]+s),tuple(P[i+1]+s2),tuple(P[i+1]-s2),m)
    for k in range(950):
        t=r.random()*6.283; lay=r.random(); rad=3.6+1.9*lay+r.gauss(0,.35); fr=max(0,math.sin(t)); z=.15+(2.3-2.0*fr)*lay**.7*r.random()+.2; strip(q,(NX+rad*math.cos(t),NY+rad*math.sin(t),z),t+math.pi/2+r.gauss(0,.5),r.uniform(2.,5.),r.uniform(.05,.13),r.uniform(.02,.16),r.uniform(-.06,.12),0)
    for k in range(420): t=r.random()*6.283; rad=3.4*math.sqrt(r.random()); strip(q,(NX+rad*math.cos(t),NY+rad*math.sin(t),.25+.05*rad),r.random()*6.3,r.uniform(1.5,3.5),r.uniform(.04,.10),r.uniform(-.15,.15),r.uniform(-.02,.06),0)
    q.build('bum',[M['bumaga']])
    for k in range(300): t=r.random()*6.283; rad=4.9+1.6*r.random(); a=t+math.pi/2+r.gauss(0,.28); L=r.uniform(2.2,4.6); p=Vector((NX+rad*math.cos(t),NY+rad*math.sin(t),r.uniform(.3,2.5-1.9*max(0,math.sin(t))))); tube('sol',[tuple(p),tuple(p+Vector((math.cos(a),math.sin(a),r.uniform(-.02,.10)))*L*.5),tuple(p+Vector((math.cos(a+.5),math.sin(a+.5),r.uniform(-.06,.10)))*L)],r.uniform(.014,.030),M['solom'],res=1)
    # вата
    for k in range(13):
        t=r.random()*6.28; t=R(r.uniform(150,390)); rad=r.uniform(3.2,4.6); o=sphere('vata',r.uniform(.8,1.5),(NX+rad*math.cos(t),NY+rad*math.sin(t),.5),M['vata'],3,(1.2,1,.55)); d=o.modifiers.new('d','DISPLACE'); tx=bpy.data.textures.new('v%d'%k,'CLOUDS'); tx.noise_scale=.5; d.texture=tx; d.strength=.5; fuzz(o,M['vataH'],1500,.5,.0026,k+1,1.3,.8)
    # пуговица, напёрсток, спичечный коробок, лампочка гирлянды
    bt=lathe('pug',[(0,.1),(.5,.1),(.62,.22),(.8,.24),(.86,.12),(.8,0),(0,0)],36,M['pugR'],loc=(NX+7.3,NY-4.6,.5)); bt.rotation_euler=(R(52),R(12),R(30))
    for a in range(4): sphere('dr',.085,(.2*math.cos(a*math.pi/2+.78),.2*math.sin(a*math.pi/2+.78),.1),M['chernyy'],2,(1,1,.4),bt)
    np_=lathe('nap',[(.95,0),(.98,.08),(.90,.14),(.80,1.5),(.6,1.85),(0,1.95)],36,M['stalN'],loc=(NX-6.6,NY-4.8,.1))
    kb=empty('korob',(NX-3.5,NY-9.2,.1)); kb.rotation_euler=(R(0),0,R(14)); box('k1',(5.2,3.6,1.5),(0,0,.8),M['karton'],.05,parent=kb); box('k2',(5.3,1.5,.05),(0,0,1.57),M['pugR'],.01,parent=kb)
    for k in range(3): tube('sp',[(NX+5.5+k*.7,NY-8,.15+.1*k),(NX+9.0+k*.2,NY-6.0+.6*k,.2)],.10,M['solom']); sphere('sg',.17,(NX+9.05+k*.2,NY-5.97+.6*k,.22),M['pugR'],2)
    tube('prov',[(NX+12,-25,9),(NX+5,-24.2,10.5),(NX+1,-22,8.9),(NX-.2,-20.4,7.9),(NX-.3,-20.2,7.3)],.10,M['zelen']); tube('prov2',[(NX-.3,-20.2,7.3),(NX-3,-22,9),(NX-9,-24,10.4),(NX-16,-25,9)],.10,M['zelen'])
    lathe('cok',[(0,1.3),(.36,1.3),(.40,.3),(.34,.0)],20,M['zelen'],loc=(NX-.3,-20.2,6.2)); lathe('lampa',[(0,-1.7),(.18,-1.5),(.38,-.9),(.44,-.3),(.34,.1),(0,.12)],24,emis('lam',(1,.52,.17),16),loc=(NX-.3,-20.2,6.2)); point((NX-.3,-19.4,5.2),3900,(1,.70,.42),.5); area((NX+1.,NY+3,12),(NX,NY,1),9,2300,(1,.78,.55))
def nmats():
    M['solom']=pbr('solom',(.55,.40,.18),.7); M['vata']=pbr('vata',(.82,.79,.74),1.,sheen=.5); M['vataH']=hairmat('vataH',(.86,.83,.78),(.95,.93,.90),.6); M['pugR']=pbr('pugR',(.60,.05,.04),.28,coat=.4); M['stalN']=pbr('stalN',(.72,.66,.55),.28,metal=1,bump=(3.2,.6)); M['karton']=pbr('karton',(.50,.36,.20),.85)
def cards(blink=True): pass

PUPS=((-1.72,.55,196,1.,0),(.05,.85,182,.97,0),(1.80,.50,166,1.,0),(-.85,-.75,190,.93,1.02),(1.05,-.95,171,.90,1.0))
def litter(): return [pup((NX+x,NY+y,.75+z),R(rz),0,k+1,sc) for k,(x,y,rz,sc,z) in enumerate(PUPS)]
def catcard(d):
    "силуэт кошачьей головы и плеч для тени"
    P=[(-15,-60),(-13,-20),(-7,-7),(-8.6,0),(-8.4,4.5),(-7.6,13.5),(-3.4,8.8),(3.4,8.8),(7.6,13.5),(8.4,4.5),(8.6,0),(7,-7),(13,-20),(15,-60)]; o=mesh('ten',[(x*1.15,y*1.15,0) for x,y in P],[tuple(range(len(P)))],M['chernyy']); o.rotation_mode='QUATERNION'; o.visible_camera=False; o.visible_diffuse=False; o.visible_glossy=False; return o
