"рендер одного спуска: python3 rnd.py <номер 0..9 или 10> [время,время для пробы]"
from gorka import *
i=int(sys.argv[1]); prev=[float(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else None
bpy.context.preferences.edit.keyframe_new_interpolation_type='LINEAR'
if i<10: s,tr,rig,legs,arms,cam=scene(i,6); D=HOLD[i]+RIDE[i]; fn=lambda t:pose(i,tr,rig,legs,arms,cam,t); hold=HOLD[i]+.35
else: F=final_scene(6); s,tr,rig,legs,arms,cam,by=F; D=3.3; fn=lambda t:final_pose(F,t); hold=1.3
n=int(round(D*30)); d=HERE+'/fr/r%02d'%i; os.makedirs(d,exist_ok=True); info=[]
W=None
if 0:
    W=empty('mir'); tops=[o for o in bpy.data.objects if o.parent is None and o not in (W,cam,rig) and o.type!='LIGHT']
    for o in tops: o.parent=W
for f in range(-1,n+2):
    info.append(fn(f/30))
    if W: q=rig.location.copy(); W.location=-q; cam.location=cam.location-q; rig.location=(0,0,0); W.keyframe_insert('location',frame=f)
    for o in (cam,rig): o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_quaternion',frame=f)
    cam.data.keyframe_insert('lens',frame=f)
    for o in legs: o.keyframe_insert('rotation_euler',frame=f)
    if i==10: arms[1].keyframe_insert('location',frame=f); arms[1].keyframe_insert('rotation_euler',frame=f)
if i<10: np.save(d+'/info.npy',np.array(info[1:n+1]))
s.render.use_motion_blur=True; s.render.motion_blur_shutter=.5
L=[int(t*30) for t in prev] if prev else range(n)
for f in L:
    p=d+'/%04d.png'%f if not prev else HERE+'/pv/v%02d_%04d.png'%(i,f)
    if os.path.exists(p) and not prev: continue
    s.render.resolution_percentage=90 if f/30<hold else 80; s.cycles.samples=5 if f/30<hold else 4; s.cycles.seed=f; t0=time.time(); s.frame_set(f); s.render.filepath=d+'/_t.png'; bpy.ops.render.render(write_still=True); os.replace(d+'/_t.png',p); print('кадр',i,f,'/',n,round(time.time()-t0,1),flush=True)
if not prev: open(d+'/done','w').write('ok')
