#include <algorithm>
#include <cmath>
#include <vector>
using namespace std;
struct V{
 double x,y,z;
 V operator-(V b)const{return{x-b.x,y-b.y,z-b.z};}
 double dot(V b)const{return x*b.x+y*b.y+z*b.z;}
 V cross(V b)const{return{y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
};
struct Box{
 V l,h;
 Box(V a,V b,V c):l{min({a.x,b.x,c.x}),min({a.y,b.y,c.y}),min({a.z,b.z,c.z})},
 h{max({a.x,b.x,c.x}),max({a.y,b.y,c.y}),max({a.z,b.z,c.z})}{}
 bool overlap(const Box& b)const{
 return !(h.x<b.l.x||l.x>b.h.x||h.y<b.l.y||l.y>b.h.y||h.z<b.l.z||l.z>b.h.z);
 }
};
struct Tri{
 V a,b,c,u,v,w,n;
 Box box;
 Tri(V a,V b,V c):a(a),b(b),c(c),u(b-a),v(c-b),w(a-c),n(u.cross(v)),box(a,b,c){}
 bool cut(const Tri& t)const{
 if(!box.overlap(t.box))return false;
 auto split=[&](V d){
 double x=a.dot(d),y=b.dot(d),z=c.dot(d),i=t.a.dot(d),j=t.b.dot(d),k=t.c.dot(d);
 return max({x,y,z})+1e-9<min({i,j,k})||max({i,j,k})+1e-9<min({x,y,z});
 };
 if(split(n)||split(t.n))return false;
 for(auto e:{u,v,w}){
 if(split(n.cross(e)))return false;
 for(auto f:{t.u,t.v,t.w})if(split(e.cross(f)))return false;
 }
 for(auto f:{t.u,t.v,t.w})if(split(t.n.cross(f)))return false;
 return true;
 }
};
extern "C" int intersections(V *p,int count,V* cloth,int nc,int self){
 vector<Tri> a,b;
 for(int i=0;i<count*3;i+=3)a.emplace_back(p[i],p[i+1],p[i+2]);
 for(int i=0;i<nc*3;i+=3)b.emplace_back(cloth[i],cloth[i+1],cloth[i+2]);
 int total=0;
 if(self){
 // Two triangles per span; exclude same and adjoining spans only in the diagnostic sweep.
 for(int i=0;i<count;i++)for(int j=i+1;j<count;j++)
 if(abs(i%(count/2)-j%(count/2))>1&&a[i].cut(a[j]))total++;
 }else{
 for(auto& t:a)for(auto& s:b)if(t.cut(s))total++;
 }
 return total;
}
// Per cell: strict descent and common transverse ordering imply a simple horizontal slice.
// A tangent plane of the next smaller capped cylinder separates the entire cell.
extern "C" void certify(V* p,int n,int m,double R,double H,double *output){
 double gap=1e5,order=1e5,descent=1e5;
 for(int i=0;i<n-1;i++){
 V* a=p+i*m;V* b=a+m;
 descent=min(descent,a->y-b->y);
 V f=a[m/2],g=b[m/2];
 double fx=f.x/hypot(f.x,f.z)+g.x/hypot(g.x,g.z),fz=f.z/hypot(f.x,f.z)+g.z/hypot(g.x,g.z);
 V direction={fz/hypot(fx,fz),0,-fx/hypot(fx,fz)};
 for(int j=0;j<m-1;j++){
 order=min({order,(a[j+1]-a[j]).dot(direction),(b[j+1]-b[j]).dot(direction)});
 V d={(a[j].x+a[j+1].x+b[j].x+b[j+1].x)/(R*R),
 max(0.,2*(a[j].y+b[j].y))/(H*H),
 (a[j].z+a[j+1].z+b[j].z+b[j+1].z)/(R*R)};
 double support=hypot(hypot(d.x,d.z)*R,d.y*H);
 double dist=(min({a[j].dot(d),a[j+1].dot(d),b[j].dot(d),b[j+1].dot(d)})-support)/sqrt(d.dot(d));
 gap=min(gap,dist);
 }
 }
 output[0]=gap;output[1]=order;output[2]=descent;
}
extern "C" void clothTest(V* strip,int n,int m,V* cloth,int nc,double* rec){
 vector<Tri> c;for(int i=0;i<nc*3;i+=3)c.emplace_back(cloth[i],cloth[i+1],cloth[i+2]);
 double top=-1000;
 for(auto &t:c)top=max(top,t.box.h.y);
 for(int k=0;k<21;k++,strip+=n*m,rec+=4){
 double count=0,factor=0,near=1e4,part=-1;
 for(int i=n-2;i>=0;i--){
 V *a=strip+i*m,*b=a+m;
 if(b->y>top+4)break;
 for(int j=0;j<m-1;j++){
 Tri u(a[j],b[j],a[j+1]),v(b[j],a[j+1],b[j+1]);
 double x0=min(u.box.l.x,v.box.l.x),x1=max(u.box.h.x,v.box.h.x);
 double z0=min(u.box.l.z,v.box.l.z),z1=max(u.box.h.z,v.box.h.z);
 for(int l=0;l<nc;l++){
 auto& t=c[l];auto box=t.box;
 if(b->y>box.h.y+4||x1+2<box.l.x||x0-2>box.h.x||z1+2<box.l.z||z0-2>box.h.z)continue;
 near=min(near,b->y-box.h.y);
 factor=max(factor,(box.h.y+3-b->y)/(-b->y));
 if(u.cut(t)||v.cut(t)){count++;part=l;}
 }
 }
 }
 rec[0]=count;rec[1]=factor;rec[2]=near;rec[3]=part;
 }
}
