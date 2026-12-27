import java.util.Locale;
class Sleeve extends Fine {
 public static void main(String[] args)throws Exception{
  Locale.setDefault(Locale.US);
  System.out.println("start,end,guidePixels,v59Pixels,v60Pixels,v59Extra,v60Extra,v59Missing,v60Missing");
  boolean[][] prev=null;
  for(int i=0;i<=32;i++){
   String f=String.format("f%03d.png",i*3);
   boolean[][] p={small(new Pic("full/"+f,1)),small(new Pic("../turn-hair-imagegen-v59/composite/"+f,1)),small(new Pic("composite/"+f,1))};
   if(i>0){
    int[] stats=new int[7];
    for(int j=0;j<N;j++){
     int x=j%W,y=j/W;
     if(y<492||!(x>=105&&x<141||x>=322&&x<374))continue;
     boolean ref=prev[0][j]!=p[0][j];
     if(ref)stats[0]++;
     for(int k=1;k<=2;k++){
      boolean changed=prev[k][j]!=p[k][j];
      if(changed)stats[k]++;
      if(changed!=ref)stats[k+(ref?4:2)]++;
     }
    }
    System.out.printf("%.2f,%.2f",(i-1)*.1,i*.1);
    for(int count:stats)System.out.print(","+count);
    System.out.println();
   }
   prev=p;
  }
 }
}
