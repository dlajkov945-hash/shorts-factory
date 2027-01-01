"кухня глазами мыши. 1 единица = 1 см. стена с норкой y=0, комната y>0"
from lib3d import *
from city import MB
import importlib.util
def sweep(name,pts,rad,mat,n=28,sub=1,fold=0,seed=0,parent=None,sq=1.,k=10):
    P=crv(pts,k); rr=np.interp(np.linspace(0,1,len(P)),np.linspace(0,1,len(rad)),rad); v=[];f=[]; ph=np.random.default_rng(seed).uniform(0,6.3,6); up=Vector((1,0,0)); L=0
    for i,p in enumerate(P):
        a=Vector(P[max(0,i-1)]);c=Vector(P[min(len(P)-1,i+1)]); T=(c-a).normalized(); up=(up-T*up.dot(T)).normalized(); x=up; y=T.cross(x); L+=(Vector(p)-Vector(P[i-1])).length if i else 0
        for q in range(n):
            t=2*math.pi*q/n; r=rr[i]*(1+fold*math.sin(L*3+2*math.sin(t+ph[0])+ph[1])); v.append(tuple(Vector(p)+x*math.cos(t)*r+y*math.sin(t)*r*sq))
    for i in range(len(P)-1):
        for q in range(n): f.append((i*n+q,i*n+(q+1)%n,(i+1)*n+(q+1)%n,(i+1)*n+q))
    f.append(tuple(range(n))[::-1]); f.append(tuple(range((len(P)-1)*n,len(P)*n))); o=mesh(name,v,f,mat,True,parent)
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
    if sub: m=o.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=sub
    return o
def blob(name,balls,mat,res=.1,parent=None):
    mb=bpy.data.metaballs.new(name); mb.resolution=res; mb.render_resolution=res; mb.threshold=.35; o=bpy.data.objects.new(name,mb); bpy.context.scene.collection.objects.link(o)
    for (x,y,z),r,sc in balls:
        e=mb.elements.new(); e.co=(x,y,z); e.type='ELLIPSOID'; e.radius=r*1.55; e.size_x,e.size_y,e.size_z=sc
    bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); return link(bpy.data.objects.new(name,me),mat,True,parent)
def fuzz(o,mat,n,l,r,seed=1,rnd=.25,tan=.0,down=None,child=0,group=None):
    "шерсть: n волос длины l (см), радиус r"
    o.data.materials.append(mat); p=o.modifiers.new('h%d'%seed,'PARTICLE_SYSTEM').particle_system; s=p.settings; s.type='HAIR'; s.use_advanced_hair=True; s.count=n; s.emit_from='FACE'; s.use_modifier_stack=True
    s.hair_length=l; s.hair_step=4; s.render_step=3; s.display_step=3; s.root_radius=r; s.tip_radius=r*.15; s.radius_scale=1.; s.brownian_factor=rnd*l*.25; s.tangent_factor=tan*l*.25
    if down: s.object_align_factor=tuple(x*l*.25 for x in down)
    s.hair_length=l; s.normal_factor=l*.12; s.brownian_factor=rnd*l*.10; s.tangent_factor=tan*l*.2
    if down: s.object_align_factor=tuple(x*l*.25 for x in down)
    s.material=len(o.data.materials); p.seed=seed
    if child: s.child_type='INTERPOLATED'; s.rendered_child_count=child; s.child_percent=1; s.clump_factor=.35; s.roughness_2=.05*l; s.roughness_endpoint=.08*l
    if group: p.vertex_group_density=group
    return p
def hairmat(name,c1,c2,rough=.45,uv=None):
    m=N(name); hi=m.n('ShaderNodeHairInfo'); col=m.ramp(hi.outputs['Random'],[(0,c1),(1,c2)]) if not uv else uv(m,hi)
    ic=m.n('ShaderNodeMix'); ic.data_type='RGBA'; ic.blend_type='MULTIPLY'; ic.inputs[0].default_value=1; m.l(col,ic.inputs[6]); m.l(m.ramp(hi.outputs['Intercept'],[(0,.45),(.5,1.),(1,1.35)]),ic.inputs[7])
    m.set(col=ic.outputs[2],rough=rough,spec=.35); tl=m.n('ShaderNodeBsdfTranslucent'); m.l(ic.outputs[2],tl.inputs[0]); q=m.n('ShaderNodeMixShader'); q.inputs[0].default_value=.25; m.l(m.b.outputs[0],q.inputs[1]); m.l(tl.outputs[0],q.inputs[2]); m.l(q.outputs[0],m.o.inputs[0]); return m.m
