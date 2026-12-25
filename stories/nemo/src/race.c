#include "../lib/c.h"
#define NB 6
#define R 36.f
typedef struct{int k;float x1,y1,x2,y2,r,w,ph;int n;float hit;}Ob; // 0 капсула,1 колокол/штырь,2 крестовина,3 ездящая планка
static Ob O[400];static int NO=0;static float YF=8350;
static float bx[NB],by[NB],vx[NB],vy[NB],an[NB],om[NB];static float ft[NB];static int hitev=0;static float hitst[64][4];static int nhs;
static void cap(float a,float b,float c,float d,float r){O[NO++]=(Ob){0,a,b,c,d,r,0,0,0,0};}
static void peg(float a,float b,float r){O[NO++]=(Ob){1,a,b,0,0,r,0,0,0,0};}
static void cross_(float a,float b,float L,float w,int n,float ph){O[NO++]=(Ob){2,a,b,L,0,17,w,ph,n,0};}
static void mov(float a,float b,float L,float amp,float w,float ph){O[NO++]=(Ob){3,a,b,L,amp,17,w,ph,0,0};}
static void build(void){
 float y=900;for(int i=0;i<4;i++){if(i%2==0)cap(30,y,770-20*i,y+150,17);else cap(1050,y,330+20*i,y+150,17);if(i%2==0)peg(960,y+120,24);else peg(130,y+120,24);y+=290;}
 y=2180;for(int j=0;j<7;j++)for(int i=0;i<6;i++){float x=130+i*164+(j%2?82:0);if(x<1010)peg(x,y+j*150,19);}
 cap(30,3330,330,3440,17);cap(1050,3330,750,3440,17);
 cross_(540,3680,165,1.9f,4,0);cross_(265,3990,150,-2.3f,3,.4f);cross_(815,3990,150,2.3f,3,.9f);cross_(540,4300,165,-2.0f,4,.2f);
 cap(30,4560,430,4760,17);cap(1050,4560,650,4760,17); // воронка
 for(int i=0;i<5;i++){float yy=4990+i*165;if(i%2)cap(700,yy,1050,yy-70,17);else cap(380,yy,30,yy-70,17);peg(i%2?430:650,yy-14,22);}
 for(int i=0;i<4;i++){mov(540,5930+i*210,120,250,1.5f+.25f*i,i*1.7f);}
 for(int i=0;i<3;i++){peg(150,6030+i*210,24);peg(930,6030+i*210,24);}
 cap(30,6780,300,6900,17);cap(1050,6780,780,6900,17);
 cross_(540,7120,235,1.25f,5,0);
 for(int j=0;j<4;j++)for(int i=0;i<5;i++){float x=170+i*185+(j%2?92:0);if(x<960)peg(x,7480+j*165,j%2?26:21);}
 cap(30,8110,240,8200,17);cap(1050,8110,840,8200,17);}
static void solve(int i,float qx,float qy,float r,float e,float svx,float svy,int o){float dx=bx[i]-qx,dy=by[i]-qy,d=hypotf(dx,dy);if(d>=R+r||d<1e-4f)return;float nx=dx/d,ny=dy/d;bx[i]=qx+nx*(R+r);by[i]=qy+ny*(R+r);float rx=vx[i]-svx,ry=vy[i]-svy;float vn=rx*nx+ry*ny;if(vn<0){float j=-(1+e)*vn;vx[i]+=j*nx;vy[i]+=j*ny;if(vn<-90){O[o].hit=1;if(nhs<60){hitst[nhs][0]=bx[i];hitst[nhs][1]=-vn;hitst[nhs][2]=O[o].k;hitst[nhs][3]=i;nhs++;}}}
 float tx=-ny,ty=nx;float vt=rx*tx+ry*ty+om[i]*R*0;float dv=(vt-om[i]*R);om[i]+=dv/R*.12f;vx[i]-=tx*dv*.018f;vy[i]-=ty*dv*.018f;}
