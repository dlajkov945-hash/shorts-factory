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

def go(n,f):
    s.render.resolution_percentage=80; t0=time.time(); s.frame_set(f); a=time.time()-t0; s.render.filepath='/tmp/%s.png'%n; bpy.ops.render.render(write_still=True); print('ТЕСТ',n,f,round(a,1),round(time.time()-t0,1),flush=True)
go('base',150); go('base',151); s.cycles.samples=4; go('s4',152); s.cycles.samples=6
for o in bpy.data.objects:
    for m in o.modifiers:
        if m.type=='PARTICLE_SYSTEM': m.show_render=False; m.show_viewport=False
go('nohair',153); go('nohair',154)
s.cycles.use_denoising=False; go('nodn',155); s.cycles.use_denoising=True
for o in bpy.data.objects:
    if o.name.startswith('sloy'): o.hide_render=True
go('nocl',156); go('nocl',157)
