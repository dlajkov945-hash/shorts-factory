import sys; sys.path.insert(0,'/home/claude/champ')
from drv import *; from props import *; from kitchen import icemat
A=sys.argv; which=A[1]; prev=[float(x) for x in A[2].split(',')] if len(A)>2 and A[2]!='go' else None
s=reset(16); s.cycles.diffuse_bounces=2; PC=int(A[3]) if len(A)>3 else 50; SP=int(A[4]) if len(A)>4 else (16 if prev else 32); FN='/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf'
cam=camera(50)
def studio(c=(.035,.045,.06),ctop=(.05,.07,.10)):
    m=N('st'); m.set(col=c,rough=.42,coat=.25,coatr=.25); m.bump(m.noise(2.5,6,.65),.05,.02)
    p=[(-14,0),(4,0)]+[(4+5*math.sin(a),5-5*math.cos(a)) for a in np.linspace(.1,math.pi/2,14)]+[(9,26)]; v=[];f=[]
    for y,z in p: v+= [(-30,y,z),(30,y,z)]
    for i in range(len(p)-1): f.append((2*i,2*i+1,2*i+3,2*i+2))
    return mesh('studio',v,f,m.m,True)
def facemesh(name,rows,mat,y=0,nx=40,parent=None):
    "плоское сечение: rows=[(r,z)], сетка, атрибут d = расстояние до стенки"
    v=[];f=[];d=[]
    for r,z in rows:
        for i in range(nx+1): u=i/nx*2-1; v.append((u*r,y,z)); d.append(r*(1-abs(u)))
    for j in range(len(rows)-1):
        for i in range(nx): a=j*(nx+1)+i; f.append((a,a+1,a+nx+2,a+nx+1))
    o=mesh(name,v,f,mat,False,parent); at=o.data.attributes.new('d','FLOAT','POINT'); at.data.foreach_set('value',np.array(d,np.float32)); return o
