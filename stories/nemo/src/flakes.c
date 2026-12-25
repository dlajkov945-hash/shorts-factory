#include "../lib/c.h"
#define G 601
#define T2 11.2f
#define TE 26.0f
static float*FL;static const int SL[9]={0,1,2,3,8,5,6,7,4};
static float*BG0,*BGF;static int BH;static int LW,LH;static float*cov,*fro,*tmp,*bl1,*bl2;
static void blur1(float*a,float*o,float*t,int w,int h,int r){float k=1.f/(2*r+1);
 #pragma omp parallel for
 for(int y=0;y<h;y++){float s=0;float*p=a+(size_t)y*w,*q=t+(size_t)y*w;for(int x=-r;x<=r;x++)s+=p[x<0?0:x>=w?w-1:x];for(int x=0;x<w;x++){q[x]=s*k;s+=p[x+r+1>=w?w-1:x+r+1]-p[x-r<0?0:x-r];}}
 #pragma omp parallel for schedule(static,64)
 for(int x=0;x<w;x++){float s=0;for(int y=-r;y<=r;y++)s+=t[(size_t)(y<0?0:y>=h?h-1:y)*w+x];for(int y=0;y<h;y++){o[(size_t)y*w+x]=s*k;s+=t[(size_t)(y+r+1>=h?h-1:y+r+1)*w+x]-t[(size_t)(y-r<0?0:y-r)*w+x];}}}
static void bgat(float x,float y,float*o){x=clampf(x,0,W-1.01f);y=clampf(y,0,H-1.01f);int i=x,j=y;float*p=BG0+3*((size_t)j*W+i);o[0]=p[0];o[1]=p[1];o[2]=p[2];}
// снежинка: центр (в точках ролика), радиус, поворот, время роста 0..1
static void flake(int k,float cx,float cy,float R,float rot,float tau,float al){float*w=FL+(size_t)k*G*G;cx*=SC;cy*=SC;R*=SC;int m=(int)(12*SC)+2;int x0=(int)fmaxf(cx-R-m,0),x1=(int)fminf(cx+R+m,W-1),y0=(int)fmaxf(cy-R-m,0),y1=(int)fminf(cy+R+m,H-1);int lw=x1-x0+1,lh=y1-y0+1;if(lw<8||lh<8)return;float s=(G*.5f*.82f)/R;float c=cosf(rot)*s,sn=sinf(rot)*s;int ss=R>260*SC?3:3;
 #pragma omp parallel for schedule(dynamic,8)
 for(int y=0;y<lh;y++)for(int x=0;x<lw;x++){float a=0,fr=0,bn=0;for(int b=0;b<ss;b++)for(int e=0;e<ss;e++){float X=x0+x+(e+.5f)/ss-cx,Y=y0+y+(b+.5f)/ss-cy;float u=X*c+Y*sn,v=-X*sn+Y*c;float j=v/.8660254f,i=u-j*.5f;
    // ближайший шестиугольник
    float q=i,r=j,z=-q-r;float rq=roundf(q),rr=roundf(r),rz=roundf(z);float dq=fabsf(rq-q),dr=fabsf(rr-r),dz=fabsf(rz-z);if(dq>dr&&dq>dz)rq=-rr-rz;else if(dr>dz)rr=-rq-rz;int I=(int)rq+G/2,J=(int)rr+G/2;if(I<0||J<0||I>=G||J>=G)continue;float t=w[J*G+I];if(t>=0&&t<=tau){a+=1;fr+=expf(-(tau-t)*26);{float z=.5f+.5f*sinf(t*78);bn+=z*z*.75f+.25f*(.5f+.5f*sinf(t*230));}}}
   float n=1.f/(ss*ss);cov[(size_t)y*lw+x]=a*n*(.50f+.50f*(a>0?bn/a:0));fro[(size_t)y*lw+x]=fr*n;tmp[(size_t)y*lw+x]=a*n;}
 static float*cv=0;if(!cv)cv=malloc((size_t)W*H*4+99);memcpy(cv,tmp,(size_t)lw*lh*4);
 int r1=(int)fmaxf(1,2.0f*SC*R/(430*SC)+.5f),r2=(int)fmaxf(2,9*SC*R/(430*SC));
 blur1(cov,bl1,tmp,lw,lh,r1);blur1(bl1,bl1,tmp,lw,lh,r1);blur1(cov,bl2,tmp,lw,lh,r2);blur1(bl2,bl2,tmp,lw,lh,r2);
 #pragma omp parallel for schedule(static)
 for(int y=1;y<lh-1;y++)for(int x=1;x<lw-1;x++){size_t i=(size_t)y*lw+x;float cvv=cv[i];float gl=bl2[i];
   if(gl>.002f){float*p=FB+3*((size_t)(y+y0)*W+x+x0);float g=gl*al;p[0]+=.020f*g;p[1]+=.045f*g;p[2]+=.10f*g;}
   if(cvv<=0)continue;float gx=(bl1[i+1]-bl1[i-1])*2.2f+(bl2[i+1]-bl2[i-1])*3.5f,gy=(bl1[i+lw]-bl1[i-lw])*2.2f+(bl2[i+lw]-bl2[i-lw])*3.5f;gx*=r1*.8f;gy*=r1*.8f;v3 n=norm(V(-gx,-gy,.55f));float bg[3];bgat(x+x0+n.x*95*SC,y+y0+n.y*95*SC,bg);
   float d1=powf(sat(dot(n,norm(V(-.55f,-.65f,.52f)))),9),d2=powf(sat(dot(n,norm(V(.75f,.35f,.55f)))),12),d3=powf(sat(dot(n,norm(V(.1f,-.9f,.45f)))),20);float th=.35f+.65f*bl2[i];float bd=.72f+.75f*(bl1[i]-bl2[i]*.6f);
   v3 o=V(bg[0]*2.0f+.030f,bg[1]*2.0f+.075f,bg[2]*2.0f+.15f);o=add(o,mul(V(.62f,.84f,1.0f),.85f*d1));o=add(o,mul(V(1.0f,.62f,.34f),.75f*d2));o=add(o,mul(V(1,1,1),1.1f*d3));o=mul(add(o,mul(V(.30f,.50f,.85f),.22f*th)),bd);o=add(o,mul(V(.6f,.9f,1.3f),fro[i]*.9f));
   overpx(x+x0,y+y0,o,cvv*al*.94f);}}
