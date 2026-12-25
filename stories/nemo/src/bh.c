#include "../lib/c.h"
// чёрная дыра: луч света из глаза назад по уравнению u''=-u+1.5u^2 (rs=1)
#define SW 6144
#define SH 3072
static uint8_t*SKY;
static void mksky(void){SKY=calloc((size_t)SW*SH*3,1);
 #pragma omp parallel for schedule(dynamic,16)
 for(int y=0;y<SH;y++)for(int x=0;x<SW;x++){float th=PI*(y+.5f)/SH,ph=2*PI*(x+.5f)/SW;v3 d=V(sinf(th)*cosf(ph),cosf(th),sinf(th)*sinf(ph));
  v3 gn=norm(V(.35f,.80f,.45f));float b=dot(d,gn);float w=fbm3(d.x*3+2,d.y*3,d.z*3+5,4);float band=expf(-powf((b+.10f*(w-.5f))/.16f,2));float dust=smooth(.45f,.66f,fbm3(d.x*6,d.y*6+3,d.z*6,6))*expf(-powf(b/.09f,2));
  float cl=powf(fbm3(d.x*9+7,d.y*9,d.z*9+1,5),1.6f);v3 c=mul(mix3(V(.38f,.44f,.75f),V(1,.76f,.56f),smooth(.4f,.7f,w)),band*(.10f+.50f*cl)*(1-.88f*dust));
  float neb=smooth(.56f,.80f,fbm3(d.x*2.3f+11,d.y*2.3f+4,d.z*2.3f,5));c=add(c,mul(V(.55f,.10f,.32f),neb*.09f));float n2=smooth(.58f,.82f,fbm3(d.x*2.0f+1,d.y*2.0f+14,d.z*2.0f+3,5));c=add(c,mul(V(.06f,.26f,.50f),n2*.12f));
  uint8_t*p=SKY+3*((size_t)y*SW+x);p[0]=255*sqrtf(sat(c.x));p[1]=255*sqrtf(sat(c.y));p[2]=255*sqrtf(sat(c.z));}
 for(int i=0;i<26000;i++){float z=2*h2(i,1)-1,ph=2*PI*h2(i,2);if(i%2){z*=.5f;}float th=acosf(z);float m=powf(h2(i,3),7);float X=ph/(2*PI)*SW,Y=th/PI*SH;float s=sinf(th)+.05f;v3 c=mix3(V(1,.72f,.5f),V(.62f,.78f,1),h2(i,4));c=mix3(c,V(1,1,1),.4f);float r=.65f+1.1f*m;
  for(int y=(int)Y-4;y<=Y+4;y++)for(int x=(int)(X-4/s);x<=X+4/s;x++){if(y<0||y>=SH)continue;int xx=(x+SW)%SW;float dx=(x+.5f-X)*s,dy=y+.5f-Y;float g=(.16f+.95f*m)*expf(-(dx*dx+dy*dy)/(r*r));uint8_t*p=SKY+3*((size_t)y*SW+xx);for(int k=0;k<3;k++){float a=p[k]/255.f;a=a*a+g*(k==0?c.x:k==1?c.y:c.z);p[k]=255*sqrtf(sat(a));}}}}
static inline v3 sky(v3 d){float fx=(atan2f(d.z,d.x)/(2*PI)+1)*SW-.5f,fy=acosf(clampf(d.y,-1,1))/PI*SH-.5f;int i=(int)floorf(fx),j=(int)floorf(fy);float f=fx-i,g=fy-j;int j0=j<0?0:j,j1=j+1>SH-1?SH-1:j+1;uint8_t*a=SKY+3*((size_t)j0*SW+i%SW),*b=SKY+3*((size_t)j0*SW+(i+1)%SW),*c=SKY+3*((size_t)j1*SW+i%SW),*e=SKY+3*((size_t)j1*SW+(i+1)%SW);float o[3];for(int k=0;k<3;k++){float v=((a[k]*(1-f)+b[k]*f)*(1-g)+(c[k]*(1-f)+e[k]*f)*g)/255.f;o[k]=v*v;}return V(o[0],o[1],o[2]);}
static v3 bb(float T){ // цвет накала, T 0..2
 v3 a=V(1,.16f,.02f),b=V(1,.50f,.14f),c=V(1,.86f,.62f),d=V(.72f,.84f,1);if(T<.5f)return mix3(a,b,T/.5f);if(T<1)return mix3(b,c,(T-.5f)/.5f);return mix3(c,d,sat((T-1)/.8f));}
