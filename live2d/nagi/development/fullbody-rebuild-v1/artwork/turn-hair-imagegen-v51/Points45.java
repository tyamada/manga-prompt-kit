class Points45 {
 public static void main(String[] args)throws Exception {
  String f="/f069.png",old="../turn-hair-imagegen-v44/";
  int[] guide=Region40.pixels("full"+f), before=Region40.pixels(old+"composite"+f),
        bare=Region40.pixels(old+"bare"+f),after=Region40.pixels("composite"+f);
  int[] mask=new int[guide.length];
  for(String dir:new String[]{"back","short","long","bangs"}){
   int[] layer=Region40.pixels(old+"layers/"+dir+f);
   for(int j=0;j<mask.length;j++)mask[j]|=layer[j]>>>24;
  }
  System.out.println("x,y,guideRGB,v44RGB,v50RGB,guideSkin,oldHairAlpha,oldExposedBare,stillBright");
  for(int y=319;y<434;y++){
   int row=y*780,x=557;
   while(x>479&&((guide[row+x-1]>>8)&255)<135)x--;
   for(int u=x-12;u<x+6;u++){
    int j=row+u;
    if(((before[j]>>8)&255)>228&&((guide[j]>>8)&255)<220)
     System.out.printf("%d,%d,#%06x,#%06x,#%06x,%b,%d,%b,%b%n",u,y,guide[j]&0xffffff,before[j]&0xffffff,after[j]&0xffffff,Audit.skin(guide[j]),mask[j],before[j]==bare[j],((after[j]>>8)&255)>228);
   }
  }
 }
}
