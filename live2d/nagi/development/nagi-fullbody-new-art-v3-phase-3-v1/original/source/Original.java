package nagi;
import static nagi.BuildNagi.*;
import java.util.*;
import java.io.*;
import java.nio.file.*;
import java.awt.geom.*;
import java.awt.image.BufferedImage;
import java.awt.Color;
import java.awt.BasicStroke;
import java.awt.RenderingHints;
import javax.imageio.ImageIO;
import com.live2d.cubism.doc.model.CModelSource;
import com.live2d.cubism.doc.model.deformer.rotation.*;
import com.live2d.cubism.doc.model.deformer.warp.*;
import com.live2d.cubism.doc.model.interpolator.*;
import com.live2d.cubism.doc.model.id.*;
import com.live2d.cubism.doc.model.texture.textureAtlas.CTextureAtlas;
import com.live2d.cubism.doc.model.exporter.*;
import com.live2d.type.CDeformerGuid;

// Blank document. Only the repository's mesh/atlas writer is shared.
public class Original {
    static final String NAME="nagi-phase3-v1";
    final CModelSource m=new CModelSource("瀬尾凪 フェーズ3 v1 新作",false);
    final Map<String,Key> params=new LinkedHashMap<>();
    final Map<String,Joint> joints=new HashMap<>();
    final List<CTextureAtlas> pages=new ArrayList<>();
    record Joint(CDeformerGuid id,float x,float y){}
    int tx=6,ty=6,rh=0;
    void param(String id,float lo,float hi,float rest){
        params.put(id,parameter(m,"Param"+id,id,lo,hi,rest));
    }
    static float bodyX(float weight,float y){return weight*29*Math.max(0,Math.min(1,(916-y)/415));}
    static float bodyY(float breath,float bow,float y){
        return -3*breath*Math.max(0,Math.min(1,(405-y)/160))+bow*32*Math.max(0,Math.min(1,(395-y)/179));
    }
    void joint(String name,String parent,float x,float y,String angle){
        var d=new CRotationDeformerSource(m);
        d.setId(new CDeformerId("Joint"+name));d.setLocalName(name);d.setVisible(true);
        d.setHandleLengthOnCanvas(44);d.setCircleRadiusOnCanvas(9);
        var par=joints.get(parent);
        if(par!=null)d.setTargetDeformerGuid(par.id);
        float a=x-(par==null?0:par.x),b=y-(par==null?0:par.y);
        var f=new CRotationDeformerForm(d,null,d.getCoordType());
        f.setOriginX(a);f.setOriginY(b);f.setAngle(0);f.setScale(1);d.getKeyforms().add(f);
        var grid=d.getKeyformGridSource();grid.setInitialKeyform(f.getGuid());
        m.getRootPart().addChild(d,m.getRootPart().getChildren().size());
        List<String> ids=new ArrayList<>(List.of(angle));
        if(par==null)ids.addAll(List.of("Weight","Breath","Bow"));
        for(var id:ids){
            var k=params.get(id);
            for(float val:k.values())grid.addKey(val,k.parameter().getGuid());
        }
        for(var cell:grid.getKeyformsOnGrid()){
            var q=d.getKeyForm(cell.b());
            float ox=a,oy=b,ang=0;
            for(var k:cell.a().a())for(String id:ids)if(k.getParameterGuid().equals(params.get(id).parameter().getGuid())){
                float v=k.getValue();
                if(id.equals(angle))ang=v;
                else if(id.equals("Weight"))ox+=bodyX(v,y);
                else if(id.equals("Breath"))oy+=bodyY(v,0,y);
                else if(id.equals("Bow"))oy+=bodyY(0,v,y);
            }
            q.setOriginX(ox);q.setOriginY(oy);q.setAngle(ang);q.setScale(1);q.setUpdated();
        }
        d.setUpdatedFlag();joints.put(name,new Joint(d.getGuid(),x,y));
    }
    void faceWarp(){
        var n=joints.get("Neck");
        var d=new CWarpDeformerSource(m);
        d.setId(new CDeformerId("FaceXY"));d.setLocalName("FaceXY");d.setTargetDeformerGuid(n.id);
        d.setRow(30);d.setCol(24);
        m.getDeformerSourceSet().add(d,m.getDeformerSourceSet().getSources().size());
        m.getRootPart().addChild(d,m.getRootPart().getChildren().size());
        var grid=new KeyformGridSource(d);d.setKeyformGridSource(grid);d.getKeyforms().clear();
        for(String id:List.of("AngleX","AngleY","Bow")){
            var key=params.get(id);var b=new KeyformBindingSource(grid);
            b.setParameterGuid(key.parameter().getGuid());b.setKeys(new ArrayList<>(key.values()));
            b.setInterpolationType(InterpolationType.LINEAR);grid.getKeyformBindings().add(b);
        }
        for(int h=0;h<2;h++)for(int j=0;j<3;j++)for(int i=0;i<3;i++){
            var f=new CWarpDeformerForm(d,null,LOCAL);
            var pts=points(160,0,320,480,30,24);
            for(int t=0;t<pts.length;t+=2){
                float x=pts[t]-320,y=pts[t+1],gain=Math.max(0,1-x*x/7200);
                float top=Math.max(0,Math.min(1,(245-y)/60));
                pts[t]=x+(i-1)*(2+16*gain)*top*Math.max(0,Math.min(1,(y-44)/78));
                pts[t+1]=y-n.y+top*((1-j)*(1+3*gain)+h*(16+(.13f*(155-y))));
            }
            f.setPositions(pts);f.setOpacity(1);d.getKeyforms().add(f);
            var bs=grid.getKeyformBindings();
            var at=new KeyformGridAccessKey(List.of(new KeyOnParameter(bs.get(0),i),new KeyOnParameter(bs.get(1),j),new KeyOnParameter(bs.get(2),h)));
            grid.getKeyformsOnGrid().add(new KeyformOnGrid(at,f.getGuid()));
        }
        d.setUpdatedFlag();joints.put("Face",new Joint(d.getGuid(),0,0));
    }
    static float num(String s){return Float.parseFloat(s);}
    static Color col(String s){return new Color(Integer.parseInt(s,16));}
    // Compact path notation: fill/stroke/width, followed by absolute M,L,Q,C,Z.
    void art(String[] a)throws Exception{
        String id=a[0],target=a[1],style=a[2],side=a[3];
        int order=Integer.parseInt(a[4]);float sign=side.equals("L")?-1:1;
        int scale=2;
        var im=new BufferedImage(1280,2048,BufferedImage.TYPE_INT_ARGB);
        var g=im.createGraphics();g.scale(scale,scale);
        if(sign<0){g.translate(640,0);g.scale(-1,1);}
        g.setRenderingHint(RenderingHints.KEY_ANTIALIASING,RenderingHints.VALUE_ANTIALIAS_ON);
        Rectangle2D box=null;
        for(String line:a[6].split(";")){
            String[] z=line.trim().split(" +");int t=3;
            var path=new Path2D.Float();
            while(t<z.length)switch(z[t++]){
                case "M"->path.moveTo(num(z[t++]),num(z[t++]));
                case "L"->path.lineTo(num(z[t++]),num(z[t++]));
                case "Q"->path.quadTo(num(z[t++]),num(z[t++]),num(z[t++]),num(z[t++]));
                case "C"->path.curveTo(num(z[t++]),num(z[t++]),num(z[t++]),num(z[t++]),num(z[t++]),num(z[t++]));
                case "Z"->path.closePath();
                default->throw new Exception(id+" "+line);
            }
            box=box==null?path.getBounds2D():box.createUnion(path.getBounds2D());
            if(!z[0].equals("-")){g.setColor(col(z[0]));g.fill(path);}
            if(!z[1].equals("-")){g.setColor(col(z[1]));g.setStroke(new BasicStroke(num(z[2]),1,1));g.draw(path);}
        }
        g.dispose();
        int left=(int)Math.floor(sign<0?640-box.getMaxX():box.getMinX())-2,top=(int)Math.floor(box.getMinY())-2;
        int w=(int)Math.ceil(box.getWidth())+5,h=(int)Math.ceil(box.getHeight())+5;
        ImageIO.write(im.getSubimage(left*2,top*2,w*2,h*2),"png",new File(id+".png"));
        if(tx+w*2>2040){tx=6;ty+=rh+8;rh=0;}
        if(pages.isEmpty()||ty+h*2>2040){
            var page=new CTextureAtlas(m,"Nagi "+pages.size(),2048,2048);
            m.getTextureManager().addTextureAtlas(page,pages.size());pages.add(page);tx=ty=6;rh=0;
        }
        int rows=Math.max(3,h/12),cols=Math.max(4,w/12);
        var base=points(left,top,w,h,rows,cols);
        var mesh=sprite(m,pages.get(pages.size()-1),new Sprite(id,left,top,.5f,w*2,h*2),tx,ty,rows,cols,base);
        tx+=w*2+8;rh=Math.max(rh,h*2);
        mesh.setId(new CDrawableId(id));mesh.setLocalName(id);
        var parent=joints.get(target);
        if(parent!=null)mesh.setTargetDeformerGuid(parent.id);
        var keys=new ArrayList<Key>();int count=1;
        if(!a[5].equals("-"))for(var key:a[5].split(",")){var k=params.get(key);keys.add(k);count*=k.values().size();}
        var forms=new ArrayList<Form>();
        for(int j=0;j<count;j++){
            int rest=j;var idx=new ArrayList<Integer>();float[] v=new float[6];int n=0;
            for(var k:keys){int r=rest%k.values().size();idx.add(r);v[n++]=k.values().get(r);rest/=k.values().size();}
            var pts=base.clone();float opacity=1;
            for(int t=0;t<pts.length;t+=2){
                float x=pts[t],y=pts[t+1];
                if(id.startsWith("Ribbon")||id.startsWith("Collar"))x+=3;
                if(id.equals("TempleL"))x+=3;
                if(id.equals("EarL"))x+=4;
                if(id.startsWith("Leg"))x+=sign*1.45f*Math.exp(-Math.pow((y-665)/68,2));
                if(id.equals("SideL"))x+=3;
                if(id.equals("FringeL"))x+=2;
                switch(style){
                    case "body","hair","ribbon"->{
                        x+=bodyX(v[0],y);y+=bodyY(v[1],v[2],y);
                        if(style.equals("hair"))x+=v[3]*Math.max(0,(y-130)/300)*15;
                        if(style.equals("ribbon")){x+=v[3]*(y-252)*.16f;y+=v[3]*(x-320)*.08f;}
                    }
                    case "fringe"->x+=v[0]*(y-70)*.044f;
                    case "lock"->x+=v[0]*(y-114)*.061f;
                    case "brow"->{y-=v[0]*4+v[1]*sign*(x-(320-23*sign))*.18f;}
                    case "closed"->{opacity=1-v[0];float u=(x-(320-sign*24))/16;y-=v[1]*4*(1-u*u);}
                    case "eye","iris","lid"->{
                        if(style.equals("iris")){x+=v[1]*2.4f;y-=v[2]*1.25f;}
                        float close=1-v[0];y=150+(y-150)*(.08f+.92f*v[0]);
                        if(style.equals("lid")){y+=v[1]*close*1.6f;opacity=v[0];}
                        else opacity=Math.min(1,v[0]*2);
                    }
                    case "light"->opacity=1-v[0];
                    case "mouth","inside"->{
                        float edge=Math.min(1,Math.abs(x-322)/9);
                        x=322+(x-322)*(1+.23f*v[1]);y=181+(y-181)*(.10f+.90f*v[0])-v[2]*edge*3;
                        if(style.equals("inside"))opacity=v[0];
                    }
                    case "rest"->opacity=(1-v[0])*(1-v[1]);
                    case "palm"->opacity=v[0];
                }
                if(style.matches("eye|iris|lid|closed|brow"))x+=2.6f;
                if(style.equals("mouth")||style.equals("inside"))x+=.7f;
                if(target.equals("Face")){x=(x-160)/320;y/=480;}
                else if(parent!=null){x-=parent.x;y-=parent.y;}
                pts[t]=x;pts[t+1]=y;
            }
            forms.add(new Form(pts,order,opacity,parent==null?CANVAS:LOCAL,idx));
        }
        setKeys(mesh,keys,forms);
    }
    void run()throws Exception{
        com.live2d.graphics.filter.CubismStaticFilterLibrary.INSTANCE.initFilter();
        m.getCanvas().setPixelSize(640,1024);
        for(String s:Files.readAllLines(Path.of("parameters.txt"))){
            String[] a=s.split(" ");param(a[0],num(a[1]),num(a[2]),num(a[3]));
        }
        joint("Neck","root",320,204,"AngleZ");faceWarp();
        for(String side:List.of("R","L")){
            int k=side.equals("R")?1:-1;
            joint("Arm"+side,"root",320-k*71,264,"Arm"+side);
            joint("Elbow"+side,"Arm"+side,320-k*90,387,"Elbow"+side);
            joint("Hand"+side,"Elbow"+side,320-k*115,517,"Wrist"+side);
        }
        for(String line:Files.readAllLines(Path.of("draw.txt")))art(line.split("\\|"));
        var progress=Class.forName("com.live2d.util.a.a");
        var neutral=progress.getMethod("e").invoke(null);
        for(var page:pages)page.getClass().getMethod("updateTexture",boolean.class,boolean.class,progress).invoke(page,true,true,neutral);
        m.updateModelInstances();
        var file=new File(NAME+".cmo3").getCanonicalFile();
        if(!m.saveModel(file,false))throw new Exception("save");
        var model=CModelSource.Companion.a(file,false);
        var options=new CModelExportSettingDialogData();options.setup(model);
        var settings=options.toMocSetting();settings.setExportFormat(CMocExportFormat.V5_00_00);
        settings.setOriginX(320);settings.setOriginY(512);settings.setPixelsPerUnit(640);settings.setExportInvisibleArtMesh(true);
        var exporter=new com.live2d.cubism.doc.model.exporter.x();exporter.a(settings);
        var data=exporter.a(model,null);byte[] raw=new byte[data.a().size()];
        for(int i=0;i<raw.length;i++)raw[i]=data.a().get(i);
        Files.write(Path.of(NAME+".moc3"),raw);
        for(int i=0;i<data.b().size();i++)try(var stream=Files.newOutputStream(Path.of("texture_"+i+".png"))){
            data.b().get(i).getImage().writeImageAsPng(stream);
        }
        System.out.println("Saved "+model.getAllDrawables().size()+" meshes and "+data.b().size()+" atlases");
    }
    public static void main(String[] args){try{new Original().run();System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}}
}