static void step1(float t,float dt,int open){
 for(int i=0;i<NB;i++){vy[i]+=1150*dt;float s=hypotf(vx[i],vy[i]);if(s>1050){vx[i]*=1050/s;vy[i]*=1050/s;}vx[i]*=.99985f;bx[i]+=vx[i]*dt;by[i]+=vy[i]*dt;an[i]+=om[i]*dt;
  if(!open&&by[i]>560-R){by[i]=560-R;vy[i]*=-.3f;}
  if(bx[i]<30+R){bx[i]=30+R;vx[i]=fabsf(vx[i])*.55f;}if(bx[i]>1050-R){bx[i]=1050-R;vx[i]=-fabsf(vx[i])*.55f;}
  if(by[i]>YF+420-R){by[i]=YF+420-R;vy[i]*=-.35f;vx[i]*=.995f;}}
 for(int o=0;o<NO;o++){Ob*q=&O[o];float yb=q->y1;for(int i=0;i<NB;i++){if(fabsf(by[i]-yb)>420)continue;
   if(q->k==0){float dx=q->x2-q->x1,dy=q->y2-q->y1;float h=clampf(((bx[i]-q->x1)*dx+(by[i]-q->y1)*dy)/(dx*dx+dy*dy),0,1);solve(i,q->x1+dx*h,q->y1+dy*h,q->r,.32f,0,0,o);}
   else if(q->k==1)solve(i,q->x1,q->y1,q->r,q->r>23?.80f:.52f,0,0,o);
   else if(q->k==2){for(int a=0;a<q->n;a++){float A=q->ph+q->w*t+a*2*PI/q->n;float ex=cosf(A),ey=sinf(A);float h=clampf((bx[i]-q->x1)*ex+(by[i]-q->y1)*ey,0,q->x2);solve(i,q->x1+ex*h,q->y1+ey*h,q->r,.35f,-ey*h*q->w,ex*h*q->w,o);}}
   else {float cx=q->x1+q->y2*sinf(q->w*t+q->ph),sv=q->y2*q->w*cosf(q->w*t+q->ph);float h=clampf(bx[i]-cx,-q->x2,q->x2);solve(i,cx+h,q->y1,q->r,.45f,sv,0,o);}}}
 for(int i=0;i<NB;i++)for(int j=i+1;j<NB;j++){float dx=bx[i]-bx[j],dy=by[i]-by[j],d=hypotf(dx,dy);if(d>=2*R||d<1e-4f)continue;float nx=dx/d,ny=dy/d,p=(2*R-d)*.5f;bx[i]+=nx*p;by[i]+=ny*p;bx[j]-=nx*p;by[j]-=ny*p;float vn=(vx[i]-vx[j])*nx+(vy[i]-vy[j])*ny;if(vn<0){float J=-.5f*(1.55f)*vn;vx[i]+=J*nx;vy[i]+=J*ny;vx[j]-=J*nx;vy[j]-=J*ny;if(vn<-90&&nhs<60){hitst[nhs][0]=(bx[i]+bx[j])/2;hitst[nhs][1]=-vn;hitst[nhs][2]=5;nhs++;}}}}
