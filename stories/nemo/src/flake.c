#include "../lib/c.h"
// модель Рейтера: вода замерзает у края кристалла, 9 разных погод, 9 разных снежинок
#ifndef G
#define G 401
#endif
#define C0 (G/2)
#define NFL 9
#define NT 96
static float *S,*TT; // время замерзания
int main(void){static const float P[NFL][3]={ // alpha, beta, gamma
 {1.0f,.40f,.0010f},{1.0f,.95f,.0f},{1.2f,.30f,.0005f},{1.0f,.65f,.0f},{1.5f,.42f,.0009f},{1.5f,.50f,.0f},{.9f,.55f,.0008f},{1.0f,.18f,.0070f},{1.7f,.42f,.0030f}};
 float*out=malloc(sizeof(float)*G*G*NFL);
 #pragma omp parallel for schedule(dynamic)
 for(int k=0;k<NFL;k++){float al=P[k][0],be=P[k][1],ga=P[k][2];float*s=malloc(G*G*4),*u=malloc(G*G*4),*v=malloc(G*G*4),*w=out+(size_t)k*G*G;for(int i=0;i<G*G;i++){s[i]=be;w[i]=-1;}s[C0*G+C0]=1;w[C0*G+C0]=0;
  static const int dx[6]={1,-1,0,0,1,-1},dy[6]={0,0,1,-1,-1,1};int done=0,it=0;
  for(it=1;it<40000&&!done;it++){
   // меняем погоду по ходу роста, поэтому узор каждый раз другой
   float gm=ga*(1+.9f*sinf(it*(.0021f+.0006f*k)+k)),am=al*(1+.25f*sinf(it*.0013f*(1+k*.2f)+k*2));
   for(int y=1;y<G-1;y++)for(int x=1;x<G-1;x++){int i=y*G+x;int rec=s[i]>=1;if(!rec)for(int q=0;q<6;q++)if(s[i+dy[q]*G+dx[q]]>=1){rec=1;break;}if(rec){v[i]=s[i]+gm;u[i]=0;}else{v[i]=0;u[i]=s[i];}}
   for(int x=0;x<G;x++){u[x]=u[(G-1)*G+x]=u[x*G]=u[x*G+G-1]=be;v[x]=v[(G-1)*G+x]=v[x*G]=v[x*G+G-1]=0;}
   for(int y=1;y<G-1;y++)for(int x=1;x<G-1;x++){int i=y*G+x;float a=0;for(int q=0;q<6;q++)a+=u[i+dy[q]*G+dx[q]];float un=u[i]+am*.5f*(a/6-u[i]);float ns=un+v[i];if(ns>=1&&w[i]<0){w[i]=it;float cx=(x-C0)+(y-C0)*.5f,cy=(y-C0)*.8660254f;if(hypotf(cx,cy)>C0*.80f)done=1;}s[i]=ns;}}
  float mx=it;for(int i=0;i<G*G;i++)if(w[i]>=0)w[i]/=mx;fprintf(stderr,"снежинка %d: %d шагов\n",k,it);}
 FILE*f=fopen("seg/flakes.f","wb");fwrite(out,4,(size_t)G*G*NFL,f);fclose(f);}
