#include "../lib/c.h"
static float *FG; // 7 каналов 1080x1920
static float PPD; // точек на градус
typedef struct{float t0,t1;int k;float diam;v3 lc;float li;float cy;}Seg;
static Seg S[]={ // начало, конец, что, угловой размер (град), цвет света, сила
 {-0.9f,2.0f,5,21.06f,{1,.80f,.60f},.62f,900},
 {2.0f,5.0f,0,.518f,{.80f,.88f,1},.10f,560},
 {5.0f,7.8f,1,1.010f,{1,.55f,.32f},.13f,600},
 {7.8f,11.0f,2,1.899f,{.50f,.74f,1},.22f,590},
 {11.0f,15.0f,3,7.37f,{.24f,.50f,1},.42f,620},
 {15.0f,20.6f,4,17.83f,{1,.84f,.58f},.60f,790},
 {20.6f,26.4f,5,21.06f,{1,.80f,.60f},.72f,650},
 {26.4f,31.2f,6,130.f,{1,.72f,.38f},3.0f,0},
 {31.2f,34.0f,0,.518f,{.80f,.88f,1},.10f,560}};
#define NS 9
static v3 pal(const float*la,const int*c,int n,float y){if(y<=la[0])return srgb(c[0]);for(int i=0;i<n-1;i++)if(y<la[i+1]){float t=(y-la[i])/(la[i+1]-la[i]);t=t*t*(3-2*t);return mix3(srgb(c[i]),srgb(c[i+1]),t);}return srgb(c[n-1]);}
static v3 texJ(v3 p){ // Юпитер
 static const float la[]={-1,-.82f,-.66f,-.56f,-.47f,-.40f,-.33f,-.24f,-.13f,-.07f,0,.08f,.13f,.22f,.29f,.36f,.46f,.56f,.68f,.84f,1};
 static const int c[]={0x6f6660,0x8d8074,0xb9a68e,0x9a8069,0xd9c7ab,0xeadfca,0xc48b5e,0x9c5a36,0xb4764a,0xf0e6d2,0xe8d8b8,0xf4ecdc,0xb87646,0x8c4a2a,0xc99a6e,0xeee2cc,0xc3a583,0xe0d0b4,0xa8937c,0x867a70,0x6b645f};
 float lon=atan2f(p.z,p.x);float gx=lon-1.1f;if(gx>PI)gx-=2*PI;if(gx<-PI)gx+=2*PI;float gy=(p.y+.36f);
 float gd=sqrtf(gx*gx/.075f+gy*gy/.0078f); // большое пятно
 float w1=fbm3(p.x*3.2f,p.y*9,p.z*3.2f,4)-.47f;
 float w2=fbm3(p.x*8+w1*4,p.y*26,p.z*8,4)-.47f;
 float w3=fbm3(p.x*22+w2*6,p.y*60,p.z*22+w1*5,3)-.44f;
 float swirl=smooth(2.4f,1.0f,gd);
 float y=p.y+.055f*w1+.040f*w2+.016f*w3+swirl*.05f*sinf(gd*7-gx*3);
 v3 a=pal(la,c,21,y);
 float d=1+.55f*w2+.65f*w3;a=mul(a,d);
 a=mix3(a,mul(srgb(0xf2e6d2),1+.8f*w3),smooth(1.55f,1.15f,gd)*.8f*smooth(.85f,1.1f,gd));
 float in=smooth(1.05f,.85f,gd);if(in>0){float s=.5f+.5f*sinf(gd*15+atan2f(gy*3,gx)*1.0f+w3*5);a=mix3(a,mix3(srgb(0xa8432a),srgb(0xd27850),s*.7f),in);}
 for(int i=0;i<7;i++){float ox=-2.6f+i*.62f;float ex=lon-ox;if(ex>PI)ex-=2*PI;if(ex<-PI)ex+=2*PI;float ey=p.y+.555f;float q=ex*ex/.006f+ey*ey/.0009f;a=mix3(a,srgb(0xf4ece0),.75f*smooth(1.2f,.5f,q));}
 return a;}
