// общий движок: линейный HDR-буфер, свечение, тонмап, слои текста, вывод в ffmpeg
#pragma once
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <stdint.h>
#include <omp.h>
#define PI 3.14159265358979f
typedef struct{float x,y,z;}v3;
static inline v3 V(float x,float y,float z){return (v3){x,y,z};}
static inline v3 add(v3 a,v3 b){return V(a.x+b.x,a.y+b.y,a.z+b.z);}
static inline v3 sub(v3 a,v3 b){return V(a.x-b.x,a.y-b.y,a.z-b.z);}
static inline v3 mul(v3 a,float s){return V(a.x*s,a.y*s,a.z*s);}
static inline v3 mulv(v3 a,v3 b){return V(a.x*b.x,a.y*b.y,a.z*b.z);}
static inline float dot(v3 a,v3 b){return a.x*b.x+a.y*b.y+a.z*b.z;}
static inline v3 cross(v3 a,v3 b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);}
static inline float len(v3 a){return sqrtf(dot(a,a));}
static inline v3 norm(v3 a){return mul(a,1.f/(len(a)+1e-20f));}
static inline float clampf(float x,float a,float b){return x<a?a:x>b?b:x;}
static inline float sat(float x){return clampf(x,0,1);}
static inline float mixf(float a,float b,float t){return a+(b-a)*t;}
static inline v3 mix3(v3 a,v3 b,float t){return V(mixf(a.x,b.x,t),mixf(a.y,b.y,t),mixf(a.z,b.z,t));}
static inline float smooth(float a,float b,float x){float t=sat((x-a)/(b-a));return t*t*(3-2*t);}
static inline float ease(float t){t=sat(t);return t*t*t*(t*(t*6-15)+10);}
static inline float easeout(float t){t=sat(t);return 1-(1-t)*(1-t)*(1-t);}
static inline float backout(float t){t=sat(t);float s=1.3f;t-=1;return t*t*((s+1)*t+s)+1;}
static inline uint32_t hu(uint32_t x){x^=x>>16;x*=0x7feb352d;x^=x>>15;x*=0x846ca68b;x^=x>>16;return x;}
static inline float h1(int a){return (hu((uint32_t)a*2654435761u+17u)&0xffffff)/16777216.f;}
static inline float h2(int a,int b){return (hu((uint32_t)a*73856093u^(uint32_t)b*19349663u)&0xffffff)/16777216.f;}
static inline float h3(int a,int b,int c){return (hu((uint32_t)a*73856093u^(uint32_t)b*19349663u^(uint32_t)c*83492791u)&0xffffff)/16777216.f;}
static inline float vn2(float x,float y){int i=(int)floorf(x),j=(int)floorf(y);float f=x-i,g=y-j;f=f*f*(3-2*f);g=g*g*(3-2*g);
 return mixf(mixf(h2(i,j),h2(i+1,j),f),mixf(h2(i,j+1),h2(i+1,j+1),f),g);}
static inline float vn3(float x,float y,float z){int i=(int)floorf(x),j=(int)floorf(y),k=(int)floorf(z);float f=x-i,g=y-j,h=z-k;
 f=f*f*(3-2*f);g=g*g*(3-2*g);h=h*h*(3-2*h);
 float a=mixf(mixf(h3(i,j,k),h3(i+1,j,k),f),mixf(h3(i,j+1,k),h3(i+1,j+1,k),f),g);
 float b=mixf(mixf(h3(i,j,k+1),h3(i+1,j,k+1),f),mixf(h3(i,j+1,k+1),h3(i+1,j+1,k+1),f),g);return mixf(a,b,h);}
static inline float fbm3(float x,float y,float z,int o){float s=0,a=.5f;for(int i=0;i<o;i++){s+=a*vn3(x,y,z);x=x*2.03f+7.1f;y=y*2.03f+3.7f;z=z*2.03f+1.3f;a*=.5f;}return s;}
static inline float fbm2(float x,float y,int o){float s=0,a=.5f;for(int i=0;i<o;i++){s+=a*vn2(x,y);float nx=x*1.6f+y*1.2f+7.1f;y=-x*1.2f+y*1.6f+3.7f;x=nx;a*=.5f;}return s;}
static inline v3 hsv(float h,float s,float v){h=(h-floorf(h))*6;float c=v*s,x=c*(1-fabsf(fmodf(h,2)-1)),m=v-c;v3 r;
 if(h<1)r=V(c,x,0);else if(h<2)r=V(x,c,0);else if(h<3)r=V(0,c,x);else if(h<4)r=V(0,x,c);else if(h<5)r=V(x,0,c);else r=V(c,0,x);return V(r.x+m,r.y+m,r.z+m);}