#define TG 3.4f
static double simT=0,outT=0;static int slowm=0;static double twO=-1;
static float camy=300,camv=0;static int rk[NB];static float rx_[NB];static float tw=-1;static int win=-1;
static void reset(int seed){for(int i=0;i<NB;i++){bx[i]=165+i*150+(h2(seed,i)-.5f)*46;by[i]=440+h2(seed,i+9)*30;vx[i]=(h2(seed,i+20)-.5f)*30;vy[i]=0;an[i]=h2(seed,i+30)*6;om[i]=0;ft[i]=-1;rk[i]=i;rx_[i]=i;}camy=-330;tw=-1;win=-1;simT=0;twO=-1;for(int o=0;o<NO;o++)O[o].hit=0;}
static void frame_(int f,float *lead){(void)f;int NS_=10;if(slowm){float my=0;for(int i=0;i<NB;i++)if(by[i]>my)my=by[i];if(my>YF-330&&(win<0||simT-tw<.22f))NS_=3;}float t=simT;outT=f/60.0;nhs=0;for(int o=0;o<NO;o++)O[o].hit*=.88f;for(int s=0;s<NS_;s++)step1(t+s/600.f,1/600.f,t+s/600.f>TG);simT+=NS_/600.0;
 for(int i=0;i<NB;i++)if(ft[i]<0&&by[i]>YF){ft[i]=t;if(win<0){win=i;tw=t;twO=outT;}}
 int id[NB];for(int i=0;i<NB;i++)id[i]=i;for(int a=0;a<NB;a++)for(int b=a+1;b<NB;b++){float ya=ft[id[a]]>=0?1e6-ft[id[a]]:by[id[a]],yb=ft[id[b]]>=0?1e6-ft[id[b]]:by[id[b]];if(yb>ya){int q=id[a];id[a]=id[b];id[b]=q;}}
 for(int a=0;a<NB;a++)rk[id[a]]=a;float ty=by[id[0]]*.55f+by[id[1]]*.27f+by[id[2]]*.18f;if(win>=0)ty=YF+60;if(t<TG)ty=570;float target=ty-900;camy+=(target-camy)*(t<TG?.0f:.075f);if(camy>YF-1250)camy+=(YF-1250-camy)*.3f;if(camy<-330)camy=-330;for(int i=0;i<NB;i++)rx_[i]+=(rk[i]-rx_[i])*.14f;*lead=by[id[0]];}
static v3 BC[NB];
static float BW[1024][4];
static void stripes(float s,float w,v3*c){float q=fmodf(s+w*.9f+20000,62)/62;float a=smooth(.0f,.05f,q)*(1-smooth(.5f,.55f,q));*c=mix3(V(.92f,.93f,.96f),V(.72f,.03f,.05f),a);}
static void capsule(float x1,float y1,float x2,float y2,float r,int mode,float glow){y1-=camy;y2-=camy;float ax=fminf(x1,x2)-r-16,bx_=fmaxf(x1,x2)+r+16,ay=fminf(y1,y2)-r-26,by_=fmaxf(y1,y2)+r+26;if(by_<0||ay>1920)return;float dx=x2-x1,dy=y2-y1,L=hypotf(dx,dy)+1e-5f;float ux=dx/L,uy=dy/L;float up=uy*0+(ux<0?-1:1);
 #pragma omp parallel for
 for(int y=(int)fmaxf(ay*SC,0);y<(int)fminf(by_*SC,H);y++)for(int x=(int)fmaxf(ax*SC,0);x<(int)fminf(bx_*SC,W);x++){float X=(x+.5f)/SC,Y=(y+.5f)/SC;float s=(X-x1)*ux+(Y-y1)*uy;float w=((X-x1)*-uy+(Y-y1)*ux)*up;float cs=clampf(s,0,L);float px_=X-x1-ux*cs,py_=Y-y1-uy*cs;float d=hypotf(px_,py_);
  float al=sat((r-d)*SC+.5f);
  if(al>0){float nx=px_/r,ny=py_/r,nz=sqrtf(fmaxf(1-nx*nx-ny*ny,0));v3 c;if(mode==0)stripes(s,w,&c);else if(mode==1)c=mix3(V(.10f,.38f,.80f),V(.65f,.90f,1.0f),.5f+.5f*sinf(s*.09f));else c=mix3(V(.75f,.42f,.06f),V(1,.72f,.2f),.5f+.5f*sinf(s*.12f));
   float df=sat(nx*-.40f+ny*-.62f+nz*.67f);float sp=powf(sat(nx*-.33f+ny*-.50f+nz*.80f),30);v3 o=add(mul(c,.16f+.95f*df),V(sp*.55f,sp*.55f,sp*.6f));o=add(o,mul(c,glow*.9f));overpx(x,y,o,al);}
  if(mode==0&&fabsf(uy)<.8f&&s>-r*.4f&&s<L+r*.4f){float th=9+5*vn2(s*.035f+x1,3)+3*sinf(s*.07f);float edge=smooth(-r*.4f,r*1.2f,s)*(1-smooth(L-r*1.2f,L+r*.4f,s));float top=-w-r*.62f;float q=top-th*edge;float a=sat((th*edge-fabsf(top-th*.35f*edge)*.9f)*SC*.7f+.3f)*smooth(0,.15f,edge);if(w<0&&a>0&&q<4){float l=.62f+.38f*sat(top/th);overpx(x,y,V(.80f*l,.88f*l,1.0f*l),a);}}}}
