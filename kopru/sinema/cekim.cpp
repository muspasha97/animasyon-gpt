// Headless CPU rasterizer for the Three.js scene stream. Coordinates in world metres.
#include <algorithm>
#include <vector>
#include <cmath>
#include <cstdio>
#include <cstdlib>
using namespace std;
struct V{
 float x,y,z;
 V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
 V operator*(float s)const{return {x*s,y*s,z*s};}
 V operator*(V b)const{return {x*b.x,y*b.y,z*b.z};}
 float dot(V b)const{return x*b.x+y*b.y+z*b.z;}
 V cross(V b)const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
 V unit()const{return *this*(1.f/sqrtf(dot(*this)+1e-18f));}
};
struct M{ V x;float a;V y;float b;V z;float c;V pos;float d;
 V mul(V v)const{return x*v.x+y*v.y+z*v.z+pos;}
 V inv(V v)const{v=v-pos;return {x.dot(v),y.dot(v),-z.dot(v)};}
};
struct Tr{V a,b,c,col;float glow;};
struct Pose{M mat;float glow;};
struct Shot{M cam;float f,t;vector<Pose> obj;};
const V sun=V{.37f,.137f,-1}.unit();
float sat(float a){return clamp(a,0.f,1.f);}
V mix(V a,V b,float t){return a+(b-a)*sat(t);}
vector<vector<Tr>> scene;
float grainHash(int x,int y){
 unsigned k=unsigned(x)*467193u+unsigned(y)*73856093u;k^=k>>13;k*=1274126177u;
 return float(k^(k>>15))*(1.f/4294967296.f);
}
float noise(float x,float y){
 int i=floorf(x),j=floorf(y); x-=i;y-=j;
 x=x*x*(3-2*x);y=y*y*(3-2*y);
 return (grainHash(i,j)*(1-x)+grainHash(i+1,j)*x)*(1-y)+(grainHash(i,j+1)*(1-x)+grainHash(i+1,j+1)*x)*y;
}
int theme;
V sky(V d,float t){
 float h=max(.0f,d.y),s=max(0.f,2-2*d.dot(sun));
 V col=mix({255,174,109},{199,121,136},h*4);
 col=mix(col,{49,76,135},(h-.135f)*2.2f);
 if(theme==1)col=mix({210,238,250},{52,140,204},h*2.1f);
 if(theme==2)col=mix({255,111,48},{73,44,113},h*2.3f);
 if(theme==3){
  col=mix({58,49,102},{7,16,47},h*2.8f);
  const float u=atan2f(d.x,-d.z)*370,w=d.y*370;
  if(grainHash(floorf(u),floorf(w))>.992f && fabsf(u-roundf(u)-.0f)>.33f && fabsf(w-roundf(w))>.33f) col=col+V{150,165,205};
  return col+V{135,181,231}*sat((.0012f-s)*7600)+V{44,62,85}*(.005f/(s+.005f));
 }
 if(h>.015f){
  float x=d.x/(h+.04f)*2.2f-t*.036f,y=d.z/(h+.04f)*4.5f;
  float a=noise(x,y)+.48f*noise(x*2,y*2)+.25f*noise(x*4,y*4)+.12f*noise(x*8,y*8);
  col=mix(col,theme==1?V{255,255,255}:V{255,186,151},(a-1.05f)*1.32f*sat(h*15));
 }
 col=col+V{68,63,25}*(.048f/(s+.048f))+V{49,80,114}*(.005f/(s+.005f));
 return col+V{274,285,262}*sat((.00145f-s)*10500);
}
template<class T>void read1(T &a){if(fread(&a,sizeof(a),1,stdin)!=1)exit(2);}
vector<unsigned char> render(Shot &sh,int W,int H){
 const int wh=W*H;float f=sh.f*H*.5f;auto cam=sh.cam;
 vector<V> rgb(wh);vector<float> dep(wh,0);
 for(int m=0;m<int(scene.size());m++){
  auto &po=sh.obj[m];auto &model=po.mat;
  for(const auto &tr:scene[m]){
   V a=model.mul(tr.a),b=model.mul(tr.b),c=model.mul(tr.c);
   V A=cam.inv(a),B=cam.inv(b),C=cam.inv(c);
   if(min({A.z,B.z,C.z})<.12f)continue;
   auto screen=[&](V p){return V{W*.5f+f*p.x/p.z,H*.5f-f*p.y/p.z,1/p.z};};
   auto l=screen(A),q=screen(B),r=screen(C);
   int xl=max(0,int(ceilf(min({l.x,q.x,r.x})))),xh=min(W-1,int(floorf(max({l.x,q.x,r.x}))));
   int yl=max(0,int(ceilf(min({l.y,q.y,r.y})))),yh=min(H-1,int(floorf(max({l.y,q.y,r.y}))));
   if(xl>xh || yl>yh)continue;
   V u=q-l,v=r-l; float det=u.x*v.y-v.x*u.y;if(fabsf(det)<1e-7f)continue;
   V center=(a+b+c)*(1.f/3),d=center-cam.pos,eye=d.unit(),n=(b-a).cross(c-a).unit();
   if(n.dot(eye)>0)n=n*(-1);
   float nd=n.dot(sun),facing=-n.dot(eye),rim=powf(1-sat(facing),3);
   V light=V{.43,.39,.55}+V{.18,.18,.19}*n.y+V{.69,.49,.23}*sat(nd+.12f);
   V color=tr.col*light+V{14,13,28};
   if(tr.glow==-2){
     float a=.52f+.16f*sinf(center.x+sh.t*1.7f)+.12f*sinf(center.z*2.6f+sh.t*1.4f);
     color=tr.col*a+V{14,41,58};
   }else if(tr.glow<0){
     float h=(tr.a.y+tr.b.y+tr.c.y)/3;
     float fire=po.glow*expf(-.021f*(h-3)*(h-3));
     color=tr.col*(light+V{.27,.21,.15})+V{42,21,8}*sat(nd+.48f)+V{95,63,27}*rim+V{12,7,19};
     color=color+V{258,123,21}*fire;
   }else if(tr.glow>0)color=tr.col*tr.glow+V{45,12,9};
   if(theme==1)color=color*V{1.08f,1.28f,1.24f};
   if(theme==2)color=color*V{1.13f,.86f,.94f};
   if(theme==3 && tr.glow==-.5f)color=color*V{.82f,.85f,.98f};
   else if(theme==3 && tr.glow<=0){
     float fire=tr.glow==-1?po.glow*expf(-.022f*powf((tr.a.y+tr.b.y+tr.c.y)/3-3,2)):0.f;
     color=color*V{.39f,.54f,.77f}+V{138,57,7}*fire;
   }
   float dist=sqrtf(d.dot(d));
   float haze=(1-expf(-max(0.f,dist-12)*(.0058f+.004f*sat((12-center.y)/15))))*(tr.glow<0?.74f:1.f);
   float glint=1/(1+24*max(0.f,1-eye.dot(sun)));
   V air=mix({167,109,142},{255,159,99},glint+.21f*sat((dist-90)/160));
   if(theme==3){air=V{43,45,84};glint*=.2f;}
   if(theme==1)air=V{132,192,211};
   color=mix(color,air,haze)+V{52,25,8}*(glint*glint*sat((dist-8)/65));
   if(theme==4){
     V key=V{-.53f,.74f,.42f}.unit();
     float soft=sat((n.dot(key)+.33f)*.75f);
     float bounce=sat(n.x*.68f+n.y*.39f+n.z*.52f);
     float edge=powf(1-sat(facing),3.f)*sat(n.y*.65f-n.z*.42f+.27f);
     V light=V{.54f,.52f,.59f}+V{.51f,.45f,.36f}*soft+V{.10f,.14f,.22f}*bounce;
     color=tr.col*light+V{5,3,7}+V{68,43,21}*edge;
     if(tr.glow>0)color=tr.col*tr.glow;
     color=mix(color,{78,45,65},.018f*max(0.f,dist-3.f));
   }
   float ix=v.y/det,iy=-v.x/det,jx=-u.y/det,jy=u.x/det;
   for(int y=yl;y<=yh;y++)for(int x=xl;x<=xh;x++){
    float i=(x-l.x)*ix+(y-l.y)*iy,j=(x-l.x)*jx+(y-l.y)*jy;
    if(i<-.00001f || j<-.00001f || i+j>1.00001f)continue;
    float z=l.z+u.z*i+v.z*j;int k=y*W+x;
    if(z>dep[k]){dep[k]=z;rgb[k]=color;
      if(tr.glow==-2){
        V ray=cam.x*((x-W*.5f)/f)+cam.y*((H*.5f-y)/f)-cam.z;
        V pos=cam.pos+ray*(1/z);
        float w=.35f*sinf(pos.x*1.8f+sh.t*2.2f+pos.z)+.4f*sinf(pos.z*3.3f+sh.t*2.7f)+.25f*sinf(pos.x*1.4f+pos.z*5.1f-sh.t*2);
        ray.y=-ray.y;
        float glare=sat((ray.unit().dot(sun)-.927f)*13+w*.32f);
        rgb[k]=color+V{36,61,59}*sat(w)+ (theme==3?V{79,99,142}:V{247,163,61})*(glare*glare*glare);
      }}
   }
  }
 }
 // Quarter-resolution optical bloom
 const int D=8,U=(W+D-1)/D,R=(H+D-1)/D; vector<V> glow(U*R),tmp(U*R);
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
  int k=y*W+x;
  if(dep[k]==0)rgb[k]=sky((cam.x*(x-W*.5f)+cam.y*(H*.5f-y)-cam.z*f).unit(),sh.t);
  V a=rgb[k];float hot=sat((a.x+.6f*a.y-297)*.009f);
  if(hot>0)glow[y/D*U+x/D]=glow[y/D*U+x/D]+a*(hot/(D*D));
 }
 for(int pass=0;pass<3;pass++){
  int s=pass==0?1:2;
  for(int y=0;y<R;y++)for(int x=0;x<U;x++){
   V a={};for(int j=-s;j<=s;j++)a=a+glow[y*U+clamp(x+j,0,U-1)];tmp[y*U+x]=a*(1.f/(s*2+1));
  }
  for(int y=0;y<R;y++)for(int x=0;x<U;x++){
   V a={};for(int j=-s;j<=s;j++)a=a+tmp[clamp(y+j,0,R-1)*U+x];glow[y*U+x]=a*(1.f/(s*2+1));
  }
 }
 vector<unsigned char> out(wh*3);
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
   int k=y*W+x;float X=max(0.f,(x+.5f)/D-.5f),Y=max(0.f,(y+.5f)/D-.5f);
   int i=int(X),j=int(Y),ii=min(U-1,i+1),jj=min(R-1,j+1);
   V b=mix(mix(glow[j*U+i],glow[j*U+ii],X-i),mix(glow[jj*U+i],glow[jj*U+ii],X-i),Y-j);
   float xx=(x-W*.5f)/W,yy=(y-H*.5f)/H;
   V a=(rgb[k]+b*.19f)*(1.076f-.39f*(xx*xx+yy*yy));
   float grain=3.9f*(grainHash(x,y+int(sh.t*24)*71)-.5f);
   auto pack=[=](float c){return (unsigned char)clamp(c+grain-4.f,0.f,255.f);};
   out[k*3]=pack(a.x);out[k*3+1]=pack(a.y);out[k*3+2]=pack(a.z);
 }
 return out;
}
int main(int argc,char** argv){
 if(argc<3)return 1;
 int n;read1(n);if(n<1||n>4500)return 2;scene.resize(n);
 int budget=680000;
 for(auto &g:scene){int k;read1(k);if(k<0||k>budget)return 2;budget-=k;g.resize(k);for(auto &t:g)read1(t);}
 int frames;read1(frames);read1(theme);if(frames<48||frames>480)return 2;
 vector<Shot> shots(frames);
 for(auto &s:shots){read1(s.cam);read1(s.f);read1(s.t);s.obj.resize(n);for(auto &m:s.obj)read1(m);}
 int count=argc==3?frames:argc-3;
 #pragma omp parallel for ordered schedule(dynamic,1)
 for(int h=0;h<count;h++){
  auto frame=render(shots.at(argc==3?h:atoi(argv[h+3])),atoi(argv[1]),atoi(argv[2]));
  #pragma omp ordered
  fwrite(frame.data(),1,frame.size(),stdout);
 }
}