static inline v3 srgb(int hex){float r=((hex>>16)&255)/255.f,g=((hex>>8)&255)/255.f,b=(hex&255)/255.f;return V(powf(r,2.2f),powf(g,2.2f),powf(b,2.2f));}
static int W=1080,H=1920;
static float *FB;            // линейный RGB
static uint8_t *OUT;
static FILE *PIPE;
static float SC=1;           // масштаб предпросмотра
static int F0=0,F1=0;static double FPS=60;
// аргументы: старт конец файл [масштаб]; файл = .mp4 или папка для кадров, если конец<0 -> список
static void openout(const char*path){char c[900];
 snprintf(c,900,"ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s %dx%d -r %g -i - -an -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -g %d -bf 2 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -vf scale=out_color_matrix=bt709:out_range=tv -threads 2 %s",W,H,FPS,(int)FPS,path);
 PIPE=popen(c,"w");}
static void initfb(void){FB=aligned_alloc(64,((size_t)W*H*3*4+63)/64*64);OUT=malloc((size_t)W*H*3);}
static inline void px(int x,int y,v3 c){if(x<0||y<0||x>=W||y>=H)return;float*p=FB+3*((size_t)y*W+x);p[0]=c.x;p[1]=c.y;p[2]=c.z;}
static inline void addpx(int x,int y,v3 c){if(x<0||y<0||x>=W||y>=H)return;float*p=FB+3*((size_t)y*W+x);p[0]+=c.x;p[1]+=c.y;p[2]+=c.z;}
static inline void overpx(int x,int y,v3 c,float a){if(x<0||y<0||x>=W||y>=H||a<=0)return;float*p=FB+3*((size_t)y*W+x);p[0]+=(c.x-p[0])*a;p[1]+=(c.y-p[1])*a;p[2]+=(c.z-p[2])*a;}
// свечение: уменьшение в 4 раза, три размытия коробкой
static void boxblur(float*a,float*t,int w,int h,int r){float k=1.f/(2*r+1);
 #pragma omp parallel for
 for(int y=0;y<h;y++)for(int c=0;c<3;c++){float s=0;float*p=a+3*y*w+c,*q=t+3*y*w+c;for(int x=-r;x<=r;x++)s+=p[3*(x<0?0:x>=w?w-1:x)];
  for(int x=0;x<w;x++){q[3*x]=s*k;int i=x+r+1,j=x-r;s+=p[3*(i>=w?w-1:i)]-p[3*(j<0?0:j)];}}
 #pragma omp parallel for
 for(int x=0;x<w;x++)for(int c=0;c<3;c++){float s=0;float*p=t+3*x+c,*q=a+3*x+c;int st=3*w;for(int y=-r;y<=r;y++)s+=p[(y<0?0:y>=h?h-1:y)*st];
  for(int y=0;y<h;y++){q[y*st]=s*k;int i=y+r+1,j=y-r;s+=p[(i>=h?h-1:i)*st]-p[(j<0?0:j)*st];}}}
static void bloom(float thr,float k1,float k2){int w=W/4,h=H/4;static float*a,*b,*t;static int cw=0;if(cw!=w){a=malloc(w*h*12);b=malloc(w*h*12);t=malloc(w*h*12);cw=w;}
 #pragma omp parallel for
 for(int y=0;y<h;y++)for(int x=0;x<w;x++)for(int c=0;c<3;c++){float s=0;for(int j=0;j<4;j++)for(int i=0;i<4;i++){float v=FB[3*((size_t)(y*4+j)*W+x*4+i)+c]-thr;s+=v>0?(v>12?12:v):0;}a[3*(y*w+x)+c]=s/16;}
 int r1=(int)(4*SC+1),r2=(int)(22*SC+1);
 boxblur(a,t,w,h,r1);boxblur(a,t,w,h,r1);memcpy(b,a,w*h*12);boxblur(b,t,w,h,r2);boxblur(b,t,w,h,r2);
 #pragma omp parallel for
 for(int y=0;y<H;y++){float fy=(y+.5f)/4-.5f;int j=(int)floorf(fy);float g=fy-j;int j0=j<0?0:j>=h?h-1:j,j1=j+1<0?0:j+1>=h?h-1:j+1;
  for(int x=0;x<W;x++){float fx=(x+.5f)/4-.5f;int i=(int)floorf(fx);float f=fx-i;int i0=i<0?0:i>=w?w-1:i,i1=i+1<0?0:i+1>=w?w-1:i+1;float*p=FB+3*((size_t)y*W+x);
   for(int c=0;c<3;c++){
    #define B4(z) ((z[3*(j0*w+i0)+c]*(1-f)+z[3*(j0*w+i1)+c]*f)*(1-g)+(z[3*(j1*w+i0)+c]*(1-f)+z[3*(j1*w+i1)+c]*f)*g)
    p[c]+=k1*B4(a)+k2*B4(b);}}}}
