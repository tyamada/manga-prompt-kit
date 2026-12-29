#include <algorithm>
#include <cmath>
using namespace std;
struct V{
 double x,y,z;
 V operator+(V a)const{return{x+a.x,y+a.y,z+a.z};}
 V operator-(V a)const{return{x-a.x,y-a.y,z-a.z};}
 V operator*(double s)const{return{x*s,y*s,z*s};}
 double dot(V a)const{return x*a.x+y*a.y+z*a.z;}
 double len()const{return sqrt(dot(*this));}
};
double clamp1(double t){return max(0.,min(1.,t));}
V sphere(V p){return {p.x/94,(p.y+4)/119,p.z/107};}
// Narrow phase: finite line segments, including end caps.
V distance3(V p,V u,V q,V v,double &s,double &t){
 V w=p-q;
 double a=u.dot(u),b=u.dot(v),c=v.dot(v),d=u.dot(w),e=v.dot(w);
 double D=a*c-b*b;
 s=D>1e-10?clamp1((b*e-c*d)/D):0;
 t=clamp1((b*s+e)/max(c,1e-12));
 s=clamp1((b*t-d)/max(a,1e-12));
 return w+u*s-v*t;
}
void move(V *p,int i,double t,V delta){
 double a=i%9?1-t:0,b=t;
 double w=max(.05,a*a+b*b);
 p[i]=p[i]+delta*(a/w);p[i+1]=p[i+1]+delta*(b/w);
}
bool farAxis(double a,double b,double c,double d,double pad){
 return min(a,b)>max(c,d)+pad||min(c,d)>max(a,b)+pad;
}
extern "C" void check(int n,V *points,double *out,double pad,int solve,int mode,double* lifts){
 for(int frame=0;frame<n;frame++){
 V *p=points+frame*189;
 double *r=out+frame*3;
 r[0]=r[1]=r[2]=1e3;
 for(int i=0;i<189;i++){
 if(i%9==8)continue;
 double radius=i%9==0?2:4;
 V h=sphere(p[i]),u=sphere(p[i+1])-h;
 double t=clamp1(-h.dot(u)/max(1e-12,u.dot(u)));
 V v=h+u*t;
 double g=(v.len()-1)*94-radius;
 r[0]=min(r[0],g);
 if(mode!=2&&solve&&g<pad)move(p,i,t,V{94*v.x,119*v.y,107*v.z}*((pad-g)/94/max(1e-9,v.len())));
 if(mode!=1)for(int sign:{-1,1}){
 double s;
 V diff=distance3(p[i],p[i+1]-p[i],V{40.*sign,-205+lifts[2*frame+(sign>0)],0},V{74.*sign,-17,0},s,t);
 g=diff.len()-43-radius;r[1]=min(r[1],g);
 if(solve&&g<pad)move(p,i,s,diff*((pad-g)/max(1e-9,diff.len())));
 }
 for(int j=(i/9+1)*9;j<189;j++){
 if(j%9==8)continue;
 double sum=radius+(j%9==0?2:4),bound=sum+max(pad,min(20.,r[2]));
 V a=p[i],b=p[i+1],c=p[j],d=p[j+1];
 if(farAxis(a.x,b.x,c.x,d.x,bound)||farAxis(a.y,b.y,c.y,d.y,bound)||farAxis(a.z,b.z,c.z,d.z,bound))continue;
 double s;
 V diff=distance3(a,b-a,c,d-c,s,t);
 g=diff.len()-sum;r[2]=min(r[2],g);
 if(solve&&g<pad){
 V delta=diff*((pad-g)/max(1e-8,diff.len()));
 double share=i%9==0&&s<.15?.05:(j%9==0&&t<.15?.95:.5);
 move(p,i,s,delta*share);move(p,j,t,delta*(share-1));
 }
 }
 }
 }
}
