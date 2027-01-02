import sys,re
d=sys.argv[1]; sys.path.insert(0,d); src=open(d+'/film.py').read(); src=src[:src.index("if g in 'b': K.hide_render=False")]
sys.argv=['film.py',sys.argv[2],'0']; exec(compile(src,'f','exec'))
q=[]; 
for f in range(0,n):
    frame(f/30); q.append(cam.rotation_quaternion.copy())
v=[math.degrees(q[i].rotation_difference(q[i+1]).angle) for i in range(len(q)-1)]; v=[min(x,360-x) for x in v]
j=[math.degrees((q[i].rotation_difference(q[i+1])).rotation_difference(q[i+1].rotation_difference(q[i+2])).angle) for i in range(len(q)-2)]; j=[min(x,360-x) for x in j]
print('КАМ',d[-5:],g,'макс поворот/кадр %.1f°'%max(v),'дрожь средняя %.2f°'%(sum(j)/len(j)),'макс %.1f°'%max(j))
