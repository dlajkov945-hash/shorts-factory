import sys; sys.path.insert(0,'/home/claude/champ')
from drv import *; from room import *
A=sys.argv; which=A[1]; prev=[float(x) for x in A[2].split(',')] if len(A)>2 and A[2]!='go' else None
s=reset(16); s.cycles.diffuse_bounces=2; PC=int(A[3]) if len(A)>3 else 50; SP=int(A[4]) if len(A)>4 else (16 if prev else 32)
Q=room(full_flutes=(which=='s15')); cam=camera(50); tz=Q.tz
def go(n,d,ap,step,**k): shot(n,d,ap,step,pct=PC if prev else 100,samples=SP,prev=prev,**k)
hands=[c for e in(Q.clock.h,Q.clock.m) for c in e.children]
def foc(p): cam.data.dof.focus_distance=(Vector(cam.location)-Vector(p)).length
if which=='s4a':
    track(hands)
    def ap(t):
        k=t/1.4; Q.clock.set(18*60+8+70*k); aim(cam,(-4.6+2.6*k,-19.5+2.6*k,13.9-.5*k),(1.2+.5*k,6,10.4),0,32,None,1.6); foc((0,1,8))
    go('s4a',1.4,ap,4)
if which=='s4b':
    def ap(t): k=t/.75; aim(cam,(-3.6+.9*k,-4.2+.5*k,12.4-.5*k),(-1.7,1.9,8.75),-4+3*k,45,None,1.0); foc((-1.8,.7,9.0))
    go('s4b',.75,ap,4)
if which=='s4c':
    def ap(t): k=t/.95; aim(cam,(6.2+1.0*k,-3.6+1.2*k,10.6+.9*k),(12.4,14.2,12.4+.8*k),3-3*k,46,None,.8); foc((10.6,9.6,11.5))
    go('s4c',.95,ap,4)
if which=='s10b':
    track(hands)
    def ap(t): k=smooth(t,-.3,2.2); Q.clock.set(23*60+50+t*.4); aim(cam,(1.6+.7*k,-6.6+1.3*k,10.1+.4*k),(2.3+.5*k,8,11.4+1.2*k),0,42,None,1.0); a=Vector((3.1,-.2,9.6)); b=Vector((3.4,22,17.5)); f=smooth(t,.55,1.35); cam.data.dof.focus_distance=lerp((Vector(cam.location)-a).length,(Vector(cam.location)-b).length,f)
    go('s10b',2.0,ap,4)
if which=='s15':
    s.cycles.max_bounces=10; s.cycles.transmission_bounces=10; track(hands)
    B=bottle((1.1,-1.55,tz),(0,0,R(-6)),opaque=True); frost(B,.17)
    gl=[m for m in bpy.data.materials if m.name.startswith('fluteg')][0]; lm=[m for m in bpy.data.materials if m.name.startswith('champ')][0]
    fg,fl=flute(gl,fill=1.05,lm=lm,name='ff'); F=[(2.35,-2.0),(.05,-2.35),(2.9,-.9)]
    fg.location=(*F[0],tz); fl.location=(*F[0],tz)
    for x,y in F[1:]: inst(fg,(x,y,tz)); inst(fl,(x,y,tz))
    bm_=pbr('bb',(1,.93,.72),.05,coat=1,em=(1,.8,.4),ems=.35); b0=sphere('bb0',.5,(0,0,-90),bm_,2); rg=np.random.default_rng(4); BB=[]
    for (x,y) in F:
        for k in range(70):
            st=k%7; a=st*.9; r=.10*(st%3)/2+.02; BB.append((inst(b0,(0,0,-90),(0,0,0),rg.uniform(.016,.034)),x+r*math.cos(a),y+r*math.sin(a),rg.random(),rg.uniform(.42,.6)))
        for k in range(46): a=rg.uniform(0,6.28); r=.225*math.sqrt(rg.random()); inst(b0,(x+r*math.cos(a),y+r*math.sin(a),tz+2.87),(0,0,0),rg.uniform(.02,.045))
    # серпантин
    sm=[pbr('serp%d'%i,c,.4,coat=.3) for i,c in enumerate([(.75,.08,.06),(.85,.60,.12)])]
    for q,(x0,y0,mi) in enumerate([(-.9,-3.0,0),(3.9,-2.7,1)]):
        pts=[(x0+.16*th*.35+.22*math.cos(th),y0+.10*th*.3+.22*math.sin(th),tz+.10+.05*abs(math.sin(th*.5))) for th in np.linspace(0,19,150)]; v=[];f=[]
        for p in pts: v+= [(p[0],p[1],p[2]-.075),(p[0],p[1],p[2]+.075)]
        for i in range(len(pts)-1): f.append((2*i,2*i+2,2*i+3,2*i+1))
        mesh('serp',v,f,sm[mi],True)
    area((-3,-7,tz+5),(1.2,-1.6,tz+1.5),2.0,190,(1,.80,.58)); area((6,-.2,tz+3.4),(1.2,-1.6,tz+1.6),1.0,90,(1,.62,.32))
    track([b[0] for b in BB],10)
    def ap(t):
        Q.clock.set(23*60+59)
        for o,x,y,ph,sp in BB: u=(ph+t*sp)%1.; o.location=(x*1.,y,tz+1.16+u*1.70)
        k=smooth(t,-1,4.4); aim(cam,(-2.0+2.0*k,-9.6+1.0*k,tz+2.7-.15*k),(1.35,-1.4,tz+1.72),0,46,None,.75); foc((1.2,-2.0,tz+1.6))
    go('s15',3.9,ap,5)
