# «В пещере горного короля» (Григ, 1875): ноты -> путь кубика, каждый удар ровно в ноту
import random,sys,json,math
B,Cs,D,E,Fs,G,A=59,61,62,64,66,67,69
A1=[(59,1),(61,1),(62,1),(64,1),(66,1),(62,1),(66,2),(65,1),(61,1),(65,2),(64,1),(60,1),(64,2),
    (59,1),(61,1),(62,1),(64,1),(66,1),(62,1),(66,1),(71,1),(69,1),(66,1),(62,1),(66,1),(69,4)]
B1=[(66,1),(68,1),(70,1),(71,1),(73,1),(70,1),(73,2),(74,1),(70,1),(74,2),(73,1),(70,1),(73,2),
    (66,1),(68,1),(70,1),(71,1),(73,1),(70,1),(73,2),(74,1),(70,1),(74,2),(73,4)]
seq=[(n,l,0) for n,l in A1]+[(n,l,1) for n,l in A1]+[(n,l,2) for n,l in B1]+[(n+0,l,3) for n,l in A1]+[(n+12,l,4) for n,l in A1]
tot=sum(l for _,l,_ in seq);t=.9;notes=[];pos=0
for n,l,s in seq:
    notes.append((t,n,l,s));e=pos/tot
    for q in range(int(l)): t+=.262*(1-e)**1.25+.092; pos+=1;e=pos/tot
end=t
print(len(notes),'нот, конец',round(end,2),'мин. шаг',min(b[0]-a[0] for a,b in zip(notes,notes[1:])))
S=46 # сторона кубика
def V(t): # скорость растёт вместе с темпом
    k=min(1,max(0,(t-.9)/(end-.9)));return 760+820*k
sys.setrecursionlimit(9000)
def box(x0,y0,x1,y1,p): return (min(x0,x1)-p,min(y0,y1)-p,max(x0,x1)+p,max(y0,y1)+p)
def hit(a,b): return a[0]<b[2] and a[2]>b[0] and a[1]<b[3] and a[3]>b[1]
best=None
def run(seed):
    r=random.Random(seed);N=len(notes);paths=[];walls=[];st=[]
    # состояние: точка, направление; на ноте отражаем одну ось
    x,y,dx,dy=0.,0.,1,1
    i=0;x0,y0=x-V(0)*.707*.9,y-V(0)*.707*.9
    choice=[None]*N;pts=[(0.,x0,y0)];dirs=[(1,1)];cnt=0
    paths=[[box(x0+(x-x0)*k/4,y0+(y-y0)*k/4,x0+(x-x0)*(k+1)/4,y0+(y-y0)*(k+1)/4,S/2-2) for k in range(4)]]
    pos=[(x,y)]
    while i<N-1:
        cnt+=1
        if cnt>60000:return None
        if choice[i] is None:
            o=[0,1];r.shuffle(o);
            # держим путь идущим вниз
            if r.random()<.30:o.sort(key=lambda q:-(dirs[i][1]*(-1 if q==1 else 1)))
            choice[i]=o
        ok=False
        while choice[i]:
            ax=choice[i].pop();dx,dy=dirs[i];x,y=pos[i];
            if ax==0: w=box(x+dx*(S/2+9),y-24,x+dx*(S/2+9),y+24,0);w=(w[0]-9,w[1],w[2]+9,w[3]);nd=(-dx,dy)
            else: w=box(x-24,y+dy*(S/2+9),x+24,y+dy*(S/2+9),0);w=(w[0],w[1]-9,w[2],w[3]+9);nd=(dx,-dy)
            dt=notes[i+1][0]-notes[i][0];v=V(notes[i][0])*.7071
            nx,ny=x+nd[0]*v*dt,y+nd[1]*v*dt
            # путь по кусочкам
            pb=[box(x+(nx-x)*k/6,y+(ny-y)*k/6,x+(nx-x)*(k+1)/6,y+(ny-y)*(k+1)/6,S/2-2) for k in range(6)]
            if any(hit(w,p) for P in paths[-90:] for p in (P if isinstance(P,list) else [P])):continue
            if any(hit(p,q) for q in walls[-90:] for p in pb):continue
            if any(hit(p,w) for p in pb[1:]):continue
            ok=True;break
        if ok:
            walls.append(w);paths.append(pb);dirs.append(nd);pos.append((nx,ny));i+=1
            if i<N:choice[i]=None
        else:
            choice[i]=None;i-=1
            if i<0:return None
            walls.pop();paths.pop();dirs.pop();pos.pop()
    return pos,dirs,walls,cnt
for sd in range(2500):
    q=run(sd)
    if q:
        pos,dirs,walls,c=q;h=max(p[1] for p in pos)-min(p[1] for p in pos);w=max(p[0] for p in pos)-min(p[0] for p in pos)
        sc=w
        if best is None or sc<best[0]:best=(sc,sd,q);print(sd,c,'ширина',round(w),'высота',round(h))
_,sd,(pos,dirs,walls,c)=best
with open('seg/square.txt','w') as f:
    f.write(f"{len(pos)} {end}\n")
    for i,(p,d) in enumerate(zip(pos,dirs)):
        w=walls[i] if i<len(walls) else (p[0]-24,p[1]+S/2,p[0]+24,p[1]+S/2+18)
        t,n,l,s=notes[i];f.write(f"{t} {p[0]} {p[1]} {w[0]} {w[1]} {w[2]} {w[3]} {n} {s} {l}\n")
json.dump(notes,open('seg/square.json','w'))