static v3 texS(v3 p){static const float la[]={-1,-.75f,-.55f,-.4f,-.25f,-.1f,0,.1f,.22f,.36f,.5f,.66f,.8f,.93f,1};
 static const int c[]={0x8b7c62,0xa8956f,0xc4ad80,0xd8c290,0xe5d2a2,0xf0dfb4,0xf6e8c4,0xefdcae,0xdcc592,0xe3cd9c,0xcdb684,0xb9a478,0xa59676,0x8f8a7c,0x77766f};
 float w=fbm3(p.x*2.4f,p.y*20,p.z*2.4f,4)-.47f,w2=fbm3(p.x*6,p.y*70,p.z*6,3)-.44f;return mul(pal(la,c,15,p.y+.03f*w),1+.18f*w2+.12f*w);}
static v3 texN(v3 p){float w=fbm3(p.x*2.2f,p.y*7,p.z*2.2f,4)-.47f;float b=.5f+.5f*sinf(p.y*13+w*3);v3 a=mix3(srgb(0x1f4fc4),srgb(0x4f93ee),b*.7f+.3f*w+.15f);
 a=mix3(a,srgb(0x15307f),smooth(.55f,1.0f,fabsf(p.y))*.6f);
 float st=fbm3(p.x*3.5f+w*2,p.y*26+w*3,p.z*3.5f,5);float ci=smooth(.56f,.74f,st)*smooth(.75f,.3f,fabsf(p.y+.1f));a=mix3(a,V(.95f,.97f,1),ci*.85f);
 float lon=atan2f(p.z,p.x)-1.35f;float q=lon*lon/.10f+(p.y+.32f)*(p.y+.32f)/.016f;a=mul(a,1-.55f*smooth(1.3f,.6f,q));a=mix3(a,V(.9f,.95f,1),.8f*smooth(.35f,.1f,fabsf(q-1.5f))*smooth(.0f,-.25f,p.y+.36f));return a;}
static v3 texE(v3 p,float*ocean){float c=fbm3(p.x*1.7f+3,p.y*1.7f+8,p.z*1.7f+1,6);float land=smooth(.49f,.52f,c);float dry=fbm3(p.x*3+9,p.y*3,p.z*3,4);
 v3 l=mix3(srgb(0x2f6a35),srgb(0xc2a064),smooth(.4f,.6f,dry+.25f*(1-fabsf(p.y)*1.6f)-.1f));v3 o=mix3(srgb(0x0a2f78),srgb(0x1a62a8),smooth(.42f,.5f,c));v3 a=mix3(o,l,land);
 a=mix3(a,V(.95f,.97f,1),smooth(.80f,.88f,fabsf(p.y)+.12f*(dry-.5f)));float w=fbm3(p.x*2+5,p.y*3,p.z*2,3);float cl=fbm3(p.x*3.2f+w*2.4f,p.y*5.5f+w*2,p.z*3.2f+4,6);cl=smooth(.47f,.66f,cl);*ocean=(1-land)*(1-cl);return mix3(a,V(1,1,1),cl*.92f);}
