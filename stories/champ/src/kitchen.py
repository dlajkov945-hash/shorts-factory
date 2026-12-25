from props import *
class Ki: pass
def garland(p0,p1,n,sag,mat,r=.09,wire=None):
    b=sphere('gbb',r,(0,0,-90),mat,2); pts=[]
    for k in range(n):
        u=k/(n-1); p=Vector(p0).lerp(Vector(p1),u); p.z-=sag*4*u*(1-u); pts.append(p); inst(b,p-Vector((0,0,r)))
    if wire: tube('wire',pts,.018,wire,res=1)
def jar(x,y,z,h,r,fill,lidm,glm):
    lathe('jar',[(max(0,a),b) for a,b in crv([(0,0),(r*.95,0),(r,.08),(r,h*.86),(r*.82,h*.95),(r*.82,h)],5)],40,glm,loc=(x,y,z)); lathe('jf',[(0,.05),(r*.93,.05),(r*.93,h*.66),(0,h*.68)],40,fill,loc=(x,y,z)); lathe('jl',[(0,h+.22),(r*.86,h+.22),(r*.88,h+.18),(r*.88,h-.02),(0,h-.02)],40,lidm,loc=(x,y,z))
def kitchen(tz=9.0):
    K=Ki(); K.tz=tz; D=3.4   # столешница y∈[-3.4,3.4], стена y=3.4
    top=wood('top',(.42,.22,.10),(.20,.09,.035),.55,.30,0); 
    for j in range(6): box('tp',(44,1.12,.55),(0,-2.85+j*1.14,tz-.275),top,.03)
    cab=pbr('cab',(.16,.25,.19),.42,coat=.2)
    for x in(-15,-9,-3,3,9,15): box('cb',(5.85,.4,8),(x,-3.0,tz-4.8),cab,.08); 
    # плитка-кабанчик
    tl=N('tile'); tl.set(col=(.78,.74,.66),rough=.12,coat=.7,coatr=.04); tl.bump(tl.noise(1.7,3,.5),.16,.05); t0=box('tile',(1.94,.16,.94),(0,0,-90),tl.m,.05,2)
    box('grout',(46,.2,16),(0,D+.18,tz+8),pbr('grout',(.42,.38,.33),.9),0)
    for j in range(14):
        for i in range(-10,11): inst(t0,(i*2+(j%2),D,tz+.5+j*1.0))
    # полка с банками
    sh=wood('shf',(.36,.19,.09),(.17,.08,.03),.7,.35,0); box('shelf',(17,2.0,.35),(2,D-1.05,tz+7.2),sh,.05)
    gl=glass('jg',(1,1,1),0,1.4); lid=pbr('lid',(.55,.36,.16),.3,1)
    fills=[pbr('f%d'%i,c,.8,bump=(20,.8)) for i,c in enumerate([(.55,.30,.12),(.70,.55,.30),(.35,.10,.05),(.80,.74,.62)])]
    for i,x in enumerate((-4.4,-2.7,-1.0,4.4,6.0)): jar(x,D-1.0,tz+7.38,1.9+.3*(i%2),.68,fills[i%4],lid,gl)
    wm=pbr('mug',(.70,.12,.09),.2,coat=.8); 
    for x in(1.2,2.7): lathe('mug',[(max(0,r),z) for r,z in crv([(0,0),(.45,0),(.5,.08),(.5,.95),(.46,.95),(.45,.12),(0,.1)],4)],40,wm,loc=(x,D-1.0,tz+7.38))
    gb=emis('gb',(1,.50,.13),10); gb.cycles.emission_sampling='NONE'; wr=pbr('wr',(.02,.05,.02),.6)
    garland((-6.5,D-.5,tz+6.9),(.4,D-.5,tz+6.9),15,1.7,gb,.11,wr); garland((.4,D-.5,tz+6.9),(8,D-.5,tz+6.9),15,1.7,gb,.11,wr)
    # разделочная доска, мандарины, еловая ветка
    bd=wood('board',(.50,.30,.15),(.28,.14,.06),.9,.45,2); o=box('board',(3.4,.32,5.0),(-2.75,D-.62,tz+2.5),bd,.14,4,(R(-7),0,0))
    lathe('vase',[(max(0,r),z) for r,z in crv([(0,0),(.6,0),(.85,.5),(.75,1.4),(.4,2.0),(.45,2.35),(.38,2.35),(.3,2.0),(0,1.9)],5)],48,pbr('vs',(.12,.26,.32),.16,coat=.8),loc=(5.6,D-1.3,tz))
    nd=pbr('nd',(.04,.13,.045),.5); rg=random.Random(3); v=[];f=[]
    for b in range(7):
        a=rg.uniform(-1.2,1.2); L=rg.uniform(2.2,3.4); dx,dz=math.sin(a)*.8,math.cos(a)
        for t in np.linspace(.12,1,80):
            p=Vector((5.6+dx*L*t,D-1.3-.5*t*rg.random()*0-.25*t,tz+2.2+dz*L*t-.35*t*t))
            for k in range(4):
                w=rg.uniform(0,6.28); d=Vector((dx*.7+math.cos(w)*.7,math.sin(w)*.7,dz*.7+rg.uniform(-.2,.2))).normalized(); s_=d.cross(Vector((.3,1,.2))).normalized()*.014; q=p+d*rg.uniform(.28,.42); i=len(v); v+= [p-s_,p+s_,q]; f.append((i,i+1,i+2))
    mesh('fir',v,f,nd)
    from room import tangerine
    tm=N('tang'); tm.set(col=(.90,.26,.015),rough=.35,sss=.15,sssr=(.4,.15,.02),sssc=.1,coat=.2); tm.bump(tm.noise(26,2,.5),.25,.02); tg=tangerine(tm.m,None); tg.location=(0,0,-90)
    for (x,y,a) in((3.6,1.1,0),(4.4,.7,2),(4.1,1.6,4),(-2.55,-1.0,1),(-2.15,-1.65,3)): inst(tg,(x,y,tz+.30),(.2,-.1,a))
    K.tang=tg
    area((0,-1.5,tz+13),(0,.6,tz),6,520,(1,.76,.50),3); area((-9,-7,tz+7),(0,0,tz+1.5),4,300,(1,.72,.46)); K.key=area((1.5,D-1.6,tz+6.9),(1.5,.8,tz),8,110,(1,.70,.40),.5); area((9,-6,tz+5),(0,0,tz+2),3,110,(.55,.70,1))
    world((.45,.34,.25),.16)
    return K