static uint8_t GL[4097];static int glinit=0;
static inline float aces(float x){x*=.8f;return sat((x*(2.51f*x+.03f))/(x*(2.43f*x+.59f)+.14f));}
static void finish(int fr,float vig,float grain,int tm){ // tm: 1 ACES, 0 без тонмапа
 if(!glinit){for(int i=0;i<=4096;i++)GL[i]=(uint8_t)(powf(i/4096.f,1/2.2f)*255+.5f);glinit=1;}
 #pragma omp parallel for
 for(int y=0;y<H;y++){uint32_t s=hu(fr*7919u+y*104729u)|1;for(int x=0;x<W;x++){float*p=FB+3*((size_t)y*W+x);uint8_t*o=OUT+3*((size_t)y*W+x);
  float dx=(x-W*.5f)/W,dy=(y-H*.5f)/H;float v=1-vig*(dx*dx*1.6f+dy*dy*1.6f)*1.6f;if(v<0)v=0;
  s^=s<<13;s^=s>>17;s^=s<<5;float n=((s&0xffff)/65536.f-.5f);
  for(int c=0;c<3;c++){float q=p[c]*v;q=tm?aces(q):sat(q);float g=powf(q,1/2.2f)*255+n*grain*2+.5f;o[c]=(uint8_t)clampf(g,0,255);}}}}
// слои текста: файл = int w,h + RGBA
typedef struct{int w,h;uint8_t*d;}Layer;
static Layer loadl(const char*p){Layer l={0,0,0};FILE*f=fopen(p,"rb");if(!f){fprintf(stderr,"нет слоя %s\n",p);return l;}int a[2];if(fread(a,4,2,f)!=2)exit(1);l.w=a[0];l.h=a[1];l.d=malloc((size_t)l.w*l.h*4);if(fread(l.d,1,(size_t)l.w*l.h*4,f)==0)exit(1);fclose(f);return l;}
// центр cx,cy в координатах 1080x1920
static void drawl(Layer l,float cx,float cy,float a){if(!l.d||a<=0.002f)return;float s=1/SC;int dw=(int)(l.w*SC),dh=(int)(l.h*SC);int x0=(int)lroundf(cx*SC-dw*.5f),y0=(int)lroundf(cy*SC-dh*.5f);
 for(int y=0;y<dh;y++){int Y=y0+y;if(Y<0||Y>=H)continue;for(int x=0;x<dw;x++){int X=x0+x;if(X<0||X>=W)continue;int sx=(int)(x*s),sy=(int)(y*s);if(sx>=l.w||sy>=l.h)continue;uint8_t*p=l.d+4*((size_t)sy*l.w+sx);if(!p[3])continue;float k=p[3]/255.f*a;uint8_t*o=OUT+3*((size_t)Y*W+X);for(int c=0;c<3;c++)o[c]=(uint8_t)(o[c]+(p[c]-o[c])*k+.5f);}}}
static Layer WM;
static void wm(void){if(!WM.d)WM=loadl("txt/wm.l");drawl(WM,950,1890-26,1);}
static void put(void){fwrite(OUT,1,(size_t)W*H*3,PIPE);}
static void saveppm(const char*p){FILE*f=fopen(p,"wb");fprintf(f,"P6\n%d %d\n255\n",W,H);fwrite(OUT,1,(size_t)W*H*3,f);fclose(f);}
// появление/уход: t0..t1, скорость d
static inline float fade(float t,float t0,float t1,float d){return smooth(t0,t0+d,t)*(1-smooth(t1-d,t1,t));}
