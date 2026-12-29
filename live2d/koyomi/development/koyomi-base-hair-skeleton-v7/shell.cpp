#include <algorithm>
#include <cmath>
using namespace std;
struct V {
 double x,y,z;
 V operator-(V b)const{return{x-b.x,y-b.y,z-b.z};}
 V cross(V b)const{return{y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
 double dot(V b)const{return x*b.x+y*b.y+z*b.z;}
};
extern "C" void roof(int n,V* line,V* tri,int count,double* out){
 for(int i=0;i<21;i++)out[i]=0;
 for(int j=0;j<count;j++,tri+=3){
   V t=tri[0],u=tri[1],v=tri[2];
   double top=max({t.y,u.y,v.y}),x0=min({t.x,u.x,v.x}),x1=max({t.x,u.x,v.x}),z0=min({t.z,u.z,v.z}),z1=max({t.z,u.z,v.z});
   for(int i=0;i<21;i++){
     for(int k=0;k<n-1;k++){
      V a=line[n*i+k],b=line[n*i+k+1];
      if(min(a.y,b.y)>top+1||max(a.x,b.x)<x0||min(a.x,b.x)>x1||max(a.z,b.z)<z0||min(a.z,b.z)>z1)continue;
      // Clip projected segment against barycentric half spaces of the moving face.
      double den=(u.x-t.x)*(v.z-t.z)-(u.z-t.z)*(v.x-t.x);
      if(abs(den)<1e-10)continue;
      auto bc=[&](V p){
        double s=((p.x-t.x)*(v.z-t.z)-(p.z-t.z)*(v.x-t.x))/den;
        double d=((u.x-t.x)*(p.z-t.z)-(u.z-t.z)*(p.x-t.x))/den;
        return V{1-s-d,s,d};
      };
      V l=bc(a),r=bc(b);double lo=0,hi=1;
      auto clip=[&](double x,double y){
        if(x<0&&y<0){hi=-1;return;}
        if(x<0)lo=max(lo,x/(x-y));
        if(y<0)hi=min(hi,x/(x-y));
      };
      clip(l.x,r.x);clip(l.y,r.y);clip(l.z,r.z);
      if(hi<lo)continue;
      V h{t.y,u.y,v.y};double m=l.dot(h)-a.y+1,delta=r.dot(h)-b.y+1-m;
      out[i]=max({out[i],m+lo*delta,m+hi*delta});
     }
   }
 }
}
