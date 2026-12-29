// Split intersecting locks into finer fibres. Cut only the region away from
// the centre rail. All operations are on head-space triangles, before projection.
#include "contact.cpp"
P operator+(P a,P b){return {a.x+b.x,a.y+b.y,a.z+b.z};}
P operator*(P a,double s){return {a.x*s,a.y*s,a.z*s};}
double len(P a){return sqrt(a.dot(a));}
P normal(T a){return (a.p[1]-a.p[0]).cross(a.p[2]-a.p[0]);}
#include "self.cpp"
struct Plane{
 P n;double b;
 double at(P a)const{return n.dot(a)+b;}
 Plane flip()const{return {n*(-1),-b};}
};
Plane weight(T t,int id){
 // Vertex labels follow sheet(): abc,bdc, with rail in column 1.
 int tag[4][3]={{1,1,0},{1,0,0},{0,0,1},{0,1,1}};
 auto w=tag[id%4];
 P a=t.p[0],u=t.p[1]-a,v=t.p[2]-a,n=u.cross(v);
 P grad=(v.cross(n)*(w[1]-w[0])+n.cross(u)*(w[2]-w[0]))*(1/max(1e-24,n.dot(n)));
 return {grad,w[0]-grad.dot(a)};
}
using Poly=vector<P>;
Poly clip(const Poly& p,Plane s){
 Poly out;if(p.empty())return out;
 P a=p.back();double x=s.at(a);
 for(P b:p){
  double y=s.at(b);
  if((x<0)!=(y<0))out.push_back(a+(b-a)*(x/(x-y)));
  if(y>=0)out.push_back(b);
  a=b;x=y;
 }
 return out;
}
static double slit=.00012;
extern "C" void setWidth(double s){slit=s;}
// Separate raster coverage, never submitted to collision or skeleton tests.
static thread_local vector<T> fillMesh;
static thread_local int fillEnd[22];
extern "C" int coverage(T* out,int cap,int* ends){
 if(fillMesh.size()>(size_t)cap)return -1;
 copy(fillMesh.begin(),fillMesh.end(),out);
 copy(fillEnd,fillEnd+22,ends);
 return fillMesh.size();
}
struct Cut{Plane face,side;double guard;};
void split(const T& t,Plane own,const vector<Cut>& cuts,vector<T>& out){
 if(cuts.empty()){out.push_back(t);return;}
 vector<Poly> cell={{t.p[0],t.p[1],t.p[2]}};
 for(auto c:cuts){
  vector<Poly> next;
  for(auto& p:cell){
   double lo=1e30,hi=-lo,lim=-lo;
   for(auto v:p){double d=c.face.at(v);lo=min(lo,d);hi=max(hi,d);lim=max(lim,c.side.at(v));}
   if(lo>slit||hi< -slit||lim<0){next.push_back(std::move(p));continue;}
   // Preserve the centre edge; part the opposite lock where it meets this edge.
   Plane guard=own;guard.b-=c.guard;
   Plane left=c.face,right=c.face.flip();left.b-=slit;right.b-=slit;
   for(auto s:{left,right,guard.flip(),c.side.flip()}){
    auto piece=clip(p,s);
    if(piece.size()>=3)next.push_back(std::move(piece));
    p=clip(p,s.flip());if(p.size()<3)break;
   }
   // What remains is the finite strip removed by this particular cut.
   for(int k=2;k<(int)p.size();++k)
     fillMesh.push_back({p[0],p[k-1],p[k]});
  }
  cell.swap(next);
 }
 for(auto& p:cell)for(int i=2;i<(int)p.size();i++){
  T a={p[0],p[i-1],p[i]};if(len(normal(a))>1e-10)out.push_back(a);
 }
}
extern "C" int part(T* mesh,int *offset,T* result,int cap,int *ends,double *areas){
 fillMesh.clear();fillEnd[0]=0;
 int n=offset[21];
 vector<Box> box(n),all(21);vector<Plane> weightAt(n),face(n);
 vector<vector<Cut>> cuts(n);
 for(int j=0;j<21;j++)for(int i=offset[j];i<offset[j+1];i++){
  auto& t=mesh[i];for(auto v:t.p){box[i].add(v);all[j].add(v);}
  weightAt[i]=i-offset[j]<128?weight(t,i-offset[j]):Plane{{0,0,0},2};
  P u=normal(t);u=u*(1/max(1e-20,len(u)));face[i]={u,-u.dot(t.p[0])};
 }
 auto add=[&](int i,int k,double eps=1e-9){
  auto a=weightAt[i],b=weightAt[k];
  cuts[i].push_back({face[k],{a.n-b.n,a.b-b.b+.001},eps});
 };
 for(int j=0;j<21;j++)for(int k=j+1;k<21;k++){
  if(!all[j].hit(all[k]))continue;
  for(int a=offset[j];a<offset[j+1];a++){
   if(!box[a].hit(all[k]))continue;
   for(int b=offset[k];b<offset[k+1];b++)if(box[a].hit(box[b])&&overlap(mesh[a],mesh[b])){
    double eps=slit>=.001?1e-5:1e-9;add(a,b,eps);add(b,a,eps);
   }
  }
 }
 // Split only transverse self intersections. Do not split adjacent seams.
 if(slit<.001)for(int j=0;j<21;j++)
  for(int i=offset[j];i<offset[j+1];i++)for(int k=i+1;k<offset[j+1];k++){
   if(!box[i].hit(box[k]))continue;
   P u=face[i].n.cross(face[k].n);
   if(len(u)<1e-10)continue;
   u=u*(1/len(u));
   double a,b,c,d;
   if(interior(mesh[i],mesh[k],u,a,b)&&interior(mesh[k],mesh[i],u,c,d)&&min(b,d)-max(a,c)>1e-6){
     add(i,k,1e-10);add(k,i,1e-10);
   }
  }
 vector<T> out;out.reserve(n*3);ends[0]=0;
 for(int j=0;j<21;j++){
  double orig=0,after=0;
  for(int i=offset[j];i<offset[j+1];i++){
   orig+=len(normal(mesh[i]));split(mesh[i],weightAt[i],cuts[i],out);
  }
  fillEnd[j+1]=fillMesh.size();
  ends[j+1]=out.size();
  for(int i=ends[j];i<ends[j+1];i++)after+=len(normal(out[i]));
  areas[j]=after/orig;
 }
 if((int)out.size()>cap)return -1;
 copy(out.begin(),out.end(),result);
 return out.size();
}
#include "guard.cpp"
