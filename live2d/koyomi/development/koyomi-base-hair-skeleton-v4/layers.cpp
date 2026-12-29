#include <algorithm>
#include <cmath>
#include <vector>
using namespace std;
struct P{double x,y,z;};
struct Sample{int id;double z;};
constexpr int W=640;
struct Pixel{int n=0;Sample samples[21];};
// Each orthographic column stores a front surface per strand.
// Adjacent surfaces are separated in camera space, preserving their visibility order.
extern "C" void layers(int count,P* b,double* out){
 vector<Pixel> image(W*W);
 vector<int> touched;
 for(int f=0;f<count;f++,b+=21*66,out+=5){
  for(int k=0;k<21;k++){
   auto triangle=[&](P a,P d,P e){
    double dx=d.x-a.x,dy=d.y-a.y,ex=e.x-a.x,ey=e.y-a.y,det=dx*ey-dy*ex;
    if(abs(det)<1e-10)return;
    int x0=ceil(min({a.x,d.x,e.x})),x1=floor(max({a.x,d.x,e.x}));
    int y0=ceil(min({a.y,d.y,e.y})),y1=floor(max({a.y,d.y,e.y}));
    for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
     double s=((x-a.x)*ey-(y-a.y)*ex)/det,t=((y-a.y)*dx-(x-a.x)*dy)/det;
     if(s<0||t<0||s+t>1)continue;
     int idx=(y+W/2)*W+x+W/2;
     auto& p=image[idx];
     if(!p.n)touched.push_back(idx);
     double z=a.z+s*(d.z-a.z)+t*(e.z-a.z);
     if(p.n&&p.samples[p.n-1].id==k)p.samples[p.n-1].z=max(p.samples[p.n-1].z,z);
     else p.samples[p.n++]={k,z};
    }
   };
   for(int i=0;i<32;i++){
    P* a=b+k*66+i;
    triangle(a[0],a[1],a[33]);triangle(a[33],a[1],a[34]);
   }
  }
  out[3]=1e4;
  for(int index:touched){
   auto& p=image[index];
   if(p.n>1){
    out[0]++;
    auto q=p.samples;
    sort(q,q+p.n,[](Sample a,Sample b){return a.z>b.z;});
    double last=q[0].z;
    for(int i=1;i<p.n;i++){
     double old=q[i].z;
     if(last-old<1.)out[1]++;
     last=old;
     q[i].z=min(old,q[i-1].z-1.25);
     double gap=q[i-1].z-q[i].z;
     if(gap<1.-1e-6)out[2]++;
     out[3]=min(out[3],gap);
     out[4]=max(out[4],old-q[i].z);
    }
   }
   p.n=0;
  }
  touched.clear();
 }
}
