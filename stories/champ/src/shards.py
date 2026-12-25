from props import *
from scipy.spatial import Voronoi,Delaunay,HalfspaceIntersection,ConvexHull
from shapely.geometry import Polygon,box as sbox,Point
_p=[q for q in crv(OUT,6) if True][20:]     # стенка от донца вверх
_r=np.array([max(0,q[0]) for q in _p]); _z=np.array([q[1] for q in _p]); _u=np.concatenate([[0],np.cumsum(np.hypot(np.diff(_r),np.diff(_z)))]); U=_u[-1]
def ru(u): return np.interp(u,_u,_r)
def zu(u): return np.interp(u,_u,_z)
RB=.44
IMP=(-1.15,None)     # угол удара (рад), высота ниже
UIMP=float(np.interp(1.52,_z,_u))
def cells(n=105,seed=4,umax=None):
    rng=np.random.default_rng(seed); umax=umax or float(np.interp(2.36,_z,_u)); pts=[]
    while len(pts)<n:
        a=rng.uniform(-math.pi,math.pi); u=rng.uniform(0,umax); da=(a-IMP[0]+math.pi)%(2*math.pi)-math.pi; d=math.hypot(da*RB,u-UIMP)
        dm=.10+.17*min(1,d/.9)
        if all(math.hypot(((a-b+math.pi)%(2*math.pi)-math.pi)*RB,u-w)>dm*rng.uniform(.75,1.1) for b,w in pts): pts.append((a,u))
        elif rng.random()<.004: n-=1
    P=np.array(pts); A=P.copy(); A[:,0]*=RB; L=2*math.pi*RB
    al=[A]+[A+[s*L,0] for s in(-1,1)]; al=np.vstack(al); al=np.vstack([al,al*[1,-1],[[x,2*umax-y] for x,y in al]]); v=Voronoi(al); out=[]
    for i in range(len(A)):
        reg=v.regions[v.point_region[i]]; out.append((v.vertices[reg]/[RB,1],pts[i]))
    return out,umax
def surf(a,u,off=0.): r=ru(u)+off; return np.stack([r*np.cos(a),r*np.sin(a),zu(u)],-1)
def shardmeshes(mats,seed=4,th=.045,parent=None):
    "mats: glass, edge, paper. Возвращает список (объект,центр)"
    C,um=cells(seed=seed); res=[]; la0,la1=R(-90-72),R(-90+72)
    for poly,(ca,cu) in C:
        pg=Polygon(poly*[RB,1]).buffer(-.0025)
        if pg.is_empty or pg.area<1e-4: continue
        if pg.geom_type!='Polygon': pg=max(pg.geoms,key=lambda g:g.area)
        def tri(pg,h=.05):
            ring=[]; L=pg.exterior.length; m=max(6,int(L/h)); ring=[pg.exterior.interpolate(k/m,normalized=True).coords[0] for k in range(m)]
            x0,y0,x1,y1=pg.bounds; ins=[(x,y) for x in np.arange(x0,x1,h) for y in np.arange(y0,y1,h) if pg.buffer(-h*.45).contains(Point(x,y))]
            q=np.array(ring+ins); D=Delaunay(q); T=[t for t in D.simplices if pg.buffer(1e-4).contains(Point(q[t].mean(0)))]; return q,T,m
        q,T,m=tri(pg); a=q[:,0]/RB; u=np.clip(q[:,1],0,um); o=surf(a,u); i_=surf(a,u,-th); c=(o.mean(0)+i_.mean(0))/2
        v=np.vstack([o,i_])-c; n=len(q); f=[];mi=[]
        nrm=lambda t:np.cross(o[t[1]]-o[t[0]],o[t[2]]-o[t[0]])@(o[t[0]]*[1,1,0])
        for t in T:
            t=list(t) if nrm(t)>0 else list(t)[::-1]; f.append(tuple(t)); mi.append(0); f.append(tuple(k+n for k in t[::-1])); mi.append(1)
        ccw=pg.exterior.is_ccw
        for k in range(m):
            k2=(k+1)%m; e=(k,k2,k2+n,k+n); f.append(e if not ccw else e[::-1]); mi.append(1)
        ob=mesh('shard',v,f,None,False,parent,tuple(c)); 
        for M in mats[:2]: ob.data.materials.append(M)
        ob.data.polygons.foreach_set('material_index',mi); uv=ob.data.uv_layers.new()
        for p in ob.data.polygons:
            p.use_smooth=mi[p.index]==0
            for li in p.loop_indices: k=ob.data.loops[li].vertex_index%n; uv.data[li].uv=((a[k]+math.pi)/(2*math.pi),zu(u[k])*.36)
        # бумага этикетки на осколке
        u0,u1=np.interp([.42,1.38],_z,_u)
        for sh in(0,-2*math.pi,2*math.pi):
            lb=pg.intersection(sbox((la0+sh)*RB,u0,(la1+sh)*RB,u1))
            if lb.is_empty or lb.geom_type!='Polygon' or lb.area<1e-3: continue
            q2,T2,_=tri(lb); a2=q2[:,0]/RB; o2=surf(a2,q2[:,1],.006)-c; ff=[]
            for t in T2: 
                P=o2[t]+c; ff.append(tuple(t) if np.cross(P[1]-P[0],P[2]-P[0])@(P[0]*[1,1,0])>0 else tuple(t[::-1]))
            l=mesh('paper',o2,ff,mats[2],True,ob); uv=l.data.uv_layers.new()
            for p in l.data.polygons:
                for li in p.loop_indices: k=l.data.loops[li].vertex_index; uv.data[li].uv=((a2[k]-sh-la0)/(la1-la0),(zu(q2[k,1])-.42)/.96)
        res.append((ob,c))
    return res
