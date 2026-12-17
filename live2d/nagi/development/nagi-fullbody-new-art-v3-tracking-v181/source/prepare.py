import sys,shutil
from pathlib import Path
dev=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(dev/'nagi-fullbody-new-art-v3-tracking-v166/source'))
from prepare_v166 import copy_inputs
base,work=map(Path,sys.argv[1:])
work.mkdir(parents=True,exist_ok=True)
copy_inputs(base,work)
for pattern in ('TurnArt','MouthArt','BlinkArt','Detail'):
    for f in base.glob(pattern+'*.png'):shutil.copy2(f,work/f.name)
s=(base/'TrackingModel.java').read_text(encoding='utf8').replace('tracking-v180','tracking-v181').replace('追従 v180','追従 v181')
def insert(key,code):
 global s
 assert s.count(key)==1,key
 s=s.replace(key,code)
anchor='        var samples=Files.readAllLines(Path.of("turn-plates.csv"));'
insert(anchor,"""
        // Only the right cheek on the three affected yaw plates. Keep the chin row fixed.
        var cheekKey=withValues(BuildNagi.parameter(model,"ParamNagiRightCheek","右頬の張り",0,12,0),0,12);
        var localCheek=warp("TurnRightCheek",parent,cheekKey,64,18,(xy,j,value)->{
            float px=xy[j]*.9375f+20,py=xy[j+1]*.9375f;
            float gain=fade((px-333)/24)*fade((403-px)/31);
            float height=fade((py-134)/23)*fade((187-py)/15);
            xy[j]+=value*gain*height/1.875f;
        });
"""+anchor)
insert('var art=mesh(name,name,x,y,w,h,rows,cols,parent);','''boolean cheekPlate=(i==109||i==112||i==115);
                var art=mesh(name,name,x,y,w,h,rows,cols,cheekPlate?localCheek:parent);''')
anchor='        var progress=Class.forName("com.live2d.util.a.a");'
insert(anchor,"""
        // Reuse the original neutral plate for the ears and lower face, below the facial features.
        var restPlate=ImageIO.read(new File("TurnHead064.png"));
        var edgeTex=new java.awt.image.BufferedImage(144,84,java.awt.image.BufferedImage.TYPE_INT_ARGB);
        for(int j=0;j<84;j++)for(int i=0;i<144;i++){
            int px=252+i,py=115+j;
            int argb=restPlate.getRGB(px-207,py-39);
            float side=fade((Math.abs(px-324)-40)/9f);
            float lower=fade((py-151)/8f);
            float weight=Math.max(side,lower)*fade((py-115)/8f)*fade((198-py)/7f)*
                fade((72-Math.abs(px-324))/10f);
            edgeTex.setRGB(i,j,(Math.round((argb>>>24)*weight)<<24)|(argb&0xffffff));
        }
        ImageIO.write(edgeTex,"png",new File("RestEdge.png"));
        var edgeKey=withValues(BuildNagi.parameter(model,"ParamNagiRestEdge","正面・耳と顎のつなぎ",-1,1,0),
            -1,-.8f,-.6f,-.4f,-.2f,0,.2f,.4f,.6f,.8f,1);
        var restEdge=mesh("RestEdge","RestEdge",232/.9375f,115/.9375f,144/.9375f,84/.9375f,6,8,BuildNagi.ROOT);
        var edgeForms=new ArrayList<BuildNagi.Form>();
        for(int k=0;k<edgeKey.values().size();k++){
            float val=edgeKey.values().get(k);
            var xy=BuildNagi.points(232/.9375f,115/.9375f,144/.9375f,84/.9375f,6,8);
            for(int j=0;j<xy.length;j+=2){
                float px=xy[j]*.9375f+20,py=xy[j+1]*.9375f;
                float center=fade((59-Math.abs(px-324))/37);
                // The closing jaw is still right of centre. Follow it without shifting the ears.
                float motion=val<0?(k<2?0:-1f):(k==10?0:k==9?1.5f:k==8?3f:4f);
                xy[j]+=motion*center*fade((py-145)/37)/.9375f;
            }
            edgeForms.add(new BuildNagi.Form(xy,120,Math.abs(val),BuildNagi.CANVAS,List.of(k)));
        }
        BuildNagi.setKeys(restEdge,List.of(edgeKey),edgeForms);
"""+anchor)
(work/'TrackingModel.java').write_text(s,encoding='utf8')
