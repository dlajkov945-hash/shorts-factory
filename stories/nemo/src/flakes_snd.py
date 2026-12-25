import sys;sys.path.insert(0,'lib');from syn import *
D=26.0;m=Mix(D);g=np.random.default_rng(11);t=T(D)
m.add(bp(noise(D,4),260,1300)*(.5+.5*np.sin(t*.55))*.05,0,1,send=.2)
for a,d,ms in((0,6.6,[50,57,62,65,69]),(5.6,6.6,[46,53,58,62,69]),(11.2,6.2,[53,60,65,69,72]),(16.4,5,[48,55,60,64,70]),(20.6,5.4,[50,57,62,66,69])):m.add(pad(ms,d+1,a=1.6,r=1.8,br=.3),a,.62,send=.5)
# рост: россыпь стеклянных нот, всё выше
sc=[62,65,67,69,72,74,77,79,81,84,86,89,91,93]
x=.05;i=0
while x<11.1:
    q=x/11.2;n=sc[int(min(len(sc)-1,q*7+g.integers(0,7)))]
    m.add(celesta(n+(12 if g.random()<.25 and n<82 else 0),1.8),x,.16+.10*g.random(),pan=g.uniform(-.7,.7),send=.8)
    if i%6==0:m.add(pluck(int([50,46,53,48][int(x//2.8)%4]),2.2,.25,i),x,.22,send=.4)
    x+=.235-.11*q+(.0 if i%4 else .06);i+=1
# лёгкий треск льда
for _ in range(90):m.add(tick(.03,g.uniform(3500,7000),int(g.integers(99))),g.uniform(0,11),.05*g.random(),pan=g.uniform(-.6,.6),send=.4)
m.add(boom(2.4,62,36,.6),11.2,.5,send=.4);m.add(whoosh(2.0,200,2600,.4,2),11.0,.35,send=.4)
for s in range(9):
    if s==4:continue
    st=12.1+.14*((s*5)%9);ar=[65,69,72,77,81,84,89,93]
    for k in range(5):m.add(celesta(ar[(s+k)%8],1.6),st+k*.24,.13,pan=(s%3-1)*.6,send=.8)
for s in range(9):m.add(celesta([65,69,72,74,77,81,84,86,89][s],2),16.05+.07*s,.20,pan=(s%3-1)*.6,send=.7)
mel=[(77,17.4),(81,17.9),(84,18.4),(82,19.2),(81,19.7),(77,20.2),(79,21.0),(74,21.5),(77,22.2)]
for n,x in mel:m.add(celesta(n,2.4),x,.24,send=.7);m.add(bell(n,2.0,.4),x,.06,send=.7)
for k,n in enumerate((93,91,89,86,84,81,79,77,74,72,69,67,65,62)):m.add(celesta(n,1.5),23.3+k*.13,.15,pan=.6-.09*k,send=.8)
m.save('snd/flakes.wav',rev=3.6,wet=.95,dark=7000,fadeout=.5)
