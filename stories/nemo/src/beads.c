#include "../lib/c.h"
#define R 8.3f
static short*P;static int N;static v3*C1,*C2;
#define S0 66
int main(int c,char**v){F0=atoi(v[1]);F1=atoi(v[2]);SC=c>4?atof(v[4]):1;W=1080*SC;H=1920*SC;FPS=60;N=atoi(getenv("BN"));float HOLD=atof(getenv("HOLD"));initfb();
 int TOT=atoi(getenv("TOT"));P=malloc((size_t)N*4*TOT);FILE*f=fopen("seg/beads.pos","rb");if(fread(P,4,(size_t)N*TOT,f)==0)return 1;fclose(f);
 uint8_t*im=malloc(1080*1920*6);f=fopen("txt/moroz.u8","rb");if(!fread(im,1,1080*1920*3,f))return 1;fclose(f);f=fopen("txt/moroz2.u8","rb");if(!fread(im+1080*1920*3,1,1080*1920*3,f))return 1;fclose(f);
 C1=malloc(N*12);C2=malloc(N*12);int hf=(HOLD-.8f)*60;
 for(int i=0;i<N;i++){float X=P[2*((size_t)hf*N+i)]/16.f,Y=(P[2*((size_t)hf*N+i)+1]+16000)/16.f;for(int q=0;q<2;q++){v3 s=V(0,0,0);int n=0;for(int y=-6;y<=6;y+=2)for(int x=-6;x<=6;x+=2){int a=clampf(X+x,0,1079),b=clampf(Y+y,0,1919);uint8_t*p=im+(size_t)q*1080*1920*3+3*(b*1080+a);s=add(s,V(powf(p[0]/255.f,2.2f),powf(p[1]/255.f,2.2f),powf(p[2]/255.f,2.2f)));n++;}
   s=mul(s,(.88f+.24f*h1(i*3+5))/n);if(q)C2[i]=s;else C1[i]=s;}}
 Layer a=loadl("txt/bd_1.l"),b=loadl("txt/bd_2.l");
 // фон
 float*BG=malloc((size_t)W*H*12);
 #pragma omp parallel for
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){float X=x/SC,Y=y/SC;float d=hypotf(X-540,(Y-700)*.8f)/900;v3 q=mix3(V(.055f,.11f,.27f),V(.008f,.014f,.045f),sat(d));float n=fbm2(X/260,Y/260,4);q=mul(q,.8f+.5f*n);float*p=BG+3*((size_t)y*W+x);p[0]=q.x;p[1]=q.y;p[2]=q.z;}
 int list=!strcmp(v[3],"list");if(!list)openout(v[3]);char nm[99];
 for(int fr=F0;fr<F1;fr++){int F=list?(int)(atof(v[5+fr])*60):fr+S0;float t=F/60.f;short*p=P+2*(size_t)F*N,*q=F?P+2*(size_t)(F-1)*N:p;memcpy(FB,BG,(size_t)W*H*12);
  // тени
  float r=R*SC;
  for(int pass=0;pass<2;pass++)for(int i=0;i<N;i++){if(p[2*i]<=-31999)continue;float X=p[2*i]/16.f*SC,Y=(p[2*i+1]+16000)/16.f*SC;if(Y>H+20||Y<-20)continue;
   if(!pass){float ox=X+3*SC,oy=Y+5*SC,rr=r*1.25f;for(int y=(int)(oy-rr);y<=oy+rr;y++)for(int x=(int)(ox-rr);x<=ox+rr;x++){float d=hypotf(x+.5f-ox,y+.5f-oy);overpx(x,y,V(0,0,.004f),.55f*smooth(rr,rr*.45f,d));}continue;}
   v3 cc=C1[i];float wk=(t>HOLD-1.55f&&t<HOLD-1.0f)?1:0;if(wk)cc=C2[i];
   for(int y=(int)(Y-r-1);y<=Y+r+1;y++)for(int x=(int)(X-r-1);x<=X+r+1;x++){float u=(x+.5f-X)/r,w=(y+.5f-Y)/r,d2=u*u+w*w;float al=sat((1-sqrtf(d2))*r+.5f);if(al<=0)continue;float z=sqrtf(fmaxf(1-d2,0));
     float df=sat(u*-.42f+w*-.58f+z*.70f);float s1=powf(sat(u*-.36f+w*-.50f+z*.787f),42);float rm=powf(1-z,2.4f);v3 o=mul(cc,.26f+1.02f*df);o=add(o,mul(cc,.55f*sat(u*.3f+w*.6f+.1f)*rm));o=add(o,V(s1*.85f,s1*.85f,s1*.85f));o=mul(o,1-.42f*rm);
     overpx(x,y,o,al);}
   // след падения
   float vy=(p[2*i+1]-q[2*i+1])/16.f*SC,vx=(p[2*i]-q[2*i])/16.f*SC;if(vy>7*SC&&q[2*i]>-31999){int n=vy;for(int k=1;k<n;k++){float a2=.16f*(1-(float)k/n);float xx=X-vx*k/n,yy=Y-vy*k/n-r*.5f;for(int x=(int)(xx-r*.6f);x<=xx+r*.6f;x++)overpx(x,(int)yy,cc,a2);}}}
  bloom(.9f,.10f,.05f);finish(F,.28f,.6f,0);
  drawl(a,540,430,1-smooth(4.6f,5.2f,t));drawl(b,540,1730,smooth(HOLD-2.9f,HOLD-2.5f,t)*(1-smooth(HOLD+.3f,HOLD+.6f,t)));wm();
  if(list){sprintf(nm,"prev/bd_%02d.ppm",fr);saveppm(nm);}else put();}
 if(PIPE)pclose(PIPE);}
