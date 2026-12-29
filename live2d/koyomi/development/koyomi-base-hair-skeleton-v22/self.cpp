// Require a positive-length segment inside both triangles. Exclude seams,
// coplanar contacts and vertex/edge touches on both meshes.
bool interior(T a,T b,P u,double &lo,double &hi){
 P v=normal(b);
 double vl=len(v);if(vl<1e-10)return false;
 v=v*(1/vl);
 double d[3];
 for(int i=0;i<3;i++)d[i]=v.dot(a.p[i]-b.p[0]);
 if(*min_element(d,d+3)>=-1e-8||*max_element(d,d+3)<=1e-8)return false;
 lo=1e12;hi=-1e12;
 for(int i=0;i<3;i++){
  int j=(i+1)%3;
  if((d[i]<0)==(d[j]<0))continue;
  P x=a.p[i]+(a.p[j]-a.p[i])*(d[i]/(d[i]-d[j]));
  lo=min(lo,x.dot(u));hi=max(hi,x.dot(u));
 }
 return true;
}
extern "C" int selftest(T *mesh,int n){
 vector<Box> box(n);
 for(int i=0;i<n;i++)for(auto v:mesh[i].p)box[i].add(v);
 for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){
  if(!box[i].hit(box[j]))continue;
  T a=mesh[i],b=mesh[j];
  P u=normal(a).cross(normal(b));
  double mag=len(u);if(mag<1e-16)continue;
  u=u*(1/mag);
  double l,h,r,s;
  if(interior(a,b,u,l,h)&&interior(b,a,u,r,s)&&min(h,s)-max(l,r)>1e-6)return 1;
 }
 return 0;
}
