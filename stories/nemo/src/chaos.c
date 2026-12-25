#include "../lib/c.h"
#define NP 1000
#define TS 14.2f
#define TT 19.4f
typedef double D;
static void der(const D*s,D*o){const D g=9.81;D d=s[0]-s[1];D c=cos(d),sn=sin(d);D den=2-c*c*1.0; // m1=m2=1,l=1
 D den2=1+sn*sn;(void)den;o[0]=s[2];o[1]=s[3];o[2]=(-g*(2*sin(s[0]))-g*sin(s[0]-2*s[1])*1.0*1.0-2*sn*(s[3]*s[3]+s[2]*s[2]*c))/(2*den2)*1.0;
 // стандартная запись: (-g(2m1+m2)sin a - m2 g sin(a-2b) - 2 sin(a-b) m2 (wb^2 + wa^2 cos)) / (2m1+m2-m2cos(2a-2b))
 D q=3-cos(2*s[0]-2*s[1]);o[2]=(-g*3*sin(s[0])-g*sin(s[0]-2*s[1])-2*sn*(s[3]*s[3]+s[2]*s[2]*c))/q;o[3]=(2*sn*(2*s[2]*s[2]+2*g*cos(s[0])+s[3]*s[3]*c))/q;}
static void rk(D*s,D h){D a[4],b[4],c[4],d[4],t[4];der(s,a);for(int i=0;i<4;i++)t[i]=s[i]+a[i]*h/2;der(t,b);for(int i=0;i<4;i++)t[i]=s[i]+b[i]*h/2;der(t,c);for(int i=0;i<4;i++)t[i]=s[i]+c[i]*h;der(t,d);for(int i=0;i<4;i++)s[i]+=h/6*(a[i]+2*b[i]+2*c[i]+d[i]);}
static float*A;static float*TR;
static void line(float*B,float x0,float y0,float x1,float y1,v3 c,float w){float dx=x1-x0,dy=y1-y0;int st=fabsf(dy)>fabsf(dx);if(st){float t=x0;x0=y0;y0=t;t=x1;x1=y1;y1=t;}if(x0>x1){float t=x0;x0=x1;x1=t;t=y0;y0=y1;y1=t;}dx=x1-x0;dy=y1-y0;float m=dx>1e-4f?dy/dx:0;float cs=1/sqrtf(1+m*m);c=mul(c,1);float hw=w*.5f/cs;for(int x=(int)ceilf(x0);x<=x1;x++){float y=y0+m*(x-x0);int a=(int)floorf(y-hw-.5f),b=(int)ceilf(y+hw+.5f);for(int q=a;q<=b;q++){float k=sat(hw+.5f-fabsf(q-y));if(k<=0)continue;int X=st?q:x,Y=st?x:q;if(X<0||Y<0||X>=W||Y>=H)continue;float*p=B+3*((size_t)Y*W+X);p[0]+=c.x*k;p[1]+=c.y*k;p[2]+=c.z*k;}}}
int main(int c,char**v){F0=atoi(v[1]);F1=atoi(v[2]);SC=c>4?atof(v[4]):1;W=1080*SC;H=1920*SC;FPS=60;initfb();
 int NS=TS*60+1;A=malloc((size_t)NS*NP*8);D a0=atof(getenv("A0")?getenv("A0"):"2.25"),b0=atof(getenv("B0")?getenv("B0"):"2.9");
 #pragma omp parallel for
 for(int i=0;i<NP;i++){D s[4]={a0,b0+5e-5*(i/(D)NP-.5),0,0};for(int k=0;k<900;k++)rk(s,1e-3);for(int f=0;f<NS;f++){A[2*((size_t)f*NP+i)]=s[0];A[2*((size_t)f*NP+i)+1]=s[1];for(int k=0;k<16;k++)rk(s,1/60.0/16*.78);}}
 if(!strcmp(v[3],"div")){for(int f=0;f<NS;f+=60){float m=0;for(int i=1;i<NP;i++)m=fmaxf(m,fabsf(A[2*((size_t)f*NP+i)+1]-A[2*((size_t)f*NP)+1]));printf("%d:%.4f ",f/60,m);}printf("\n");return 0;}
 static v3 col[NP];for(int i=0;i<NP;i++){float h=i/(float)NP;v3 q=hsv(.98f-.86f*h,.86f,1);col[i]=V(powf(q.x,1.8f),powf(q.y,1.8f),powf(q.z,1.8f));}
 TR=calloc((size_t)W*H*3,4);Layer l1=loadl("txt/ch_1.l"),l2=loadl("txt/ch_2.l"),l3=loadl("txt/ch_3.l"),l4=loadl("txt/ch_4.l");
 int list=!strcmp(v[3],"list");if(!list)openout(v[3]);char nm[99];int k=0;float L=238*SC,CX=540*SC,CY=930*SC;
 int start=list?0:(F0>200?F0-200:0);int nx=0;
 for(int F=start;F<(list?(int)(TT*60):F1);F++){float t=F/60.f;float ts=t;if(t>TS-.6f){float q=(t-(TS-.6f))/(TT-.6f-(TS-.6f));q=sat(q);ts=(TS-.6f)*(1-ease(q));}int fi=(int)(ts*60);if(fi>=NS)fi=NS-1;float fr_=ts*60-fi;int f2=fi+1<NS?fi+1:fi;
  // насколько разошлись
  float mx=0,my=0;static float px1[NP],py1[NP],px2[NP],py2[NP];for(int i=0;i<NP;i++){float*p=A+2*((size_t)fi*NP+i),*q=A+2*((size_t)f2*NP+i);float a=mixf(p[0],q[0],fr_),b=mixf(p[1],q[1],fr_);px1[i]=CX+L*sinf(a);py1[i]=CY+L*cosf(a);px2[i]=px1[i]+L*sinf(b);py2[i]=py1[i]+L*cosf(b);mx+=px2[i];my+=py2[i];}mx/=NP;my/=NP;float sp=0;for(int i=0;i<NP;i++)sp+=hypotf(px2[i]-mx,py2[i]-my);sp/=NP*L;
  float I=mixf(.0042f,.030f,smooth(.0f,.45f,sp));
  float dec=t>TS-.6f?.80f:.945f;
  #pragma omp parallel for
  for(size_t i=0;i<(size_t)W*H*3;i++)TR[i]*=dec;
  static float ox[NP],oy[NP],pts=0;static int has=0;int ns=t>TS-.6f?6:1;
  if(has)for(int q=1;q<=ns;q++){float tq=mixf(pts,ts,(float)q/ns);int f1=(int)(tq*60);if(f1>=NS)f1=NS-1;float ff=tq*60-f1;int g2=f1+1<NS?f1+1:f1;for(int i=0;i<NP;i++){float*p=A+2*((size_t)f1*NP+i),*r=A+2*((size_t)g2*NP+i);float a=mixf(p[0],r[0],ff),b=mixf(p[1],r[1],ff);float X=CX+L*(sinf(a)+sinf(b)),Y=CY+L*(cosf(a)+cosf(b));line(TR,ox[i],oy[i],X,Y,mul(col[i],I*1.15f),2.0f*SC);ox[i]=X;oy[i]=Y;}}
  if(!has)for(int i=0;i<NP;i++){ox[i]=px2[i];oy[i]=py2[i];}has=1;pts=ts;
  int want=list?(k<F1&&F==(int)(atof(v[5+k])*60)):(F>=F0);if(!want)continue;
  #pragma omp parallel for
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){float X=x/SC,Y=y/SC;float d=hypotf(X-540,Y-930)/1000;v3 q=mix3(V(.012f,.013f,.030f),V(.002f,.002f,.007f),sat(d));float*p=TR+3*((size_t)y*W+x);px(x,y,add(q,V(p[0],p[1],p[2])));}
  for(int i=0;i<NP;i++){line(FB,CX,CY,px1[i],py1[i],mul(col[i],I*.55f),2.6f*SC);line(FB,px1[i],py1[i],px2[i],py2[i],mul(col[i],I*.8f),2.6f*SC);}
  for(int i=0;i<NP;i++)for(int e=0;e<2;e++){float X=e?px2[i]:px1[i],Y=e?py2[i]:py1[i],r=(e?9.f:6.f)*SC;for(int y=(int)(Y-r);y<=Y+r;y++)for(int x=(int)(X-r);x<=X+r;x++){float d=hypotf(x+.5f-X,y+.5f-Y);addpx(x,y,mul(col[i],I*2.2f*sat(r-d)));}}
  for(int y=(int)(CY-9*SC);y<=CY+9*SC;y++)for(int x=(int)(CX-9*SC);x<=CX+9*SC;x++){float d=hypotf(x+.5f-CX,y+.5f-CY);overpx(x,y,V(.8f,.8f,.85f),sat(8*SC-d));}
  bloom(.6f,.22f,.30f);finish(F,.3f,.7f,1);
  drawl(l1,540,250,t<.02f?1:1-smooth(3.2f,3.6f,t));drawl(l2,540,250,smooth(5.4f,5.7f,t)*(1-smooth(8.0f,8.3f,t)));drawl(l3,540,250,smooth(8.6f,8.9f,t)*(1-smooth(12.4f,12.7f,t)));drawl(l4,540,250,smooth(13.0f,13.3f,t)*(1-smooth(17.6f,18.0f,t)));
  wm();if(list){sprintf(nm,"prev/ch_%02d.ppm",k++);saveppm(nm);if(k>=F1)break;}else put();}
 (void)nx;if(PIPE)pclose(PIPE);}
