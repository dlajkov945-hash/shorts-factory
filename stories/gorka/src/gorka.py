from city import *
import city
FPS=30
HS=[3,6,12,25,50,100,200,400,800,1600]
HOLD=[.75,.35,.35,.4,.75,.9,1.0,1.2,1.5,2.5]
RIDE=[1.1,1.25,1.5,1.8,2.1,2.5,3.0,3.6,4.6,6.6]
YE=11.5   # здесь врезаемся в сугроб
def noise1(t,seed): return sum(math.sin(t*f*2*math.pi+seed*p)*a for f,p,a in ((1.3,1.7,.5),(2.9,3.1,.3),(5.7,5.3,.2)))
class Track:
    def __init__(s,H):
        th=R(36 if H<=6 else 41 if H<=25 else 46 if H<=100 else 50); z0=.42; h=H-z0; r=min(h*.62/(1-math.cos(th)),170 if H>200 else 60); r2=min(h*.14/(1-math.cos(th)),7)
        p=[]; step=lambda l:max(4,int(l/ (.25 if H<60 else 1.)))
        y=0;z=z0
        # снизу вверх
        n=step(r*th); arc=[(-r*math.sin(a),z0+r*(1-math.cos(a))) for a in np.linspace(0,th,n)]
        y1,z1=arc[-1]; top=H; zs=top-r2*(1-math.cos(th)); ys=y1-(zs-z1)/math.tan(th); n=step(math.hypot(ys-y1,zs-z1)); ln=[(y1+(ys-y1)*t,z1+(zs-z1)*t) for t in np.linspace(0,1,n)][1:]
        cy=ys-r2*math.sin(th); n=max(6,step(r2*th)); a2=[(ys-(r2*math.sin(th)-r2*math.sin(a)),top-r2*(1-math.cos(a))) for a in np.linspace(th,0,n)][1:]
        plat=[(cy-t,top) for t in np.linspace(0,2.2,5)][1:]
        run=[(YE+3.5-t,z0-.1*max(0,(YE+3.5-t-6))/9) for t in np.linspace(0,YE+3.5,16)][:-1]
        q=np.array((run+arc+ln+a2+plat)[::-1]); s.p=q; d=np.hypot(*np.diff(q,axis=0).T); keep=np.r_[True,d>1e-6]; s.p=q[keep]; s.s=np.r_[0,np.cumsum(np.hypot(*np.diff(s.p,axis=0).T))]; s.L=s.s[-1]; s.th=th; s.H=H; s.y0=cy
        s.start=.95; s.end=float(np.interp(YE,s.p[:,0],s.s))
    def at(s,d):
        y=np.interp(d,s.s,s.p[:,0]); z=np.interp(d,s.s,s.p[:,1]); e=.6; a=(np.interp(d-e,s.s,s.p[:,0]),np.interp(d-e,s.s,s.p[:,1])); b=(np.interp(d+e,s.s,s.p[:,0]),np.interp(d+e,s.s,s.p[:,1])); T=Vector((0,b[0]-a[0],b[1]-a[1])).normalized(); return Vector((0,y,z)),T,Vector((0,-T.z,T.y))