def bucket(loc,a0=0,a1=360):
    B=Ki(); e=B.e=empty('bucket',loc)
    m=N('zinc'); m.set(col=(.62,.65,.68),metal=1.); v=m.n('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=5.; m.l(m.co('Object',(1,1,1)),v.inputs['Vector']); m.set(rough=m.math('ADD',.24,m.math('MULTIPLY',v.outputs['Color'],.12))); m.set(col=m.ramp(v.outputs['Color'],[(0,(.56,.60,.63)),(1,(.70,.73,.76))]))
    r=lambda z:1.12+.46*z/2.9
    p=[(0,.10),(r(0)-.05,.10),(r(0)-.03,.0),(r(0)+.02,0),(r(.1),.1)]
    for z in np.linspace(.2,2.75,52):
        q=r(z); 
        for zc in(.72,2.05): q+=.055*math.exp(-((z-zc)/.07)**2)
        p.append((q,z))
    p+= [(r(2.8)+.02,2.82),(r(2.8)+.075,2.86),(r(2.8)+.07,2.93),(r(2.8)+.01,2.95),(r(2.8)-.035,2.9)]+[(r(z)-.045,z) for z in np.linspace(2.8,.2,20)]+[(r(.1)-.06,.14),(0,.14)]
    B.o=lathe('bucket',p,120,m.m,a0,a1,e); B.r=r; B.m=m
    st=pbr('hs',(.55,.57,.6),.3,1); wd=wood('grip',(.45,.22,.09),(.2,.08,.03),2,.4,0)
    if a1-a0==360:
        R0=r(2.6)+.06
        for sx in(-1,1): box('ear',(.10,.5,.55),(sx*(R0),0,2.52),st,.04,parent=e); sphere('rv',.07,(sx*(R0+.08),0,2.62),st,2,parent=e)
        h=B.h=empty('han',(0,0,2.6),e); pts=[((R0+.09)*math.cos(t),0,(R0+.12)*math.sin(t)) for t in np.linspace(0,math.pi,60)]; tube('wire',pts,.05,st,h,3)
        g=lathe('grip',[(max(0,r_),z) for r_,z in crv([(0,-.6),(.13,-.6),(.17,-.3),(.155,0),(.17,.3),(.13,.6),(0,.6)],5)],32,wd,parent=h); g.rotation_euler=(0,R(90),0); g.location=(0,0,R0+.12); h.rotation_euler=(R(78),0,0)
    return B
def icecube(name,s=.42,seed=0,mat=None):
    rng=random.Random(seed); bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.subdivide_edges(bm,edges=bm.edges,cuts=7,use_grid_fill=True)
    ph=[rng.uniform(0,6) for _ in range(6)]
    for v in bm.verts:
        c=v.co*2; L=(abs(c.x)**7+abs(c.y)**7+abs(c.z)**7)**(1/7); d=c/L*.5
        k=1+.035*math.sin(c.x*4+ph[0])*math.sin(c.y*3+ph[1])+.03*math.sin(c.z*5+ph[2]); d=d*k; d.x*=1-.10*(c.z+1)/2; d.y*=1-.10*(c.z+1)/2; v.co=d*s
    m=bpy.data.meshes.new(name); bm.to_mesh(m); bm.free(); o=bpy.data.objects.new(name,m); return link(o,mat,True)
def icemat(name='ice',tint=(.88,.95,1.),cloud=.35,rough=.05):
    m=N(name); m.set(col=tint,rough=rough,trans=1,ior=1.31); 
    im=frosttex(m,1.6,'BOX',3); b=m.n('ShaderNodeBump'); b.inputs['Strength'].default_value=.12; b.inputs['Distance'].default_value=.03; m.l(im[0],b.inputs['Height']); m.l(b.outputs[0],m.b.inputs['Normal'])
    d=m.n('ShaderNodeBsdfPrincipled'); d.inputs['Base Color'].default_value=(.86,.94,1,1); d.inputs['Roughness'].default_value=.25
    f=m.math('MULTIPLY',m.math('SUBTRACT',im[0],1-cloud),1.5,clamp=True); f=m.math('MULTIPLY',f,.8); d.inputs['Emission Color'].default_value=(.75,.9,1,1); d.inputs['Emission Strength'].default_value=.06
    x=m.n('ShaderNodeMixShader'); m.l(f,x.inputs[0]); m.l(m.b.outputs[0],x.inputs[1]); m.l(d.outputs[0],x.inputs[2]); clearshadow(m,x.outputs[0],.75); return m.m
if __name__=='__main__':
    s=reset(16); s.render.resolution_percentage=50; s.cycles.diffuse_bounces=2
    K=kitchen(); z=K.tz; B=bottle((-1.55,-.2,z),(0,0,R(8)),opaque=True); frost(B,0); b=bucket((1.15,.1,z)); 
    im=icemat(); q=[icecube('ic%d'%i,.46,i,im) for i in range(3)]
    for k in range(6): inst(q[k%3],(-.4+.55*k+.1*math.sin(k*9),-1.6+.2*math.sin(k*5),z+.23),(0,0,k*1.3))
    cam=camera(50); aim(cam,(-.6,-8.6,z+3.1),(0,0,z+1.9),0,45,8.5,1.2); still(HERE+'/pv/k1.png')
    aim(cam,(1.4,-3.3,z+5.6),(1.15,.05,z+1.7),0,38,None,2.0); still(HERE+'/pv/k2.png')
