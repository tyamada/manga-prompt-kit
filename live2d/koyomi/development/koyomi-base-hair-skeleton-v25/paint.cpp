#include <cmath>
#include <algorithm>
struct P {float x,y;};
extern "C" void paint(int w,int n,int* start,float* coords,float* rgba,int* order,unsigned char* out){
 int* seen=new int[w*w]();
 float scale=w/640.f;
 for(int l=0;l<n;l++){
    int j=order[l];float* c=rgba+j*4;
    if(c[3]<=0)continue;
    auto pt=[&](int k){return P{(coords[2*k]-192)*scale,(coords[2*k+1]-74)*scale};};
    auto triangle=[&](P a,P b,P d){
        float u=b.x-a.x,v=b.y-a.y,r=d.x-a.x,s=d.y-a.y,det=u*s-v*r;
        if(fabs(det)<1e-7)return;
        int x0=std::max(0,int(std::min({a.x,b.x,d.x}))),x1=std::min(w-1,int(std::max({a.x,b.x,d.x})));
        int y0=std::max(0,int(std::min({a.y,b.y,d.y}))),y1=std::min(w-1,int(std::max({a.y,b.y,d.y})));
        for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
          int i=y*w+x;if(seen[i]==j+1)continue;
          float h=x+.5f-a.x,k=y+.5f-a.y;
          float p=(h*s-k*r)/det,q=(k*u-h*v)/det;
          if(p>=0&&q>=0&&p+q<=1.000001f){
             seen[i]=j+1;
             for(int t=0;t<3;t++){auto &z=out[3*i+t];z=std::round(z+(c[t]-z)*c[3]);}
          }
        }
    };
    for(int a=start[j];a<start[j+1]-3;a+=3)for(int k=a;k<a+2;k++){
        triangle(pt(k),pt(k+1),pt(k+3));triangle(pt(k+3),pt(k+1),pt(k+4));
    }
 }
 delete[]seen;
}
