"""Рендер шота ключевыми кадрами + точная промежуточная сборка по глубине.
shot(name,dur,apply,step,...) : apply(t) ставит сцену на время t (сек, местное)"""
from lib3d import *
import OpenEXR,cv2,json
FPS=30
def movers(): return [o for o in bpy.context.scene.objects if o.pass_index>0]
def track(objs,start=1):
    "помечает движущиеся предметы номерами"
    for i,o in enumerate(objs): o.pass_index=start+i
    return start+len(objs)
def cam_mat(sc,cam):
    bpy.context.view_layer.update(); V=np.array(cam.matrix_world.inverted()); r=sc.render; H=r.resolution_y*r.resolution_percentage/100; W=r.resolution_x*r.resolution_percentage/100
    f=cam.data.lens/36*H    # sensor_fit VERTICAL
    return V,f,W,H
def depth_of(pos):
    "из точки в мире оставляем только глубину, остальное восстановим по камере"
    bpy.context.view_layer.update(); V=np.array(bpy.context.scene.camera.matrix_world.inverted(),np.float32); z=-(pos@V[2,:3]+V[2,3]); z[np.abs(pos).sum(2)==0]=0; return z.astype(np.float32)
def aux(path):
    s=bpy.context.scene; vl=s.view_layers[0]; c=s.cycles; cam=s.camera
    keep=(c.samples,c.use_denoising,c.filter_width if hasattr(c,'filter_width') else None,cam.data.dof.use_dof,vl.material_override,c.use_adaptive_sampling,s.render.use_motion_blur)
    m=bpy.data.materials.get('ovr') or emis('ovr',(1,1,1),1)
    c.samples=1; c.use_denoising=False; c.use_adaptive_sampling=False; c.filter_width=.01; cam.data.dof.use_dof=False; vl.material_override=m
    vl.use_pass_position=True; vl.use_pass_object_index=True
    i=s.render.image_settings; old=(getattr(i,'media_type',None),i.file_format)
    try: i.media_type='MULTI_LAYER_IMAGE'
    except Exception: pass
    i.file_format='OPEN_EXR_MULTILAYER'; i.color_depth='32'; i.exr_codec='ZIPS'
    pc=s.render.resolution_percentage; s.render.resolution_percentage=pc*2; s.render.filepath='/tmp/aux_%d.exr'%os.getpid(); bpy.ops.render.render(write_still=True); s.render.resolution_percentage=pc
    if old[0]: i.media_type=old[0]
    i.file_format=old[1]; i.color_depth='16'
    c.samples,c.use_denoising,fw,cam.data.dof.use_dof,vl.material_override,c.use_adaptive_sampling,_=keep; c.filter_width=1.5
    vl.use_pass_position=False; vl.use_pass_object_index=False
    ex=OpenEXR.File(s.render.filepath,separate_channels=True); ch=ex.parts[0].channels if len(ex.parts)==1 else {k:v for p in ex.parts for k,v in p.channels.items()}
    g=lambda suf:[ch[k].pixels for k in ch if k.endswith(suf)][0]
    pos=np.dstack([g('Position.X'),g('Position.Y'),g('Position.Z')]).astype(np.float32); ids=np.rint(g('Object Index.X')).astype(np.int32)
    np.savez(path,z=depth_of(pos),ids=ids.astype(np.uint16))
def shot(name,dur,apply,step=4,only=None,keys=None,pct=100,samples=32,prev=None):
    """prev=[t...] : только пробные кадры"""
    s=bpy.context.scene; s.cycles.samples=samples; s.cycles.use_light_tree=name[:3] in("s4a","s4b","s4c","s10b","s15","s2","s3") or name in("s2","s3","s15","s10b"); cam=s.camera; d=HERE+'/fr/'+name; os.makedirs(d,exist_ok=True); s.render.resolution_percentage=pct
    if prev is not None:
        for t in prev: apply(t); s.frame_set(int(t*FPS)+1); still(HERE+'/pv/%s_%05.2f.png'%(name,t))
        return
    n=int(round(dur*FPS)); K=sorted(set(keys if keys else list(range(0,n,step))+[n-1])); mv=movers()
    M=np.zeros((n,len(mv)+1,4,4),np.float64); M[:,0]=np.eye(4); C=[]
    for f in range(n):
        apply(f/FPS); bpy.context.view_layer.update()
        for i,o in enumerate(mv): M[f,i+1]=np.array(o.matrix_world)
        V,fc,W,H=cam_mat(s,cam); C.append((V,fc))
    np.savez(d+'/track.npz',M=M,idx=np.array([0]+[o.pass_index for o in mv]),V=np.array([c[0] for c in C]),f=np.array([c[1] for c in C]),keys=np.array(K),W=W,H=H,n=n)
    s.render.image_settings.color_depth='16'
    if os.environ.get('AUX'):
        for k in K: apply(k/FPS); aux(d+'/a%04d.npz'%k)
        print('глубина готова',name,len(K),flush=True); return
    for k in (only if only else K):
        p=d+'/k%04d.png'%k
        if os.path.exists(p) and os.path.exists(d+'/a%04d.npz'%k): continue
        t0=time.time(); apply(k/FPS); s.cycles.seed=7
        aux(d+'/a%04d.npz'%k); t1=time.time(); s.render.filepath=d+'/_t.png'; bpy.ops.render.render(write_still=True); os.replace(d+'/_t.png',p); print(name,k,'/',n,'глубина',round(t1-t0,1),'кадр',round(time.time()-t1,1),flush=True)
    open(d+'/done','w').write('ok')
def args(default=()):
    a=sys.argv[1:]; return a