def cracks(mat,parent,seed=4,r=.0024):
    "трещины по тем же границам; возвращает [(кривая,d0,d1)] расстояния от точки удара"
    C,um=cells(seed=seed); E={}; 
    for poly,_ in C:
        for k in range(len(poly)):
            p,q=poly[k],poly[(k+1)%len(poly)]; key=tuple(sorted([(round(p[0]%(2*math.pi),3),round(p[1],3)),(round(q[0]%(2*math.pi),3),round(q[1],3))]))
            if key not in E: E[key]=(p,q)
    out=[]; rng=np.random.default_rng(1)
    dist=lambda p:math.hypot(((p[0]-IMP[0]+math.pi)%(2*math.pi)-math.pi)*RB,p[1]-UIMP)
    for p,q in E.values():
        if min(p[1],q[1])<.001 or max(p[1],q[1])>um-.001: 
            if abs(p[1]-q[1])<1e-3: continue
        if dist(p)>dist(q): p,q=q,p
        L=math.hypot((p[0]-q[0])*RB,p[1]-q[1]); 
        if L<.012: continue
        n=max(3,int(L/.02)); s=np.linspace(0,1,n); jit=np.cumsum(rng.normal(0,.0085,n)); jit-=jit[0]+(jit[-1]-jit[0])*s
        a=p[0]+(q[0]-p[0])*s+jit/RB; u=np.clip(p[1]+(q[1]-p[1])*s+jit[::-1],0,um); P=surf(a,u,.004)
        c=tube('crack',P,r*rng.uniform(.6,1.25),mat,parent,1); c.data.bevel_factor_mapping_end='SPLINE'; c.data.bevel_factor_end=0; c.hide_render=True; out.append((c,dist(p),max(dist(q),dist(p)+L*.6)))
    # мелкие веточки от трещин
    base=[(p,q) for p,q in E.values() if dist(p)<1.1]
    for k in range(190):
        p,q=base[rng.integers(len(base))]; s0=rng.random(); a=np.array([(p[0]+(q[0]-p[0])*s0)*RB,p[1]+(q[1]-p[1])*s0]); th=rng.uniform(0,6.28); L=rng.uniform(.04,.16); pts=[a]
        for _ in range(7): th+=rng.normal(0,.45); pts.append(pts[-1]+L/7*np.array([math.cos(th),math.sin(th)]))
        pts=np.array(pts); u=np.clip(pts[:,1],.05,um-.02); c=tube('crack',surf(pts[:,0]/RB,u,.004),r*.5,mat,parent,1); c.data.bevel_factor_end=0; c.hide_render=True; d=dist((a[0]/RB,a[1])); out.append((c,d+.04,d+.04+L*1.5))
    return out
def grow(cr,d):
    for c,a,b in cr:
        k=(d-a)/(b-a); c.hide_render=k<=.02; c.data.bevel_factor_end=max(0.0,min(1,k))
def icechunks(mat,n=70,seed=3,parent=None,z0=.09,z1=2.3):
    rng=np.random.default_rng(seed); P=[]
    while len(P)<n:
        z=rng.uniform(z0,z1); r=rad(max(z,.2),.05)*math.sqrt(rng.random()); a=rng.uniform(0,2*math.pi)
        if rng.random()<(rad(max(z,.2))/.44)**2: P.append((r*math.cos(a),r*math.sin(a),z))
    P=np.array(P); res=[]
    for i,p in enumerate(P):
        hs=[]
        for j,q in enumerate(P):
            if j==i: continue
            nv=q-p; m=(p+q)/2; L=np.linalg.norm(nv)
            if L<1.1: nv/=L; hs.append([*nv,-(nv@m)+.006])
        rr=rad(max(p[2],.2),.05); sl=(rad(max(p[2]+.05,.2),.05)-rad(max(p[2]-.05,.2),.05))/.1
        for k in range(20):
            a=2*math.pi*k/20; nv=np.array([math.cos(a),math.sin(a),-sl]); L=np.linalg.norm(nv); w=np.array([rr*math.cos(a),rr*math.sin(a),p[2]]); nv/=L; hs.append([*nv,-(nv@w)])
        hs+= [[0,0,-1,z0],[0,0,1,-z1]]
        try: H=HalfspaceIntersection(np.array(hs),p*[.98,.98,1]); v=H.intersections; h=ConvexHull(v)
        except Exception: continue
        c=v[h.vertices].mean(0); bm=bmesh.new(); vs=[bm.verts.new(tuple(x-c)) for x in v[h.vertices]]; bmesh.ops.convex_hull(bm,input=vs); bmesh.ops.dissolve_limit(bm,angle_limit=.05,verts=bm.verts,edges=bm.edges)
        try: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=.008,segments=1,affect='EDGES')
        except Exception: pass
        me=bpy.data.meshes.new('chunk'); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('chunk',me); o.location=c; link(o,mat,False,parent); res.append((o,c))
    return res
