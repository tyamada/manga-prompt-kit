class Bare50 {
 public static void main(String[] args)throws Exception{
  System.out.println("version,aboveEarDark,jawColumns,multipleDarkRuns,noDarkRuns,largestStep");
  for(int v:new int[]{57,58}){
   int[] a=Region40.pixels("../turn-hair-imagegen-v"+v+"/bare/f072.png");
   int dots=0,split=0,missing=0,last=0,step=0;
   for(int y=265;y<281;y++)for(int x=305;x<325;x++)if(Stack.green(a[y*780+x])<136)dots++;
   for(int x=337;x<=386;x++){
    int runs=0,low=255,at=0;boolean ink=false;
    for(int y=353;y<430;y++){
     int g=Stack.green(a[y*780+x]);
     if(g<140&&!ink)runs++;
     ink=g<140;
     if(g<low){low=g;at=y;}
    }
    if(runs>1)split++;
    if(runs==0)missing++;
    if(last!=0)step=Math.max(step,Math.abs(at-last));
    last=at;
   }
   System.out.printf("%d,%d,50,%d,%d,%d%n",v,dots,split,missing,step);
  }
 }
}
