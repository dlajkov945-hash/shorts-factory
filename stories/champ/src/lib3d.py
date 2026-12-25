import bpy,math,random,os,sys,time,bmesh
import numpy as np
from mathutils import Vector,Matrix,Euler
R=math.radians
HERE='/home/claude/champ'
def reset(samples=32,res=(720,1280)):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine='CYCLES'
    c=s.cycles; c.device='CPU'; c.samples=samples; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'
    c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_prefilter='FAST'
    c.use_adaptive_sampling=True; c.adaptive_threshold=0.03; c.adaptive_min_samples=8
    c.max_bounces=8; c.transmission_bounces=8; c.glossy_bounces=3; c.diffuse_bounces=2; c.transparent_max_bounces=8
    c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4; c.sample_clamp_direct=30; c.blur_glossy=0.5
    c.use_fast_gi=False
    s.render.resolution_x,s.render.resolution_y=res; s.render.resolution_percentage=100
    s.render.use_persistent_data=True; s.render.threads_mode='FIXED'; s.render.threads=2
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'
    s.render.image_settings.file_format='PNG'
    w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True
    return s
def world(col,strength=1.):
    b=bpy.context.scene.world.node_tree.nodes['Background']; b.inputs[0].default_value=(*col,1); b.inputs[1].default_value=strength
def link(o,mat=None,smooth=False,parent=None):
    if o.name not in bpy.context.scene.collection.objects: bpy.context.scene.collection.objects.link(o)
    if mat is not None: o.data.materials.append(mat)
    if smooth and o.type=='MESH': o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
    if parent: o.parent=parent
    return o
def mesh(name,v,f,mat=None,smooth=False,parent=None,loc=None):
    m=bpy.data.meshes.new(name); m.from_pydata([tuple(p) for p in v],[],[tuple(q) for q in f]); m.update()
    o=bpy.data.objects.new(name,m)
    if loc: o.location=loc
    return link(o,mat,smooth,parent)
def empty(name='e',loc=(0,0,0),parent=None):
    o=bpy.data.objects.new(name,None); o.location=loc; bpy.context.scene.collection.objects.link(o)
    if parent: o.parent=parent
    return o
def inst(o,loc,rot=(0,0,0),sc=1,parent=None):
    n=bpy.data.objects.new(o.name+'_i',o.data); n.location=loc; n.rotation_euler=rot
    n.scale=(sc,)*3 if not hasattr(sc,'__len__') else sc
    bpy.context.scene.collection.objects.link(n)
    if parent: n.parent=parent
    for md in o.modifiers:
        k=n.modifiers.new(md.name,md.type)
        for p in ('width','segments','limit_method','levels','render_levels'):
            if hasattr(md,p): setattr(k,p,getattr(md,p))
    return n
def crv(p,n=8):
    "сглаживание профиля Катмулл-Ромом"
    p=[np.array(q,float) for q in p]; o=[]
    P=[2*p[0]-p[1]]+p+[2*p[-1]-p[-2]]
    for i in range(1,len(P)-2):
        a,b,c,d=P[i-1:i+3]
        for k in range(n):
            t=k/n; o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    o.append(p[-1]); return o
def lathe(name,prof,n=64,mat=None,a0=0,a1=360,parent=None,smooth=True,loc=None,cap=False):
    full=abs(a1-a0-360)<1e-6; m=n if full else n+1
    v=[];f=[]
    for r,z in prof:
        for k in range(m):
            a=R(a0+(a1-a0)*k/n); v.append((max(r,0)*math.cos(a),max(r,0)*math.sin(a),z))
    for i in range(len(prof)-1):
        for k in range(n):
            k2=(k+1)%m; a=i*m+k;b=i*m+k2;c=(i+1)*m+k2;d=(i+1)*m+k
            f.append((a,b,c,d))
    o=mesh(name,v,f,mat,smooth,parent,loc)
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
    if smooth: o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
    return o
def box(name,size,loc=(0,0,0),mat=None,bev=.03,seg=3,rot=(0,0,0),parent=None):
    x,y,z=[s/2 for s in size]
    v=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
    f=[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    o=mesh(name,v,f,mat,False,parent,loc); o.rotation_euler=rot
    if bev:
        b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=seg; b.limit_method='ANGLE'
        o.data.polygons.foreach_set('use_smooth',[True]*6); wn=o.modifiers.new('w','WEIGHTED_NORMAL')
    return o
def sphere(name,r,loc=(0,0,0),mat=None,sub=3,sc=None,parent=None):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=r); m=bpy.data.meshes.new(name); bm.to_mesh(m); bm.free()
    o=bpy.data.objects.new(name,m); o.location=loc
    if sc: o.scale=sc
    return link(o,mat,True,parent)