M={}
def mats():
    # паркетная доска
    m=N('pol'); tc=m.co('Object'); sp=m.n('ShaderNodeSeparateXYZ'); m.l(tc,sp.inputs[0]); W=14.; rowf=m.math('DIVIDE',sp.outputs[0],W); row=m.math('FLOOR',rowf); wn=m.n('ShaderNodeTexWhiteNoise'); wn.noise_dimensions='1D'; m.l(row,wn.inputs['W']); yf=m.math('ADD',m.math('DIVIDE',sp.outputs[1],95.),m.math('MULTIPLY',wn.outputs[0],7.)); col=m.math('FLOOR',yf)
    w2=m.n('ShaderNodeTexWhiteNoise'); w2.noise_dimensions='2D'; cb=m.n('ShaderNodeCombineXYZ'); m.l(row,cb.inputs[0]); m.l(col,cb.inputs[1]); m.l(cb.outputs[0],w2.inputs['Vector']); rnd=w2.outputs['Value']
    off=m.n('ShaderNodeCombineXYZ'); m.l(m.math('MULTIPLY',sp.outputs[0],.55),off.inputs[0]); m.l(m.math('ADD',m.math('MULTIPLY',sp.outputs[1],.030),m.math('MULTIPLY',rnd,90.)),off.inputs[1]); m.l(m.math('MULTIPLY',rnd,40.),off.inputs[2])
    g1=m.noise(.55,8,.62,off.outputs[0],1.6); g2=m.noise(3.2,5,.7,off.outputs[0],.4); g=m.math('ADD',m.math('MULTIPLY',g1,.72),m.math('MULTIPLY',g2,.28))
    c=m.ramp(g,[(.30,(.10,.045,.017)),(.47,(.25,.125,.052)),(.62,(.37,.205,.095))]); hv=m.n('ShaderNodeHueSaturation'); m.l(c,hv.inputs['Color']); m.l(m.math('ADD',.72,m.math('MULTIPLY',rnd,.5)),hv.inputs['Value'])
    fx=m.math('FRACT',rowf); ed=m.math('MINIMUM',fx,m.math('SUBTRACT',1,fx)); fy=m.math('FRACT',yf); ey=m.math('MULTIPLY',m.math('MINIMUM',fy,m.math('SUBTRACT',1,fy)),6.8); e=m.math('MINIMUM',ed,ey); gap=m.ramp(e,[(.008,0),(.026,1)])
    mx=m.n('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; m.l(hv.outputs[0],mx.inputs[6]); m.l(m.ramp(e,[(.008,.06),(.024,1)]),mx.inputs[7]); m.set(col=mx.outputs[2])
    dust=m.noise(.06,5,.6,tc); scr=m.noise(1.2,4,.8,m.co('Object',(.15,2.2,1))); m.set(rough=m.math('ADD',.24,m.math('MULTIPLY',m.math('ADD',dust,m.math('MULTIPLY',scr,.5)),.26)),coat=.25,coatr=.18)
    m.bump(m.math('ADD',m.math('MULTIPLY',gap,1.),m.math('MULTIPLY',g,.10)),.8,.16); M['pol']=m.m
    # старая белая краска с трещинами
    m=N('kraska'); n=m.noise(.5,7,.65); vor=m.n('ShaderNodeTexVoronoi'); vor.feature='DISTANCE_TO_EDGE'; vor.inputs['Scale'].default_value=.35; dv=m.n('ShaderNodeVectorMath'); dv.operation='ADD'; m.l(m.co(),dv.inputs[0]); dn=m.n('ShaderNodeTexNoise'); dn.inputs['Scale'].default_value=.5; dn.inputs['Detail'].default_value=5; dd=m.n('ShaderNodeVectorMath'); dd.operation='SCALE'; dd.inputs['Scale'].default_value=3.; m.l(dn.outputs['Color'],dd.inputs[0]); m.l(dd.outputs[0],dv.inputs[1]); m.l(dv.outputs[0],vor.inputs['Vector']); cr=m.math('MAXIMUM',m.ramp(vor.outputs[0],[(.0,0),(.005,1)]),m.ramp(m.noise(.12,4,.6),[(.50,1),(.56,0)])); chip=m.ramp(m.noise(.33,9,.74),[(.385,0),(.395,1)]); k=m.math('MULTIPLY',cr,chip)
    mx=m.n('ShaderNodeMix'); mx.data_type='RGBA'; m.l(k,mx.inputs[0]); mx.inputs[6].default_value=(.20,.11,.06,1); m.l(m.ramp(n,[(.3,(.52,.48,.40)),(.7,(.72,.69,.61))]),mx.inputs[7]); m.set(col=mx.outputs[2],rough=.42); m.bump(m.math('ADD',k,m.math('MULTIPLY',n,.2)),.7,.07); M['kraska']=m.m
    # обои
    m=N('oboi'); v=m.co('Object'); s2=m.n('ShaderNodeSeparateXYZ'); m.l(v,s2.inputs[0]); u=m.math('ABSOLUTE',m.math('SUBTRACT',m.math('FRACT',m.math('DIVIDE',m.math('ADD',s2.outputs[0],s2.outputs[1]),9.)),.5)); st=m.ramp(u,[(.18,(.48,.50,.40)),(.2,(.60,.58,.46)),(.44,(.62,.60,.48)),(.46,(.45,.30,.20))]); m.set(col=st,rough=.85); m.bump(m.noise(6,3,.6),.25,.05); M['oboi']=m.m
    M['derevo']=wood('derevo',(.30,.15,.065),(.11,.045,.018),.06,.33,2); M['derevoX']=wood('derevoX',(.34,.19,.09),(.14,.065,.028),.06,.4,0); M['brus']=wood('brus',(.25,.18,.125),(.10,.068,.045),.28,.95,2); M['brusX']=wood('brusX',(.25,.18,.125),(.10,.068,.045),.28,.95,0)
    # льняная скатерть в клетку
    m=N('skat'); uvn=m.n('ShaderNodeUVMap'); sp=m.n('ShaderNodeSeparateXYZ'); m.l(uvn.outputs[0],sp.inputs[0]); S=7.0
    def band(a): return m.math('LESS_THAN',m.math('FRACT',m.math('DIVIDE',a,S)),.5)
    bx,by=band(sp.outputs[0]),band(sp.outputs[1]); k=m.math('MULTIPLY',m.math('ADD',bx,by),.5); th=9.0
    wx=m.math('SINE',m.math('MULTIPLY',sp.outputs[0],2*math.pi*th)); wy=m.math('SINE',m.math('MULTIPLY',sp.outputs[1],2*math.pi*th)); cks=m.math('MULTIPLY',wx,wy); ov=m.math('GREATER_THAN',cks,0); tk=m.n('ShaderNodeMix'); m.l(ov,tk.inputs[0]); m.l(m.math('ABSOLUTE',wx),tk.inputs[2]); m.l(m.math('ABSOLUTE',wy),tk.inputs[3]); 
    sl=m.noise(1.4,4,.7,uvn.outputs[0]); base=m.ramp(k,[(0,(.74,.70,.60)),(.5,(.60,.16,.12)),(1,(.40,.030,.028))]); mx=m.n('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=.75; m.l(base,mx.inputs[6]); m.l(m.ramp(m.math('ADD',m.math('MULTIPLY',tk.outputs[0],.75),m.math('MULTIPLY',sl,.4)),[(.1,.28),(.9,1.05)]),mx.inputs[7]); m.set(col=mx.outputs[2],rough=.92,sheen=.4); m.bump(m.math('ADD',tk.outputs[0],m.math('MULTIPLY',sl,.6)),.9,.035)
    tl=m.n('ShaderNodeBsdfTranslucent'); m.l(mx.outputs[2],tl.inputs[0]); q=m.n('ShaderNodeMixShader'); q.inputs[0].default_value=.22; m.l(m.b.outputs[0],q.inputs[1]); m.l(tl.outputs[0],q.inputs[2]); m.l(q.outputs[0],m.o.inputs[0]); M['skat']=m.m
    m=N('syr'); n=m.noise(.35,5,.6); f=m.noise(7,4,.7); m.set(col=m.ramp(n,[(.3,(.80,.37,.045)),(.7,(.88,.48,.08))]),rough=.36,sss=.35,sssr=(1.,.5,.15),sssc=.5,coat=.12); m.bump(f,.16,.03); M['syr']=m.m
    m=N('korka'); m.set(col=m.ramp(m.noise(.8,6,.6),[(.3,(.48,.17,.03)),(.7,(.70,.33,.07))]),rough=.5); M['korka']=m.m
    m=N('hleb'); n=m.noise(.22,8,.66); m.set(col=m.ramp(n,[(.3,(.17,.065,.018)),(.5,(.40,.18,.055)),(.7,(.62,.35,.13))]),rough=.6); m.bump(m.noise(1.3,8,.72),.7,.25); M['hleb']=m.m
    m=N('myakish'); v=m.n('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=1.9; m.l(m.co('Object'),v.inputs['Vector']); n=m.noise(3,6,.7); m.set(col=m.ramp(n,[(.3,(.62,.44,.23)),(.7,(.80,.64,.40))]),rough=.9,sss=.1,sssr=(.5,.3,.1),sssc=.3); m.bump(m.math('ADD',v.outputs[0],n),.9,.28); M['myakish']=m.m
    m=N('mandarin'); v=m.n('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=5.5; m.l(m.co('Object'),v.inputs['Vector']); m.set(col=m.ramp(m.noise(.3,4,.6),[(.3,(.80,.20,.012)),(.7,(.90,.31,.02))]),rough=.34,sss=.12,sssr=(1,.3,.05),sssc=.4,coat=.2); m.bump(v.outputs[0],.35,.05); M['mand']=m.m
    M['farfor']=pbr('farfor',(.80,.80,.77),.12,coat=.5); M['kobalt']=pbr('kobalt',(.02,.05,.28),.15,coat=.5); M['zoloto']=pbr('zoloto',(.80,.52,.18),.22,metal=1); M['stal']=pbr('stal',(.62,.62,.62),.20,metal=1,bump=(3,.02)); M['chay']=pbr('chay',(.10,.025,.006),.04)
    M['chernyy']=pbr('chernyy',(.02,.02,.02),.5); M['shkaf']=pbr('shkaf',(.30,.38,.34),.5,var=(.03,.2)); M['stena']=pbr('stena',(.66,.56,.40),.9); M['belyy']=pbr('belyy',(.80,.76,.68),.5); M['zelen']=pbr('zelen',(.05,.13,.03),.6)
    M['shtuk']=pbr('shtuk',(.42,.37,.31),.95,bump=(1.1,.8),var=(.5,.45)); M['pyl']=pbr('pyl',(.25,.22,.19),1.,bump=(2,.8))
    m=N('bumaga'); oi=m.n('ShaderNodeNewGeometry'); tx=m.noise(4,3,.8,m.co('Object',(1,.2,1))); c=m.ramp(oi.outputs['Random Per Island'],[(0,(.78,.73,.62)),(.5,(.86,.83,.76)),(.68,(.62,.50,.34)),(.82,(.80,.60,.55)),(.9,(.55,.64,.70))],'CONSTANT'); mx=m.n('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=.5; m.l(c,mx.inputs[6]); m.l(m.ramp(tx,[(.52,1.),(.6,.35)]),mx.inputs[7]); tl=m.n('ShaderNodeBsdfTranslucent'); m.l(mx.outputs[2],tl.inputs[0]); m.set(col=mx.outputs[2],rough=.9); q=m.n('ShaderNodeMixShader'); q.inputs[0].default_value=.35; m.l(m.b.outputs[0],q.inputs[1]); m.l(tl.outputs[0],q.inputs[2]); m.l(q.outputs[0],m.o.inputs[0]); M['bumaga']=m.m
HW,HH=2.5,5.4   # норка
def hole_pts(n=90,seed=2,g=1.):
    r=np.random.default_rng(seed); ph=r.uniform(0,6.3,8); p=[(HW*g,0)]
    for i in range(n+1):
        a=math.pi*i/n; k=1+sum(math.sin(a*w+ph[j])*b for j,(w,b) in enumerate(((3,.03),(7,.022),(13,.018),(23,.014),(41,.010))))*(.5+.5*math.sin(a)); p.append((HW*g*math.cos(a)*k,(HH-HW)*g+HW*g*1.05*math.sin(a)*k))
    p.append((-HW*g,0)); return p
def wall_with_hole(y0,y1,zt,xl,xr,mat,seed,g=1.,name='st'):
    "стенка с прогрызенной аркой"
    H=hole_pts(seed=seed,g=g); O=[(xr,0),(xr,zt)]+[(x,zt) for x in np.linspace(xr,xl,9)[1:-1]]+[(xl,zt),(xl,0)]; v=[];f=[]
    for y in (y0,y1): v+=[(x,y,z) for x,z in H]+[(x,y,z) for x,z in O]
    nh,no=len(H),len(O); n=nh+no; oi=np.interp(np.linspace(0,1,nh),np.linspace(0,1,no),range(no)).round().astype(int)
    for s,b in ((1,0),(-1,n)):
        for i in range(nh-1):
            q=[b+i,b+i+1,b+nh+oi[i+1]]; f.append(tuple(q[::s]))
            for o in range(oi[i],oi[i+1]): f.append(tuple([b+i,b+nh+o+1,b+nh+o][::s]))
    ne=len(f)
    for i in range(nh-1): f.append((i,i+n,i+1+n,i+1))
    nf=len(f)
    for o in range(no-1): f.append((nh+o,nh+o+1,nh+o+1+n,nh+o+n))
    o=mesh(name,v,f,mat); o.data.materials.append(M['shtuk'] if name=='stena' else M['brus']); [setattr(o.data.polygons[i],'material_index',1) for i in list(range(ne,nf))+(list(range(0,ne//2)) if name=='stena' else [])]; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); return o
TX,TY,TW,TD,TH=45.,150.,130.,78.,74.   # стол: центр, размеры
TYN=TY-TD/2                              # ближний край стола
def cloth_y(x,z):
    "ближняя свисающая сторона скатерти: складки"
    d=min(1,(TH-z)/30.); return TYN-1.0-d*(2.6+2.4*math.sin(x*.20+.6)+1.1*math.sin(x*.47+1.9)+.5*math.sin(x*.09))-.3*math.sin(z*.13+x*.05)*d
def room():
    plane('pol',900,900,(0,300,0),(0,0,0),M['pol'])
    wall_with_hole(-1.4,0,300,-300,300,M['oboi'],2,1.12,'stena'); sk=wall_with_hole(-.2,1.3,9.5,-260,260,M['kraska'],3,1.,'plintus'); box('pl2',(520,2.1,1.1),(0,1.0,9.9),M['kraska'],.4)
    for s in (-1,1): box('pl3',(260-HW-1.,.9,1.2),(s*(130+HW/2+.6),1.75,.6),M['kraska'],.35)
    # прогрызенный край: щепки
    r=random.Random(3)
    for i,(x,z) in enumerate(hole_pts(150,3)):
        for k in range(1):
            a=r.uniform(-.9,.9); l=r.uniform(.05,.28); yy=r.uniform(-.1,1.35); mesh('sch',[(x-.035,yy,z),(x+.035,yy+.05,z+.05),(x*(1-l*.30)+a*.06,yy+r.uniform(-.1,.1),z-(z-2.5)*l*.10)],[(0,1,2)],M['brus'])
    for k in range(60): sphere('kr',r.uniform(.04,.16),(r.gauss(0,2.6),1.8+abs(r.gauss(0,3)),.06),M['brus'] if k%2 else M['kraska'],1,(1,1.4,.6))
    # окно слева, дальняя стена, кухня
    X=-175; b=MB(); 
    for (y0,z0,y1,z1) in ((-5,0,620,86),(-5,232,620,300),(-5,86,62,232),(232,86,620,232)): b.box(X-22,y0,z0,X,y1,z1,0)
    b.build('stO',[M['stena']]); fr=MB()
    for y in (62,145,149,228): fr.box(X-16,y,86,X-9,y+5,232,0)
    for z in (86,226,186): fr.box(X-16,62,z,X-9,233,z+6,0)
    fr.box(X-10,52,82,X+22,242,86,0); fr.build('rama',[M['belyy']])
    for s,yy in ((-1,48),(1,246)):  # шторы
        v=[];f=[];n=40
        for j,z in enumerate((262,150,20)):
            for i in range(n): u=i/(n-1); v.append((X+14+4.5*math.sin(u*25)+1.5*math.sin(u*11+j),yy+(u-.5)*44,z))
        for j in range(2):
            for i in range(n-1): f.append((j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i))
        cm=pbr('shtora',(.66,.60,.48),.9,sheen=.3); mesh('sht',v,f,cm,True)
    b=MB(); b.box(-180,470,0,320,490,300,0); b.box(300,-5,0,320,490,300,0); b.build('stD',[M['stena']]); plane('potolok',900,900,(0,300,290),(R(180),0,0),M['belyy'])
    c=MB()
    for i in range(7): x=-60+i*50; c.box(x+.6,418,10,x+49.4,420,82,0); c.box(x+.6,436,150,x+49.4,438,225,0); c.box(x+40,416.5,70,x+41.5,418,79,1); c.box(x+40,434.5,153,x+41.5,436,163,1)
    c.box(-60,420,8,290,470,84,0); c.box(-62,416,84,292,470,88,2); c.box(-60,438,150,290,470,226,0); c.build('kuh',[M['shkaf'],M['zoloto'],M['derevoX']])
    for i in range(5): lathe('banka',[(0,0),(4.5,0),(5,1),(5,11),(3.5,13),(3.5,15),(0,15)],20,M['mand'] if i%2 else M['zelen'],loc=(40+i*17,440,88))
    lathe('chaynik',[(0,0),(10,0),(12,4),(11,12),(5,19),(0,20)],28,M['stal'],loc=(160,438,88))
    gc=[emis('ge%d'%i,c,26) for i,c in enumerate([(1,.55,.16),(1,.10,.05),(.15,.45,1),(.2,1,.3)])]
    for i in range(64): x=-60+i*5.6; sphere('og',1.0,(x,433,146-7*abs(math.sin(i*.33))),gc[i%4],2)
    # стол
    for sx in (-1,1):
        for sy in (-1,1): 
            lathe('nozhka',[(2.1,0),(2.6,2),(2.3,5),(3.2,9),(2.8,20),(3.6,44),(3.,50),(4.0,54),(3.4,57),(3.7,62),(3.7,73)],28,M['derevo'],loc=(TX+sx*(TW/2-9),TY+sy*(TD/2-9),0))
    box('carga',(TW-14,TD-14,9),(TX,TY,67),M['derevoX'],.5); box('stolesh',(TW,TD,2.6),(TX,TY,TH-1.5),M['derevoX'],.8)
    for (cx,cy,rz) in ((TX-20,TY+62,0),(TX+58,TY+55,12)):
        e=empty('stul',(cx,cy,0)); e.rotation_euler=(0,0,R(rz))
        for sx in (-1,1):
            for sy in (-1,1): box('sn',(3.4,3.4,45),(sx*17,sy*17,22.5),M['derevo'],.6,parent=e)
            box('sp',(3.2,2.6,48),(sx*17,18,68),M['derevo'],.6,parent=e); box('pr',(2,33,2.4),(sx*17,0,16),M['derevo'],.4,parent=e)
        box('sid',(40,40,3.4),(0,0,46),M['derevoX'],1.2,parent=e)
        for k in range(4): box('pl',(32,1.6,5),(0,18.4,58+k*10),M['derevoX'],.5,parent=e)
def cloth():
    S=1.3; nx=int((TW+4)/S); v=[];uv=[];f=[]; x0=TX-TW/2-2; rows=[]; L=0
    col=[]   # сечение вдоль Y: низ ближней стороны -> стол -> дальняя сторона
    zs=list(np.arange(.25,TH-1.2,1.3)); 
    for z in zs: col.append(('a',z))
    for a in np.linspace(0,math.pi/2,6)[1:]: col.append(('c',a))
    for y in np.arange(TYN+1.2,TY+TD/2,1.5): col.append(('t',y))
    for z in np.arange(TH-1,40,-2.5): col.append(('b',z))
    import mathutils
    rl=0; prev=None
    for j,(k,q) in enumerate(col):
        for i in range(nx):
            x=x0+i*S
            if k=='a': y,z=cloth_y(x,q),q
            elif k=='c': yy=cloth_y(x,TH-1.2); y,z=yy+(1-math.cos(q))*(TYN+1.-yy),TH-1.2+1.35*math.sin(q)
            elif k=='t': y,z=q,TH+.15+.10*mathutils.noise.noise(Vector((x*.06,q*.06,3)))+.16*max(0,mathutils.noise.noise(Vector((x*.022,q*.10,9))))*1.4
            else: y,z=TY+TD/2+1+min(1,(TH-q)/20)*(2+2*math.sin(x*.2)),q
            v.append((x,y,z))
        rl+=0 if j==0 else {'a':1.3,'c':.45,'t':1.5,'b':2.5}[k]
        uv+=[(i*S,rl) for i in range(nx)]
    for j in range(len(col)-1):
        for i in range(nx-1): f.append((j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i))
    o=mesh('skat',v,f,M['skat'],True); l=o.data.uv_layers.new(name='UVMap'); idx=np.empty(len(o.data.loops),int); o.data.loops.foreach_get('vertex_index',idx); l.data.foreach_set('uv',np.array(uv)[idx].ravel().astype(np.float32)); s=o.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=1; s2=o.modifiers.new('t','SOLIDIFY'); s2.thickness=.08
CH=(TX+2,TY+4)     # сыр
def cheese():
    z=TH+.25; R_=17; h=8.5; a0,a1=R(196),R(246); v=[];f=[]; n=18; ap=Vector((0,0,0)); P=[(0,0)]+[(R_*math.cos(a0+(a1-a0)*i/n),R_*math.sin(a0+(a1-a0)*i/n)) for i in range(n+1)]; m=len(P)
    v=[(x,y,0) for x,y in P]+[(x,y,h) for x,y in P]; f=[tuple(range(m))[::-1],tuple(range(m,2*m))]+[(i,(i+1)%m,(i+1)%m+m,i+m) for i in range(m)]
    o=mesh('syr',v,f,M['syr']); o.data.materials.append(M['korka']); [setattr(p,'material_index',1) for k,p in enumerate(o.data.polygons) if 3<=k<3+n-1 or k==1 and False]; bb=o.modifiers.new('b','BEVEL'); bb.width=.18; bb.segments=3
    r=random.Random(6); hs=bmesh.new()
    for k in range(22):
        t=r.random(); side=r.random()<.5; a=a0 if side else a1; d=r.uniform(3.5,15.5); q=Vector((d*math.cos(a),d*math.sin(a),r.uniform(1.2,h-1.0))); bmesh.ops.create_icosphere(hs,subdivisions=3,radius=r.uniform(.45,1.5),matrix=Matrix.Translation(q)@Matrix.Diagonal((1,1,.85,1)))
    for k in range(7): d=r.uniform(4,14); a=r.uniform(a0+.15,a1-.15); bmesh.ops.create_icosphere(hs,subdivisions=3,radius=r.uniform(.5,1.2),matrix=Matrix.Translation((d*math.cos(a),d*math.sin(a),h)))
    me=bpy.data.meshes.new('dyr'); hs.to_mesh(me); hs.free(); c=bpy.data.objects.new('dyr',me); bpy.context.scene.collection.objects.link(c); me.materials.append(M['syr']); c.hide_render=True; bo=o.modifiers.new('bo','BOOLEAN'); bo.object=c; bo.operation='DIFFERENCE'; bo.solver='EXACT'
    bpy.context.view_layer.update(); me2=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data=me2; bpy.data.objects.remove(c); o.location=(CH[0]+9,CH[1]+13,z+1.6); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); w=o.modifiers.new('e','EDGE_SPLIT'); w.split_angle=R(35)
    return o
def chunk(name='kusok',s=1.,seed=3,parent=None):
    "отломанный кусочек сыра"
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1.); bmesh.ops.subdivide_edges(bm,edges=bm.edges,cuts=22,use_grid_fill=True); r=np.random.default_rng(seed); import mathutils
    for w in bm.verts:
        p=w.co.copy(); w.co=Vector((p.x*1.75*s,p.y*1.25*s,p.z*1.0*s)); w.co*=(1-.10*p.length); w.co+=Vector([mathutils.noise.noise(p*3+Vector((seed,k*7,0))) for k in range(3)])*.16*s
        for c,rr in ((Vector((.5,.1,.15)),.24),(Vector((-.22,-.5,.12)),.20),(Vector((-.25,.12,.5)),.20),(Vector((.2,-.5,-.2)),.13),(Vector((.2,-.1,.5)),.13),(Vector((-.5,.1,-.1)),.2),(Vector((.1,.5,.1)),.2)):
            d=(p-c).length
            if d<rr: w.co+=(Vector((0,0,0))-c).normalized()*math.sqrt(rr*rr-d*d)*.95*s
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(name,me); link(o,M['syr'],True,parent); q=o.modifiers.new('s','SUBSURF'); q.levels=q.render_levels=1; return o
def table():
    z=TH+.25; cloth(); r=random.Random(11)
    # доска с сыром и хлебом
    bd=box('doska',(44,26,1.5),(CH[0]+4,CH[1]+8,z+.8),wood('dsk',(.46,.27,.13),(.24,.12,.05),.08,.5,0),.6); bd.rotation_euler=(0,0,R(8)); cheese()
    lo=blob('hleb',[((x,0,4.6),5.6-abs(x)*.10,(1,.95,.9)) for x in np.linspace(-9,9,10)],M['hleb'],.55); lo.location=(CH[0]+28,CH[1]+20,z+1.0); lo.rotation_euler=(0,0,R(24)); d=lo.modifiers.new('d','DISPLACE'); t=bpy.data.textures.new('hl','CLOUDS'); t.noise_scale=3; d.texture=t; d.strength=1.1
    for k in range(3): 
        sl=lathe('lomot',[(0,0),(4.9,0),(5.3,.3),(5.3,1.3),(4.9,1.6),(0,1.6)],40,M['myakish'],loc=(CH[0]+22-k*1.9,CH[1]+3-k*1.2,z+1.9+k*1.35)); sl.rotation_euler=(R(6*k),R(-8*k),k); lathe('kor',[(5.25,-.02),(5.62,.3),(5.62,1.3),(5.25,1.62)],40,M['hleb'],parent=sl)
    # кружка с чаем, блюдце, ложка
    cx,cy=CH[0]-24,CH[1]+16; lathe('blud',[(0,.3),(4,.3),(7.6,1.5),(7.8,1.35),(4.3,0),(0,0)],56,M['farfor'],loc=(cx,cy,z)); lathe('chash',[(0,.6),(2.7,.6),(3.1,1.2),(4.3,4),(4.7,7.6),(4.5,7.7),(4.1,4.1),(2.6,1.4),(0,1.2)],56,M['farfor'],loc=(cx,cy,z)); lathe('ob',[(4.72,7.25),(4.78,7.45),(4.74,7.62)],56,M['zoloto'],loc=(cx,cy,z)); lathe('uz',[(3.72,2.6),(4.38,4.0),(4.50,4.8),(4.42,4.85)],56,M['kobalt'],loc=(cx,cy,z)); lathe('chay',[(0,6.6),(4.52,6.6)],40,M['chay'],loc=(cx,cy,z)); tube('ruch',[(cx+4.3+2.4*math.sin(a),cy-.6,z+4.3+2.1*math.cos(a)) for a in np.linspace(.1,3.0,14)],.42,M['farfor'],res=5)
    tube('lozh',[(cx-9,cy-7.5,z+.5),(cx-5,cy-6.9,z+.6),(cx,cy-6.3,z+1.3)],.28,M['stal'],res=4); sphere('lz',1.5,(cx+2,cy-6.1,z+1.5),M['stal'],3,(1.35,.9,.28))
    # мандарины, веточка ели, шарик
    for k,(x,y,s) in enumerate(((-16,-10,3.1),(-10.5,-13.5,2.9),(38,-16,3.2),(33,-20,2.8),(-34,0,3.))):
        o=lathe('mn',[(0,-.78),(.45,-.82),(.85,-.5),(1,0),(.86,.5),(.42,.80),(.12,.76),(0,.70)],48,M['mand'],loc=(CH[0]+x,CH[1]+y,z+s*.80)); o.scale=(s,)*3; o.rotation_euler=(r.uniform(-.4,.4),r.uniform(-.4,.4),r.random()*6); q=o.modifiers.new('s','SUBSURF'); q.levels=q.render_levels=1; sphere('pl',.16,(0,0,.74),M['zelen'],2,(1,1,.5),o)
    for k in range(4):  # корки мандарина
        v=[];f=[]; n=10
        for i in range(n+1):
            for j in range(7): a=(i/n-.5)*1.7; b=(j/6-.5)*1.1*math.cos(a*1.1); v.append((2.9*math.sin(a),2.9*math.sin(b),2.9*(1-math.cos(a)*math.cos(b))*1.2))
        for i in range(n):
            for j in range(6): f.append((i*7+j,i*7+j+1,(i+1)*7+j+1,(i+1)*7+j))
        o=mesh('kork',v,f,M['mand'],True,loc=(CH[0]-19+k*3.2,CH[1]-20+(k%2)*3,z+.15)); o.rotation_euler=(r.uniform(-.2,.2),r.uniform(-.2,.2),r.random()*6); s=o.modifiers.new('t','SOLIDIFY'); s.thickness=.28
    gl=glass('steklo',(1,1,1),0); lathe('bokal',[(0,0),(3.4,.05),(3.3,.25),(.5,.7),(.32,2),(.32,7),(.8,8.2),(2.3,10.5),(3.0,14),(2.9,19),(2.82,19),(2.9,14),(2.2,10.7),(.5,8.4),(0,8.2)],48,gl,loc=(CH[0]-14,CH[1]+27,z))
    for k in range(150): x,y=CH[0]+r.gauss(-2,12),CH[1]+r.gauss(-6,8); sphere('kr',r.uniform(.06,.26),(x,y,z+.12),M['syr'] if k%3==0 else M['myakish'] if k%3==1 else M['hleb'],2,(1,r.uniform(.6,1.2),.7)) if y>TYN+4 else None
def light(sun=13.,el=31,az=-128,aimp=(34,92,10)):
    w=bpy.context.scene.world.node_tree; b=w.nodes['Background']; b.inputs[0].default_value=(.55,.72,1,1); b.inputs[1].default_value=1.0
    l=bpy.data.lights.new('sun','SUN'); l.energy=sun; l.color=(1,.79,.54); l.angle=R(.9); o=bpy.data.objects.new('sun',l); d=Vector((math.sin(R(az))*math.cos(R(el)),math.cos(R(az))*math.cos(R(el)),math.sin(R(el)))); o.rotation_euler=d.to_track_quat('Z','Y').to_euler(); bpy.context.scene.collection.objects.link(o)
    for q in bpy.data.objects:
        if q.name.startswith(('stena','stO','rama','potolok','stD','sht')): q.visible_shadow=False
    g=MB(); W,H,HT=150,74,235; B=900; f=5.
    g.quad((-B,-B,0),(-W,-B,0),(-W,B,0),(-B,B,0),0); g.quad((W,-B,0),(B,-B,0),(B,B,0),(W,B,0),0); g.quad((-W,HT,0),(W,HT,0),(W,B,0),(-W,B,0),0); g.quad((-W,-B,0),(W,-B,0),(W,-108,0),(-W,-108,0),0)
    for x in (-62,60): g.quad((x-f,-108,0),(x+f,-108,0),(x+f,HT,0),(x-f,HT,0),0)
    [g.quad((-W,q,0),(W,q,0),(W,q+7,0),(-W,q+7,0),0) for q in (-52,28,138)]; gb=g.build('gobo',[M['chernyy']]); gb.location=Vector(aimp)+d*330; gb.rotation_mode='QUATERNION'; gb.rotation_quaternion=d.to_track_quat('Z','Y'); gb.visible_camera=False; gb.visible_diffuse=False; gb.visible_glossy=False; gb.visible_transmission=False
    area((-168,147,160),(40,150,40),160,230000,(.80,.88,1),140); area((60,250,285),(60,200,0),300,230000,(1,.84,.64)); area((20,30,120),(20,80,0),120,26000,(1,.86,.70))
def setup(samples=8):
    s=reset(samples,(576,1024)); c=s.cycles; c.use_light_tree=False; c.use_fast_gi=True; c.fast_gi_method='REPLACE'; c.ao_bounces_render=2; s.world.light_settings.distance=80; s.world.light_settings.ao_factor=.35; c.max_bounces=5; c.transmission_bounces=4; c.adaptive_threshold=.06; c.adaptive_min_samples=4; c.denoising_quality='BALANCED'; c.sample_clamp_indirect=3; s.view_settings.exposure=.12; mats(); return s
