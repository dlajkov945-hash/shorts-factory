#include "../lib/c.h"
// краска собирается в лису: обратная карта течения
static float *M,*M2; static uint8_t*IM; static float*PYR[7];static int PWX[7],PHX[7];
static int GW,GH;static float*U;
#define TA 19.0f
#define TT 26.8f
#define TB 24.9f
static float spd(float t){ return (t<13?1.0f:1.0f-ease((t-13)/6.0f)*1.0f)*(.75f+.25f*smooth(0,1.5f,t)); }
static void field(float t,float k){ // скорость в точках/с, сетка 1/8
 float cx[10],cy[10],s[10],a[10];
 for(int i=0;i<10;i++){float p=h1(i*7+3)*6.28f,q=h1(i*7+4)*6.28f;float bx=(i%2?.74f:.27f)*1080,by=(.10f+.20f*(i/2)+.02f*(i%2))*1920;
  cx[i]=bx+95*sinf(t*.23f*(1+.4f*h1(i))+p);cy[i]=by+120*sinf(t*.19f*(1+.4f*h1(i+50))+q);s[i]=150+95*h1(i*3+9);a[i]=((i/2+i)%2?1:-1)*(330+120*h1(i*5+1))*s[i];}
 #pragma omp parallel for
 for(int y=0;y<GH;y++)for(int x=0;x<GW;x++){float X=x*8,Y=y*8,u=0,v=0;
  float ps=0,px_=0,py_=0;for(int i=0;i<10;i++){float dx=X-cx[i],dy=Y-cy[i],e=a[i]*expf(-(dx*dx+dy*dy)/(2*s[i]*s[i]));ps+=e;px_-=e*dx/(s[i]*s[i]);py_-=e*dy/(s[i]*s[i]);}
  float bx=sinf(PI*sat((X+36)/1152)),by=sinf(PI*sat((Y+36)/1992));float w1=powf(bx,.5f),w2=powf(by,.5f);
  float dwx=bx>.02f?.5f/sqrtf(bx)*cosf(PI*(X+36)/1152)*PI/1152:0,dwy=by>.02f?.5f/sqrtf(by)*cosf(PI*(Y+36)/1992)*PI/1992:0;
  u=(py_*w1*w2+ps*w1*dwy);v=-(px_*w1*w2+ps*dwx*w2);U[2*(y*GW+x)]=u*k;U[2*(y*GW+x)+1]=v*k;}}
static inline void vel(float X,float Y,float*u,float*v){float x=clampf(X/8,0,GW-1.01f),y=clampf(Y/8,0,GH-1.01f);int i=x,j=y;float f=x-i,g=y-j;float*p=U+2*(j*GW+i),*q=p+2*GW;*u=(p[0]*(1-f)+p[2]*f)*(1-g)+(q[0]*(1-f)+q[2]*f)*g;*v=(p[1]*(1-f)+p[3]*f)*(1-g)+(q[1]*(1-f)+q[3]*f)*g;}
static inline void cub(float f,float*w){w[0]=((-.5f*f+1)*f-.5f)*f;w[1]=(1.5f*f-2.5f)*f*f+1;w[2]=((-1.5f*f+2)*f+.5f)*f;w[3]=(.5f*f-.5f)*f*f;}
static void step(float dt){ // M_new(x)=M(x+u*dt)
 #pragma omp parallel for schedule(static)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){float X=x/SC,Y=y/SC,u,v;vel(X,Y,&u,&v);vel(X+u*dt*.5f,Y+v*dt*.5f,&u,&v);float A=(X+u*dt)*SC,B=(Y+v*dt)*SC,a=clampf(A,0,W-1),b=clampf(B,0,H-1);
  int i=a,j=b;float wx[4],wy[4];cub(a-i,wx);cub(b-j,wy);float s0=0,s1=0;for(int q=0;q<4;q++){int J=j+q-1;J=J<0?0:J>=H?H-1:J;float r0=0,r1=0;for(int p=0;p<4;p++){int I=i+p-1;I=I<0?0:I>=W?W-1:I;float*m=M+2*((size_t)J*W+I);r0+=m[0]*wx[p];r1+=m[1]*wx[p];}s0+=r0*wy[q];s1+=r1*wy[q];}
  float*o=M2+2*((size_t)y*W+x);o[0]=s0+(A-a)/SC;o[1]=s1+(B-b)/SC;}
 float*t=M;M=M2;M2=t;}
