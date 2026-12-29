#include <algorithm>
#include <cmath>
struct V3 {
    double x,y,z;
    V3 operator+(V3 b)const{return {x+b.x,y+b.y,z+b.z};}
    V3 operator-(V3 b)const{return {x-b.x,y-b.y,z-b.z};}
    V3 operator*(double s)const{return {x*s,y*s,z*s};}
    double dot(V3 b)const{return x*b.x+y*b.y+z*b.z;}
};

extern "C" void cap(V3 *v,V3 *z,int *locked,int n,int count,double limit,int passes,int smooth){
 auto project=[&](int i,V3 d){return locked[i]?z[i]*d.dot(z[i]):d;};
 for(int p=0;p<passes;p++){
  double high=0;
  for(int j=0;j<n;j++){
   int a=p%4<2?j:n-1-j,b=(a+1)%n;
   for(int k=0;k<count;k++){
    V3 &x=v[a*count+k], &y=v[b*count+k],d=y-x;
    double s=d.dot(d);
    if(s<=limit*limit)continue;
    high=std::max(high,s-limit*limit);
    V3 l=project(a,d),r=project(b,d);
    double den=d.dot(l+r);
    if(den>1e-10){
      double t=(p<passes-30?1.75:1.05)*(1-limit/sqrt(s))*s/den;
      x=x+l*t;y=y-r*t;
    }
   }
  }
  if(smooth && (p%10==0 || p>=passes-20)){
   for(int i=0;i<n;i++)for(int k=0;k<count;k++){
    V3 &x=v[i*count+k];
    x=x+project(i,v[((i+1)%n)*count+k]+v[((i+n-1)%n)*count+k]-x*2)*.22;
   }
  }
  if(high<1e-8 && p>50)break;
 }
}