static float DT;
#define RI 3.0f
#define RO 11.0f
static v3 disk(v3 p,float r,v3 dir,float*al){float om=.5f/powf(r,1.5f)*3.2f;float a=atan2f(p.z,p.x);float s=0,wS=0;
 for(int k=0;k<2;k++){float P=14;float ph=fmodf(DT/P+k*.5f,1);float w=1-fabsf(2*ph-1);float an=a+om*(ph-.5f)*P+k*2.7f;float ca=cosf(an),sa=sinf(an);
  float lr=r*1.9f;float n=fbm3(ca*3.2f+lr*.12f,sa*3.2f,lr*1.3f+k*9,4);float n2=fbm3(ca*9,sa*9,lr*5+k*5,3);s+=w*(n*1.15f+n2*.62f);wS+=w;}
 s/=wS;float den=smooth(.44f,1.02f,s)*1.7f+.10f;den*=smooth(RI,RI+.45f,r)*smooth(RO,RO-4.5f,r);
 float v=sqrtf(.5f/(r-1));v3 vd=norm(V(-p.z,0,p.x));float mu=-dot(vd,dir);float g=sqrtf(1-1/r)*sqrtf(1-v*v)/(1-v*mu);
 float T=1.18f*powf(RI/r,.75f)*g;float I=powf(g,3.0f)*powf(RI/r,1.9f)*3.6f*(.35f+1.1f*den);*al=sat(den*.92f);return mul(bb(T),I);}