static v3 texM(v3 p){float w=fbm3(p.x*2.1f+4,p.y*2.1f,p.z*2.1f+2,5);v3 a=mix3(srgb(0xe08a52),srgb(0x8a4324),smooth(.45f,.62f,w));a=mul(a,.8f+.5f*fbm3(p.x*9,p.y*9,p.z*9,3));return mix3(a,V(.95f,.95f,1),smooth(.86f,.90f,p.y));}
static v3 texL(v3 p){float w=fbm3(p.x*1.8f+2,p.y*1.8f+1,p.z*1.8f,4);return mul(mix3(V(.85f,.84f,.80f),V(.40f,.41f,.44f),smooth(.45f,.6f,w)),1);}
static v3 rot(v3 p,float ax,float ay,float az){float c=cosf(az),s=sinf(az);p=V(c*p.x-s*p.y,s*p.x+c*p.y,p.z);c=cosf(ax);s=sinf(ax);p=V(p.x,c*p.y-s*p.z,s*p.y+c*p.z);c=cosf(ay);s=sinf(ay);return V(c*p.x+s*p.z,p.y,-s*p.x+c*p.z);}
static float ringd(float r,float*br){ // плотность колец, r в радиусах планеты
 float d=0;if(r<1.24f||r>2.27f){*br=0;return 0;}
 if(r<1.53f)d=.16f+.10f*smooth(1.24f,1.53f,r);else if(r<1.95f)d=.92f;else if(r<2.03f)d=.05f;else d=.72f;
 if(r>2.206f&&r<2.218f)d=.08f;d*=smooth(1.24f,1.27f,r)*smooth(2.27f,2.255f,r);
 float n=vn2(r*150,3.3f)*.5f+vn2(r*420,9.1f)*.3f+vn2(r*47,1.2f)*.4f;*br=.62f+.62f*n;return d*(.80f+.25f*n);}
// цвет планеты поверх неба
static void planet(int k,float cx,float cy,float R,float t,float vis){
 v3 L=norm(V(-.60f,.42f,.70f));int x0=0,x1=W-1,y0=0,y1=(int)(1470*SC);float ext=k==4?2.35f*R:R+3;
 if(cx-ext>0)x0=(int)(cx-ext);if(cx+ext<W)x1=(int)(cx+ext);if(cy-ext>0)y0=(int)(cy-ext);if(cy+ext<y1)y1=(int)(cy+ext);
 float rx=k==4?.42f:.12f,rz=k==4?.72f:k==5?.10f:k==3?.4f:.3f;  // наклон
 v3 rn=V(0,1,0);{ // нормаль колец в мировых осях: обратный поворот
  float c=cosf(-rx),s=sinf(-rx);rn=V(rn.x,c*rn.y-s*rn.z,s*rn.y+c*rn.z);c=cosf(-rz);s=sinf(-rz);rn=V(c*rn.x-s*rn.y,s*rn.x+c*rn.y,rn.z);}
 #pragma omp parallel for schedule(dynamic,8)
 for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float u=(x+.5f-cx)/R,v=-(y+.5f-cy)/R,r2=u*u+v*v;float r=sqrtf(r2);float al=sat((1-r)*R+.5f);
  v3 col=V(0,0,0);float zf=-9;
  if(al>0){float z=sqrtf(fmaxf(1-r2,0));v3 n=V(u,v,z);zf=z;float nl=dot(n,L);v3 p=rot(n,rx,t*(k==0||k==2?.05f:.085f)+(k==5?-.25f:k==3?-.2f:k==2?2.1f:0),rz);v3 a;float oc=0;
   if(k==0)a=texL(p);else if(k==1)a=texM(p);else if(k==2)a=texE(p,&oc);else if(k==3)a=texN(p);else if(k==4)a=texS(p);else a=texJ(p);
   float li=smooth(-.10f,.55f,nl)*(.35f+.75f*sat(nl))+.012f;
   if(k==4){float dn=dot(L,rn);float q=-dot(n,rn)/dn;if(q>0){v3 h=add(n,mul(L,q));float br;float d=ringd(len(h),&br);li*=1-.78f*d;}}
   col=mul(a,li*1.55f);if(k==2){v3 hh=norm(add(L,V(0,0,1)));col=add(col,mul(V(1,.95f,.8f),oc*powf(sat(dot(n,hh)),60)*1.2f));}
   v3 atm=k==2?V(.35f,.6f,1):k==3?V(.3f,.55f,1):k==1?V(1,.6f,.4f):V(1,.85f,.65f);float fr=powf(1-z,3.2f);col=add(col,mul(atm,fr*sat(nl+.25f)*(k==0?0:k==2||k==3?1.0f:.28f)));
   if(k>=4)col=mul(col,1-.45f*fr);}
  if(k==4){ // кольца: луч (u,v,+inf) вниз по z
   float q=-(rn.x*u+rn.y*v)/rn.z;v3 h=V(u,v,q);float rr=len(h),br;float d=ringd(rr,&br);
   if(d>0){float b=dot(h,L),cc=dot(h,h)-1;float sh=1;if(b<0){float ds=b*b-cc;sh=1-smooth(-.02f,.02f,ds);}
    v3 rc=mul(mix3(srgb(0xd9c49c),srgb(0xbfae92),smooth(1.5f,2.2f,rr)),br*(.05f+1.05f*sh));float a=d;
    if(q>zf||al<=0){col=mix3(col,rc,a);al=al+(1-al)*a;if(al>0&&zf<-5)col=rc;}
    else {float na=al+(1-al)*a;if(al<1)col=mix3(rc,col,al/na);al=na;}}}
  overpx(x,y,col,al*vis);}}