int main(int c,char**v){F0=atoi(v[1]);F1=atoi(v[2]);SC=c>4?atof(v[4]):1;W=1080*SC;H=1920*SC;FPS=60;initfb();FL=malloc((size_t)G*G*9*4);FILE*f=fopen("seg/flakes.f","rb");if(!fread(FL,4,(size_t)G*G*9,f))return 1;fclose(f);
 size_t Z=(size_t)W*H*4+4096;cov=malloc(Z);fro=malloc(Z);tmp=malloc(Z);bl1=malloc(Z);bl2=malloc(Z);BH=H+(int)(240*SC);BGF=malloc((size_t)W*BH*12);BG0=BGF;
 // фон: ночное окно, тёплые огни в расфокусе
 #pragma omp parallel for
 for(int y=0;y<BH;y++)for(int x=0;x<W;x++){float X=x/SC,Y=y/SC;float g=Y/1920;float n=fbm2(X/340,Y/340,4);v3 q=mix3(V(.006f,.012f,.045f),V(.016f,.030f,.085f),g);q=mul(q,.55f+n);float*p=BG0+3*((size_t)y*W+x);p[0]=q.x;p[1]=q.y;p[2]=q.z;}
 static const int bc[]={0xff9a3c,0xffb95a,0x4a90ff,0xff6a4a,0x62c8ff,0xffd890};for(int i=0;i<54;i++){float X=h2(i,1)*1080,Y=1000+h2(i,2)*1180-(h2(i,5)>.7f?700*h2(i,6):0),r=26+h2(i,3)*80;v3 cc=srgb(bc[(int)(h2(i,4)*5.99f)]);for(int y=(int)((Y-r)*SC);y<=(Y+r)*SC;y++)for(int x=(int)((X-r)*SC);x<=(X+r)*SC;x++){if(x<0||y<0||x>=W||y>=BH)continue;float d=hypotf(x/SC-X,y/SC-Y)/r;float g=smooth(1,.80f,d)*(.7f+.5f*d*d)*.050f;float*p=BG0+3*((size_t)y*W+x);p[0]+=cc.x*g;p[1]+=cc.y*g;p[2]+=cc.z*g;}}
 Layer a=loadl("txt/fl_1.l"),b=loadl("txt/fl_2.l"),nb[9];char nm[99];for(int i=0;i<9;i++){sprintf(nm,"txt/fl_n%d.l",i);nb[i]=loadl(nm);}
 int list=!strcmp(v[3],"list");if(!list)openout(v[3]);
 for(int fr=F0;fr<F1;fr++){int F=list?(int)(atof(v[5+fr])*60):fr;float t=F/60.f;BG0=BGF+3*(size_t)W*(int)(t*8.5f*SC);memcpy(FB,BG0,(size_t)W*H*12);
  // дальний снег
  float fall=ease((t-23.2f)/2.8f);
  for(int i=0;i<260;i++){float z=.3f+h2(i,7)*.9f;float X=h2(i,5)*1080+26*sinf(t*z*.8f+i),Y=fmodf(h2(i,6)*2000+t*56*z,2000)-40;float r=1.3f+2.6f*z*z;v3 cc=V(.55f,.72f,1);for(int y=(int)((Y-r)*SC);y<=(Y+r)*SC;y++)for(int x=(int)((X-r)*SC);x<=(X+r)*SC;x++){float d=hypotf((x+.5f)/SC-X,(y+.5f)/SC-Y);overpx(x,y,cc,.42f*smooth(r,r*.2f,d));}}
  float m=ease((t-T2)/2.4f);
  for(int q=0;q<10;q++){int s=q<9?q:4;if(q==4&&1)continue;float gx=540+(s%3-1)*338,gy=1010+(s/3-1)*372;int hero=s==4;float tau,R,X,Y,al=1,rot;
   if(hero){float g=.045f+.955f*powf(sat((t+.2f)/(T2-.2f)),.92f);tau=t<T2?g:1.01f;R=mixf(480,150,m);X=mixf(540,gx,m);Y=mixf(960,gy,m);rot=.12f*sinf(t*.25f)+t*.035f+.26f;
     // увеличение, пока снежинка маленькая
     float zo=mixf(2.6f,1,ease(t/7.0f));if(t<7)R*=zo;}
   else {float st=T2+.9f+.14f*((s*5)%9);tau=ease((t-st)/2.6f)*1.01f;if(tau<=0.005f)continue;R=150;X=gx;Y=gy;rot=.26f+.1f*s+.05f*sinf(t*.7f+s*1.3f);al=1;}
   float fl=fall>0?(t-23.2f):0;if(fl>0){float w=.6f+.8f*h2(s,3);Y+=520*fl*fl*w*.55f;X+=60*sinf(fl*2+s)*fl*.5f;rot+=fl*.6f*(h2(s,4)-.5f)*2;}
   Y+=7*sinf(t*.9f+s*1.7f);if(Y-R>1960)continue;flake(SL[s],X,Y,R,rot,tau,al);}
  bloom(.55f,.20f,.16f);finish(F,.40f,.8f,1);
  drawl(a,540,250,t<.02f?1:1-smooth(4.6f,5.1f,t));drawl(b,540,250,smooth(16.2f,16.7f,t)*(1-smooth(23.2f,23.7f,t)));
  for(int s=0;s<9;s++){float gx=540+(s%3-1)*338,gy=1010+(s/3-1)*372;drawl(nb[s],gx,gy+176,smooth(16.0f+.07f*s,16.4f+.07f*s,t)*(1-smooth(23.0f,23.3f,t)));}
  wm();if(list){sprintf(nm,"prev/fl_%02d.ppm",fr);saveppm(nm);}else put();}
 if(PIPE)pclose(PIPE);}