def plane(name,sx,sy,loc,rot,mat,parent=None):
    o=mesh(name,[(-sx/2,-sy/2,0),(sx/2,-sy/2,0),(sx/2,sy/2,0),(-sx/2,sy/2,0)],[(0,1,2,3)],mat,False,parent,loc); o.rotation_euler=rot
    uv=o.data.uv_layers.new(); 
    for i,c in enumerate([(0,0),(1,0),(1,1),(0,1)]): uv.data[i].uv=c
    return o
def tube(name,pts,r,mat,parent=None,res=3,cyc=False):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=res; c.use_fill_caps=True
    s=c.splines.new('POLY'); s.points.add(len(pts)-1)
    for i,p in enumerate(pts): s.points[i].co=(*p,1)
    s.use_cyclic_u=cyc; s.use_smooth=True
    o=bpy.data.objects.new(name,c); return link(o,mat,False,parent)
def text(name,t,size,loc,rot,mat,ext=.03,bev=.006,font='/usr/share/fonts',parent=None,align='CENTER'):
    c=bpy.data.curves.new(name,'FONT'); c.body=t; c.size=size; c.extrude=ext; c.bevel_depth=bev; c.align_x=align; c.align_y='CENTER'
    if os.path.isfile(font): c.font=bpy.data.fonts.load(font,check_existing=True)
    o=bpy.data.objects.new(name,c); o.location=loc; o.rotation_euler=rot; return link(o,mat,False,parent)
def area(loc,to,size,energy,col=(1,1,1),sy=None,spread=180):
    l=bpy.data.lights.new('a','AREA'); l.energy=energy; l.color=col; l.size=size; l.spread=R(spread)
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=bpy.data.objects.new('a',l); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return link(o)
def point(loc,energy,col=(1,1,1),r=.1):
    l=bpy.data.lights.new('p','POINT'); l.energy=energy; l.color=col; l.shadow_soft_size=r
    o=bpy.data.objects.new('p',l); o.location=loc; return link(o)
def camera(lens=50):
    c=bpy.data.cameras.new('c'); c.lens=lens; c.sensor_fit='VERTICAL'; c.sensor_height=36; o=bpy.data.objects.new('c',c); link(o); bpy.context.scene.camera=o; c.clip_start=.02; return o
def aim(cam,loc,to,roll=0,lens=None,focus=None,fstop=None,dm=.1):
    cam.location=loc; q=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y'); cam.rotation_euler=(q.to_matrix()@Matrix.Rotation(R(roll),3,'Z')).to_euler()
    if lens: cam.data.lens=lens
    if fstop:
        cam.data.dof.use_dof=True; cam.data.dof.aperture_fstop=fstop
        cam.data.dof.focus_distance=focus if focus else (Vector(to)-Vector(loc)).length
