// перенос кадра в новую камеру с двойным сглаживанием и чистыми краями
#include <math.h>
#include <string.h>
#include <stdlib.h>
#include <omp.h>
typedef float F;
static inline F mn(F a,F b){return a<b?a:b;} static inline F mx_(F a,F b){return a>b?a:b;}
// чистка смешанных пикселей на границах глубины
float ZC=1e9f; void setzc(F v){ZC=v;} // ZC: дальше этой глубины кадр размыт, края не чистим
void clean(const F*img,const F*z,int W,int H,F tol,F*out){
  unsigned char*m=calloc(W*H,1);
  // фон чистится шире (RB): светлая кайма от сглаживания тянется на 2 пикселя исходника; передний план узко (RF)
  enum{RB=6,RF=2}; F*l1=malloc(4*W*H),*h1=malloc(4*W*H);
  #pragma omp parallel for
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){ F lo=z[y*W+x],hi=lo; for(int i=-RB;i<=RB;i++){int X=x+i; if(X<0||X>=W)continue; F q=z[y*W+X]; lo=mn(lo,q); if(i>=-RF&&i<=RF)hi=mx_(hi,q);} l1[y*W+x]=lo;h1[y*W+x]=hi; }
  #pragma omp parallel for
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){ F c=z[y*W+x],lo=c,hi=c; for(int j=-RB;j<=RB;j++){int Y=y+j; if(Y<0||Y>=H)continue; lo=mn(lo,l1[Y*W+x]); if(j>=-RF&&j<=RF)hi=mx_(hi,h1[Y*W+x]);} m[y*W+x]=(c>lo*(1+tol)&&lo<ZC?1:0)|(c<hi*(1-tol)&&c<ZC?2:0); }
  free(l1);free(h1);
  #pragma omp parallel for
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){ int o=y*W+x; memcpy(out+3*o,img+3*o,12); int k=m[o]; if(!k)continue; F c=z[o]; F s[3]={0,0,0},w=0;
    for(int R=2;R<=9&&w==0;R++) for(int j=-R;j<=R;j++)for(int i=-R;i<=R;i++){int X=x+i,Y=y+j; if(X<0||Y<0||X>=W||Y>=H)continue; int q=Y*W+X; if(m[q])continue; if(fabsf(z[q]-c)>tol*c)continue; F g=1.f/(1+i*i+j*j); for(int a=0;a<3;a++)s[a]+=g*img[3*q+a]; w+=g;}
    if(w>0) for(int a=0;a<3;a++) out[3*o+a]=s[a]/w; }
  free(m);
}
// SS=2: цель вдвое крупнее. st: 1 точно, 2 край, 3 растянутая дыра
void warp(const F*pos,const int*ids,int W,int H,const F*R,const F*V,F f,F tol,int S,F*mx,F*my,F*mz,unsigned char*st){
  int TW=W*S,TH=H*S; F*sx=malloc(4*W*H),*sy=malloc(4*W*H),*sz=malloc(4*W*H);
  #pragma omp parallel for
  for(int i=0;i<W*H;i++){ const F*p=pos+3*i; const F*r=R+12*ids[i]; F q[3],c[3];
    for(int a=0;a<3;a++) q[a]=r[a*4]*p[0]+r[a*4+1]*p[1]+r[a*4+2]*p[2]+r[a*4+3];
    for(int a=0;a<3;a++) c[a]=V[a*4]*q[0]+V[a*4+1]*q[1]+V[a*4+2]*q[2]+V[a*4+3];
    F z=-c[2]; if(z<.02f){sz[i]=-1;continue;} sx[i]=(W*.5f+f*c[0]/z)*S-.5f; sy[i]=(H*.5f-f*c[1]/z)*S-.5f; sz[i]=z; }
  for(int i=0;i<TW*TH;i++){mz[i]=1e9f;mx[i]=my[i]=-1;st[i]=0;}
  for(int pass=0;pass<2;pass++)
  #pragma omp parallel
  { int T=omp_get_num_threads(),id=omp_get_thread_num(); int y0b=(long)TH*id/T,y1b=(long)TH*(id+1)/T;
    for(int y=0;y<H-1;y++)for(int x=0;x<W-1;x++){
      int c4[4]={y*W+x,y*W+x+1,(y+1)*W+x,(y+1)*W+x+1}; F za=sz[c4[0]],zb=sz[c4[1]],zc=sz[c4[2]],zd=sz[c4[3]]; if(za<0||zb<0||zc<0||zd<0)continue;
      F Y0=mn(mn(sy[c4[0]],sy[c4[1]]),mn(sy[c4[2]],sy[c4[3]])),Y1=mx_(mx_(sy[c4[0]],sy[c4[1]]),mx_(sy[c4[2]],sy[c4[3]])); if(Y1<y0b||Y0>=y1b)continue;
      F lo=mn(mn(za,zb),mn(zc,zd)),hi=mx_(mx_(za,zb),mx_(zc,zd)); int brk=(hi-lo)>tol*lo||ids[c4[0]]!=ids[c4[1]]&&(hi-lo)>tol*.25f*lo; if(brk!=pass)continue;
      F X0=mn(mn(sx[c4[0]],sx[c4[1]]),mn(sx[c4[2]],sx[c4[3]])),X1=mx_(mx_(sx[c4[0]],sx[c4[1]]),mx_(sx[c4[2]],sx[c4[3]]));
      int small=(X1-X0)<S*2.2f&&(Y1-Y0)<S*2.2f; int q[2][3]={{0,1,2},{1,3,2}};
      for(int k=0;k<2;k++){ int i0=c4[q[k][0]],i1=c4[q[k][1]],i2=c4[q[k][2]]; F x0=sx[i0],y0=sy[i0],x1=sx[i1],y1=sy[i1],x2=sx[i2],y2=sy[i2];
        int ya=(int)ceilf(mn(y0,mn(y1,y2))),yb=(int)floorf(mx_(y0,mx_(y1,y2))); if(ya<y0b)ya=y0b; if(yb>=y1b)yb=y1b-1; if(ya>yb)continue;
        int xa=(int)ceilf(mn(x0,mn(x1,x2))),xb=(int)floorf(mx_(x0,mx_(x1,x2))); if(xa<0)xa=0; if(xb>=TW)xb=TW-1; if(xa>xb||xb-xa>900||yb-ya>900)continue;
        F D=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0); if(fabsf(D)<1e-9f)continue; if(D<0&&!pass)continue; D=1/D;
        for(int yy=ya;yy<=yb;yy++)for(int xx=xa;xx<=xb;xx++){
          F w1=((xx-x0)*(y2-y0)-(x2-x0)*(yy-y0))*D,w2=((x1-x0)*(yy-y0)-(xx-x0)*(y1-y0))*D,w0=1-w1-w2; if(w0<-1e-4f||w1<-1e-4f||w2<-1e-4f)continue; int o=yy*TW+xx;
          if(!pass){ F z=w0*sz[i0]+w1*sz[i1]+w2*sz[i2]; if(z<mz[o]){mz[o]=z;st[o]=1;mx[o]=w0*(i0%W)+w1*(i1%W)+w2*(i2%W);my[o]=w0*(i0/W)+w1*(i1/W)+w2*(i2/W);} }
          else if(small){ int b=w0>w1?(w0>w2?i0:i2):(w1>w2?i1:i2); F z=sz[b]; if(z<mz[o]*(st[o]==1?.999f:1.f)||st[o]==3){mz[o]=z;st[o]=2;mx[o]=b%W;my[o]=b/W;} }
          else { if(st[o]==1||st[o]==2)continue; int b=i0; if(sz[i1]>sz[b])b=i1; if(sz[i2]>sz[b])b=i2; if(st[o]==3&&mz[o]>=sz[b])continue; st[o]=3;mz[o]=sz[b];mx[o]=b%W;my[o]=b/W; }
        } } } }
  free(sx);free(sy);free(sz);
}
