#include "../lib/c.h"
static int N;static float ND[400][10],TE;
static v3 SCol[6];
static float hp2(float x,float y,float*id,float*edge){int i=(int)floorf(x),j=(int)floorf(y);float d1=9,d2=9;int bi=0,bj=0;for(int b=-1;b<=1;b++)for(int a=-1;a<=1;a++){float px_=i+a+.15f+.7f*h2(i+a,j+b),py_=j+b+.15f+.7f*h2(i+a+77,j+b-31);float d=(px_-x)*(px_-x)+(py_-y)*(py_-y);if(d<d1){d2=d1;d1=d;bi=i+a;bj=j+b;}else if(d<d2)d2=d;}*id=h2(bi*3+1,bj*5+2);*edge=sqrtf(d2)-sqrtf(d1);return sqrtf(d1);}
static float cx_,cy_,Z;
#define SX(x) (((x)-cx_)*Z+540)
#define SY(y) (((y)-cy_)*Z+900)
static inline float rbox(float x,float y,float hx,float hy,float r){float qx=fabsf(x)-hx+r,qy=fabsf(y)-hy+r;return hypotf(fmaxf(qx,0),fmaxf(qy,0))+fminf(fmaxf(qx,qy),0)-r;}
int main(int c,char**v){F0=atoi(v[1]);F1=atoi(v[2]);SC=c>4?atof(v[4]):1;W=1080*SC;H=1920*SC;FPS=60;initfb();
 FILE*f=fopen("seg/square.txt","r");if(fscanf(f,"%d %f",&N,&TE)!=2)return 1;for(int i=0;i<N;i++)for(int k=0;k<10;k++)if(fscanf(f,"%f",&ND[i][k])!=1)return 1;fclose(f);
 SCol[0]=V(.10f,.45f,1.0f);SCol[1]=V(.05f,.85f,.75f);SCol[2]=V(.55f,.25f,1.0f);SCol[3]=V(1.0f,.22f,.55f);SCol[4]=V(1.0f,.45f,.08f);SCol[5]=V(1,.8f,.3f);
 // сглаженная камера: заранее
 int NF=(int)((TE+4)*60);float*CX=malloc(NF*4),*CY=malloc(NF*4),*PX_=malloc(NF*4),*PY_=malloc(NF*4);
 for(int i=0;i<NF;i++){float t=i/60.f;int k=0;while(k<N-1&&t>=ND[k+1][0])k++;float x,y;if(t<ND[0][0]){float vx=(ND[1][1]-ND[0][1]);(void)vx;float q=ND[0][0]-t;float sp=760*.7071f;float dx=1,dy=1;x=ND[0][1]-dx*sp*q;y=ND[0][2]-dy*sp*q;}else if(k>=N-1){x=ND[N-1][1];y=ND[N-1][2];}else{float q=(t-ND[k][0])/(ND[k+1][0]-ND[k][0]);x=mixf(ND[k][1],ND[k+1][1],q);y=mixf(ND[k][2],ND[k+1][2],q);}PX_[i]=x;PY_[i]=y;}
 for(int i=0;i<NF;i++){float sx=0,sy=0,s=0;for(int j=-34;j<=46;j++){int q=i+j;q=q<0?0:q>=NF?NF-1:q;float w=expf(-(j-5)*(j-5)/(2*15.f*15.f));sx+=PX_[q]*w;sy+=PY_[q]*w;s+=w;}CX[i]=sx/s;CY[i]=sy/s;}
 Layer a=loadl("txt/sq_1.l"),b=loadl("txt/sq_2.l");int list=!strcmp(v[3],"list");if(!list)openout(v[3]);char nm[99];
 for(int fr=F0;fr<F1;fr++){int F=list?(int)(atof(v[5+fr])*60):fr;float t=F/60.f;int Fi=F<NF?F:NF-1;float prog=sat((t-1)/(TE-1));
  Z=mixf(1.95f,1.30f,ease(prog));if(t>TE)Z=mixf(1.30f,.95f,ease((t-TE)/2.4f));cx_=CX[Fi];cy_=CY[Fi];
  int k=-1;for(int i=0;i<N;i++)if(t>=ND[i][0])k=i;int sec=k<0?0:(int)ND[k][8];float since=k<0?9:t-ND[k][0];v3 col=SCol[sec];if(k>=0&&sec>0){int first=k;while(first>0&&(int)ND[first-1][8]==sec)first--;float q=smooth(0,.8f,t-ND[first][0]);col=mix3(SCol[sec-1],SCol[sec],q);}
  float shake=(k==N-1?14*expf(-since*5):0)+2.2f*prog*expf(-since*22);cx_+=shake*sinf(t*90);cy_+=shake*cosf(t*77);
  float lx=SX(PX_[Fi]),ly=SY(PY_[Fi]);float beat=expf(-since*7);float fin=t>TE-.3f?smooth(TE-.35f,TE,t)*expf(-(t-TE+.35f)*.9f):0;fin=t>=ND[N-1][0]?expf(-since*1.2f):0;
  #pragma omp parallel for schedule(static)
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){float X=x/SC,Y=y/SC;float wx=(X-540)/Z+cx_*.55f,wy=(Y-900)/Z+cy_*.55f;float id,e;hp2(wx/150,wy/150,&id,&e);float id2,e2;hp2(wx/420+9,wy/420,&id2,&e2);
   float dx=X-lx,dy=Y-ly,d=sqrtf(dx*dx+dy*dy);float li=1/(1+(d/260)*(d/260));li*=1+.6f*beat;float fac=.25f+.95f*id*id2+.25f*id;float ed=smooth(.075f,.0f,e)*.55f;
   v3 q=mul(col,(.012f+.17f*li+.35f*fin)*fac);q=add(q,mul(add(col,V(.25f,.25f,.25f)),ed*(.05f*li+.01f+.25f*fin)));q=add(q,mul(V(.012f,.016f,.045f),.6f+.6f*id));px(x,y,q);}
  // след
  for(int j=26;j>=1;j--){int q=Fi-j;if(q<0||(t>TE&&0))continue;float r=(23-j*.55f)*Z,al=.20f*(1-j/27.f);float X=SX(PX_[q]),Y=SY(PY_[q]);for(int y=(int)((Y-r)*SC);y<=(Y+r)*SC;y++)for(int x=(int)((X-r)*SC);x<=(X+r)*SC;x++){float d=rbox(x/SC-X,y/SC-Y,r,r,r*.35f);if(d<0)overpx(x,y,mul(add(col,V(.15f,.15f,.15f)),1.1f),al);}}
  // стенки
  for(int i=0;i<N;i++){float*w=ND[i];float X=SX((w[3]+w[5])*.5f),Y=SY((w[4]+w[6])*.5f),hx=(w[5]-w[3])*.5f*Z,hy=(w[6]-w[4])*.5f*Z;if(X<-200||X>1280||Y<-200||Y>2120)continue;float s=t-w[0];if(s<-1.6f)continue;v3 cc=hsv(.60f-.055f*(w[7]-59)*.62f+(w[7]>74?.0f:0),.80f,1);cc=V(powf(cc.x,1.6f),powf(cc.y,1.6f),powf(cc.z,1.6f));
   float on=s>=0?1:0,pop=s>=0?expf(-s*9):0;float ap=smooth(-1.6f,-1.1f,s);float gl=on?(.55f+3.2f*expf(-s*4.5f)):.10f;gl+=on*fin*1.6f;float ex=1+pop*.25f;hx*=ex;hy*=ex;float off=pop*7*Z;
   // сдвиг от удара наружу
   float sx=0,sy=0;if(hx<hy)sx=(X>SX(w[1])?1:-1)*off;else sy=(Y>SY(w[2])?1:-1)*off;X+=sx;Y+=sy;float R=70*Z;
   for(int y=(int)((Y-hy-R)*SC);y<=(Y+hy+R)*SC;y++)for(int x=(int)((X-hx-R)*SC);x<=(X+hx+R)*SC;x++){float d=rbox((x+.5f)/SC-X,(y+.5f)/SC-Y,hx,hy,7*Z);float al=sat(-d*SC+.5f);v3 o=mul(cc,.16f+gl);float hl=smooth(5*Z,0,fabsf(d+3*Z));o=add(o,mul(V(1,1,1),(on?.35f:.10f)*hl));if(al>0)overpx(x,y,o,al*ap*(on?1:.72f));else if(on)addpx(x,y,mul(cc,.30f*gl*expf(-d/(15*Z))*sat(1-d/R)));}
   if(on&&s<.7f){float rr=(26+230*easeout(s/.7f))*Z,a2=(1-s/.7f);float CX_=SX(w[1]),CY_=SY(w[2]);for(int y=(int)((CY_-rr-6)*SC);y<=(CY_+rr+6)*SC;y++)for(int x=(int)((CX_-rr-6)*SC);x<=(CX_+rr+6)*SC;x++){float d=hypotf(x/SC-CX_,y/SC-CY_);float g=smooth(5,0,fabsf(d-rr));if(g>0)addpx(x,y,mul(cc,g*a2*a2*.8f));}
    int np=i==N-1?90:11;for(int p=0;p<np;p++){float A=h2(i*31+p,1)*6.283f,sp=(130+420*h2(i*31+p,2))*(i==N-1?1.8f:1);float X2=CX_+cosf(A)*sp*s*(1-.5f*s)*Z,Y2=CY_+(sinf(A)*sp*s*(1-.5f*s)+260*s*s)*Z;float r=(4.5f-4*s)*Z*(.6f+.8f*h2(p,i));for(int y=(int)((Y2-r)*SC);y<=(Y2+r)*SC;y++)for(int x=(int)((X2-r)*SC);x<=(X2+r)*SC;x++){float d=hypotf(x/SC-X2,y/SC-Y2);if(d<r)addpx(x,y,mul(cc,2.4f*(1-s/.7f)));}}}}
  // кубик с глазами
  {float r=23*Z;float vx=0,vy=0;{int q=Fi+1<NF?Fi+1:Fi;vx=PX_[q]-PX_[Fi>0?Fi-1:0];vy=PY_[q]-PY_[Fi>0?Fi-1:0];float L=hypotf(vx,vy)+1e-4f;vx/=L;vy/=L;}
   int hor=k>=0?fabsf(ND[k][5]-ND[k][3])<fabsf(ND[k][6]-ND[k][4]):0;float sq=since<.16f?.26f*sinf(since/.16f*PI):0;float hx=r*(hor?1-sq:1+sq),hy=r*(hor?1+sq:1-sq);float X=lx,Y=ly;
   for(int y=(int)((Y-90*Z)*SC);y<=(Y+90*Z)*SC;y++)for(int x=(int)((X-90*Z)*SC);x<=(X+90*Z)*SC;x++){float u=(x+.5f)/SC-X,w=(y+.5f)/SC-Y;float d=rbox(u,w,hx,hy,8*Z);float al=sat(-d*SC+.5f);if(al<=0){addpx(x,y,mul(add(col,V(.4f,.4f,.4f)),.5f*expf(-d/(20*Z))*sat(1-d/(66*Z))));continue;}
    float g=.5f-.5f*w/hy;v3 o=mix3(V(.92f,.80f,.55f),V(1.25f,1.18f,1.0f),g);
    float bl=fmodf(t,3.1f)<.12f||(k==N-1&&since>.0f&&0)?.15f:1;for(int s=-1;s<=1;s+=2){float ex=u-s*8.6f*Z-vx*4.0f*Z,ey=(w+2*Z-vy*4.0f*Z)/(bl);float ed=hypotf(ex/(4.4f*Z),ey/(6.4f*Z));o=mix3(o,V(.02f,.02f,.05f),sat((1-ed)*5*Z));float sd=hypotf(ex+1.4f*Z,ey+2.4f*Z)/(1.7f*Z);o=mix3(o,V(1.3f,1.3f,1.3f),sat((1-sd)*3));}
    {float mx=u-vx*3*Z,my=w-8*Z-vy*3*Z;float mw=(k==N-1||since<.10f)?5.0f*Z:3.4f*Z;float md=fabsf(hypotf(mx,my+1.5f*Z)-mw);if(my>-1.0f*Z&&fabsf(mx)<mw*1.05f)o=mix3(o,V(.05f,.02f,.05f),sat(1.7f-md/(Z*.8f)));}
    overpx(x,y,o,al);}}
  bloom(.7f,.18f,.20f);finish(F,.45f,.7f,1);
  drawl(a,540,300,t<.02f?1:1-smooth(3.4f,3.9f,t));drawl(b,540,420,smooth(TE+.7f,TE+1.1f,t));wm();
  if(list){sprintf(nm,"prev/sq_%02d.ppm",fr);saveppm(nm);}else put();}
 if(PIPE)pclose(PIPE);}