def slide(tr):
    ice=N('ice'); v=ice.co('Object',(9,.35,.35)); a=ice.noise(2.2,6,.65,v); c=ice.noise(.55,4,.6,ice.co('Object')); f=ice.math('ADD',ice.math('MULTIPLY',a,.55),ice.math('MULTIPLY',c,.45)); ice.set(col=ice.ramp(f,[(.34,(.33,.50,.66)),(.5,(.58,.74,.86)),(.66,(.90,.94,.98))]),rough=ice.ramp(f,[(.4,.07),(.64,.5)]),spec=.6,coat=.3,coatr=.05); ice.bump(a,.25,.02)
    wd=wood('doska',(.50,.33,.19),(.27,.15,.075),.9,.6,1); W=[wd,city.M['red'],city.M['blue'],city.M['yel'],city.M['grn'],city.M['snow'],city.M['iron'],pbr('kanat',(.5,.45,.35),.9)]
    n=len(tr.s); hw=.86; cols=[-hw,-.6,-.3,0,.3,.6,hw]; hh=[.16,.05,.01,0,.01,.05,.16]; v=[];f=[]
    F=[tr.at(x) for x in tr.s]
    for P_,T,U in F:
        for x,h in zip(cols,hh): v.append(tuple(P_+Vector((x,0,0))+U*h))
    for i in range(n-1):
        for k in range(6): a=i*7+k; f.append((a,a+7,a+8,a+1))
    mesh('led',v,f,ice.m,True)
    b=MB(); H=tr.H; pl=2.0; k=0; x=0.
    def bar(d0,d1,x0,x1,u0,u1,m,skip=''):
        A,B=tr.at(d0),tr.at(d1); g=.0
        q=[]
        for (P_,T,U) in (A,B):
            for (xx,uu) in ((x0,u0),(x1,u0),(x1,u1),(x0,u1)): q.append(tuple(P_+Vector((xx,0,0))+U*uu))
        for idx in ((0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)): b.quad(*[q[i] for i in idx],m)
    end=float(np.interp(8,tr.p[:,0],tr.s)); rr=random.Random(5)
    while x<end-.4:
        d=min(pl,end-x)
        for s in (-1,1):
            c=(1+(k//1)%4) if k%2==0 else 0
            x0,x1=sorted((s*hw,s*(hw+.055))); j=rr.uniform(-.015,.015)
            bar(x+.02,x+d-.02,x0,x1,-.10,.24,0); bar(x+.02,x+d-.02,x0,x1,.26,.52+j,c); bar(x+.02,x+d-.02,x0-.02,x1+.02,.525+j,.575+j,5)
        if d==pl and H<=100 or k%2==0: 
            for s in (-1,1): bar(x-.05,x+.05,*sorted((s*(hw+.06),s*(hw+.16))),-.25,.62,0)
        bar(x+.9,x+1.05,-hw-.25,hw+.25,-.30,-.14,0)
        x+=pl;k+=1
    # флажки вдоль бортов
    gap=5. if H<=200 else 7.; x=1.2; prev=None; m=0
    while x<end:
        P_,T,U=tr.at(x); tops=[]
        for s in (-1,1):
            q=P_+Vector((s*(hw+.2),0,0)); b.box(q.x-.03,q.y-.03,q.z-.2,q.x+.03,q.y+.03,q.z+2.1,0); tops.append(q+Vector((0,0,2.05)))
        if prev:
            for a,c in zip(prev,tops):
                nn=9
                for i in range(nn):
                    t0=(i+.1)/nn;t1=(i+.9)/nn; sg=lambda t:a.lerp(c,t)-Vector((0,0,.5*4*t*(1-t))); p0,p1=sg(t0),sg(t1); b.quad(tuple(p0),tuple(p1),tuple((p0+p1)/2-Vector((rr.uniform(-.06,.06),0,.30))),tuple((p0+p1)/2-Vector((0,0,.30))),1+(m%4)); m+=1
                    b.quad(tuple(sg(i/nn)),tuple(sg((i+1)/nn)),tuple(sg((i+1)/nn)+Vector((0,0,.02))),tuple(sg(i/nn)+Vector((0,0,.02))),7)
        prev=tops; x+=gap
    # опоры
    sp=max(4.,min(40.,tr.L/36)); x=.3
    while x<end:
        P_,T,U=tr.at(x)
        if P_.z>1.2:
            w=.10 if H<=25 else .22 if H<=200 else .6; sx=hw+.05 if H<=25 else 1.6+P_.z*.012; mt=0 if H<=25 else 6
            for s in (-1,1): b.box(s*sx-w/2,P_.y-w/2,0,s*sx+w/2,P_.y+w/2,P_.z-.2,mt)
            zz=2.
            while zz<P_.z-1: b.box(-sx,P_.y-w/3,zz,sx,P_.y+w/3,zz+w*.7,mt); zz+=max(3.,P_.z/14)
        x+=sp
    b.build('borta',W)
    return tr
def sweep(name,pts,rad,mat,n=28,sub=1,fold=0,quilt=0,seed=0,parent=None,sq=1.):
    P=crv(pts,10); rr=np.interp(np.linspace(0,1,len(P)),np.linspace(0,1,len(rad)),rad); v=[];f=[]; rg=np.random.default_rng(seed); ph=rg.uniform(0,6.3,6)
    up=Vector((1,0,0)); L=0
    for i,p in enumerate(P):
        a=Vector(P[max(0,i-1)]);c=Vector(P[min(len(P)-1,i+1)]); T=(c-a).normalized(); x=(up-T*up.dot(T)).normalized(); y=T.cross(x); L+=(Vector(p)-Vector(P[i-1])).length if i else 0
        for k in range(n):
            t=2*math.pi*k/n; r=rr[i]
            if fold: r*=1+fold*(math.sin(L*46+2.2*math.sin(t+ph[0])+ph[1])*.5+math.sin(L*23+3*math.sin(t*2+ph[2]))*.6)*(.5+.5*math.sin(t+ph[3]))
            if quilt: r*=1+quilt*(abs(math.sin(L*math.pi/.085))**.6-.5)
            v.append(tuple(Vector(p)+x*math.cos(t)*r+y*math.sin(t)*r*sq))
    for i in range(len(P)-1):
        for k in range(n): f.append((i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k))
    f.append(tuple(range(n))[::-1]); f.append(tuple(range((len(P)-1)*n,len(P)*n))); o=mesh(name,v,f,mat,True,parent)
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
    if sub: m=o.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=sub
    return o
def blob(name,balls,mat,res=.012,parent=None):
    "мягкая форма из шаров и капсул, превращённая в сетку"
    mb=bpy.data.metaballs.new(name); mb.resolution=res; mb.render_resolution=res; mb.threshold=.35; o=bpy.data.objects.new(name,mb); bpy.context.scene.collection.objects.link(o)
    for (x,y,z),r,sc in balls:
        e=mb.elements.new(); e.co=(x,y,z); e.type='ELLIPSOID'; e.radius=r*1.55; e.size_x,e.size_y,e.size_z=sc
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); q=bpy.data.objects.new(name,me); return link(q,mat,True,parent)
def fuzz(o,mat_i,n,l,r=.00035,seed=1,rnd=.6):
    p=o.modifiers.new('h','PARTICLE_SYSTEM').particle_system; s=p.settings; s.type='HAIR'; s.count=n; s.hair_length=l; s.hair_step=3; s.render_step=3; s.root_radius=r*1000/1000; s.tip_radius=r*.3; s.radius_scale=1.; s.brownian_factor=rnd*l*.6; s.material=mat_i; s.use_advanced_hair=True; p.seed=seed; return p
def rider(rig):
    "ноги в валенках, варежки, ватрушка; оси: X вправо, Y вперёд, Z от горки"
    tb=N('tent'); g=tb.n('ShaderNodeTexCoord'); sx=tb.n('ShaderNodeSeparateXYZ'); tb.l(g.outputs['Object'],sx.inputs[0]); an=tb.math('ARCTAN2',sx.outputs[0],sx.outputs[1]); u=tb.math('FRACT',tb.math('MULTIPLY',tb.math('ADD',an,math.pi),8/(2*math.pi)))
    c=tb.ramp(u,[(0,(.50,.025,.02)),(.5,(.035,.06,.20))],'CONSTANT'); tb.set(col=c,rough=.5); nz=tb.noise(5,5,.6,tb.co('Object')); tb.bump(nz,.35,.05)
    n=72;m=24;Rr=.47;r=.225; v=[];f=[]
    for i in range(n):
        a=2*math.pi*i/n
        for k in range(m):
            t=2*math.pi*k/m; rr=r*(1+.018*abs(math.sin(a*8/2+.0))**.3*-1+.012*math.sin(a*24)*max(0,math.sin(t))); x=(Rr+rr*math.cos(t)); v.append((x*math.sin(a),x*math.cos(a)*1.06,.20+rr*math.sin(t)*.86))
    for i in range(n):
        for k in range(m): f.append((i*m+k,i*m+(k+1)%m,((i+1)%n)*m+(k+1)%m,((i+1)%n)*m+k))
    t=mesh('tube',v,f,tb.m,True,rig); mm=t.modifiers.new('s','SUBSURF'); mm.levels=mm.render_levels=1
    web=pbr('web',(.02,.02,.025),.75,bump=(160,.3)); pants=N('pants'); pn=pants.noise(260,2,.5,pants.co('Object',(1,1,1))); pants.set(col=(.020,.030,.062),rough=.66,sheen=.2); pants.bump(pn,.12,.002); red=pbr('kant',(.75,.10,.03),.6)
    felt=N('felt'); n1=felt.noise(38,7,.72,felt.co('Object')); felt.set(col=felt.ramp(n1,[(.3,(.15,.14,.135)),(.7,(.30,.285,.27))]),rough=.95,sheen=.5); felt.bump(n1,.5,.006)
    gal=pbr('galosha',(.012,.012,.014),.16,spec=.7); jac=N('jac'); jn=jac.noise(11,5,.65,jac.co('Object')); jac.set(col=(.07,.075,.04),rough=.55,sheen=.15); jac.bump(jn,.3,.01)
    # вязка
    kn=N('knit'); tc=kn.n('ShaderNodeTexCoord'); sp=kn.n('ShaderNodeSeparateXYZ'); kn.l(tc.outputs['Object'],sp.inputs[0]); S=125.
    xx=kn.math('MULTIPLY',kn.math('ADD',sp.outputs[0],kn.math('MULTIPLY',sp.outputs[2],.55)),S); fx=kn.math('ABSOLUTE',kn.math('SUBTRACT',kn.math('FRACT',xx),.5)); yy=kn.math('ADD',kn.math('MULTIPLY',sp.outputs[1],S*.95),kn.math('MULTIPLY',fx,1.3)); st=kn.math('ABSOLUTE',kn.math('SUBTRACT',kn.math('FRACT',yy),.5))
    hgt=kn.math('SUBTRACT',kn.math('SUBTRACT',1,kn.math('MULTIPLY',st,1.5)),kn.math('MULTIPLY',kn.math('POWER',kn.math('MULTIPLY',fx,2),6),.6)); row=kn.math('FLOOR',yy); col=kn.math('FLOOR',xx)
    rb=kn.math('MODULO',kn.math('ADD',row,400),14); chk=kn.math('MODULO',kn.math('ADD',kn.math('ADD',row,col),800),4); pat=kn.math('MAXIMUM',kn.math('LESS_THAN',rb,1.5),kn.math('MULTIPLY',kn.math('LESS_THAN',kn.math('ABSOLUTE',kn.math('SUBTRACT',rb,7)),2.5),kn.math('LESS_THAN',chk,1.5)))
    mixc=kn.ramp(pat,[(.49,(.55,.022,.022)),(.51,(.80,.77,.70))],'CONSTANT'); dk=kn.ramp(hgt,[(.15,(.35,.35,.35)),(.75,(1,1,1))]); mxx=kn.n('ShaderNodeMix'); mxx.data_type='RGBA'; mxx.blend_type='MULTIPLY'; mxx.inputs[0].default_value=.85; kn.l(mixc,mxx.inputs[6]); kn.l(dk,mxx.inputs[7]); kn.set(col=mxx.outputs[2],rough=.95,sheen=.6); kn.bump(hgt,.9,.004)
    hr=pbr('puh',(.62,.10,.09),.9); hf=pbr('puhf',(.34,.32,.30),.95)
    legs=[]
    for s in (-1,1):
        e=empty('leg%d'%s,(0,0,0),rig); legs.append(e)
        sweep('bryuk',[(s*.13,-.22,.40),(s*.185,.06,.50),(s*.20,.30,.555),(s*.195,.47,.52),(s*.19,.62,.445),(s*.185,.74,.385)],[.112,.108,.100,.094,.098,.112],pants.m,48,1,.06,0,3+s,e); q=[x for x in bpy.data.objects if x.name.startswith('bryuk')][-1]; dd=q.modifiers.new('d','DISPLACE'); tx=bpy.data.textures.new('sk%d'%s,'STUCCI'); tx.noise_scale=.085; tx.turbulence=12; dd.texture=tx; dd.strength=.034; dd.mid_level=.5
        sweep('kant',[(s*.185+s*.108,.10,.52),(s*.20+s*.098,.30,.565),(s*.195+s*.092,.47,.53),(s*.19+s*.088,.64,.445)],[.006]*3,red,8,1,parent=e)
        # валенок: голенище вдоль голени, стопа вверх
        bl=[]; A=Vector((s*.19,.66,.43)); B=Vector((s*.185,1.02,.275)); 
        for k in range(9): q=A.lerp(B,k/8); bl.append((tuple(q),.088,(1,1,1)))
        d=(B-A).normalized(); up=Vector((0,-d.z,d.y)); 
        for k,rr in zip(range(8),(.088,.090,.088,.085,.082,.080,.076,.066)): q=B+d*.022+up*(k/7*.215-.025); bl.append((tuple(q),rr,(1,1,1)))
        v_=blob('val',bl,felt.m,.014,e); 
        gb=[]
        for k,rr in zip(range(8),(.086,.090,.088,.085,.084,.083,.079,.068)): q=B+d*.050+up*(k/7*.222-.03); gb.append((tuple(q),rr,(1,1,1)))
        gl=blob('gal',gb,gal,.014,e); v_.data.materials.append(hf); fuzz(v_,2,5200,.006,.00045,3+s)
        # снег на валенке
    arms=[]
    for s in (-1,1):
        e=empty('arm%d'%s,(0,0,0),rig); arms.append(e); hx,hy,hz=s*.315,.345,.475
        sweep('rukav',[(s*.43,-.34,.86),(s*.50,-.10,.66),(s*.47,.09,.575),(s*.385,.235,.525)],[.095,.088,.080,.074],jac.m,32,1,.02,.16,5+s,e)
        bb=[]; 
        for k in range(8):
            a=k/7; bb.append(((hx+s*.055*(1-a)-s*.0*a,hy-.115+.15*a,hz+.03+.028*math.sin(a*3.1)-.035*a*a),.050+.012*math.sin(a*3),(1.12,1,.80)))
        for k in range(4): a=k/3; bb.append(((hx-s*.055+s*.004*a,hy-.045+.075*a,hz+.018-.02*a),.030-.004*a,(1,1,1)))
        for k in range(4): a=k/3; bb.append(((hx-s*.005,hy+.045+.012*a,hz+.005-.055*a),.046,(1.15,.9,1)))
        mt=blob('var',bb,kn.m,.009,e); mt.data.materials.append(hr); fuzz(mt,2,4200,.007,.00028,9+s)
        cf=sweep('manzh',[(s*.415,.175,.538),(s*.385,.225,.525),(s*.365,.262,.515)],[.066,.071,.066],kn.m,32,1,.03,0,7+s,e); 
        # ручка ватрушки
        tube('ruchka',[(s*.345,.24,.37),(s*.33,.27,.43),(s*.318,.35,.455),(s*.305,.43,.43),(s*.30,.47,.37)],.016,web,rig,4)
    if 0: sweep('zhivot',[(0,-.50,.42),(0,-.30,.50),(0,-.14,.58)],[.16,.185,.15],jac.m,32,1,.02,.05,2,rig,1.)
    return legs,arms
def yard(extra):
    M=city.M; rng=random.Random(8)
    # утоптанный снег с буграми
    n=150; X=np.linspace(-62,62,n); Y=np.linspace(-60,64,n); xx,yy=np.meshgrid(X,Y); g=np.random.default_rng(3); import cv2
    nz=sum(cv2.resize(g.normal(0,1,(k,k)).astype(np.float32),(n,n),interpolation=cv2.INTER_CUBIC)*a for k,a in ((9,.10),(24,.07),(60,.035)))
    z=.16+nz; z-=.13*np.exp(-((xx+.02*yy)/3.2)**2)*(yy>6); sg=1.25*np.exp(-((xx/2.9)**2+((yy-16.2)/3.0)**2)**1.3); z=z+sg*(1+.25*nz/.1*.1); z*=np.clip((62-np.abs(xx))/6,0,1)*np.clip((62-np.abs(yy))/6,0,1); z=np.maximum(z,0)+.035
    v=np.stack([xx,yy,z],2).reshape(-1,3); f=[(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j) for i in range(n-1) for j in range(n-1)]; o=mesh('dvor',v,f,snowmat('snowy',1.,(.84,.87,.93)),True); md=o.modifiers.new('s','SUBSURF'); md.levels=md.render_levels=1
    zf=lambda x,y:float(z[int(np.argmin(abs(Y-y))),int(np.argmin(abs(X-x)))])
    # снеговик
    sm=snowmat('snowm',2.2,(.90,.92,.96)); hd=empty('sneg',(1.55,15.2,zf(1.55,15.2)-.1)); 
    for r,h in ((.62,.5),(.44,1.35),(.30,1.98)): 
        q=sphere('ball',r,(0,0,h),sm,4,(1,1,.93),hd); q.modifiers.new('d','DISPLACE'); t=bpy.data.textures.new('c%f'%r,'CLOUDS'); t.noise_scale=.22; q.modifiers['d'].texture=t; q.modifiers['d'].strength=.07
    car_=pbr('morkov',(.82,.24,.03),.55,bump=(30,.3)); k=lathe('nos',[(.0,-.02),(.045,0),(.036,.10),(.02,.22),(.0,.33)],16,car_,parent=hd,loc=(0,-.28,1.98)); k.rotation_euler=(R(92),0,0)
    coal=pbr('ugol',(.01,.01,.01),.5); 
    for x,z_ in ((-.1,2.09),(.1,2.09)): sphere('eye',.032,(x,-.262,z_),coal,2,parent=hd)
    for i in range(5): a=-.5+i*.25; sphere('rot',.018,(a*.28,-.272,1.865+.10*a*a),coal,2,parent=hd)
    for h in (1.2,1.42,1.6): sphere('pug',.03,(0,-.43+(.05 if h>1.5 else 0),h),coal,2,parent=hd)
    lathe('vedro',[(.0,.30),(.17,.30),(.175,.28),(.235,0),(.245,-.01)],28,M['blue'],parent=hd,loc=(.02,.02,2.20)).rotation_euler=(R(-6),R(9),0)
    sc=sweep('sharf',[(.27*math.cos(a),.27*math.sin(a),1.73+.02*math.sin(3*a)) for a in np.linspace(0,6.28,14)],[.055,.055],M['red'],12,1,.05,parent=hd); sweep('sharf2',[(.12,-.28,1.72),(.17,-.43,1.55),(.16,-.45,1.28)],[.05,.045,.05],M['red'],12,1,.06,parent=hd,sq=.5)
    for s in (-1,1): tube('ruka',[(s*.36,0,1.45),(s*.75,-.1,1.7),(s*1.0,-.1,1.95)],.017,M['bark'],hd); tube('ruka2',[(s*.75,-.1,1.7),(s*.95,-.18,1.72)],.011,M['bark'],hd)
    # дворовая ёлка с гирляндой
    F=inst(extra['firs'],(-11.5,30,0),(0,0,1),1.25); F.hide_render=False; b=[]; cols=[emis('g%d'%i,c,34) for i,c in enumerate([(1,.55,.16),(1,.08,.05),(.12,.45,1),(.15,1,.3),(1,.75,.4)])]
    for i in range(170): t=i/170; a=i*.62; rr=13.75*.27*(1-t)**.85*.96+.1; sphere('l',.075,(-11.5+rr*math.cos(a),30+rr*math.sin(a),13.75*(.06+.9*t)),cols[i%5],1)
    st=emis('zv',(1,.5,.12),22); 
    for k in range(5): a=math.pi/2+k*2*math.pi/5; w=.16; p=Vector((-11.5,30,13.9)); c=Vector((math.cos(a),0,math.sin(a))); u=Vector((-math.sin(a),0,math.cos(a))); mesh('zv',[p+c*.85,p+u*w*1.6,p-c*.1+Vector((0,-.16,0)),p-u*w*1.6],[(0,1,2),(0,2,3)],st)
    # площадка: качели, лавки, песочница, фонари, домик
    def swing(x,y,r):
        e=empty('kach',(x,y,0)); e.rotation_euler=(0,0,r)
        for s in (-1,1): tube('k',[(s*1.5,-.9,0),(s*1.5,0,2.5),(s*1.5,.9,0)],.045,M['blue'],e)
        tube('k',[(-1.5,0,2.5),(1.5,0,2.5)],.045,M['yel'],e)
        for s in (-.28,.28): tube('k',[(s,0,2.5),(s,.25,.62)],.014,M['iron'],e)
        box('sid',(.7,.32,.05),(0,.25,.60),M['red'],.01,parent=e); box('sn',(.66,.28,.07),(0,.25,.66),M['snow'],.03,parent=e)
    swing(13,24,.35); swing(17.5,26,.35)
    def bench(x,y,r):
        e=empty('lav',(x,y,0)); e.rotation_euler=(0,0,r)
        for s in (-.7,.7): box('n',(.08,.4,.5),(s,0,.3),M['iron'],.01,parent=e)
        for k in range(3): box('d',(1.9,.11,.045),(0,-.14+k*.14,.57),M['yel'] if k%2 else M['grn'],.008,parent=e)
        for k in range(2): box('d',(1.9,.045,.11),(0,.24,.80+k*.17),M['grn'],.008,parent=e)
        box('s',(1.8,.42,.10),(0,0,.64),M['snow'],.045,parent=e)
    bench(-7.5,21,R(-60)); bench(8.5,20,R(50)); bench(-16,24,R(30))
    lamp=emis('lamp',(1,.62,.28),30)
    for x,y in ((-8,40),(9,43),(-26,18),(27,14),(20,46),(-24,50)):
        tube('st',[(x,y,0),(x,y,5.6),(x+.5,y-.3,6.1),(x+1.2,y-.6,6.15)],.055,M['iron']); sphere('lm',.17,(x+1.25,y-.62,6.05),lamp,2,(1.2,1,.55))
    for a in np.linspace(0,math.pi*2,9)[:-1]: pass
    dm=empty('dom',(-20,38,0)); box('d',(3,2.4,1.5),(0,0,.9),M['yel'],.02,parent=dm); 
    for s in (-1,1): box('kr',(3.4,1.75,.08),(0,s*.68,2.15),M['red'],.01,rot=(R(-s*42),0,0),parent=dm); box('krs',(3.3,1.65,.14),(0,s*.70,2.26),M['snow'],.05,rot=(R(-s*42),0,0),parent=dm)
    # низкий заборчик
    for x0 in range(-36,37,3):
        if abs(x0)<4: continue
        for k in range(2): tube('z',[(x0,58,.35+k*.35),(x0+2.9,58,.35+k*.35)],.025,M['grn'] if x0%2 else M['yel'],res=1)
        tube('z',[(x0,58,0),(x0,58,.8)],.03,M['iron'],res=1)
    return dict(snow=hd)
def clouds(tr,H):
    "два рваных слоя облаков: плотность из шума, подсветка со стороны солнца"
    if H<400: return
    for k,z in enumerate((585,622)):
        m=N('obl%d'%k); vec=m.co('Object'); off=m.n('ShaderNodeVectorMath'); off.operation='ADD'; off.inputs[1].default_value=(-42,24,0); m.l(vec,off.inputs[0])
        def dens(v):
            a=m.noise(.00105,3,.5,v,.3); c=m.noise(.0052,9,.62,v,.5); return m.math('ADD',m.math('MULTIPLY',a,.55),m.math('MULTIPLY',c,.45))
        d=dens(vec); d2=dens(off.outputs[0]); al=m.ramp(d,[(.485+.025*k,0),(.60+.02*k,1)]); al=m.math('MULTIPLY',al,.97)
        li=m.math('ADD',.86,m.math('MULTIPLY',m.math('SUBTRACT',d,d2),5.5)); col=m.ramp(li,[(.45,(.62,.70,.88)),(.86,(1.05,1.05,1.12)),(1.,(1.5,1.32,1.12))])
        e=m.n('ShaderNodeEmission'); m.l(col,e.inputs[0]); e.inputs[1].default_value=.92; tp=m.n('ShaderNodeBsdfTransparent'); x=m.n('ShaderNodeMixShader'); m.l(al,x.inputs[0]); m.l(tp.outputs[0],x.inputs[1]); m.l(e.outputs[0],x.inputs[2]); m.l(x.outputs[0],m.o.inputs[0])
        o=plane('sloy%d'%k,60000,60000,(0,0,z),(0,0,0),m.m); o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False
def scene(i,samples=12):
    H=HS[i]; s=reset(samples); s.cycles.transmission_bounces=2; s.cycles.transparent_max_bounces=10; s.cycles.max_bounces=4; s.cycles.glossy_bounces=2; s.cycles.adaptive_threshold=.08; s.cycles.adaptive_min_samples=4; s.cycles.use_light_tree=False; s.cycles.use_fast_gi=True; s.cycles.fast_gi_method='REPLACE'; s.cycles.ao_bounces_render=1; s.world.light_settings.distance=30; s.cycles.denoising_prefilter='FAST'; s.cycles.denoising_quality='BALANCED'; ex=city.build(); city.sky(17,-62,.21); tr=Track(H); slide(tr); yd=yard(ex); clouds(tr,H)
    rig=empty('rig'); rig.rotation_mode='QUATERNION'; legs,arms=rider(rig); finish(); cam=camera(18.5); cam.data.clip_end=40000; cam.rotation_mode='QUATERNION'; s.view_settings.exposure=.1
    return s,tr,rig,legs,arms,cam
def ride(i,tr,t):
    "позиция на горке и взгляд. t местное"
    H=HS[i]; h,T=HOLD[i],RIDE[i]; u=max(0,min(1.06,(t-h)/T)); pw=1.75 if H<100 else 1.6
    d0=tr.start; d=d0+(tr.end-d0)*(u**pw if u<=1 else 1+(u-1)*pw)
    v=(tr.end-d0)/T*pw*u**(pw-1) if u>0 else 0
    return d,v,u
def pose(i,tr,rig,legs,arms,cam,t):
    H=HS[i]; d,v,u=ride(i,tr,t); P_,T,U=tr.at(d); X=Vector((1,0,0)); sh=min(1,v/22); k=.006+.016*sh
    jz=noise1(t*2.1,1)*k*.9; jx=noise1(t*1.7,2)*k*1.3; P2=P_+U*(.012+abs(jz))+X*jx*.9
    M_=Matrix((X,T,U)).transposed().to_4x4(); M_.translation=P2; M_=M_@Matrix.Rotation(noise1(t*.9,4)*.02*(.3+sh),4,'Y')@Matrix.Rotation(noise1(t*.8,7)*.025*(.3+sh),4,'Z')
    rig.matrix_world=M_; rig.rotation_quaternion=M_.to_quaternion(); rig.location=M_.translation; rig.scale=(1,1,1)
    for s,e in zip((-1,1),legs): e.rotation_euler=(noise1(t*1.6,11+s)*.022*(.25+sh),0,noise1(t*1.1,15+s)*.02*(.3+sh)); 
    eye=M_@Vector((noise1(t*1.1,21)*.012,-.20,1.13+noise1(t*1.5,23)*.014*(.4+sh)))
    # взгляд: вдоль спуска, на вершине сначала вдаль, потом вниз
    la=tr.at(min(tr.L,d+6+v*.55))[0]; dirn=(la+Vector((0,0,.25))-eye).normalized(); base=-.05
    far=Vector((0,1,-.10)).normalized(); dn=Vector((0,math.cos(tr.th*.86),-math.sin(tr.th*.86)))
    h=HOLD[i]
    if t<h+.5:
        q=smooth(t/h,.18,.78) if H>=50 else smooth(t/h,.0,.6); top=far.slerp(dn,q) if H>=12 else far.slerp(dn,.55+.35*q); w=smooth(t,h+.05,h+.55); dirn=top.slerp(dirn,w)
    ang=base*(1-.0); ax=dirn.cross(Vector((0,0,1))).normalized(); dirn=Matrix.Rotation(ang*(.75 if t<h else 1),3,ax)@dirn
    lx=.10*math.sin(t*1.3+i)*(1 if t<h else .25); dirn=Matrix.Rotation(lx,3,'Z')@dirn
    q=dirn.to_track_quat('-Z','Y'); roll=noise1(t*.8,31)*.035*(.3+sh); cam.rotation_quaternion=q@Matrix.Rotation(roll,3,'Z').to_quaternion(); cam.location=eye; cam.data.lens=18.5-2.2*min(1,v/90)
    return P_.z,v

def final_scene(samples=8):
    "сидим в сугробе с морковкой, потом оборачиваемся на горку"
    s,tr,rig,legs,arms,cam=scene(9,samples); by=18.2; rig.location=(0,by,.42); rig.rotation_quaternion=(1,0,0,0)
    for o in list(bpy.data.objects):
        if o.name.startswith('tube') or o.name.startswith('ruchka'): o.hide_render=True
    sm=bpy.data.materials['snowm']; sn=[o for o in bpy.data.objects if o.name.startswith('sneg')][0]; rg=random.Random(4)
    for c in sn.children:
        z=c.location.z
        if c.name.startswith(('ball','ruka','pug','sharf','nos')): c.hide_render=not(c.name.startswith('ball') and z>1.9)
    sn.location=(.95,by+2.5,-1.33); sn.rotation_euler=(R(8),R(-24),R(14))
    for k in range(46):
        a=rg.uniform(-2.9,2.9); rr=rg.uniform(.55,2.4); q=sphere('kom',rg.uniform(.07,.30),(rr*math.sin(a),by+.45+rr*math.cos(a),rg.uniform(.22,.42)),sm,3,(1,1,rg.uniform(.6,.95)))
        d=q.modifiers.new('d','DISPLACE'); t=bpy.data.textures.new('km%d'%k,'CLOUDS'); t.noise_scale=.11; d.texture=t; d.strength=.10
    for x,y,z,r in ((-.2,.62,.60,.13),(.21,.50,.63,.11),(.18,.98,.52,.14),(-.19,.25,.60,.10),(0,.35,.38,.22),(0,.75,.32,.24)):
        q=sphere('kom',r,(x,by+y,z+.30),sm,4,(1.15,1.3,.62)); d=q.modifiers.new('d','DISPLACE'); t=bpy.data.textures.new('kn%f'%(x+y),'CLOUDS'); t.noise_scale=.08; d.texture=t; d.strength=.07
    mk=lathe('mork',[(.0,-.02),(.040,0),(.033,.09),(.019,.20),(.0,.30)],20,bpy.data.materials['morkov'],parent=arms[1],loc=(.20,.43,.50)); mk.rotation_euler=(R(18),R(-78),0)
    finish(); return s,tr,rig,legs,arms,cam,by
def final_pose(F,t):
    s,tr,rig,legs,arms,cam,by=F
    k=smooth(t,.15,.65)-smooth(t,1.25,1.65); pv=Vector((.43,-.34,.86)); m=Matrix.Translation(pv)@Matrix.Rotation(R(34*k),4,'X')@Matrix.Rotation(R(13*k),4,'Z')@Matrix.Rotation(R(3*math.sin(t*7)*k),4,'Y')@Matrix.Translation(-pv); arms[1].matrix_local=m; arms[0].rotation_euler=(R(-4),0,0)
    w=smooth(t,1.35,2.05); eye=Vector((0,by-.24,1.62+.02*math.sin(t*5))); a=Vector((.06,1,-.24+.05*math.sin(t*2))).normalized(); up_=smooth(t,1.7,3.1)
    yaw=math.pi*w; d=Vector((.06*(1-w)+math.sin(yaw)*.9,math.cos(yaw),-.24*(1-w)+w*(.18+.62*up_))).normalized(); cam.location=eye; cam.rotation_quaternion=d.to_track_quat('-Z','Y'); cam.data.lens=18.5
