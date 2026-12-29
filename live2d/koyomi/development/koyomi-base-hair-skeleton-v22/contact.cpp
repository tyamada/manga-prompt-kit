#include <algorithm>
#include <cmath>
#include <vector>
using namespace std;
struct P{
 double x,y,z;
 P operator-(P b)const{return {x-b.x,y-b.y,z-b.z};}
 double dot(P b)const{return x*b.x+y*b.y+z*b.z;}
 P cross(P b)const{return {y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
 double at(int i)const{return i==0?x:i==1?y:z;}
};
struct T{P p[3];};
struct Box{
 double lo[3]={1e8,1e8,1e8},hi[3]={-1e8,-1e8,-1e8};
 void add(P a){for(int i=0;i<3;i++){lo[i]=min(lo[i],a.at(i));hi[i]=max(hi[i],a.at(i));}}
 bool hit(const Box &b)const{for(int i=0;i<3;i++)if(lo[i]>b.hi[i]+1e-8||hi[i]<b.lo[i]-1e-8)return false;return true;}
};
bool overlap(const T&a,const T&b){
 auto disjoint=[&](P n){
  double nn=n.dot(n);if(nn<1e-22)return false;
  double eps=1e-8*sqrt(nn);
  double x=n.dot(a.p[0]),y=n.dot(a.p[1]),z=n.dot(a.p[2]);
  double i=n.dot(b.p[0]),j=n.dot(b.p[1]),k=n.dot(b.p[2]);
  return max({x,y,z})+eps<min({i,j,k})||max({i,j,k})+eps<min({x,y,z});
 };
 P e[3],f[3];
 for(int i=0;i<3;i++){e[i]=a.p[(i+1)%3]-a.p[i];f[i]=b.p[(i+1)%3]-b.p[i];}
 P u=e[0].cross(e[1]),v=f[0].cross(f[1]);
 if(disjoint(u)||disjoint(v))return false;
 for(auto x:e)for(auto y:f)if(disjoint(x.cross(y)))return false;
 for(auto x:e)if(disjoint(u.cross(x)))return false;
 for(auto y:f)if(disjoint(v.cross(y)))return false;
 return true;
}
// Each group is a mesh. In hair groups, four faces form one strip interval.
extern "C" void detect(const T* tri,int *offset,int groups,int *out){
 int n=offset[groups];
 vector<Box> bounds(n),whole(groups);
 for(int i=0;i<groups;i++)for(int a=offset[i];a<offset[i+1];a++)
  for(auto p:tri[a].p){bounds[a].add(p);whole[i].add(p);}
 for(int i=0;i<21;i++)for(int j=i;j<groups;j++){
  if(!whole[i].hit(whole[j]))continue;
  bool found=false;
  for(int a=offset[i];a<offset[i+1]&&!found;a++){
   if(!bounds[a].hit(whole[j]))continue;
   for(int b=i==j?offset[i]+4*((a-offset[i])/4+2):offset[j];b<offset[j+1];b++)
    if(bounds[a].hit(bounds[b])&&overlap(tri[a],tri[b])){
     out[(i*groups+j)*2]=a-offset[i];out[(i*groups+j)*2+1]=b-offset[j];found=true;break;
    }
  }
 }
}
extern "C" int pierce(P *p,T *m,int n){
 for(int k=0;k<2;k++)for(int i=0;i<n;i++){
  auto a=m[i].p;P d=p[k+1]-p[k],e=a[1]-a[0],f=a[2]-a[0],h=d.cross(f),s=p[k]-a[0];
  double det=e.dot(h);if(abs(det)<1e-10)continue;
  double u=s.dot(h)/det,v=d.dot(s.cross(e))/det,t=f.dot(s.cross(e))/det;
  if(u>=-1e-9&&v>=-1e-9&&u+v<=1+1e-9&&t>1e-8&&t<=1)return 1;
 }
 return 0;
}
// Compute forbidden view-depth translations of a relative to b by continuous SAT.
extern "C" int intervals(const T *A,int na,const T *B,int nb,double *dest,int cap){
 vector<Box> boxes(nb);
 for(int j=0;j<nb;j++)for(auto p:B[j].p)boxes[j].add(p);
 int count=0;
 for(int i=0;i<na;i++){
  Box h;auto &a=A[i];for(auto p:a.p)h.add(p);h.lo[2]=-1e6;h.hi[2]=1e6;
  for(int j=0;j<nb;j++){
   if(!h.hit(boxes[j]))continue;
   auto &b=B[j];double lo=-1e6,hi=1e6;
   auto separate=[&](P n){
    if(n.dot(n)<1e-22)return false;
    double x=n.dot(a.p[0]),y=n.dot(a.p[1]),z=n.dot(a.p[2]);
    double r=n.dot(b.p[0]),s=n.dot(b.p[1]),t=n.dot(b.p[2]);
    double l=min({r,s,t})-max({x,y,z}),u=max({r,s,t})-min({x,y,z});
    if(abs(n.z)<1e-12)return l>1e-8||u< -1e-8;
    if(n.z<0)swap(l,u);
    lo=max(lo,l/n.z);hi=min(hi,u/n.z);
    return lo>hi+1e-8;
   };
   P e[3],f[3];
   for(int k=0;k<3;k++){e[k]=a.p[(k+1)%3]-a.p[k];f[k]=b.p[(k+1)%3]-b.p[k];}
   P u=e[0].cross(e[1]),v=f[0].cross(f[1]);
   if(separate(u)||separate(v))continue;
   bool skip=false;
   for(auto x:e){for(auto y:f)if(separate(x.cross(y)))skip=true;
    if(skip)break;}
   if(skip)continue;
   for(auto x:e)if(separate(u.cross(x)))skip=true;
   for(auto y:f)if(separate(v.cross(y)))skip=true;
   if(skip)continue;
   if(count>=cap)return -1;
   dest[2*count]=lo;dest[2*count+1]=hi;count++;
  }
 }
 return count;
}
extern "C" void scan(T* a,int n,int m,T* skin,int ns,int* ids){
 vector<Box> boxes(ns);
 for(int j=0;j<ns;j++)for(auto p:skin[j].p)boxes[j].add(p);
 vector<vector<int>> grid(32*32*32);
 auto ix=[](double x){return clamp(int(floor(x/10))+16,0,31);};
 auto cells=[&](Box& b,auto fn){
  for(int x=ix(b.lo[0]);x<=ix(b.hi[0]);x++)
  for(int y=ix(b.lo[1]);y<=ix(b.hi[1]);y++)
  for(int z=ix(b.lo[2]);z<=ix(b.hi[2]);z++)fn(grid[(x*32+y)*32+z]);
 };
 for(int j=0;j<ns;j++)cells(boxes[j],[&](vector<int>& list){list.push_back(j);});
 for(int i=0;i<n;i++){
  for(int k=0;k<m && ids[i]<0;k++){
   T& t=a[i*m+k];Box b;for(auto p:t.p)b.add(p);
   cells(b,[&](vector<int>& list){for(int j:list)if(ids[i]<0&&b.hit(boxes[j])&&overlap(t,skin[j])){ids[i]=k;break;}});
  }
 }
}