if which=='s6':
    studio(); E=empty('E',(0,0,.55)); 
    lathe('pod',[(0,0),(1.55,0),(1.6,.05),(1.6,.48),(1.55,.53),(0,.53)],96,pbr('podm',(.06,.09,.14),.3,coat=.5))
    TH=.075
    # половинка бутылки: задняя
    gm=N('hg'); gm.set(col=(.03,.15,.06),rough=.05,coat=1,coatr=.02); 
    out=prof(); inn=[(max(0,r-TH),z+(TH*1.3 if z<.3 else 0)) for r,z in out]
    lathe('hb',out,96,gm.m,0,180,E)
    gi=N('hgi'); gi.set(col=(.06,.26,.11),rough=.1,coat=.5); lathe('hbi',inn,96,gi.m,0,180,E)
    # торец стекла
    gf=N('gf'); gf.set(col=(.035,.21,.095),rough=.12,coat=1,coatr=.03,em=(.10,.5,.25),ems=.05)
    for sx in(-1,1):
        v=[];f=[]
        for (r,z),(r2,z2) in zip(out,inn): v+= [(sx*r,0,z),(sx*r2,0,z2)]
        for i in range(len(out)-1): q=(2*i,2*i+1,2*i+3,2*i+2); f.append(q if sx>0 else q[::-1])
        mesh('gfc',v,f,gf.m,False,E)
    # фольга и пробка в разрезе
    fm=N('foil'); fm.set(col=(.80,.55,.20),metal=1.,rough=.28); fm.bump(fm.noise(9,5,.6),.5,.03)
    fp=crv([(rad(2.45)+.012,2.45),(rad(2.62)+.012,2.62),(.19,2.82),(.185,2.95),(.205,3.02),(.205,3.09),(.19,3.14),(.215,3.22),(.222,3.32),(.205,3.42),(.13,3.475),(0,3.485)],5); lathe('fh',[(max(0,r),z) for r,z in fp],64,fm.m,0,180,E)
    ck=N('cork'); ck.set(col=ck.ramp(ck.noise(16,5,.7),[(.35,(.30,.17,.08)),(.62,(.62,.42,.24))]),rough=.75); ck.bump(ck.noise(22,4,.7),.4,.03)
    cp=[(0,2.72),(.088,2.72),(.092,2.80),(.10,3.05),(.15,3.12),(.195,3.20),(.20,3.36),(.15,3.44),(0,3.455)]; CK=empty('CK',(0,0,0),E); lathe('ch',cp,48,ck.m,0,180,CK); facemesh('chf',cp[1:-1],ck.m,-.002,10,CK)
    # жидкость/лёд
    lm=N('lq'); at=lm.n('ShaderNodeAttribute'); at.attribute_name='d'; d=at.outputs['Fac']
    V=lm.n('ShaderNodeValue'); V.outputs[0].default_value=0
    tx=frosttex(lm,1.5,'BOX',1); nz=tx[0]; fine=tx[2]
    front=lm.math('MULTIPLY',V.outputs[0],lm.math('ADD',.45,lm.math('MULTIPLY',nz,1.1)))
    ed=lm.math('MULTIPLY',lm.math('SUBTRACT',front,d),26.,clamp=True)
    rim=lm.math('SUBTRACT',1.,lm.math('ABSOLUTE',lm.math('SUBTRACT',lm.math('MULTIPLY',lm.math('SUBTRACT',front,d),14.),.5)),clamp=True)
    lm.set(col=(.42,.20,.02),rough=.05,coat=1.,coatr=.02,em=lm.ramp(lm.n('ShaderNodeSeparateXYZ').outputs[2],[(0,(.55,.17,.01)),(.55,(.95,.45,.05)),(1,(1.,.72,.22))]),ems=.62)
    sx=[q for q in lm.t.nodes if q.bl_idname=='ShaderNodeSeparateXYZ'][0]; lm.l(lm.n('ShaderNodeTexCoord').outputs['Generated'],sx.inputs[0])
    ic=lm.n('ShaderNodeBsdfPrincipled'); lm.l(lm.ramp(fine,[(.10,(.10,.30,.52)),(.55,(.36,.64,.84)),(.95,(.90,.98,1))]),ic.inputs['Base Color']); ic.inputs['Roughness'].default_value=.22; ic.inputs['Coat Weight'].default_value=.8; ic.inputs['Coat Roughness'].default_value=.08
    ic.inputs['Emission Color'].default_value=(.45,.78,1,1); lm.l(lm.math('ADD',lm.math('MULTIPLY',fine,.16),lm.math('MULTIPLY',rim,1.1)),ic.inputs['Emission Strength'])
    b=lm.n('ShaderNodeBump'); b.inputs['Strength'].default_value=.55; b.inputs['Distance'].default_value=.03; lm.l(fine,b.inputs['Height']); lm.l(b.outputs[0],ic.inputs['Normal'])
    mx=lm.n('ShaderNodeMixShader'); lm.l(ed,mx.inputs[0]); lm.l(lm.b.outputs[0],mx.inputs[1]); lm.l(ic.outputs[0],mx.inputs[2]); lm.l(mx.outputs[0],lm.o.inputs[0])
    L0,L1=2.44,2.715; zs=np.concatenate([np.linspace(.0,1,150)]); ir=np.array([q[0] for q in inn][24:]); iz=np.array([q[1] for q in inn][24:]); zb=.085; br_=np.array([q[0] for q in inn][:25]); bz=np.array([q[1] for q in inn][:25])
    def rows(top): return [(float(np.interp(max(z,.22),iz,ir))-.001,z) for z in zb+(top-zb)*zs]
    LQ=facemesh('lqf',rows(L0),lm.m,-.004,56,E)
    def setlevel(top):
        rr=rows(top); nx=56; v=np.empty((len(rr)*(nx+1),3),np.float32); dd=np.empty(len(v),np.float32); k=0; uu=np.linspace(-1,1,nx+1)
        for r,z in rr: bt=np.interp(abs(uu*r),br_,bz)+.003; v[k:k+nx+1]=np.stack([uu*r,np.full(nx+1,-.004),np.maximum(z,bt)],1); dd[k:k+nx+1]=np.minimum(r*(1-abs(uu)),np.maximum(z-bt,0)+.004); k+=nx+1
        LQ.data.vertices.foreach_set('co',v.ravel()); LQ.data.attributes['d'].data.foreach_set('value',dd); LQ.data.update()
    # пузырьки поднимаются
    bm_=N('bub'); bm_.set(col=(1,.88,.55),rough=.05,coat=1,em=(1,.75,.3),ems=.5); b0=sphere('bub',.5,(0,0,-60),bm_.m,2); rg=np.random.default_rng(3); BB=[]
    for k in range(130): BB.append((inst(b0,(0,0,-60),(0,0,0),rg.uniform(.016,.045),E),rg.uniform(-1,1),rg.random(),rg.uniform(.10,.26)))
    n=track([b[0] for b in BB])
    kids=list(CK.children); n=track(kids,n)
    # черта исходного уровня и подпись
    wm=emis('wm',(1,1,1),1.6); dash=[box('ds',(.085,.012,.014),(.36+k*.135,-.02,L0),wm,0,parent=E) for k in range(5)]
    tm=pbr('tm',(.90,.95,1),.25,coat=.6,em=(.6,.85,1),ems=.35); T9=text('t9','+9%',.32,(.66,-.05,L0+.19),(R(90),0,0),tm,.03,.006,FN,E); 
    track([T9],n); rg_=emis('rd',(1,.10,.04),0); ring=lathe('rg',[(.093,2.71),(.12,2.70),(.12,2.735),(.093,2.735)],40,rg_,0,180,E); gl=point((0,-.35,3.25),0,(1,.16,.06),.12); gl.parent=E
    area((-3.2,-4,5.5),(0,0,2),2.2,260,(.78,.88,1)); area((3.4,-1.6,3.5),(0,0,2),1.2,150,(1,.68,.38),3); area((0,3.2,6.5),(0,0,2),3,330,(.40,.62,1)); world((.10,.14,.22),.35)
    def ap(t):
        g=.47*smooth(t,.15,3.4)**1.15+.10*smooth(t,3.2,5.1); V.outputs[0].default_value=g
        lv=L0+(L1-L0)*smooth(t,2.1,5.25); setlevel(lv)
        for o,u,ph,sp in BB:
            z=zb+.1+((ph+t*sp)%1.)*(lv-zb-.14); r=float(np.interp(z,iz,ir)); room=r-g*.95; x=u*max(0,room-.03); z=max(z,float(np.interp(abs(x),br_,bz))+.05)
            vis=room>.05 and t<3.3; o.location=(x+.012*math.sin(t*5+ph*20),-.02,z) if vis else (0,0,-60)
        for i,q in enumerate(dash): q.hide_render=t<2.2+.05*i
        k=smooth(t,3.0,3.35); T9.scale=(max(.001,k*(1+.18*math.sin(k*math.pi))),)*3; T9.location.z=L0+.10+.16*smooth(t,3.0,5.2)
        p=smooth(t,5.15,5.4); w=p*(.7+.3*math.sin((t-5.2)*22)); rg_.node_tree.nodes[[n_.name for n_ in rg_.node_tree.nodes if n_.type=='EMISSION'][0]].inputs[1].default_value=14*w; gl.data.energy=5*w; CK.location=(.006*p*math.sin(t*90),0,.02*p)
        c=smooth(t,1.6,4.6); aim(cam,(lerp(-.75,.35,smooth(t,0,6.4)),lerp(-6.6,-3.9,c),lerp(2.75,3.45,c)),(lerp(0,.22,c),0,lerp(2.25,2.95,c)),0,46,None,1.8)
        cam.data.dof.focus_distance=(Vector(cam.location)-Vector((0,0,2.6))).length
    shot('s6',6.4,ap,4,pct=PC if prev else 100,samples=SP,prev=prev)