static void shadowdisc(float X,float Y,float r,float a){Y-=camy;for(int y=(int)((Y-r)*SC);y<=(Y+r)*SC;y++)for(int x=(int)((X-r)*SC);x<=(X+r)*SC;x++){float d=hypotf((x+.5f)/SC-X,(y+.5f)/SC-Y);overpx(x,y,V(.002f,.004f,.012f),a*smooth(r,r*.35f,d));}}
static void disc(float X,float Y,float r,v3 c,float ang,int mode,float gl,int sticker){ // 0 украшение-штырь, 1 шарик-гонщик
 for(int y=(int)((Y-r-2)*SC);y<=(Y+r+2)*SC;y++)for(int x=(int)((X-r-2)*SC);x<=(X+r+2)*SC;x++){float u=((x+.5f)/SC-X)/r,w=((y+.5f)/SC-Y)/r,d=sqrtf(u*u+w*w);float al=sat((1-d)*r*SC+.5f);if(al<=0)continue;float z=sqrtf(fmaxf(1-d*d,0));v3 k=c;
  if(mode==1){float ca=cosf(ang),sa=sinf(ang);float px_=u*ca+w*sa,py_=-u*sa+w*ca;float lat=asinf(clampf(py_,-1,1)),lon=atan2f(px_,z);
   float b=smooth(.34f,.30f,fabsf(lat));float zz=fabsf(fmodf(lon*3.2f+20,1)-.5f)*2;float zg=smooth(.10f,.06f,fabsf(fabsf(lat)-.10f-.12f*zz+.02f)); k=mix3(k,sticker>5?V(.05f,.16f,.60f):V(.95f,.95f,.98f),(b*(1-smooth(.26f,.30f,fabsf(lat)))*0+zg*.92f));float ln=smooth(.035f,.02f,fabsf(fabsf(lat)-.44f));k=mix3(k,V(1,.80f,.30f),ln*.9f);}
  float df=sat(u*-.42f+w*-.60f+z*.68f);float sp=powf(sat(u*-.34f+w*-.48f+z*.81f),55);float fr=powf(1-z,3);v3 o=mul(k,.20f+1.0f*df);o=add(o,V(sp,sp,sp));o=add(o,mul(add(mul(k,.5f),V(.06f,.10f,.2f)),fr*.8f));float win_=smooth(.10f,.05f,fabsf(u+.30f-w*.1f))*0;(void)win_;o=add(o,mul(k,gl*1.6f));overpx(x,y,o,al);}}
static void ball(int i,float X,float Y,float r,float ang){ // шарик с колпачком
 float ca=sinf(ang),sa=-cosf(ang);for(int k=0;k<14;k++){float q=r*(.93f+.017f*k);disc(X+ca*q,Y+sa*q,r*.17f,V(.95f,.66f,.18f),0,0,0,0);}
 disc(X,Y,r,BC[i],ang,1,0,1+i);}
