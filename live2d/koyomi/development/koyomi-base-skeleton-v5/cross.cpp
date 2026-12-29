// Ring broad phase, then exact triangle separating axes including coplanar axes.
#include <algorithm>
#include <cmath>
#include <vector>
using namespace std;
struct P {
 double x,y,z;
 P operator-(P b)const{return {x-b.x,y-b.y,z-b.z};}
 double dot(P b)const{return x*b.x+y*b.y+z*b.z;}
 P cross(P b)const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
};
struct Box{
 double l[3]={1e8,1e8,1e8},h[3]={-1e8,-1e8,-1e8};
 void add(P p){double a[]={p.x,p.y,p.z};for(int i=0;i<3;++i){l[i]=min(l[i],a[i]);h[i]=max(h[i],a[i]);}}
 bool apart(const Box&b)const{for(int i=0;i<3;i++)if(l[i]>b.h[i]||h[i]<b.l[i])return true;return false;}
};
struct T:Box{
 const P *v[3]; P e[3],n;
 void set(const P*a,const P*b,const P*c){
  v[0]=a;v[1]=b;v[2]=c;
  for(int i=0;i<3;i++){add(*v[i]);e[i]=*v[(i+1)%3]-*v[i];}
  n=e[0].cross(e[1]);
 }
 bool hit(const T& b)const{
  if(apart(b))return false;
  for(auto i:v)for(auto j:b.v)if(i==j)return false;
  auto sep=[&](P d){
   double a0=d.dot(*v[0]),a1=d.dot(*v[1]),a2=d.dot(*v[2]);
   double b0=d.dot(*b.v[0]),b1=d.dot(*b.v[1]),b2=d.dot(*b.v[2]);
   return max({a0,a1,a2})<min({b0,b1,b2})||max({b0,b1,b2})<min({a0,a1,a2});
  };
  if(sep(n)||sep(b.n))return false;
  for(P x:e)for(P y:b.e)if(sep(x.cross(y)))return false;
  for(P x:e)if(sep(n.cross(x)))return false;
  for(P x:b.e)if(sep(b.n.cross(x)))return false;
  return true;
 }
};
struct Band:Box{int panel,row;T face[40];};
extern "C" void check(const P* p,int frames,int* out){
 int sizes[]={20,6,8,33,8,33};
 for(int f=0;f<frames;f++,out+=36){
  vector<Band> bands(102);
  int idx=0;
  for(int k=0;k<6;k++){
   for(int i=0;i<sizes[k]-1;i++){
    auto&b=bands[idx++];b.panel=k;b.row=i;
    auto a=p+20*i;
    for(int u=0;u<20;u++){
     int v=(u+1)%20;b.add(a[u]);b.add(a[u+20]);
     b.face[2*u].set(a+u,a+v,a+20+u);
     b.face[2*u+1].set(a+v,a+20+v,a+20+u);
    }
   }
   p+=20*sizes[k];
  }
  for(int i=0;i<idx;i++)for(int j=i;j<idx;j++){
   auto&a=bands[i];auto&b=bands[j];if(a.apart(b))continue;
   int m=a.panel,n=b.panel;
   if(m==0&&n==1&&a.row==18&&b.row==0)continue;
   if(m==0&&(n==2||n==4)&&a.row<9&&b.row<5)continue;
   if(m==1&&(n==3||n==5)&&b.row<5)continue;
   for(int u=0;u<40;++u)for(int v=i==j?u+1:0;v<40;++v)
    if(a.face[u].hit(b.face[v]))out[6*m+n]++;
  }
 }
}