if which=='s7':
    studio((.05,.05,.055)); gd=pbr('pd',(.07,.08,.10),.3,coat=.5); lathe('pod',[(0,0),(1.25,0),(1.3,.05),(1.3,.38),(1.25,.43),(0,.43)],96,gd,loc=(-1.75,0,0))
    B=bottle((-1.75,0,.43),(0,0,R(4)),opaque=True); frost(B,.30)
    # колесо
    W=empty('wheel',(2.0,.6,3.25)); rb=N('rub'); rb.set(col=(.018,.018,.02),rough=.62); rb.bump(rb.noise(30,3,.6),.2,.02); Rr=3.2; w=1.15
    pr=crv([(1.98,-.62),(2.10,-.80),(2.45,-.98),(2.85,-1.0),(3.08,-.92),(3.17,-.72),(3.2,-.35),(3.205,0),(3.2,.35),(3.17,.72),(3.08,.92),(2.85,1.0),(2.45,.98),(2.10,.80),(1.98,.62)],4)
    P=[]
    ty=lathe('tyre',[(r,z) for r,z in pr],160,rb.m,parent=W); ty.rotation_euler=(R(90),0,0)
    tb=[]; bk=box('trd',(.20,.40,.09),(0,0,-90),rb.m,.02,2)
    for k in range(76):
        a=2*math.pi*k/76
        for q,(yy,sk) in enumerate(((-.70,.35),(-.24,-.3),(.24,.3),(.70,-.35))):
            aa=a+(q%2)*math.pi/76; o=inst(bk,((Rr+.015)*math.cos(aa),yy,(Rr+.015)*math.sin(aa)),(0,-aa+math.pi/2,sk),1,W)
    al=pbr('alu',(.72,.73,.75),.22,1); dk=pbr('dk',(.05,.05,.055),.35,.6)
    rm=lathe('rimw',crv([(2.02,-.66),(2.08,-.74),(2.02,-.80),(1.92,-.72),(1.86,-.4),(1.80,.3),(1.86,.6),(2.05,.66)],5),128,al,parent=W); rm.rotation_euler=(R(90),0,0)
    dsk=lathe('dsk',[(0,.15),(1.25,.15),(1.25,.05),(0,.05)],80,pbr('dskm',(.45,.45,.47),.3,1),parent=W); dsk.rotation_euler=(R(90),0,0)
    for k in range(5):
        a=2*math.pi*k/5+math.pi/2
        for dd in(-.13,.13):
            v=[];n_=14
            pts=[((.35+1.58*q)*math.cos(a+dd*(.4+1.1*q)),-.60-.10*math.sin(q*3.1),(.35+1.58*q)*math.sin(a+dd*(.4+1.1*q))) for q in np.linspace(0,1,n_)]; tube('sp',pts,.115,al,W,3)
    h=lathe('hub',[(0,.80),(.22,.79),(.30,.72),(.52,.66),(.58,.4),(.58,0)],48,al,parent=W); h.rotation_euler=(R(90),0,0); 
    for k in range(5): a=2*math.pi*k/5+.3; q=lathe('nut',[(0,.74),(.05,.73),(.06,.6)],6,dk,parent=W,smooth=False,loc=(.40*math.cos(a),0,.40*math.sin(a))); q.rotation_euler=(R(90),0,0)
    tm=pbr('tm',(.92,.93,.95),.22,coat=.6); td=pbr('td',(.98,.62,.22),.22,coat=.6,em=(1,.5,.12),ems=.25)
    T1=empty('T1',(-1.75,-1.75,.02)); text('a','6',1.05,(-.28,0,.42),(R(90),0,0),td,.10,.02,FN,T1); text('b','атм',.42,(.42,0,.24),(R(90),0,0),td,.06,.012,FN,T1)
    T2=empty('T2',(1.75,-1.75,.02)); text('a','2,2',1.05,(-.38,0,.42),(R(90),0,0),tm,.10,.02,FN,T2); text('b','атм',.42,(.72,0,.24),(R(90),0,0),tm,.06,.012,FN,T2)
    # газ внутри: рой пузырьков вокруг этикетки не нужен, пар от холода
    area((-5,-6,8),(0,0,2),3,900,(.86,.92,1)); area((6,-3,6),(1,0,2.5),2,620,(1,.72,.42),4); area((0,5,9),(0,0,3),5,900,(.45,.65,1)); world((.12,.14,.18),.4)
    wk=[c for c in W.children]; n=track([o for o in wk]); n=track(list(T1.children)+list(T2.children),n); track([B.glass,B.foil,B.label]+[c for c in B.e.children if c.name.startswith('band')],n)
    def pop(e,t,t0): k=smooth(t,t0,t0+.28); e.scale=(max(.001,k*(1+.22*math.sin(k*math.pi))),)*3
    def ap(t):
        # 1.6 «давление», 2.55 «почти в три раза», 3.85 «колесе»
        pop(T1,t,1.75); pop(T2,t,4.0)
        x=lerp(11.5,2.0,1-(1-max(0,min(1,(t-1.9)/1.55)))**2.6); W.location=(x,.6,3.24+.06); W.rotation_euler=(0,-(x-2.0)/3.25*-1,0)
        jig=math.exp(-max(0,t-.55)*6)*math.sin(max(0,t-.55)*60)*.012 if t>.55 else 0; B.e.location=(-1.75+jig,0,.43)
        k=smooth(t,1.5,3.5); c=smooth(t,0,4.85); aim(cam,(lerp(-2.3,.35,k)+.25*c,lerp(-6.2,-18.2,k)+.6*c,lerp(2.9,4.3,k)),(lerp(-1.75,.95,k),0,lerp(2.15,2.7,k)),0,46,None,lerp(1.4,2.8,k))
        cam.data.dof.focus_distance=(Vector(cam.location)-Vector((-1.4,-.5,1.8))).length
    shot('s7',4.9,ap,5,pct=PC if prev else 100,samples=SP,prev=prev)