int main(int c,char**v){F0=atoi(v[1]);F1=atoi(v[2]);SC=c>4?atof(v[4]):1;W=1080*SC;H=1920*SC;FPS=30;initfb();mksky();
 static const char*TX[]={"bh_a0","bh_a1","bh_a2","bh_a3","bh_a4","bh_a5","bh_a6","bh_a7","bh_a8","bh_a9","bh_a10","bh_a11","bh_a12"};Layer tl[13];char b[99];for(int i=0;i<13;i++){sprintf(b,"txt/%s.l",TX[i]);tl[i]=loadl(b);}
 Layer h0=loadl("txt/bh_h.l"),pre=loadl("txt/bh_p.l"),fin=loadl("txt/bh_f.l");
 int list=!strcmp(v[3],"list");if(!list)openout(v[3]);
 // время -> log10(r-1)
 static const float kt[]={0,3.5f,8,11.5f,15,18,20.5f,23,25.5f,28,30.3f,32.0f,36};static const float kv[]={1.36f,1.16f,.78f,.42f,.0f,-.45f,-.95f,-1.6f,-2.9f,-5.2f,-9.5f,-22.0f,-25};
 for(int fr=F0;fr<F1;fr++){float t=list?atof(v[5+fr]):fr/FPS;DT=t+20;double lx=kv[0];
  {int i=0;while(i<11&&t>kt[i+1])i++;float h=kt[i+1]-kt[i],s=(t-kt[i])/h;float m0=i>0?(kv[i+1]-kv[i-1])/(kt[i+1]-kt[i-1]):(kv[1]-kv[0])/h*.6f,m1=i<11?(kv[i+2]-kv[i])/(kt[i+2]-kt[i]):0;lx=(2*s*s*s-3*s*s+1)*kv[i]+(s*s*s-2*s*s+s)*h*m0+(-2*s*s*s+3*s*s)*kv[i+1]+(s*s*s-s*s)*h*m1;}
  double eps=pow(10,lx);float r0=1+eps;float g=sqrt(1+1/eps); // 1/sqrt(1-1/r)
  float ig=1/g;
  float inc=.155f+.10f*smooth(3,17,t);float az=.5f+t*.045f;v3 er=V(cosf(inc)*cosf(az),sinf(inc),cosf(inc)*sinf(az)); // положение
  // камера: сначала к дыре, потом оборот назад
  float turn=ease((t-10.6f)/5.2f)*PI;v3 rt=norm(cross(V(0,1,0),er));v3 up0=cross(er,rt);v3 fw=add(mul(er,-cosf(turn)),mul(rt,-sinf(turn)));v3 rr=cross(up0,fw);rr=mul(rr,1);v3 uu=up0;
  float roll=.22f+.10f*sinf(t*.13f)-.22f*smooth(11,15,t);{v3 a=add(mul(rr,cosf(roll)),mul(uu,sinf(roll))),bq=sub(mul(uu,cosf(roll)),mul(rr,sinf(roll)));rr=a;uu=bq;}
  float fov=tanf(mixf(23,34,smooth(3,14,t))*PI/180);float up=mixf(.10f,0,smooth(10,15,t));
  float boost=1+.9f*log10f(fminf(g,300));
  float cr0=2.598f*ig/fov*(W*.5f);
  #pragma omp parallel for schedule(dynamic,4)
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){v3 acc=V(0,0,0);
   int ns=1;for(int s=0;s<ns;s++){
   float ox=ns==1?.5f:(s+.5f)/ns,oy=ns==1?.5f:fmodf(s*.618f+.31f,1);float sx=((x+ox)-W*.5f)/(W*.5f)*fov,sy=-((y+oy)-H*(.5f-up))/(W*.5f)*fov;v3 d=norm(add(fw,add(mul(rr,sx),mul(uu,sy))));
   float ca=dot(d,er);v3 et=sub(d,mul(er,ca));float sa=len(et);if(sa<1e-5f)sa=1e-5f;et=mul(et,1/sa);if(s==0){float bb_=r0*sa*g/2.598f;if((bb_>.93f&&bb_<1.09f)||(turn>1.f&&bb_>.88f&&bb_<1.05f&&ca>-2))ns=turn>2&&cr0<140*SC?8:7;}
   float u=1/r0;float du=-(ca/sa)*ig*u;float ph=0;v3 col=V(0,0,0);float tr=1;v3 pp=mul(er,r0);int hit=0;v3 dirl=d;
   for(int i=0;i<700;i++){float hs=.085f;if(u>.45f&&u<.95f)hs=.055f;float q=fabsf(du)*hs;if(q>.11f*u+.006f)hs*=(.11f*u+.006f)/q;if(hs<.0015f)hs=.0015f;
    float a0=-u+1.5f*u*u;float dh=du+a0*hs*.5f;float un=u+dh*hs;float a1=-un+1.5f*un*un;float dn=dh+a1*hs*.5f;ph+=hs;
    if(un>=1.0f&&u<1.0f&&i>0){hit=1;break;}if(un>1.2f){hit=1;break;}
    if(un<=.0012f){ // ушёл в небо
     float f=u/(u-un+1e-9f);if(un<=0)ph-=hs*(1-f);else ph+=un/fmaxf(-dn,1e-6f);v3 sd=add(mul(er,cosf(ph)),mul(et,sinf(ph)));
     v3 k=sky(sd);k=mul(k,boost*1.0f);if(g>3){float bl=sat(log10f(g)-.4f);k=mix3(k,V(k.x*.75f,k.y*.95f,k.z*1.4f),bl*.6f);}col=add(col,mul(k,tr));hit=1;break;}
    v3 pn=mul(add(mul(er,cosf(ph)),mul(et,sinf(ph))),1/un);
    if(pp.y*pn.y<0){float f=pp.y/(pp.y-pn.y);v3 hp=mix3(pp,pn,f);float hr=sqrtf(hp.x*hp.x+hp.z*hp.z);if(hr>RI&&hr<RO){float al;dirl=norm(sub(pn,pp));v3 dc=disk(hp,hr,dirl,&al);dc=mul(dc,g<2?1:1+.6f*(g-2)/(1+.15f*(g-2)));col=add(col,mul(dc,tr*al));tr*=1-al*.93f;}}
    pp=pn;u=un;du=dn;if(tr<.02f)break;}
   (void)hit;acc=add(acc,col);}
   px(x,y,mul(acc,1.f/ns));}
  // далёкая точка света, когда вселенная стала меньше пикселя
  float cr=2.598f*ig/fov*(W*.5f);if(turn>3.0f&&cr<6*SC){float I=6*(1-sat(cr/(6*SC)))*(1-smooth(33.3f,33.7f,t));float s=2.6f*SC;for(int y=-30;y<=30;y++)for(int x=-30;x<=30;x++){float d=hypotf(x,y);float gg=expf(-d*d/(2*s*s))+.02f*expf(-d/(9*SC));addpx(W/2+x,(int)(H*(.5f-up))+y,mul(V(.85f,.93f,1),I*gg));}}
  bloom(.75f,.16f,.26f);finish(fr,.35f,1.0f,1);
  drawl(h0,540,270,t<.02f?1:1-smooth(2.9f,3.3f,t));
  static const double lv[]={61.0,65,75,90,120,180,300,600,3600,86400,31.56e6,31.56e9,31.56e12};static float lt[13];static int li=0;
  if(!li){li=1;for(int k=0;k<13;k++){lt[k]=99;for(float q=0;q<36;q+=.01f){int i=0;while(i<11&&q>kt[i+1])i++;float h=kt[i+1]-kt[i],s2=(q-kt[i])/h;float m0=i>0?(kv[i+1]-kv[i-1])/(kt[i+1]-kt[i-1]):(kv[1]-kv[0])/h*.6f,m1=i<11?(kv[i+2]-kv[i])/(kt[i+2]-kt[i]):0;double l=(2*s2*s2*s2-3*s2*s2+1)*kv[i]+(s2*s2*s2-2*s2*s2+s2)*h*m0+(-2*s2*s2*s2+3*s2*s2)*kv[i+1]+(s2*s2*s2-s2*s2)*h*m1;double G=sqrt(1+pow(10,-l));if(G*60>=lv[k]){lt[k]=q;break;}}fprintf(stderr,"%.0f с: %.2f\n",lv[k],lt[k]);}lt[0]=3.4f;}
  drawl(pre,540,225,smooth(3.4f,3.8f,t)*(1-smooth(33.3f,33.6f,t)));
  for(int i=0;i<13;i++){float e=i<12?lt[i+1]:33.55f;drawl(tl[i],540,310,smooth(lt[i],lt[i]+.15f,t)*(1-smooth(e-.1f,e,t)));}
  drawl(fin,540,900,smooth(34.0f,34.5f,t)*(1-smooth(37.4f,37.8f,t)));
  wm();if(list){sprintf(b,"prev/bh_%02d.ppm",fr);saveppm(b);}else put();}
 if(PIPE)pclose(PIPE);}
