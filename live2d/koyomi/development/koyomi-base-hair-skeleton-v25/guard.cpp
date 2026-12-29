// Triangles and moving shoulder envelopes in world space.
extern "C" void watch(T *mesh, int frames, int groups, int stride,T* coat,int nc,double* lifts,int *out){
 vector<Box> boxes(nc);
 for(int i=0;i<nc;i++)for(auto p:coat[i].p)boxes[i].add(p);
 vector<vector<int>> grid(32*32);
 auto ix=[](double x){return clamp(int(floor(x/12))+16,0,31);};
 for(int k=0;k<nc;k++){
  Box b=boxes[k];
  for(int x=ix(b.lo[0]);x<=ix(b.hi[0]);x++)
   for(int z=ix(b.lo[2]);z<=ix(b.hi[2]);z++)grid[x*32+z].push_back(k);
 }
 for(int i=0;i<frames*groups;i++){
  for(int n=0;n<stride&&out[i]==0;n++){
   T t=mesh[i*stride+n];Box b;
   for(auto v:t.p)b.add(v);
   if(b.lo[1]>-116)continue;
   if(b.lo[2]>72||b.hi[2]<-72||b.lo[0]>167||b.hi[0]<-167)continue;
   for(int x=ix(b.lo[0]);x<=ix(b.hi[0]);x++)
    for(int z=ix(b.lo[2]);z<=ix(b.hi[2]);z++)
    for(int k:grid[x*32+z]){
    double dy=lifts[i/groups]*(k>=2*nc/3?.31:1)*48;
    auto &a=boxes[k];
    if(a.lo[1]+dy>b.hi[1]||a.hi[1]+dy<b.lo[1]||a.lo[0]>b.hi[0]||a.hi[0]<b.lo[0]||a.lo[2]>b.hi[2]||a.hi[2]<b.lo[2])continue;
    T c=coat[k];for(auto& v:c.p)v.y+=dy;
    if(overlap(t,c)){out[i]=1;break;}
   }
  }
 }
}
