// 2D шарики: расчёт один раз, позиции в файл
#include "../lib/c.h"
#define R 8.3f
#define MAXN 12000
static float X[MAXN],Y[MAXN],PXx[MAXN],PYy[MAXN],born[MAXN];static int N=0;static float V0[MAXN];
#define CS 17
#define GX (1080/CS+3)
#define GY (3200/CS+3)
static int head[GX*GY],nxt[MAXN];
int main(int c,char**v){float TF=atof(v[1]),THOLD=atof(v[2]),TEND=atof(v[3]);int target=atoi(v[4]);
 FILE*f=fopen("seg/beads.pos","wb");FILE*e=fopen("seg/beads.hit","wb");int frames=TEND*60;int SUB=12;float dt=1.f/60/SUB;float acc=0;int fin=0;
 for(int fr=0;fr<frames;fr++){float t=fr/60.f;float hit[4]={0,0,0,0};
  for(int s=0;s<SUB;s++){float ts=t+s*dt;
   if(ts<TF&&N<target){float rate=target/TF*(.86f+.17f*smooth(0,6,ts));acc+=rate*dt;
    while(acc>=1&&N<target){acc-=1;int k=N%3;float cx=540+(k-1)*300+150*sinf(ts*(1.1f+.23f*k)+k*2.1f);float x=cx+(h1(N*3+1)-.5f)*70;X[N]=x;Y[N]=-20-h1(N*3+2)*46;PXx[N]=X[N]-(h1(N*5)-.5f)*160*dt;PYy[N]=Y[N]-(520+200*h1(N*7))*dt;born[N]=ts;N++;}}
   int open=ts>THOLD;
   for(int i=0;i<N;i++){float vx=(X[i]-PXx[i]),vy=(Y[i]-PYy[i]);float sp=hypotf(vx,vy);float damp=sp<.02f?.90f:.9994f;vx*=damp;vy*=damp;PXx[i]=X[i];PYy[i]=Y[i];X[i]+=vx;Y[i]+=vy+1900*dt*dt;V0[i]=hypotf(vx,vy+1900*dt*dt);}
   for(int it=0;it<3;it++){
    memset(head,-1,sizeof head);
    for(int i=0;i<N;i++){int gx=clampf(X[i]/CS+1,0,GX-1),gy=clampf(Y[i]/CS+8,0,GY-1);int g=gy*GX+gx;nxt[i]=head[g];head[g]=i;}
    int up=1; // снизу вверх: куча устойчивее
    for(int gy=GY-2;gy>=1;gy--)for(int gx=1;gx<GX-1;gx++)for(int i=head[gy*GX+gx];i>=0;i=nxt[i]){
     for(int dy=-1;dy<=0;dy++)for(int dx=-1;dx<=1;dx++){if(dy==0&&dx>0)continue;for(int j=head[(gy+dy)*GX+gx+dx];j>=0;j=nxt[j]){if(dy==0&&dx==0&&j>=i)continue;float ax=X[i]-X[j],ay=Y[i]-Y[j];float d2=ax*ax+ay*ay;if(d2>=4*R*R||d2<1e-6f)continue;float d=sqrtf(d2),q=(2*R-d)/d*.5f;
       // нижнему меньше смещения
       float wi=ay>0?.35f:.65f,wj=1-wi;float k1=2*wi*.92f*q,k2=2*wj*.92f*q;
       if(it==0){float nx=ax/d,ny=ay/d;float rvx=(X[i]-PXx[i])-(X[j]-PXx[j]),rvy=(Y[i]-PYy[i])-(Y[j]-PYy[j]);float vn=rvx*nx+rvy*ny;if(vn/dt<-260){int b=X[i]/270;b=b<0?0:b>3?3:b;hit[b]+=-vn/dt*.001f;}
        float tx=-ny,ty=nx;float vt=rvx*tx+rvy*ty;float k=.14f*vt;PXx[i]+=k*tx*.5f;PYy[i]+=k*ty*.5f;PXx[j]-=k*tx*.5f;PYy[j]-=k*ty*.5f;}
       X[i]+=ax*k1;Y[i]+=ay*k1;X[j]-=ax*k2;Y[j]-=ay*k2;}}}
    for(int i=0;i<N;i++){if(X[i]<R){X[i]=R;if(PXx[i]>R)PXx[i]=R-(PXx[i]-R)*.3f;}if(X[i]>1080-R){X[i]=1080-R;if(PXx[i]<X[i])PXx[i]=X[i]+(X[i]-PXx[i])*.3f;}if(!open&&Y[i]>1920-R){float v=Y[i]-PYy[i];Y[i]=1920-R;PYy[i]=Y[i]+(v>.5f?v*.25f:0);PXx[i]+=(X[i]-PXx[i])*.2f;}
     if(open){float g=(ts-THOLD)*520;if(Y[i]>1920-R&&Y[i]<1960&&fabsf(X[i]-540)>g){Y[i]=1920-R;PYy[i]=Y[i];}if(Y[i]>3000)Y[i]=3000;}}}
   for(int i=0;i<N;i++){float vx=X[i]-PXx[i],vy=Y[i]-PYy[i],q=hypotf(vx,vy),m=V0[i]*.97f+25*dt;if(q>m){float k=m/q;PXx[i]=X[i]-vx*k;PYy[i]=Y[i]-vy*k;}}}
  short b[2];for(int i=0;i<target;i++){if(i<N){b[0]=clampf(X[i]*16,-32000,32000);b[1]=clampf(Y[i]*16-16000,-32000,32000);}else b[0]=b[1]=-32000;fwrite(b,2,2,f);}
  fwrite(hit,4,4,e);
  if(fr%300==0){float my=1e9;for(int i=0;i<N;i++)if(Y[i]<my&&t-born[i]>2)my=Y[i];float mx=0;for(int i=0;i<N;i++){float q=hypotf(X[i]-PXx[i],Y[i]-PYy[i])/dt;if(t-born[i]>4)mx+=q/N;}fprintf(stderr,"t=%.1f n=%d верх=%.0f дрожь=%.1f\n",t,N,my,mx);}}
 fclose(f);fclose(e);fprintf(stderr,"всего %d\n",N);}