static void pyr(uint8_t*im){for(int l=0;l<7;l++){int w=1080>>l,h=1920>>l;if(!PYR[l])PYR[l]=malloc((size_t)w*h*12);PWX[l]=w;PHX[l]=h;
  #pragma omp parallel for
  for(int y=0;y<h;y++)for(int x=0;x<w;x++)for(int c=0;c<3;c++){if(!l)PYR[0][3*(y*w+x)+c]=powf(im[3*(y*1080+x)+c]/255.f,2.2f);else{float*q=PYR[l-1];int W2=PWX[l-1];PYR[l][3*(y*w+x)+c]=.25f*(q[3*(2*y*W2+2*x)+c]+q[3*(2*y*W2+2*x+1)+c]+q[3*((2*y+1)*W2+2*x)+c]+q[3*((2*y+1)*W2+2*x+1)+c]);}}}}
static inline v3 samp(int l,float X,float Y){if(X<0)X=-X;if(X>1079)X=2158-X;if(Y<0)Y=-Y;if(Y>1919)Y=3838-Y;int w=PWX[l],h=PHX[l];float x=clampf((X+.5f)/(1<<l)-.5f,0,w-1.001f),y=clampf((Y+.5f)/(1<<l)-.5f,0,h-1.001f);int i=x,j=y;float f=x-i,g=y-j;float*p=PYR[l]+3*(j*w+i),*q=p+3*w;v3 r;r.x=(p[0]*(1-f)+p[3]*f)*(1-g)+(q[0]*(1-f)+q[3]*f)*g;r.y=(p[1]*(1-f)+p[4]*f)*(1-g)+(q[1]*(1-f)+q[4]*f)*g;r.z=(p[2]*(1-f)+p[5]*f)*(1-g)+(q[2]*(1-f)+q[5]*f)*g;return r;}
static float*HT;
static void shade(float t,float gloss,int fr,Layer a,Layer b){
 #pragma omp parallel for schedule(static)
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){float*m=M+2*((size_t)y*W+x);int x2=x+1<W?1:-1,y2=y+1<H?W:-W;float dx=hypotf(m[2*x2]-m[0],m[2*x2+1]-m[1])*SC,dy=hypotf(m[2*y2]-m[0],m[2*y2+1]-m[1])*SC;float d=fmaxf(dx,dy)*.55f/SC;float L=log2f(fmaxf(d,1));L=clampf(L,0,5.99f);int l=L;float f=L-l;v3 c=mix3(samp(l,m[0],m[1]),samp(l+1>6?6:l+1,m[0],m[1]),f);
  px(x,y,c);float lum=powf(c.x*.3f+c.y*.55f+c.z*.15f,.45f);
  HT[(size_t)y*W+x]=lum*1.0f+.10f*fminf(d,3)+.16f*vn2(m[0]*.05f,m[1]*.05f)+.05f*vn2(m[0]*.4f,m[1]*.03f);}
 if(gloss>0){
 #pragma omp parallel for schedule(static)
 for(int y=2;y<H-2;y++)for(int x=2;x<W-2;x++){size_t i=(size_t)y*W+x;float gx=(HT[i+1]-HT[i-1])*.6f+(HT[i+2]-HT[i-2])*.35f,gy=(HT[i+W]-HT[i-W])*.6f+(HT[i+2*W]-HT[i-2*W])*.35f;gx*=2.2f*SC;gy*=2.2f*SC;
  v3 n=norm(V(-gx,-gy,1));float df=dot(n,norm(V(-.45f,-.62f,.75f)));float sp=powf(sat(dot(n,norm(V(-.28f,-.40f,1.0f)))),46);float*p=FB+3*i;float k=1+gloss*(df/ .735f-1)*.95f;if(k<.25f)k=.25f;float s=gloss*(sp-.72f)*.0f+gloss*powf(sat(gx*-.6f+gy*-.8f),1.4f)*.55f;p[0]=p[0]*k+s;p[1]=p[1]*k+s;p[2]=p[2]*k+s;}}
 bloom(.95f,.06f,.05f);finish(fr,.22f,.8f,0);
 drawl(a,540,250,t<.02f?1:1-smooth(3.0f,3.6f,t));drawl(b,540,250,smooth(21.3f,21.8f,t)*(1-smooth(24.5f,24.9f,t)));wm();}
