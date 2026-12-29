#include <algorithm>
#include <cmath>
#include <vector>
using namespace std;
struct HairPoint{double x,y,z;};
// Orthographic depth buffer on the left, one translucent contribution per lock on the right.
extern "C" void draw(const HairPoint* points,const int* ids,int count,const unsigned char* colors,
                     unsigned char* left,unsigned char* right,int w,int h){
 int size=w*h;
 static vector<float> depth(size);
 static vector<int> group(size),last(size);
 fill(depth.begin(),depth.end(),-1e6f);
 fill(group.begin(),group.end(),-1);
 fill(last.begin(),last.end(),-1);
 for(int t=0;t<count;++t){
  auto a=points[3*t],b=points[3*t+1],c=points[3*t+2];
  int id=ids[t];
  int x0=max(0,(int)ceil(min({a.x,b.x,c.x}))), x1=min(w-1,(int)floor(max({a.x,b.x,c.x})));
  int y0=max(0,(int)ceil(min({a.y,b.y,c.y}))), y1=min(h-1,(int)floor(max({a.y,b.y,c.y})));
  double bx=b.x-a.x,by=b.y-a.y,bz=b.z-a.z,cx=c.x-a.x,cy=c.y-a.y,cz=c.z-a.z;
  double det=bx*cy-by*cx;
  if(abs(det)<1e-10)continue;
  double nx=by*cz-bz*cy,ny=bz*cx-bx*cz;
  double light=abs(det-.24*nx-.32*ny)/sqrt(det*det+nx*nx+ny*ny);
  double shade=(id<21?.81:.89)+(id<21?.18:.1)*light;
  for(int y=y0;y<=y1;++y){
   for(int x=x0;x<=x1;++x){
    double u=((x-a.x)*cy-(y-a.y)*cx)/det,v=((y-a.y)*bx-(x-a.x)*by)/det;
    if(u<-1e-7||v<-1e-7||u+v>1.0000001)continue;
    int j=y*w+x;
    if(id<21&&last[j]!=id){
     for(int k=0;k<3;k++)right[3*j+k]=(right[3*j+k]*7+colors[3*id+k]*3)/10;
     last[j]=id;
    }
    double z=a.z+bz*u+cz*v;
    if(z<=depth[j])continue;
    group[j]=id;depth[j]=z;
    for(int k=0;k<3;k++)left[3*j+k]=min(255.,shade*colors[3*id+k]);
   }
  }
 }
 for(int y=1;y<h-1;y++)for(int x=1;x<w-1;x++){
  int j=y*w+x,id=group[j];
  if(id<0)continue;
  if(group[j+1]!=id||group[j-1]!=id||group[j+w]!=id||group[j-w]!=id)
   for(int k=0;k<3;k++)left[3*j+k]=left[3*j+k]*.56+28;
 }
}