int main(int c,char**v){build();
 static const int hx[NB]={0xe01b24,0x1f6bff,0x18b84a,0xffc400,0xa23bff,0xe9f0fa};for(int i=0;i<NB;i++)BC[i]=srgb(hx[i]);
 float ld;if(!strcmp(v[1],"seeds")){slowm=1;int a=atoi(v[2]),b=atoi(v[3]);for(int sd=a;sd<b;sd++){reset(sd);int ch=0,last=-1,lc=0;float mx=0;for(int f=0;f<60*70;f++){frame_(f,&ld);int l=0;for(int i=0;i<NB;i++)if(rk[i]==0)l=i;if(l!=last&&f>240&&win<0){ch++;if(by[l]>7000)lc++;}last=l;}
   float s=99,th=99;int al=1;for(int i=0;i<NB;i++){if(ft[i]<0)al=0;else{if(i!=win&&ft[i]<s)s=ft[i];if(ft[i]>mx)mx=ft[i];}}(void)th;printf("%d победил %d время %.1f отрыв %.2f смен %d в конце %d все %d %.1f\n",sd,win,tw,s-tw,ch,lc,al,mx);}return 0;}
 int seed=atoi(getenv("SEED"));F0=atoi(v[1]);F1=atoi(v[2]);SC=c>4?atof(v[4]):1;W=1080*SC;H=1920*SC;FPS=60;initfb();
 reset(seed);slowm=1;
 if(!strcmp(v[3],"ev")){FILE*f=fopen("seg/race.ev","w");for(int k=F0;k<F1;k++){frame_(k,&ld);for(int i=0;i<nhs;i++)fprintf(f,"%.4f %.1f %.1f %.0f\n",k/60.f,hitst[i][0],hitst[i][1],hitst[i][2]);}fprintf(f,"-1 %f %d 0\n",twO,win);fclose(f);printf("%f %d\n",twO,win);return 0;}
 Layer a=loadl("txt/rc_1.l"),w1,w2=loadl("txt/rc_e.l");
 int list=!strcmp(v[3],"list");if(!list)openout(v[3]);char nm[99];
 for(int i=0;i<150;i++){BW[i][0]=h2(i,1)*1080;BW[i][1]=h2(i,2)*2600;BW[i][2]=18+h2(i,3)*h2(i,4)*95;BW[i][3]=h2(i,5);}
 float*BG=malloc((size_t)W*H*12);int cur=0;int k=0;
 for(int fr=F0;fr<F1;fr++){int F=list?(int)(atof(v[5+k++])*60):fr;while(cur<=F){frame_(cur,&ld);cur++;}float t=simT,to=F/60.f;
  #pragma omp parallel for
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){float X=x/SC,Y=y/SC;float g=Y/1920;float n=fbm2(X/300,(Y+camy*.35f)/300,3);v3 q=mix3(V(.012f,.030f,.075f),V(.020f,.075f,.085f),g);q=mul(q,.55f+.9f*n);float*p=FB+3*((size_t)y*W+x);p[0]=q.x;p[1]=q.y;p[2]=q.z;}
  for(int i=0;i<150;i++){float dep=.25f+.45f*(BW[i][2]/113);float Y=fmodf(BW[i][1]-camy*dep,2600);if(Y<0)Y+=2600;Y-=300;float X=BW[i][0],r=BW[i][2];if(Y<-120||Y>2040)continue;static const int bc[]={0xff8a30,0xffc050,0xff4a4a,0x4aa8ff,0x55e08a,0xffe6b0};v3 cc=srgb(bc[(int)(BW[i][3]*5.99f)]);float al=.066f*(.6f+.4f*sinf(t*1.7f+i))*(40/(r+22));for(int y=(int)((Y-r)*SC);y<=(Y+r)*SC;y++)for(int x=(int)((X-r)*SC);x<=(X+r)*SC;x++){float d=hypotf((x+.5f)/SC-X,(y+.5f)/SC-Y)/r;float g=smooth(1,.90f,d)*(.75f+.5f*d*d);if(g>0)addpx(x,y,mul(cc,al*g*1.7f));}}
  // боковые столбы
  capsule(8,camy-60,8,camy+1980,24,0,0);capsule(1072,camy-60,1072,camy+1980,24,0,0);
  if(t<TG)capsule(20,577,1060,577,16,2,0);else{float q=(t-TG)*3;if(q<1)capsule(20-q*1100,577,1060-q*1100,577,16,2,0);}
  // тени
  for(int o=0;o<NO;o++){Ob*q=&O[o];float Y=q->y1-camy;if(Y<-400||Y>2320)continue;if(q->k==1)shadowdisc(q->x1+9,q->y1+16,q->r*1.35f,.5f);else if(q->k==0){float L=hypotf(q->x2-q->x1,q->y2-q->y1);int n=L/12;for(int i=0;i<=n;i++)shadowdisc(q->x1+(q->x2-q->x1)*i/n+10,q->y1+(q->y2-q->y1)*i/n+18,22,.16f);}}
  for(int i=0;i<NB;i++)shadowdisc(bx[i]+10,by[i]+18,R*1.3f,.5f);
  // финиш
  {float Y0=YF-camy;if(Y0<1950){for(int y=(int)fmaxf((Y0-26)*SC,0);y<fminf((Y0+26)*SC,H);y++)for(int x=(int)(32*SC);x<(int)(1048*SC);x++){int i=(int)((x/SC)/26),j=(int)((y/SC-Y0+26)/26);overpx(x,y,(i+j)%2?V(.9f,.92f,.95f):V(.02f,.02f,.03f),.92f);}
    for(int y=(int)fmaxf((Y0+380)*SC,0);y<H;y++)for(int x=0;x<W;x++){float X=x/SC,Y=y/SC;float s=Y0+412+9*sinf(X/90)+5*sinf(X/37);if(Y>s){float q=sat((Y-s)/200);overpx(x,y,mix3(V(.80f,.88f,1),V(.28f,.40f,.70f),q),1);}}}}
  for(int o=0;o<NO;o++){Ob*q=&O[o];float Y=q->y1-camy;if(Y<-400||Y>2320)continue;
   if(q->k==0)capsule(q->x1,q->y1,q->x2,q->y2,q->r,0,q->hit*.25f);
   else if(q->k==1){disc(q->x1,Y,q->r,q->r>23?V(.95f,.12f,.16f):V(.95f,.62f,.14f),0,0,q->hit,0);if(q->hit>.05f){float rr=q->r+34*(1-q->hit);for(int y=(int)((Y-rr-4)*SC);y<=(Y+rr+4)*SC;y++)for(int x=(int)((q->x1-rr-4)*SC);x<=(q->x1+rr+4)*SC;x++){float d=hypotf((x+.5f)/SC-q->x1,(y+.5f)/SC-Y);float g=smooth(4,0,fabsf(d-rr))*q->hit*.9f;if(g>0)addpx(x,y,mul(V(1,.75f,.35f),g));}}}
   else if(q->k==2){for(int a2=0;a2<q->n;a2++){float A=q->ph+q->w*t+a2*2*PI/q->n;capsule(q->x1,q->y1,q->x1+cosf(A)*q->x2,q->y1+sinf(A)*q->x2,q->r,1,q->hit*.4f);}disc(q->x1,Y,30,V(.95f,.66f,.18f),0,0,q->hit*.5f,0);}
   else {float cx=q->x1+q->y2*sinf(q->w*t+q->ph);capsule(cx-q->x2,q->y1,cx+q->x2,q->y1,q->r,2,q->hit*.4f);}}
  for(int i=0;i<NB;i++){float Y=by[i]-camy;if(Y>-80&&Y<2000)ball(i,bx[i],Y,R,an[i]);}
  // снег
  for(int i=0;i<160;i++){float z=.4f+h2(i,7)*.8f;float Y=fmodf(h2(i,6)*2100+t*90*z-camy*(.6f+.6f*z),2100);if(Y<0)Y+=2100;Y-=60;float X=h2(i,5)*1080+24*sinf(t*z+i);float r=1.5f+2.2f*z;for(int y=(int)((Y-r)*SC);y<=(Y+r)*SC;y++)for(int x=(int)((X-r)*SC);x<=(X+r)*SC;x++){float d=hypotf((x+.5f)/SC-X,(y+.5f)/SC-Y);overpx(x,y,V(.8f,.88f,1),.5f*smooth(r,r*.2f,d));}}
  // место в гонке
  float hd=smooth(TG,TG+.6f,t)*(win>=0?1-smooth(twO+1.3f,twO+1.7f,to):1);
  if(hd>.01f)for(int p=NB-1;p>=0;p--)for(int i=0;i<NB;i++)if(rk[i]==p){float X=165+rx_[i]*150,Y=mixf(-60,120,hd);float r=rk[i]==0?40:31;for(int y=(int)((Y-r-8)*SC);y<=(Y+r+8)*SC;y++)for(int x=(int)((X-r-8)*SC);x<=(X+r+8)*SC;x++){float d=hypotf((x+.5f)/SC-X,(y+.5f)/SC-Y);overpx(x,y,rk[i]==0?V(1,.72f,.18f):V(.01f,.02f,.05f),(rk[i]==0?1:.75f)*sat((r+7-d)*SC));}disc(X,Y,r,BC[i],0,1,0,1+i);}
  // победитель
  float wq=win>=0?to-twO-1.5f:-1;if(wq>0){float a2=smooth(0,.5f,wq)*.72f;
   #pragma omp parallel for
   for(size_t i=0;i<(size_t)W*H*3;i++)FB[i]*=1-a2;
   for(int i=0;i<130;i++){float vx_=(h2(i,41)-.5f)*1500,vy_=-900-1100*h2(i,42);float q=wq;float X=540+vx_*q*(1-.18f*q),Y=980+vy_*q+900*q*q*.75f;if(Y>1960||q<=0)continue;float A=q*(4+8*h2(i,43))+i;float w=13*fabsf(cosf(A))+3,h=17;v3 cc=BC[i%NB];for(int y=(int)((Y-h)*SC);y<=(Y+h)*SC;y++)for(int x=(int)((X-w)*SC);x<=(X+w)*SC;x++)overpx(x,y,mul(cc,.6f+.5f*fabsf(sinf(A))),.95f);}
   float r=190*backout(wq/.55f);if(r>4){for(int y=0;y<H;y++)for(int x=0;x<W;x++){float dx=(x+.5f)/SC-540,dy=(y+.5f)/SC-900;float d=hypotf(dx,dy);float ray=.5f+.5f*sinf(atan2f(dy,dx)*12+to*1.1f);float g=.20f*expf(-(d-r)/130)*(.4f+ray)*(d>r);if(g>.001f)addpx(x,y,mul(mix3(BC[win],V(1,.9f,.7f),.4f),g));}ball(win,540,900,r,.16f*sinf(to*2.4f));}}
  bloom(.85f,.12f,.10f);finish(F,.40f,.7f,1);
  drawl(a,540,560,1-smooth(3.0f,3.4f,t));
  if(wq>0){static int lw=-1;if(lw!=win){sprintf(nm,"txt/rc_w%d.l",win);w1=loadl(nm);lw=win;}drawl(w1,540,1240,smooth(.25f,.6f,wq));drawl(w2,540,1335,smooth(.8f,1.15f,wq));}
  wm();if(list){sprintf(nm,"prev/rc_%02d.ppm",fr);saveppm(nm);}else put();}
 if(PIPE)pclose(PIPE);}