int main(int c,char**v){SC=c>2?atof(v[2]):1;W=1080*SC;H=1920*SC;FPS=60;initfb();GW=1080/8+2;GH=1920/8+2;U=malloc(GW*GH*8);M=malloc((size_t)W*H*8);M2=malloc((size_t)W*H*8);HT=calloc((size_t)W*H,4);
 IM=malloc((size_t)1080*1920*3*6);FILE*f=fopen("txt/fox.u8","rb");if(fread(IM,1,(size_t)1080*1920*18,f)==0)return 1;fclose(f);size_t Z=1080*1920*3;
 Layer a=loadl("txt/fox_1.l"),b=loadl("txt/fox_2.l");
 int prev=!strcmp(v[1],"prev");int NA=TA*60,NT=TT*60;const int CH=60;char nm[200];
 #define ID() for(int y=0;y<H;y++)for(int x=0;x<W;x++){M[2*((size_t)y*W+x)]=x/SC;M[2*((size_t)y*W+x)+1]=y/SC;}
 ID();pyr(IM);
 if(prev){int k=0;for(int i=NA;i>=0;i--){if(i<NA){float t=(i+.5f)/60;field(t,spd(t));step(1/60.f);}if(i%165==0){shade(i/60.f,1-smooth(15.6f,18.8f,i/60.f),i,a,b);sprintf(nm,"prev/pa_%02d.ppm",i/165);saveppm(nm);k++;}}return 0;}
 // 1) сборка: считаем назад, пишем кусками по 60 кадров
 uint8_t*BUF=malloc((size_t)W*H*3*CH);
 for(int ch=(NA-1)/CH;ch>=0;ch--){int s=ch*CH,e=s+CH>NA?NA:s+CH;for(int i=e-1;i>=s;i--){float t=(i+.5f)/60;field(t,spd(t));step(1/60.f);shade(i/60.f,1-smooth(15.6f,18.8f,i/60.f),i,a,b);memcpy(BUF+(size_t)(i-s)*W*H*3,OUT,(size_t)W*H*3);}
  sprintf(nm,"seg/paint/c%02d.mp4",ch);openout(nm);fwrite(BUF,1,(size_t)(e-s)*W*H*3,PIPE);pclose(PIPE);fprintf(stderr,"кусок %d\n",ch);}
 // 2) лиса оживает, потом краска быстро уходит обратно
 ID();sprintf(nm,"seg/paint/d.mp4");openout(nm);int cur=0;float tb=TA; // tb время в обратном ходе
 for(int i=NA;i<NT;i++){float t=i/60.f;int im=0;float q=t-19.7f;
  if(q>0)im=q<.05f?1:q<.10f?2:3;if(t>20.7f&&t<20.95f)im=4;if(t>21.05f&&t<21.25f)im=4;
  float bl=t-22.9f;if(bl>0&&bl<.2f)im=bl<.04f?2:bl<.08f?1:bl<.12f?0:bl<.16f?1:2;
  if(t>TB-.45f)im=t>TB-.37f?0:1;
  if(im!=cur){pyr(IM+Z*im);cur=im;}
  if(t>=TB){float p0=(t-TB)/(TT-TB),p1=(t+1/60.f-TB)/(TT-TB);float s0=TA*(1-ease(p0)*0-powf(p0,1.7f)),s1=TA*(1-powf(fminf(p1,1),1.7f));int n=(int)ceilf((s0-s1)*45);if(n<1)n=1;for(int k=0;k<n;k++){float ta=mixf(s0,s1,(k+.5f)/n);field(ta,spd(ta));step(-(s0-s1)/n);}tb=s1;}
  shade(t,t<TB?0:smooth(TB+.1f,TB+.8f,t),i,a,b);
  // живой свет в глазах и снег
  put();}
 pclose(PIPE);return 0;}