int main(int c,char**v){F0=atoi(v[1]);F1=atoi(v[2]);SC=c>4?atof(v[4]):1;W=(int)(1080*SC);H=(int)(1920*SC);FPS=30;PPD=36*SC;initfb();
 FG=malloc(1080*1920*7*4);FILE*f=fopen("txt/planets_fg.f","rb");if(fread(FG,4,1080*1920*7,f)==0)return 1;fclose(f);
 Layer q=loadl("txt/pl_q.l"),nt=loadl("txt/pl_n.l"),en=loadl("txt/pl_e.l"),nm[7],sb[7];char b[99];for(int i=0;i<7;i++){sprintf(b,"txt/pl_%d.l",i);nm[i]=loadl(b);if(i){sprintf(b,"txt/pl_%ds.l",i);sb[i]=loadl(b);}}
 float*ST=calloc((size_t)W*H*3,4);{ // звёзды и млечный путь
  #pragma omp parallel for
  for(int y=0;y<(int)(1450*SC);y++)for(int x=0;x<W;x++){float X=x/SC,Y=y/SC;float d=(X*.55f+Y*.83f-760)/210;float m=expf(-d*d)*(.35f+1.3f*powf(fbm2(X/120+3,Y/120,5),2))*smooth(.62f,.35f,fbm2(X/70+9,Y/70+2,5)*expf(-d*d*3)+.05f);float*p=ST+3*((size_t)y*W+x);p[0]=m*.050f;p[1]=m*.052f;p[2]=m*.075f;}
  for(int i=0;i<1500;i++){float X=h2(i,1)*1080,Y=h2(i,2)*1440,m=powf(h2(i,3),9)*2.6f+.05f;float r=.7f+m*.45f;v3 cc=mix3(V(1,.8f,.6f),V(.65f,.8f,1),h2(i,4));
   for(int yy=(int)((Y-4)*SC);yy<=(Y+4)*SC;yy++)for(int xx=(int)((X-4)*SC);xx<=(X+4)*SC;xx++)if(xx>=0&&yy>=0&&xx<W&&yy<H){float dx=(xx+.5f)/SC-X,dy=(yy+.5f)/SC-Y;float g=m*expf(-(dx*dx+dy*dy)/(r*r));float*p=ST+3*((size_t)yy*W+xx);p[0]+=g*cc.x;p[1]+=g*cc.y;p[2]+=g*cc.z;}}}
 int list=!strcmp(v[3],"list");if(!list)openout(v[3]);
 for(int fr=F0;fr<F1;fr++){float t=list?atof(v[5+fr]):fr/FPS;
  int s=0;for(int i=0;i<NS;i++)if(t>=S[i].t0)s=i;
  // свет от текущей и прошлой планеты
  v3 Lc=V(0,0,0);float Li=0;float PX[2],PY[2],PR[2];int PK[2],np=0;float pv[2];
  for(int i=0;i<NS;i++){float a=S[i].t0,e=S[i].t1;if(t<a||t>=e+.0f)continue;float up=(i==1||i==8)?1:easeout((t-a)/(S[i].k>=4?1.7f:1.1f));float dn=(i==NS-1||i==0||S[i+1].k==6||i==7)?0:ease((t-(e-.45f))/.45f);
   float R=S[i].diam*PPD*.5f;float ext=S[i].k==4?1.65f*R:R;float hy=(1440*SC+ext);float cy=S[i].cy*SC-(t-a)*3*SC;cy=mixf(hy,cy,up);cy=mixf(cy,hy,dn*dn);
   float cx=(540+(S[i].k==0?30:S[i].k==1?40:0)+(t-a-1.5f)*3)*SC;float l=S[i].li*sat(1-(cy-S[i].cy*SC)/(hy-S[i].cy*SC));
   if(S[i].k==6)l=S[i].li*ease((t-a)/3.6f);Lc=add(Lc,mul(S[i].lc,l));Li+=l;PX[np]=cx;PY[np]=cy;PR[np]=R;PK[np]=S[i].k;pv[np]=1;np++;}
  float stv=1/(1+Li*3.0f);
  // небо
  #pragma omp parallel for schedule(dynamic,16)
  for(int y=0;y<(int)(1475*SC);y++)for(int x=0;x<W;x++){float X=x/SC,Y=y/SC;float g=Y/1450;float*st=ST+3*((size_t)y*W+x);
   float tw=.85f+.15f*sinf(t*3+X*.7f+Y*1.3f);v3 cc=V(.0045f+.012f*g*g,.0075f+.017f*g*g,.019f+.032f*g*g);cc=add(cc,mul(V(st[0],st[1],st[2]),stv*tw));
   cc=add(cc,mul(V(1,.55f,.24f),.05f*powf(g,9)));
   for(int i=0;i<np;i++)if(PK[i]!=6){float dx=(x-PX[i]),dy=(y-PY[i]);float d=sqrtf(dx*dx+dy*dy)/PR[i];float a=fmaxf(d-1,0);cc=add(cc,mul(Lc,.055f*expf(-a*(PK[i]>=4?1.6f:.55f))+.030f*powf(g,3)));}
   px(x,y,cc);}
  for(int i=0;i<np;i++)if(PK[i]!=6)planet(PK[i],PX[i],PY[i],PR[i],t,1);
  if(s==7){float q=(t-S[7].t0);float R=1900*SC;float cy=mixf(1450*SC+R,900*SC,powf(sat(q/3.9f),1.7f));
   #pragma omp parallel for schedule(dynamic,16)
   for(int y=0;y<(int)(1475*SC);y++)for(int x=0;x<W;x++){float dx=(x-W*.5f),dy=(y-cy);float d=(sqrtf(dx*dx+dy*dy)-R)/SC;float an=atan2f(dx,-dy)*1900;
    float fl=fbm3(an/130,t*.8f,3,4);float cor=expf(-fmaxf(d,0)/(60+160*fl))*(.35f+1.6f*fl)*.9f;v3 cc=mul(V(1,.36f,.08f),d>0?cor*1.4f:0);float*p=FB+3*((size_t)y*W+x);p[0]+=cc.x;p[1]+=cc.y;p[2]+=cc.z;
    if(d<2){float gx=dx/SC,gy=(y-cy)/SC;float w=fbm3(gx/90,gy/90,t*.7f,3);float n=fbm3(gx/34+w*3,gy/34+w*2,t*1.1f+5,4);float m=smooth(.30f,.72f,n);float lim=1-expf(d/170)*.45f;v3 su=mix3(V(1.0f,.16f,.02f),V(2.6f,1.25f,.38f),m);float big=fbm3(gx/300,gy/300,t*.25f,3);su=mul(su,(.75f+1.3f*big)*lim*1.05f);overpx(x,y,su,sat(1-d*.5f));}}}
  // тонкие облака
  #pragma omp parallel for schedule(dynamic,16)
  for(int y=0;y<(int)(1475*SC);y++)for(int x=0;x<W;x++){float X=x/SC,Y=y/SC;float w=fbm2(X/400+t*.012f,Y/160,3);float n=fbm2(X/330+w*1.6f+t*.030f,Y/70+w*2,5);float a=smooth(.50f,.80f,n)*smooth(250,1000,Y)*.42f;if(a<=0)continue;overpx(x,y,add(V(.006f,.009f,.018f),mul(Lc,.16f+.10f*n)),a);}
  // двор: альбедо * свет + свечение
  float tv=.7f+.3f*vn2(t*7,1);
  #pragma omp parallel for schedule(static)
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){int sx=(int)(x/SC),sy=(int)(y/SC);if(sx>1079)sx=1079;if(sy>1919)sy=1919;float*p=FG+7*((size_t)sy*1080+sx);if(p[6]<=0)continue;float al=p[6];
   float topa=sy>5?FG[7*((size_t)(sy-5)*1080+sx)+6]:0;float rim=sat(al-topa);float dep=smooth(1380,1900,sy);float near=.55f+.55f*dep;
   v3 A=V(p[0],p[1],p[2]);v3 li=add(V(.014f,.020f,.040f),mul(Lc,.62f*near));v3 cc=mulv(A,li);float lum=(p[0]+p[1]+p[2])/3;
   cc=add(cc,mul(Lc,rim*.55f));cc=add(cc,mul(mulv(V(p[3],p[4],p[5]),V(1.25f,1.0f,.85f)),(s==7?1/(1+Li*.5f):1)*1.15f));
   if(p[5]>p[3]*1.15f)cc=mul(cc,.6f+.7f*tv);
   if(lum>.55f&&sy>1545){float sp=h2(sx/2,sy/2);if(sp>.9965f)cc=add(cc,mul(Lc,.9f*(0.5f+.5f*sinf(t*4+sp*9000))));}
   // дымка вдали
   cc=mix3(cc,add(V(.010f,.014f,.026f),mul(Lc,.16f)),.55f*smooth(1470,1385,sy)*(sx>330&&sx<760?1:.4f));
   overpx(x,y,cc,al);}
  // качели и хвост
  {float an=.16f*sinf(t*1.9f);float ox=815,oy=1488,Ln=128;for(int s2=-1;s2<=1;s2+=2){float ax=ox+s2*30,ay=oy,bx=ax+Ln*sinf(an),by=ay+Ln*cosf(an);for(int k=0;k<=260;k++){float q=k/260.f;float X=(ax+(bx-ax)*q)*SC,Y=(ay+(by-ay)*q)*SC;overpx((int)X,(int)Y,add(V(.01f,.012f,.018f),mul(Lc,.18f)),.9f);if(SC>.7f)overpx((int)X+1,(int)Y,add(V(.01f,.012f,.018f),mul(Lc,.18f)),.7f);}}
   float bx=ox+Ln*sinf(an),by=oy+Ln*cosf(an);for(int yy=(int)((by-5)*SC);yy<=(by+5)*SC;yy++)for(int xx=(int)((bx-40)*SC);xx<=(bx+40)*SC;xx++)overpx(xx,yy,yy<(by-1)*SC?add(V(.02f,.025f,.04f),mul(Lc,.55f)):add(V(.008f,.005f,.003f),mul(V(.4f,.2f,.1f),.25f*Li)),1);
   float tx=582+30,ty=1782,ta=.9f+.55f*sinf(t*(Li>.3f?13:7));for(int k=0;k<=60;k++){float q=k/60.f;float X=tx+52*q*cosf(ta*q),Y=ty-52*q*sinf(ta*q);float r=(7-3.5f*q);for(int yy=(int)((Y-r)*SC);yy<=(Y+r)*SC;yy++)for(int xx=(int)((X-r)*SC);xx<=(X+r)*SC;xx++){float d=hypotf(xx/SC-X,yy/SC-Y);overpx(xx,yy,add(V(.004f,.003f,.002f),mulv(V(.25f,.10f,.032f),mul(Lc,.62f))),sat(r-d+.5f));}}}
  // пар изо рта
  for(int i=0;i<3;i++){float ph=fmodf(t+i*.9f,2.7f)/2.7f;float X=508+ph*46,Y=1600-ph*60,r=8+ph*30,a=.10f*(1-ph)*sat(ph*8);for(int yy=(int)((Y-r)*SC);yy<=(Y+r)*SC;yy++)for(int xx=(int)((X-r)*SC);xx<=(X+r)*SC;xx++){float d=hypotf(xx/SC-X,yy/SC-Y)/r;if(d<1)overpx(xx,yy,add(V(.05f,.06f,.08f),mul(Lc,.8f)),a*(1-d*d)*(1-d*d));}}
  // снег
  for(int i=0;i<420;i++){float z=.35f+h2(i,7);float sp=(46+30*h2(i,8))*z;float X=fmodf(h2(i,5)*1200+t*(16*z)+22*sinf(t*.8f*z+i),1140)-30,Y=fmodf(h2(i,6)*2000+t*sp,1960)-20;float r=1.0f+z*z*1.9f;float a=.30f+.35f*z;v3 cc=add(V(.05f,.055f,.07f),mul(Lc,.95f));float dl=hypotf(X-336,Y-1400);cc=add(cc,mul(V(1,.62f,.3f),.7f*expf(-dl/110)));
   for(int yy=(int)((Y-r-1)*SC);yy<=(Y+r+1)*SC;yy++)for(int xx=(int)((X-r-1)*SC);xx<=(X+r+1)*SC;xx++){float d=hypotf((xx+.5f)/SC-X,(yy+.5f)/SC-Y);overpx(xx,yy,cc,a*smooth(r+.8f,r*.3f,d));}}
  bloom(.55f,.10f,.16f);
  // засветка в белое на солнце и выход к луне
  if(s==7){float w=smooth(30.1f,31.15f,t);if(w>0){
   #pragma omp parallel for
   for(size_t i=0;i<(size_t)W*H;i++){FB[3*i]+=w*w*9;FB[3*i+1]+=w*w*8;FB[3*i+2]+=w*w*7;}}}
  if(s==8){float w=1-smooth(31.2f,32.3f,t);if(w>0){w=w*w*w;
   #pragma omp parallel for
   for(size_t i=0;i<(size_t)W*H;i++){FB[3*i]+=w*9;FB[3*i+1]+=w*8;FB[3*i+2]+=w*7;}}}
  finish(fr,.55f,1.1f,1);
  if(s==0)drawl(q,540,300,t<.02f?1:1-smooth(1.8f,2.0f,t));
  if(s==1){drawl(nm[0],540,250,smooth(2.1f,2.4f,t)*(1-smooth(4.7f,5,t)));drawl(nt,540,330,smooth(2.5f,2.9f,t)*(1-smooth(4.7f,5,t)));}
  if(s>=2&&s<=7){float a=smooth(S[s].t0+.25f,S[s].t0+.6f,t)*(1-smooth(S[s].t1-(s==7?1.3f:.3f),S[s].t1-(s==7?.9f:0),t));int k=S[s].k;float yy=k==4?120:k==5?150:250;drawl(nm[k],540,yy,a);drawl(sb[k],540,yy+68,a);}
  if(s==8)drawl(en,540,250,smooth(32.1f,32.5f,t));
  wm();
  if(list){sprintf(b,"prev/pl_%02d.ppm",fr);saveppm(b);}else put();}
 if(PIPE)pclose(PIPE);return 0;}