# ---- материалы
class N:
    "короткая запись нодов"
    def __init__(s,name):
        s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.b=s.t.nodes['Principled BSDF']; s.o=s.t.nodes['Material Output']
    def n(s,typ,**k):
        x=s.t.nodes.new(typ)
        for a,b in k.items():
            if a.startswith('i_'): x.inputs[a[2:].replace('_',' ')].default_value=b
            else: setattr(x,a,b)
        return x
    def l(s,a,b): s.t.links.new(a,b); return s
    def co(s,kind='Object',scale=(1,1,1)):
        c=s.n('ShaderNodeTexCoord'); m=s.n('ShaderNodeMapping'); m.inputs['Scale'].default_value=scale; s.l(c.outputs[kind],m.inputs[0]); return m.outputs[0]
    def noise(s,scale=5,detail=4,rough=.5,vec=None,dist=0):
        x=s.n('ShaderNodeTexNoise'); x.inputs['Scale'].default_value=scale; x.inputs['Detail'].default_value=detail; x.inputs['Roughness'].default_value=rough; x.inputs['Distortion'].default_value=dist
        s.l(vec if vec is not None else s.co(),x.inputs['Vector']); return x.outputs['Fac'] if 'Fac' in x.outputs else x.outputs[0]
    def ramp(s,fac,stops,interp='LINEAR'):
        x=s.n('ShaderNodeValToRGB'); e=x.color_ramp; e.interpolation=interp
        while len(e.elements)<len(stops): e.elements.new(.5)
        for a,(p,c) in zip(e.elements,stops): a.position=p; a.color=(*c,1) if hasattr(c,'__len__') else (c,c,c,1)
        s.l(fac,x.inputs[0]); return x.outputs[0]
    def bump(s,h,strength=.3,dist=.02,to=None,prev=None):
        x=s.n('ShaderNodeBump'); x.inputs['Strength'].default_value=strength; x.inputs['Distance'].default_value=dist; s.l(h,x.inputs['Height'])
        if prev: s.l(prev,x.inputs['Normal'])
        s.l(x.outputs[0],(to or s.b).inputs['Normal']); return x.outputs[0]
    def math(s,op,a,b=None,c=None,clamp=False):
        x=s.n('ShaderNodeMath'); x.operation=op; x.use_clamp=clamp
        for i,q in enumerate((a,b,c)):
            if q is None: continue
            if hasattr(q,'links') or hasattr(q,'is_output'): s.l(q,x.inputs[i])
            else: x.inputs[i].default_value=q
        return x.outputs[0]
    def set(s,**k):
        A=dict(col='Base Color',rough='Roughness',metal='Metallic',trans='Transmission Weight',ior='IOR',coat='Coat Weight',coatr='Coat Roughness',sss='Subsurface Weight',sssr='Subsurface Radius',sssc='Subsurface Scale',em='Emission Color',ems='Emission Strength',spec='Specular IOR Level',sheen='Sheen Weight',alpha='Alpha')
        for a,b in k.items():
            i=s.b.inputs[A[a]]
            if hasattr(b,'is_output'): s.l(b,i)
            else: i.default_value=(*b,1) if (a in('col','em')) else b
        return s
def pbr(name,col,rough=.5,metal=0,bump=None,var=None,**k):
    m=N(name); m.set(col=col,rough=rough,metal=metal,**k)
    if var: # лёгкая пестрота цвета
        c2=tuple(min(1,c*(1-var[1])) for c in col); m.set(col=m.ramp(m.noise(var[0],5,.6),[(.3,c2),(.7,col)]))
    if bump: m.bump(m.noise(bump[0],bump[2] if len(bump)>2 else 6,.6),bump[1],.02)
    return m.m
def emis(name,col,s):
    m=N(name); e=m.n('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=s; m.l(e.outputs[0],m.o.inputs[0]); m.e=e; return m.m
def imgmat(name,path,rough=.5,bump=0,**k):
    m=N(name); t=m.n('ShaderNodeTexImage'); t.image=bpy.data.images.load(path,check_existing=True); m.l(t.outputs[0],m.b.inputs['Base Color']); m.set(rough=rough,**k)
    return m.m
def wood(name,c1=(.32,.16,.07),c2=(.13,.055,.02),scale=1.,rough=.35,axis=0):
    m=N(name); sc=[7,7,7]; sc[axis]=.55; v=m.co('Object',tuple(x*scale for x in sc))
    n=m.noise(1.6,8,.62,v,1.2); n2=m.noise(9,3,.7,v)
    f=m.math('ADD',m.math('MULTIPLY',n,.8),m.math('MULTIPLY',n2,.2)); m.set(col=m.ramp(f,[(.32,c2),(.5,c1),(.68,tuple(x*1.25 for x in c1))]),rough=rough,coat=.15,coatr=.2)
    m.bump(f,.12,.01); return m.m
def clearshadow(m,surf,k=.82):
    "стекло без каустики: тень полупрозрачная"
    lp=m.n('ShaderNodeLightPath'); tr=m.n('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(k,k,k,1); x=m.n('ShaderNodeMixShader'); m.l(lp.outputs['Is Shadow Ray'],x.inputs[0]); m.l(surf,x.inputs[1]); m.l(tr.outputs[0],x.inputs[2]); m.l(x.outputs[0],m.o.inputs[0]); return m
def glass(name='glass',col=(1,1,1),rough=0,ior=1.45):
    m=N(name); m.set(col=col,rough=rough,trans=1.,ior=ior); clearshadow(m,m.b.outputs[0]); return m.m
def still(path,t=None):
    s=bpy.context.scene; s.render.filepath=path; t0=time.time(); bpy.ops.render.render(write_still=True); print('кадр',os.path.basename(path),round(time.time()-t0,1),'с',flush=True)
def smooth(x,a,b):
    x=max(0,min(1,(x-a)/(b-a))); return x*x*(3-2*x)
def lerp(a,b,t): return tuple(x+(y-x)*t for x,y in zip(a,b)) if hasattr(a,'__len__') else a+(b-a)*t
