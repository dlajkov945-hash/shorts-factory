"мышь: python3 film.py <сцена a..h> [времена проб]"
from beasts import *
from scipy.interpolate import PchipInterpolator as PI
S=dict(a=2.4,b=5.0,c=2.7,d=6.2,e=1.6,f=5.5,g=3.3,h=9.2)
g=sys.argv[1]; prev=[float(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else None; D=S[g]
bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
s=setup(6); nmats(); cam=camera(18); cam.data.clip_start=.05; cam.data.clip_end=3000; cam.rotation_mode='QUATERNION'; inside=g in 'agh'
bg=bpy.context.scene.world.node_tree.nodes['Background']
if inside or g in 'cef': burrow()
if g in 'ab' or g in 'cdefg': room(); light()
if g in 'abcdef': table()
if g=='g' or g=='a': bg.inputs[1].default_value=.35 if g=='g' else .7; s.world.light_settings.distance=14; area((-6,-10,13),(-4,-10,0),12,900,(1,.80,.60))
arms,us=paws(cam)
if g=='h': nest(); P=litter(); bg.inputs[1].default_value=.2; s.world.light_settings.distance=14
if g=='g': nest()
C=None
if g in 'ab': C=cat((-27,76,0),R(25)); eye_open(C,0)
CP=Vector((45.3,145.2,TH+.85)); K=chunk('kusok',1.0,3)
if g in 'd': pass
X,ZZ=35.,0
E=TYN
def climb(z): return Vector((X,cloth_y(X,z)-2.0,z))
W=dict(
 a=[(0,(3.5,-9.8,2.0),(-24,70,7.5)),(.8,(3.3,-9.0,2.05),(-25,72,7)),(1.7,(1.2,-3.4,2.15),(-27,76,7)),(2.4,(.1,.6,2.2),(-26,77,7))],
 b=[(0,(.1,.6,2.2),(-26,77,7)),(.9,(.3,2.2,2.2),(-25,79,7.5)),(2.2,(3.5,9.5,2.15),(30,108,14)),(3.2,(18,50,2.15),(34,110,13)),(4.2,(33.3,94,2.25),(35,110,16)),(5.0,(35,101.6,2.8),(35,108.5,26))],
 d=[(0,(35,E+.6,TH+2.5),(46,160,TH+5)),(.7,(35.5,E+2.5,TH+2.35),(47,160,TH+5.5)),(1.2,(36.8,E+9,TH+2.25),(47,158,TH+4)),(2.3,(44.,138.2,TH+2.3),(46,150,TH+3.2)),(2.7,(45.2,141.2,TH+2.5),(45.4,146,TH+1.9)),(3.1,(45.3,141.8,TH+2.5),(45.3,146,TH+1.3)),(3.9,(45.3,141.5,TH+2.9),(46,152,TH+4.2)),(4.55,(44.9,140.5,TH+2.9),(34,149,TH+2.6)),(5.0,(43.9,138,TH+3.2),(31,133,TH+1.5)),(6.2,(34.5,E+4.2,TH+4.3),(28,85,40))],
 e=[(0,(34.5,E+4.2,TH+4.3),(28,85,40)),(.35,(34,E+1.6,TH+4.9),(24,70,0)),(.55,(33.8,E+1.1,TH+4.6),(24,70,0))],
 f=[(0,(24,71,1.5),(14,20,3)),(.12,(23.8,70.2,2.2),(10,30,6)),(.85,(23.5,69.4,2.2),(-20,74,7)),(1.45,(23.4,69.2,2.1),(-20,70,6)),(2.05,(22.6,67.,2.0),(2,4,4)),(3.0,(12.5,40,2.0),(2,0,5)),(3.6,(8,23,2.0),(0,0,5)),(4.25,(1.1,6.,2.0),(0,-3,2.6)),(4.65,(0,-1.2,2.0),(-2,-12,2.2)),(5.5,(-4.6,-11,2.0),(-9,-15,2.3))],
 g=[(0,(-4.6,-11.2,2.0),(-9,-15,2.3)),(.45,(-4.6,-11.3,2.05),(-11.5,-9.5,2.4)),(.9,(-4.6,-11.4,2.1),(-7,-3,2.6)),(1.35,(-4.6,-11.5,2.1),(-.4,0,2.7)),(2.5,(-4.9,-11.8,2.0),(0,0,2.9)),(2.95,(-5.3,-12.0,2.0),(-9,-3,2.6)),(3.3,(-5.6,-12.1,2.0),(-13,-8.5,2.2))],
 h=[(0,(-5.0,-9.6,2.1),(-11,-10,1.9)),(.9,(-8.6,-7.2,2.5),(NX+1,NY,1.6)),(2.0,(NX+2.0,NY+7.6,4.5),(NX+.2,NY+.2,1.3)),(3.6,(NX+1.6,NY+7.3,4.5),(NX,NY+.2,1.3)),(4.3,(NX+2.2,NY+6.6,3.9),(NX+2.2,NY+2.,1.3)),(5.2,(NX+1.6,NY+6.9,4.1),(NX+.3,NY+.4,1.4)),(8.0,(NX+.5,NY+5.0,3.1),(NX-.2,NY,1.5)),(9.4,(NX+.3,NY+4.7,2.7),(NX-.3,NY,1.6)),(10.2,(NX+.3,NY+4.7,2.6),(NX-.3,NY,1.6))])
if g in W:
    q=W[g]; T_=[k[0] for k in q]; fp=PI(T_,np.array([k[1] for k in q])); ft=PI(T_,np.array([k[2] for k in q]))
HOLD_IN=g in 'efgh'
def view(t):
    if g=='c':
        z=lambda t:3.2+(TH-3.6)*smooth(t,-.25,2.55)
        zz=z(t)
        if t<2.0:
            p=climb(zz); fw=(climb(zz+5)-climb(zz)+Vector((0,2.6,0))).normalized(); up=Vector((0,-1,.3)).normalized(); k=smooth(t,0,.9)
            if k<1: f0=(Vector((35,108.5,26))-Vector((35,101.6,2.8))).normalized(); p=Vector((35,101.6,2.8)).lerp(p,k); fw=f0.slerp(fw,k); up=Vector((0,0,1)).slerp(up,k)
            return p,fw,up
        k=smooth(t,2.0,2.7); p0=climb(z(2.0)); p1=Vector((35,E+.6,TH+2.5)); a=k*math.pi/2; p=Vector((35,p0.y+(p1.y-p0.y)*(1-math.cos(a)),p0.z+(p1.z-p0.z)*math.sin(a))); f0=(climb(z(2.0)+5)-p0+Vector((0,2.6,0))).normalized(); f1=(Vector((46,160,TH+5))-p1).normalized(); return p,f0.slerp(f1,k),Vector((0,-1,.3)).normalized().slerp(Vector((0,0,1)),k)
    if g=='e' and t>.55:
        k=(t-.55)/(D-.55); p0=Vector(fp(.55)); p1=Vector((24,71,1.5)); p=p0.lerp(p1,k); p.z=p0.z+9*k-(9+p0.z-p1.z)*k*k; f0=(Vector(ft(.55))-p0).normalized(); f1=Vector((-.19,-1,.03)).normalized(); dn=Vector((-.25,-.75,-.75)).normalized(); fw=f0.slerp(dn,smooth(k,0,.45)).slerp(f1,smooth(k,.62,1)); return p,fw,Vector((0,0,1))
    t=max(0,min(D,t)); p=Vector(fp(t)); return p,(Vector(ft(t))-p).normalized(),Vector((0,0,1))
V0=view
def _tab():
    T=np.arange(-20,int(D*120)+21)/120.; r=[V0(float(x) if g not in 'c' else max(0,min(D,float(x)))) for x in T]; A=[np.array([q[i] for q in r]) for i in range(3)]
    from scipy.ndimage import gaussian_filter1d as G
    sg=(7 if g=='e' else 14); e=np.clip(np.minimum(T,D-T)/.28,0,1)[:,None]; e=e*e*(3-2*e)
    return T,[a*(1-e)+G(a,sg,axis=0,mode='nearest')*e for a in A]
TT,VA=_tab()
def view(t): return tuple((lambda v:v if i==0 else v.normalized())(Vector([float(np.interp(t,TT,VA[i][:,k])) for k in range(3)])) for i in range(3))
dist=0; last=None; spd=0
def frame(t):
    global dist,last,spd
    p,fw,up=view(t); v=0 if last is None else (p-last).length*30; last=p.copy(); spd+=(v-spd)*.5; dist+=v/30; air=g=='e' and t>.58
    run=min(1,spd/14) if not air else 0; ph=dist/(7.5 if spd>25 else 4.6)*2*math.pi; rt=fw.cross(up).normalized(); u=rt.cross(fw).normalized()
    sn=math.sin(t*2*math.pi*3.2)*.007*(1-run)*(math.sin(t*2.1)>-.2); br=math.sin(t*2*math.pi*1.9)*.016*(1-run)
    p2=p+u*(.035*run*math.sin(ph*2)+sn+br)+rt*.015*run*math.sin(ph); q=fw.to_track_quat('-Z','Y'); m=Matrix((rt,u,-fw)).transposed(); roll=.005*run*math.sin(ph)+.006*math.sin(t*.9); m=m@Matrix.Rotation(roll,3,'Z')@Matrix.Rotation(.004*run*math.sin(ph*2+.6)+sn*.3,3,'X'); cam.rotation_quaternion=m.to_quaternion(); cam.location=p2
    for k,(e,h) in enumerate(arms):
        sd=(-1,1)[k]; a=ph+(0 if k==0 else math.pi*.85); z=-.95*math.sin(a)*run; y=.62*max(0,math.cos(a))*run-.0; rx=.16*max(0,math.cos(a))*run; x=0; ry=0; hx=-.55*max(0,math.cos(a))*run
        if air: z=-.9; y=.55; x=sd*.45; rx=.1; ry=-sd*.15; hx=.25
        idle=(1-run)*.05*math.sin(t*3.1+k*2); z+=idle
        if g=='d':
            r=smooth(t,2.65,3.05)*(1-smooth(t,4.0,4.35)); up_=smooth(t,3.15,3.6); z+=r*(-.72+.22*up_); x+=sd*(.48-.06*up_)*r; y+=r*(.66+.34*up_); hx+=-.34*r; ry+=sd*.20*r; z+=.18*r*up_
        if g=='c': y+=.62; z+=.25*run
        if g=='h':
            r=smooth(t,3.6,4.1)*(1-smooth(t,5.0,5.5)); z+=-.5*r; x+=-sd*.25*r; y+=.1*r; l=smooth(t,6.2,7.6); y+=-.15*l; 
        if g=='a' and t<.9: y+=(-.1)
        e.location=(sd*1.18+x,-2.02+y,-.10+z); e.rotation_euler=(rx,ry,0); h.rotation_euler=(hx,0,0)
    us.rotation_euler=(.05*math.sin(t*2*math.pi*6.5)*(1-run*.6)+.04*run*math.sin(ph*2),.03*math.sin(t*2*math.pi*5),0)
    # сыр: лежит -> в лапах -> во рту
    cm=cam.matrix_basis if False else Matrix.LocRotScale(cam.location,cam.rotation_quaternion,None); mouth=Matrix.Translation((.05,-2.02,-2.5))@Euler((.25,.2+.05*math.sin(t*6),.12)).to_matrix().to_4x4(); lie=Matrix.Translation(CP)@Euler((.1,.05,.5)).to_matrix().to_4x4()
    if g=='d':
        k=smooth(t,3.1,3.55); k2=smooth(t,3.9,4.3); pw=Matrix.Translation((0,-1.52,-3.25))@Euler((.35+.06*math.sin(t*9),.1,.1)).to_matrix().to_4x4(); tg=pw.lerp(mouth,k2); w=lie.lerp(cm@tg,k)
    elif g=='h': k=smooth(t,3.95,4.6); w=(cm@mouth).lerp(Matrix.Translation((NX+2.9,NY+3.55,1.75))@Euler((.1,.15,.9)).to_matrix().to_4x4(),k)
    elif g in 'efg': w=cm@mouth
    else: w=lie
    K.location,K.rotation_quaternion,_=w.decompose()
    if C: C['body'].scale=(1+.008*math.sin(t*2.4),)*2+(1+.022*math.sin(t*2.4),); C['head'].location=(9.2,-9.6,5.2+.06*math.sin(t*2.4-.5))
    if g=='h':
        for i,(e,b,h) in enumerate(P):
            f=1+.022*math.sin(t*2*math.pi*(1.25+.13*i)+i*1.9); b.scale=(f,f,1+.045*math.sin(t*2*math.pi*(1.25+.13*i)+i*1.9)); base=HR[i]
            w=math.exp(-((t-6.6)/.35)**2) if i==0 else math.exp(-((t-7.5)/.4)**2)*.6 if i==1 else 0
            h.rotation_euler=(base[0]-.10*w*math.sin(t*9)+.02*math.sin(t*3+i),base[1]+.10*w,base[2]+.22*w)
    if g=='f':
        q_=np.array([[0,56,80],[1.3,54,80],[2.15,33.5,80],[2.9,25.5,83],[3.7,20.5,88],[4.7,18.5,92]]); ten.location=(float(np.interp(t,q_[:,0],q_[:,1])),float(np.interp(t,q_[:,0],q_[:,2])),float(np.interp(t,[0,2.0,3.7,5.5],[10.2,11.2,12.3,13.6]))+.25*abs(math.sin(t*5)))
    if g=='g':
        k=smooth(t,1.25,1.7); o=1-math.exp(-((t-2.2)/.08)**2); HD.location=HB+Vector((5.5*(1-k),.9*(1-k),-1.0*(1-k)+.05*math.sin(t*7))); eye_open(C2,.35+.65*smooth(t,1.4,1.85) if o>.99 else .35+.65*o)
K.rotation_mode='QUATERNION'
if g=='f':
    so=bpy.data.objects['sun']; sd_=(so.rotation_euler.to_matrix()@Vector((0,0,1))).normalized(); ten=catcard(sd_); ten.rotation_quaternion=Euler((math.pi/2,0,0)).to_quaternion(); ten.scale=(.27,)*3; l_=bpy.data.lights.new('sp','SPOT'); l_.energy=260000; l_.color=(1,.74,.46); l_.spot_size=R(74); l_.spot_blend=.35; l_.shadow_soft_size=.22; o_=bpy.data.objects.new('sp',l_); o_.location=(27,105,12.5); o_.rotation_euler=(Vector((6,0,26))-Vector((27,105,12.5))).to_track_quat('-Z','Y').to_euler(); link(o_)
if g=='g':
    C2=cat((0,0,0),0); HD=C2['head']; 
    for o in bpy.data.objects:
        if o.parent==C2['root'] and o!=HD: o.hide_render=True
    HD.parent=None; HD.scale=(2.0,)*3; HD.rotation_euler=(R(-4),0,0); HB=Vector((0,0,2.75))-Matrix.Diagonal((2.,2.,2.))@Vector((1.95,-3.62,.70))+Vector((0.1,3.9,0)); area((-3,-7,6),(0,1,3),3,700,(1,.9,.75)); area((-1.2,-5,4.6),(0,1,3),.9,260,(1,1,1))
AN=[cam,K,us]+[x for e in arms for x in e]
HR=[tuple(p_[2].rotation_euler) for p_ in P] if g=='h' else None
if g=='h': AN+=[x for p_ in P for x in p_[1:]]
if g=='f': AN.append(ten)
if g=='g': AN+=[HD]+[l for l,_ in C2['lids']]
if C: AN+=[C['body'],C['head']]
n=int(round(D*30)); last=None
for w in range(6): frame(0)
dist=0
for f in range(-1,n+2):
    frame(f/30)
    for o in AN:
        o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_quaternion' if o.rotation_mode=='QUATERNION' else 'rotation_euler',frame=f)
        if (g=='h' and o.name.startswith('pupB')) or o.name.startswith('kotT'): o.keyframe_insert('scale',frame=f)
if g in 'b': K.hide_render=False
d=cam.data.dof; d.use_dof=True; d.aperture_fstop=.34
FO=dict(a=14,b=45,c=9,d=6,e=25,f=40,g=10,h=7)[g]; d.focus_distance=FO
if g=='c':
    for f,x in ((0,9),(58,11),(74,26),(83,30)): d.focus_distance=x; d.keyframe_insert('focus_distance',frame=f)
if g=='a':
    for f,x in ((0,16),(24,45),(72,75)): d.focus_distance=x; d.keyframe_insert('focus_distance',frame=f)
if g=='b':
    for f,x in ((0,75),(27,75),(70,45),(126,18),(150,9)): d.focus_distance=x; d.keyframe_insert('focus_distance',frame=f)
if g=='d':
    for f,x in ((0,30),(36,26),(66,10),(81,4.4),(112,4.2),(130,9),(150,12),(186,30)): d.focus_distance=x; d.keyframe_insert('focus_distance',frame=f)
if g=='h':
    for f,x in ((0,9),(27,8.5),(60,7.6),(108,7.6),(129,5),(150,6.4),(240,4.9),(306,4.7)): d.focus_distance=x; d.keyframe_insert('focus_distance',frame=f)
    d.aperture_fstop=.30
if g=='e': d.aperture_fstop=.3
if g=='c': d.aperture_fstop=1.1
dd=HERE+'/fr/'+g; os.makedirs(dd,exist_ok=True); s.render.use_motion_blur=True; s.render.motion_blur_shutter=.45
if prev: s.render.resolution_percentage=50; s.cycles.samples=5
for f in ([int(t*30) for t in prev] if prev else range(n)):
    p=dd+'/%04d.png'%f if not prev else HERE+'/pv/%s_%04d.png'%(g,f)
    if os.path.exists(p) and not prev: continue
    s.cycles.seed=f; t0=time.time(); s.frame_set(f); s.render.filepath=dd+'/_t.png'; bpy.ops.render.render(write_still=True); os.replace(dd+'/_t.png',p); print('кадр',g,f,'/',n,round(time.time()-t0,1),flush=True)
if not prev: open(dd+'/done','w').write('ok')
