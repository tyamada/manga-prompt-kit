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
public class PsdRig {
    static final String NAME="nagi-3d-bone-v2";
    final CModelSource m=new CModelSource("瀬尾凪 3Dボーンv2",false);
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
    void joint(String name,String parent,float x,float y,String angle,float gain){

        var d=new CRotationDeformerSource(m);
        d.setId(new CDeformerId("Joint"+name));d.setLocalName(name);d.setVisible(true);
        d.setHandleLengthOnCanvas(44);d.setCircleRadiusOnCanvas(9);
        var par=joints.get(parent);
        if(par!=null)d.setTargetDeformerGuid(par.id);
        float a=lx(parent,x),b=ly(parent,y);
        var f=new CRotationDeformerForm(d,null,d.getCoordType());
        f.setOriginX(a);f.setOriginY(b);f.setAngle(0);f.setScale(1);d.getKeyforms().add(f);
        var grid=d.getKeyformGridSource();grid.setInitialKeyform(f.getGuid());
        m.getRootPart().addChild(d,m.getRootPart().getChildren().size());
        List<String> ids=new ArrayList<>(List.of(angle));
        if(name.startsWith("Elbow"))ids.add("Upper"+name.substring(5));
        if(name.startsWith("Hand"))ids.add("Depth"+name.substring(4));

        if(name.startsWith("Elbow"))ids.add("HumerusFit"+name.substring(5));
        if(name.startsWith("Hand"))ids.add("RadiusFit"+name.substring(4));
        tree.add("rotation,"+name+","+parent+","+String.join("+",ids)+",");
        for(var id:ids){
            var k=params.get(id);
            for(float val:k.values())grid.addKey(val,k.parameter().getGuid());
        }
        for(var cell:grid.getKeyformsOnGrid()){
            var q=d.getKeyForm(cell.b());
            float ox=a,oy=b,ang=0,fit=0;
            for(var k:cell.a().a())for(String id:ids)if(k.getParameterGuid().equals(params.get(id).parameter().getGuid())){
                float v=k.getValue();
                if(id.startsWith("Upper")){ox=a*(1-Math.abs(v)*.40f);oy=b*(1-Math.abs(v)*.40f);}
                else if(id.startsWith("Depth")){ox=a*(1-Math.abs(v)*.78f);oy=b*(1-Math.abs(v)*.78f);}
                else if(id.contains("Fit"))fit=v*.024f;else if(name.equals("Pelvis"))ox+=bodyX(v,y);else if(id.equals(angle))ang=v*gain;
                else if(id.equals("Weight"))ox+=bodyX(v,y);
                else if(id.equals("Breath"))oy+=bodyY(v,0,y);
                else if(id.equals("Bow"))oy+=bodyY(0,v,y);
            }
            q.setOriginX(ox+a*fit);q.setOriginY(oy+b*fit);q.setAngle(ang);q.setScale(1);q.setUpdated();
        }
        d.setUpdatedFlag();joints.put(name,new Joint(d.getGuid(),x,y));
    }
    record Box(float l,float t,float w,float h){}
    final Map<String,Box> boxes=new HashMap<>();
    final List<String> tree=new ArrayList<>();
    float lx(String name,float x){var b=boxes.get(name);return b!=null?(x-b.l)/b.w:x-(joints.containsKey(name)?joints.get(name).x:0);}
    float ly(String name,float y){var b=boxes.get(name);return b!=null?(y-b.t)/b.h:y-(joints.containsKey(name)?joints.get(name).y:0);}
    static float clamp(float a){return Math.min(1,Math.max(0,a));}
    void warp(String name,String parent,int left,int top,int width,int height,int rows,int cols,String keys,String kind,float gain){
        var d=new CWarpDeformerSource(m);
        d.setId(new CDeformerId(name));d.setLocalName(name);d.setRow(rows);d.setCol(cols);
        if(joints.containsKey(parent))d.setTargetDeformerGuid(joints.get(parent).id);
        m.getDeformerSourceSet().add(d,m.getDeformerSourceSet().getSources().size());
        m.getRootPart().addChild(d,m.getRootPart().getChildren().size());
        var grid=new KeyformGridSource(d);d.setKeyformGridSource(grid);d.getKeyforms().clear();
        int count=1;
        for(String id:keys.split(",")){
            var key=params.get(id);
            if(id.equals("AngleX")&&kind.equals("hair")&&(name.contains("_Bang")||name.contains("_Temple")))
                key=new Key(key.parameter(),List.of(-16f,-12f,-4f,0f,16f),null);
            var binding=new KeyformBindingSource(grid);
            binding.setParameterGuid(key.parameter().getGuid());binding.setKeys(new ArrayList<>(key.values()));
            binding.setInterpolationType(InterpolationType.LINEAR);grid.getKeyformBindings().add(binding);
            count*=key.values().size();
        }
        for(int index=0;index<count;index++){
            var f=new CWarpDeformerForm(d,null,parent.equals("root")?CANVAS:LOCAL);
            var pts=points(left,top,width,height,rows,cols);
            var at=new ArrayList<KeyOnParameter>();float[] v=new float[6];int k=0,num=index;
            for(var binding:grid.getKeyformBindings()){
                var vals=binding.getKeys();int j=num%vals.size();num/=vals.size();at.add(new KeyOnParameter(binding,j));v[k++]=vals.get(j);
            }
            for(int t=0;t<pts.length;t+=2){
                float x=pts[t],y=pts[t+1],dx=x-322,dy=0,shift=0;
                switch(kind){
                    case "shaftFit"->{
                        float length=height==224?123:130;
                        float fraction=clamp((y-(height==224?264:387))/length);
                        shift=-gain*v[0]*.024f*(height==224?19:25)*fraction;
                        dy=length*v[0]*.024f*fraction;
                        // Redistribute width along the projected shaft; pin both joints.
                        boolean upper=height==224;
                        float scale=1-Math.abs(v[1])*(upper?.4f:.78f);
                        float z=clamp(fraction/scale);
                        float axis=320-gain*((upper?71:90)+(upper?19:25)*fraction);
                        float gradient=(z-.46f)*clamp(z*6)*clamp((1-z)*5);
                        shift+=Math.max(-28,Math.min(28,x-axis))*gradient*v[2]*.77f;
                    }
                    case "tipFan"->{
                        float u=clamp((y-553)/40);
                        shift=v[0]*u*u*4.4f;
                        dy=-Math.abs(v[0])*u*u*.6f;
                    }
                    case "rimDepth"->{
                        float u=(x-(320-gain*115))/16;
                        dy=v[0]*clamp(1-u*u)*1.55f;
                        shift=u*Math.abs(v[0])*.55f;
                    }
                    case "chest"->{dy=bodyY(v[0],v[1],y)+v[1]*25*clamp((y-224)/32)*clamp((391-y)/128)*clamp((92-Math.abs(dx))/54);dy-=v[1]*14*clamp((Math.abs(dx)-31)/32)*clamp((y-209)/35)*clamp((397-y)/100);shift=dx*.008f*v[0]*clamp((390-y)/130);}
                    case "ground"->{shift=bodyX(v[0],y);dy=.8f*v[1]*clamp((600-y)/200);}
                    case "fall"->{
                        // Root follows the ear. The hanging section stays in chest coordinates.
                        float root=clamp((243-y)/75);
                        float roll=(float)Math.toRadians(v[2]);
                        float ax=x-322,ay=y-204;
                        shift=root*(v[0]*.21f+(float)(ax*(Math.cos(roll)-1)-ay*Math.sin(roll)));
                        dy=root*(-v[1]*.35f+(float)(ay*(Math.cos(roll)-1)+ax*Math.sin(roll)));
                        float tail=clamp((y-170)/180);
                        shift+=gain*v[3]*tail*tail;
                        float hang=clamp((362-y)/171);
                        dy+=v[4]*hang*46;
                        shift-=v[4]*hang*dx*.096f;
                    }
                    case "hair","face"->{
                        float depth=clamp(1-dx*dx/6700),a=clamp((236-y)/53);
                        float yaw=v[0]/16;
                        float sweep=v[0]==-12?.735f:v[0]==-4?.29f:1;
                        if(sweep!=1)yaw=-1;
                        float cheek=clamp((y-144)/46)*clamp((224-y)/21);
                        shift=yaw*(2+14*depth)*a*clamp((y-49)/78)+yaw*cheek*6;
                        shift-=Math.abs(yaw)*dx*.115f*clamp((y-90)/40)*clamp((221-y)/22);
                        shift+=yaw*clamp((y-108)/29)*clamp((191-y)/23)*depth*4;
                        dy=a*(-v[1]/7*(1+3*depth)+v[2]*(19+.19f*(155-y)+6*depth));
                        float root=clamp((y-49)/18)*clamp((127-y)/45);
                        // Turn the parting while keeping the outer skull at the same scale.
                        float radial=clamp((Math.abs(dx)-24)/31);
                        shift+=yaw*root*depth*14*(1-radial);
                        float far=clamp(dx*yaw/28),near=clamp(-dx*yaw/25);
                        float sideBand=clamp((y-72)/44)*clamp((240-y)/70);
                        shift-=yaw*(near*8+far*1.5f)*sideBand;
                        shift-=yaw*root*radial*3;
                        if(kind.equals("face"))shift+=yaw*cheek*(6-7*near)+yaw*8*clamp((y-184)/16)*clamp((220-y)/17)*depth*depth;
                        if(kind.equals("hair")&&name.contains("_Bang")){
                            float end=clamp((y-113)/31);
                            shift+=yaw*depth*clamp((y-91)/48)*(yaw>0?10:7);
                            shift-=yaw*depth*4*clamp((y-62)/29)*clamp((129-y)/28);
                            // Carry the forehead opening towards the turn; keep the crown fixed.
                            float arc=clamp((y-69)/34)*clamp((151-y)/28);
                            shift-=clamp(-yaw)*arc*(.44f+.56f*clamp((x-283)/27))*(12-2*clamp((x-344)/16)+5*clamp((139-y)/20));
                            if(!name.contains("Outer"))dy-=Math.abs(yaw)*end*7*depth;
                            if(name.contains("Center")||name.contains("Sliver_L"))
                                {
                                    float lift=clamp(yaw)*clamp((y-105)/35);
                                    shift+=lift*2.5f*clamp((333-x)/12);
                                    dy-=lift*8*clamp((333-x)/12);
                                }
                        }
                        if(kind.equals("hair")&&name.contains("_Temple")){
                            float h=clamp((y-98)/40)*clamp((233-y)/70);
                            shift+=yaw*h*(dx*yaw>0?11:6);
                            if(name.contains("_Temple")){
                                shift+=yaw*4*near*clamp((y-122)/33)*clamp((205-y)/38);
                                // Anchor the ear-side edge separately from the cheek tip.
                                float close=name.endsWith("_R")?clamp(-yaw):clamp(yaw);
                                float band=clamp((y-110)/29)*clamp((194-y)/26);
                                if(name.endsWith("_R")){
                                    shift-=close*clamp((y-80)/32)*clamp((144-y)/23)*10;
                                    shift-=close*band*(1.1f+6.5f*clamp((166-y)/22));
                                }else{
                                    shift+=close*band*((x-281)*.22f-2.6f*clamp((y-143)/20));
                                    shift+=close*band*.105f*(x-283)*clamp((157-y)/9);
                                    float taper=clamp((y-147)/11)*clamp((184-y)/14);
                                    shift+=close*band*(1.8f-.8f*taper-.36f*(x-279)*taper);
                                }
                            }

                        }
                        if(kind.equals("hair")&&name.contains("_Cheek")){
                            float dir=name.endsWith("_L")?1:-1;
                            float end=clamp((y-150)/19);
                            float close=clamp(dir*yaw);
                            shift+=dir*close*(2.6f+7.6f*end);
                            dy+=close*end*4;
                        }
                        if(kind.equals("hair")&&name.contains("_Back")){shift*=1-.92f*clamp((y-130)/64);
                            shift+=yaw*(far*6.5f-near*3.5f)*clamp((y-94)/28)*clamp((174-y)/50);
                            shift-=yaw*(far-near)*1.2f*clamp((112-y)/18)*clamp((y-69)/17);
                            shift-=yaw*1.3f*clamp((y-164)/40)*clamp((270-y)/51);
                            // Keep the rear curtain outside the near-side jaw lock.
                            shift-=yaw*near*1.1f*clamp((y-149)/24)*clamp((215-y)/29);
                        }
                        if(sweep!=1){
                            shift*=sweep;
                            float neutral=a*(-v[1]/7*(1+3*depth)+v[2]*(19+.19f*(155-y)+6*depth));
                            dy=neutral+(dy-neutral)*sweep;
                        }
                        // Time the pitch independently of the torso; preserve the horizontal turn at zero.
                        boolean face=kind.equals("face"),rear=name.contains("_Back");
                        float pitch=face?v[3]:v[4];
                        if(pitch!=0||v[2]!=0){
                            float carry=clamp((350-y)/150);
                            float drop=65+28*clamp((y-53)/82)-21*clamp((y-144)/60);
                            if(name.contains("_Bang"))drop+=7*clamp((y-91)/52);
                            if(rear)drop=65+28*clamp((y-53)/82)-13*clamp((y-135)/68);
                            if(rear){
                                float ease=clamp((y-89)/125);
                                float anchor=clamp((Math.abs(dx)-32)/29)*ease;
                                drop+=(32-drop)*anchor;
                            }
                            if(name.contains("_Temple"))drop-=18*clamp((y-105)/65);
                            if(name.contains("_Cheek"))drop-=17;
                            if(face)drop+=clamp((y-153)/23)*(6-3*clamp((y-182)/18));
                            dy+=carry*(pitch*drop-v[2]*(32+a*(19+.19f*(155-y)+6*depth)));
                            float narrow=face?.10f+.089f*clamp((y-149)/36):rear?.095f*clamp((185-y)/96):.115f;
                            if(name.contains("_Temple"))narrow-=.072f*clamp((y-141)/50);
                            if(!face){
                                narrow-=.093f*clamp((143-y)/39);
                                if(rear)narrow+=.101f*clamp((117-y)/28);
                                else narrow-=.102f*clamp((y-48)/32)*clamp((139-y)/32);
                                if(rear)narrow-=.037f*clamp((y-137)/42)*clamp((271-y)/52);
                            }
                            shift-=pitch*dx*narrow*carry;
                            if(name.contains("_Cheek"))shift+=pitch*dx*.154f;
                            if(name.contains("Bang_Left"))shift+=pitch*clamp((y-90)/48)*2;
                            if(name.contains("_Temple"))shift-=pitch*dx*.075f*clamp((y-130)/50);
                            if(name.contains("_Bang"))dy-=pitch*clamp((y-118)/27)*3;
                        }
                        if(kind.equals("hair")){float d0=clamp((y-top-8)/(height-14));shift+=gain*v[3]*d0*d0;}
                    }
                    case "neck"->{float a=clamp((225-y)/35);shift=a*(v[0]*.28f+v[1]*.19f);dy=-a*v[2]*.3f;}
                    case "cloth"->{float a=clamp((306-y)/62)*clamp((96-Math.abs(dx))/45);
                        shift=a*v[0]*.16f;dy=a*(v[0]*dx*.002f-v[1]*.09f);}
                    case "palmPlane"->{
                        // The wrist is the pivot. Depth affects both taper and hand size.
                        float u=x-(320-gain*115),h=y-517,tip=clamp(h/65);
                        float tilt=v[0],roll=v[1],z=v[2];
                        shift=u*(.085f*z+tilt*tip*.084f-.27f*Math.abs(roll))+gain*roll*tip*5;
                        dy=h*(.075f*z-.32f*Math.abs(tilt))+roll*u*.12f*tip+tilt*clamp(1-u*u/625)*tip*3;
                    }
                    case "digits"->{
                        // Local radial bands bend toward the base of the palm.
                        float u=gain*(x-(320-gain*115)),h=y-517;
                        float angle=(float)Math.atan2(u,h),fold=0;
                        for(int j=0;j<5;j++){
                            float center=j==0?-.84f:-.26f+.235f*(j-1);
                            float wgt=clamp(1-Math.abs(angle-center)/(j==0?.52f:.24f));
                            fold+=v[j]*wgt*clamp((h-(j==0?14:28))/29);
                        }
                        dy=-h*.23f*fold;shift=-gain*u*.17f*fold;
                    }
                    case "volume"->{
                        float z=v[0],tw=v[1],open=v[2],scale=1-.78f*Math.abs(z);
                        float along=clamp((y-387)/(130*scale)),band=4*along*(1-along);
                        float u=x-(320-gain*(90+25*scale*along));
                        shift=u*(z*(along-.26f)*.094f+open*.097f*band)+gain*tw*band*3.4f;
                        // Shape the outer envelope after projection. The leading edge rolls
                        // toward the arm as the loose sleeve passes the elbow.
                        if(gain>0){
                            float lateral=clamp((-u-6)/14),sweep=v[3]*lateral;
                            float corner=clamp((y-394)/18)*clamp((461-y)/24);
                            shift+=sweep*corner*Math.max(0,-u-10)*.80f;
                            shift+=open*clamp((z-.77f)/.23f)*u*.25f*clamp((along-.3f)/.4f);
                        }
                        dy=tw*u*.11f*along+open*clamp(1-u*u/525)*along*1.45f;
                        // Preserve a rounded fold towards the wrist without a central balloon.
                        float plane=clamp(Math.abs(u)/24);
                        shift+=u*(z*.135f*(along-.42f)-open*.19f*band)*clamp((1-along)*5);
                        dy+=open*band*(1-2*plane*plane)*2.4f;
                    }
                    case "sleeve"->{
                        float a=clamp((y-330)/55),q=clamp((y-264)/123);
                        shift=gain*3*a*Math.abs(v[0])/140+gain*19*.40f*Math.abs(v[1])*q;
                        float drape=clamp((y-270)/53)*clamp((414-y)/36);
                        float offset=x-(320-gain*(71+19*q));
                        shift-=offset*drape*(.145f*v[2]+.077f*Math.abs(v[3]));
                        if(gain<0){
                            float tuck=v[4]*v[4];
                            shift+=drape*(Math.abs(v[3])*(offset*.033f-2.5f)-offset*.244f*v[4]);
                            shift-=tuck*(1.6f+offset*.063f)*clamp((y-296)/46)*clamp((405-y)/44);
                            dy+=tuck*clamp((y-292)/51)*clamp((403-y)/52)*clamp((8-offset)/19)*4;
                        }
                        if(gain>0){
                            float flare=clamp((y-262)/40)*clamp((399-y)/33)*v[4];
                            shift+=flare*(offset*.29f+3.7f);
                            float bend=clamp(-v[0]/90)*clamp((y-350)/31);
                            shift-=bend*offset*.42f;
                            dy-=bend*clamp(Math.abs(offset)/21)*8;
                        }
                        float round=clamp(Math.abs(v[0])/110)*clamp((y-350)/38);
                        shift-=round*offset*.37f;
                        dy-=round*clamp(Math.abs(offset)/23)*9;
                        dy+=-2*a*Math.abs(v[0])/140-.40f*Math.abs(v[1])*Math.max(0,y-264);
                        shift+=offset*v[1]*(q-.26f)*.088f+gain*v[5]*4*q*(1-q)*3.3f;
                        // Ease the taper towards a forward elbow, avoiding a pinched end.
                        float front=clamp(v[1])*clamp((q-.22f)/.5f);
                        shift+=offset*front*(.23f-.10f*q)*clamp((411-y)/26);
                        dy+=front*clamp((q-.65f)/.35f)*clamp(1-offset*offset/525)*3;
                        dy+=v[5]*offset*.073f*q+Math.abs(v[1])*q*clamp(1-offset*offset/625)*1.7f;
                    }
                    case "bowtie"->{float a=clamp((y-top-8)/(height-14));shift=v[0]*gain*a*a;}
                }
                pts[t]=lx(parent,x+shift);pts[t+1]=ly(parent,y+dy);
            }
            f.setPositions(pts);f.setOpacity(1);d.getKeyforms().add(f);
            grid.getKeyformsOnGrid().add(new KeyformOnGrid(new KeyformGridAccessKey(at),f.getGuid()));
        }
        d.setUpdatedFlag();joints.put(name,new Joint(d.getGuid(),0,0));
        boxes.put(name,new Box(left,top,width,height));tree.add("warp,"+name+","+parent+","+keys.replace(',','+')+","+rows+"x"+cols);
    }
    void rig(){
        joint("Pelvis","root",320,395,"Weight",0);
        joint("Torso","Pelvis",320,395,"Weight",.8f);
        warp("Ground","root",128,360,384,656,24,12,"Weight,Bow","ground",1);
        warp("Chest","Torso",-192,-192,1024,1024,32,32,"Breath,Bow","chest",1);
        joint("Neck","Chest",322,204,"AngleZ",1);
        warp("FaceXY","Neck",128,0,384,512,32,24,"AngleX,AngleY,Bow,HeadDip","face",1);
        warp("Throat","Chest",272,144,96,112,8,6,"AngleX,AngleZ,AngleY","neck",1);
        warp("Blouse","Chest",192,176,256,240,12,12,"AngleX,AngleY","cloth",1);
        for(String side:List.of("R","L")){
            int k=side.equals("R")?1:-1;
            joint("Arm"+side,"Chest",320-k*71,264,"Arm"+side,1);
            joint("Elbow"+side,"Arm"+side,320-k*90,387,"Elbow"+side,1);
            joint("Hand"+side,"Elbow"+side,320-k*115,517,"Wrist"+side,1);
            warp("UpperAxis"+side,"Arm"+side,160,208,320,224,14,10,"HumerusFit"+side+",Upper"+side+",UpperTaper"+side,"shaftFit",k);
            warp("LowerAxis"+side,"Elbow"+side,320-k*115-64,352,128,256,32,16,"RadiusFit"+side+",Depth"+side+",LowerTaper"+side,"shaftFit",k);
            warp("Sleeve"+side,"UpperAxis"+side,160,208,320,224,10,8,"Elbow"+side+",Upper"+side+",Bow,Weight"+(k<0?",SleeveTuck":",BentFold")+",ArmTwist"+side,"sleeve",k);
            int cx=320-k*115;
            warp("ForeVolume"+side,"LowerAxis"+side,cx-64,352,128,256,32,16,"Depth"+side+",ForeTwist"+side+",CuffOpen"+side+(k>0?",SleeveRoll":""),"volume",k);
            warp("PalmPlane"+side,"Hand"+side,cx-128,389,256,256,32,32,"HandPitch"+side+",HandRoll"+side+",HandDepth"+side,"palmPlane",k);
            for(String finger:List.of("Thumb","Index","Middle","Ring","Little"))
                warp("Fan"+finger+side,"PalmPlane"+side,cx-64,485,128,128,16,16,finger+"Fan"+side,"tipFan",k);
            warp("RimDepth"+side,"ForeVolume"+side,cx-64,352,128,256,32,16,"Rim"+side,"rimDepth",k);
            warp("DigitBend"+side,"PalmPlane"+side,cx-64,485,128,128,16,32,"ThumbCurl"+side+",IndexCurl"+side+",MiddleCurl"+side+",RingCurl"+side+",LittleCurl"+side,"digits",k);
            for(String type:List.of("Loop","Tail")){
                String n=type+side;
                joint(n,"Blouse",323,250,"Ribbon",type.equals("Tail")?5:2);
                warp("Curve"+n,n,272,216,104,88,8,8,"Ribbon","bowtie",type.equals("Tail")?3:1);
            }
        }
    }
    String hair(String n,int x,int y,int w,int h){
        if(n.equals("Hair_Crown"))return "FaceXY";
        String target="Bend"+n;
        if(!joints.containsKey(target)){
            boolean back=n.startsWith("Hair_Back"),bang=n.startsWith("Hair_Bang"),fall=n.startsWith("Hair_Fall");
            float gain=back?2:fall?1.8f:bang?.65f:.65f;
            float px=back?322:x+w/2,py=back?121:fall?165:y+3;
            if(fall){px=n.endsWith("_L")?280:364;y=150;h=220;x-=20;w+=40;}
            if(n.startsWith("Hair_Temple")){x-=10;w+=20;}
            if(back){x=160;y=52;w=320;h=428;}
            joint("Root"+n,fall?"Chest":"Neck",px,py,"Hair",back?-.36f:fall?-.8f:-.24f);
            warp(target,"Root"+n,x-8,y-8,w+16,h+16,Math.max(5,h/12),Math.max(5,w/14),fall?"AngleX,AngleY,AngleZ,Hair,HeadDip":"AngleX,AngleY,Bow,Hair,HeadDip",fall?"fall":"hair",gain*(n.contains("Inner")||n.contains("Wisp")?1.4f:1));
        }
        return target;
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
        mesh(id,target,style,side,style.equals("palm")?190:order,a[5],left,top,w,h,2);
    }
    Map<String,int[]> bounds=new HashMap<>();
    // Isolate the disconnected outline islands in the model import, preserving the PSD.
    final List<String[]> edges=new ArrayList<>();
    void separate(String[] z)throws Exception{
        String id=z[0];
        if(!id.matches("(Sleeve|Forearm)_[LR]|Skirt_0[08]|Hair_Back_Edge_[LR]"))return;
        var file=new File(id+".png");var img=ImageIO.read(file);
        int w=img.getWidth(),h=img.getHeight(),N=w*h;
        var ink=img.getRGB(0,0,w,h,null,0,w);
        int[] labels=new int[N],count=new int[N+1],queue=new int[N];
        int groups=0,main=0;
        for(int i=0;i<N;i++)if(labels[i]==0&&(ink[i]>>>24)>64){
            int end=1;queue[0]=i;labels[i]=++groups;
            for(int j=0;j<end;j++){
                int p=queue[j];
                for(int y=Math.max(0,p/w-1);y<=Math.min(h-1,p/w+1);y++)
                    for(int x=Math.max(0,p%w-1);x<=Math.min(w-1,p%w+1);x++){
                        int k=y*w+x;
                        if(labels[k]==0&&(ink[k]>>>24)>64){labels[k]=groups;queue[end++]=k;}
                    }
            }
            count[groups]=end;if(end>count[main])main=groups;
        }
        int[] border=new int[N];
        for(int i=0;i<N;i++)if(labels[i]!=0&&labels[i]!=main&&count[labels[i]]<110){border[i]=ink[i];ink[i]=0;}
        img.setRGB(0,0,w,h,ink,0,w);ImageIO.write(img,"png",file);
        img.setRGB(0,0,w,h,border,0,w);String mark="Edge"+id;
        ImageIO.write(img,"png",new File(mark+".png"));
        // Keep at rest; fade hidden edge remnants when the shoulder moves.
        edges.add(z);
    }
void layer(String[] z)throws Exception{
        separate(z);String id=z[0],n=z[1],side=n.endsWith("_L")?"R":"L";
        int left=Integer.parseInt(z[2]),top=Integer.parseInt(z[3]),w=Integer.parseInt(z[4]),h=Integer.parseInt(z[5]);
        String target="Ground",style="fixed",keys="-";
        String eye="Eye"+side+"Open";
        if(n.startsWith("Hair_")){
            var b=bounds.get(n);target=hair(n,b[0],b[1],b[2],b[3]);
        }else if(n.equals("Neck"))target="Throat";
        else if(n.matches("Shirt|Shoulder_.*|Collar_.*|Ribbon_Knot"))target="Blouse";
        else if(n.startsWith("Ribbon_"))target="Curve"+(n.contains("Tail")?"Tail":"Loop")+side;
        else if(n.startsWith("Sleeve_"))target="Sleeve"+side;
        else if(n.matches("(Cuff|Forearm)_.*"))target="Elbow"+side;
        else if(n.startsWith("Hand_")){target="Hand"+side;style="rest";keys="Palm"+side+(side.equals("R")?",Offer":"")+",BowHand";}
        else if(n.matches("(Thigh|Calf|Sock|Shoe|Skirt)_.*|Waist"))target="Ground";
        else{
            target="FaceXY";
            if(id.startsWith("Add_Closed")){style="closed";keys=eye+",Eye"+side+"Smile";}
            else if(n.startsWith("Iris")){style="iris";keys=eye+",EyeBallX,EyeBallY";}
            else if(n.startsWith("White")){style="eye";keys=eye;}
            else if(n.matches("(Lash|Lid).*")){style="lid";keys=eye+",Eye"+side+"Smile";}
            else if(n.startsWith("Brow")){style="brow";keys="Brow"+side+"Y,BrowAngle,Reveal";}
            else if(n.startsWith("Lip")){style=id.startsWith("Add")?"inside":"mouth";keys="MouthOpenY,MouthSmile,MouthForm";}
        }
        if(target.startsWith("Elbow")){style="shorten";keys="Depth"+side+(id.startsWith("Forearm")?",Elbow"+side+",Weight,Bow"+(side.equals("L")?",CuffEase":",BentFold,ClothTurn"):"");}
        if(id.matches("Cuff(Lip)?_L"))keys+=",ClothTurn";
        if(n.startsWith("Hair_Cheek")){style="strand";keys="AngleX";}
        if(n.startsWith("Hair_Fall")){style="lock";keys="LockCarry,LockCurve";}
        if(n.equals("Nose")){style="nose";keys="AngleX,HeadDip";}
        if(n.contains("Bang_Sliver")||n.startsWith("Hair_Cheek")){keys+=",HeadDip";if(n.contains("Bang_Sliver")){style="dipTuft";keys="HeadDip";}}
        if(style.matches("iris|eye|lid|closed|brow|mouth|inside"))keys+=",AngleX";
        if(style.matches("iris|eye|lid|closed"))keys+=",Level"+side;
        if(style.equals("closed"))keys+=",HeadDip";
        if(style.matches("mouth|inside"))keys+=",LevelLip";
        if(n.startsWith("Ear_")){style="ear";keys="AngleX,HeadDip";}
        if(id.contains("Blend")){style="blend";keys="Reveal";}
        if(z[7].equals("0")&&style.equals("fixed"))throw new Exception(id);
        // Insert the eight locks and joins between the clothing and the ear rims.
        int layer=Integer.parseInt(z[6]);
        int order=layer>=107&&layer<=114?layer-27:layer>=80&&layer<107?layer+8:layer;
        mesh(id,target,style,side,order*2,keys,left,top,w,h,1);
    }
    void mesh(String id,String target,String style,String side,int order,String controls,int left,int top,int w,int h,int scale)throws Exception{
        float sign=side.equals("L")?-1:1;
        String[] oblique={"OfferPalm","SpreadHand","CurlHand","ReleaseHand","ThanksR","ThanksL","NarrowHand","OpeningOffer","RelaxR","RelaxL"};
        int view=-1;
        for(int i=0;i<oblique.length;i++)if(id.startsWith(oblique[i]))view=i;
        boolean isTip=view>=0&&!id.equals(oblique[view]);
        boolean neutral=id.equals("Hand_L")||id.equals("Hand_R");
        if(neutral)controls+=",SeparateFingers"+side;
        boolean stretch=side.equals("R")&&(style.equals("rest")||id.startsWith("OpeningOffer")||id.startsWith("OfferPalm"));
        if(stretch)controls+=",Reach";
        boolean sculpt=id.equals("Sleeve_R");
        if(sculpt)controls="SleeveProfile";
        boolean waist=id.matches("Waist|(?:Edge)?Skirt_.*|Shirt|Add_BlouseBase|Add_SideSeam_.*|Add_PlacketBlend");
        boolean seam=id.matches("Sleeve_R|EdgeSleeve_R|Shoulder_R");
        if(waist||seam)controls=(controls.equals("-")?"":controls+",")+(waist?"WaistBend":"ShoulderFit");
        if(target.equals("Hand"+side)&&!id.equals("RoundCuff")&&!id.startsWith("CuffGuard")&&!style.startsWith("rim"))
            target=view>=0||id.startsWith("FrontPalm")||id.startsWith("PalmR")?"PalmPlane"+side:"DigitBend"+side;
        if(target.equals("Elbow"+side)&&(style.equals("shorten")||id.startsWith("EdgeForearm")))target="ForeVolume"+side;
        if(id.startsWith("CuffLip"))target="RimDepth"+side;
        if(target.equals("PalmPlane"+side))
            for(String finger:List.of("Thumb","Index","Middle","Ring","Little"))
                if(id.endsWith(finger))target="Fan"+finger+side;
        tree.add("mesh,"+id+","+target+","+controls.replace(',','+')+",");
        if(tx+w*scale>2040){tx=6;ty+=rh+8;rh=0;}
        if(pages.isEmpty()||ty+h*scale>2040){
            var page=new CTextureAtlas(m,"Nagi "+pages.size(),2048,2048);
            m.getTextureManager().addTextureAtlas(page,pages.size());pages.add(page);tx=ty=6;rh=0;
        }
        int rows=Math.max(3,h/7),cols=Math.max(4,w/7);
        var base=points(left,top,w,h,rows,cols);
        var mesh=sprite(m,pages.get(pages.size()-1),new Sprite(id,left,top,1f/scale,w*scale,h*scale),tx,ty,rows,cols,base);
        tx+=w*scale+8;rh=Math.max(rh,h*scale);
        mesh.setId(new CDrawableId(id));mesh.setLocalName(id);
        var parent=joints.get(target);
        if(parent!=null)mesh.setTargetDeformerGuid(parent.id);
        var keys=new ArrayList<Key>();int count=1;
        if(!controls.equals("-"))for(var key:controls.split(",")){var k=params.get(key);keys.add(k);count*=k.values().size();}
        if(style.matches("rest|palm|opening|gesture|thanks")){count=1;for(int i=0;i<keys.size();i++){if((stretch&&i==keys.size()-1)||controls.split(",")[i].startsWith("SeparateFingers")||controls.split(",")[i].contains("Curl")){count*=keys.get(i).values().size();continue;}var k=keys.get(i);keys.set(i,new Key(k.parameter(),List.of(0f,.25f,.5f,.75f,1f),null));count*=5;}}
        if(style.equals("lining")||style.equals("edge")||style.equals("dipFringe")){var k=keys.get(1); keys.set(1,new Key(k.parameter(),List.of(-16f,-3f,0f,3f,16f),null));count=1;for(var key:keys)count*=key.values().size();}
        if(id.startsWith("Forearm")){
            var depthKey=keys.get(0);
            count=count/depthKey.values().size()*5;
            keys.set(0,new Key(depthKey.parameter(),List.of(-1f,-.40f,0f,.40f,1f),null));
            var k=keys.get(1);
            count=count/k.values().size()*5;
            keys.set(1,new Key(k.parameter(),List.of(k.values().get(0),-25f,0f,25f,k.values().get(2)),null));
        }
        if(id.equals("Forearm_R")){
            var ease=keys.get(4);
            count=count/ease.values().size()*4;
            keys.set(4,new Key(ease.parameter(),List.of(-1f,0f,.50f,1f),null));
        }
        if(style.equals("temple")||style.equals("forehead")){var k=keys.get(0);count=count/k.values().size()*9;
            keys.set(0,new Key(k.parameter(),List.of(-16f,-12f,-8f,-4f,0f,4f,8f,12f,16f),null));}
        if(style.matches("spread|front|curl|release")){
            var k=keys.get(0);count=count/k.values().size()*5;
            keys.set(0,new Key(k.parameter(),List.of(0f,.25f,.5f,.75f,1f),null));
        }
        if(id.startsWith("Cuff_")){
            var depth=keys.get(0);
            count=count/depth.values().size()*4;
            keys.set(0,new Key(depth.parameter(),List.of(0f,.16f,.54f,1f),null));
        }
        if(style.equals("guard")){var k=keys.get(0);keys.set(0,new Key(k.parameter(),List.of(k.values().get(0),-4f,0f,4f,k.values().get(2)),null));count=5;}
        if(style.matches("eye|iris|lid|closed")){
            var k=keys.get(0); // include an intermediate lid without a second closed stroke
            int old=k.values().size();
            keys.set(0,new Key(k.parameter(),List.of(0f,.55f,1f),null));count=count/old*3;
        }
        var forms=new ArrayList<Form>();
        for(int j=0;j<count;j++){
            int rest=j;var idx=new ArrayList<Integer>();float[] v=new float[6];int n=0;
            for(var k:keys){int r=rest%k.values().size();idx.add(r);v[n++]=k.values().get(r);rest/=k.values().size();}
            var pts=base.clone();float opacity=1;
            for(int t=0;t<pts.length;t+=2){
                float x=pts[t],y=pts[t+1];
                if(isTip&&view>=4){
                    int finger=List.of("Thumb","Index","Middle","Ring","Little").indexOf(id.substring(oblique[view].length()));
                    float[][] origins=view>=8?new float[][]{{25,40},{9,54},{13,53},{16,55},{17,55}}:
                            view>=6?new float[][]{{65,42},{61,52},{56,52},{52,50},{48,46}}:
                            new float[][]{{67,44},{61,57},{56,57},{51,55},{46,51}};
                    float ox=origins[finger][0],oy=origins[finger][1];
                    float dx=x-left-(sign<0?w-1-ox:ox),dy=y-top-oy;
                    float bend=v[n-(stretch?2:1)]*clamp((dy-1.5f)/14);
                    x+=bend*(sign*(finger==0?-2.6f:1.5f)-dx*.10f);
                    y-=bend*dy*.17f;
                }
                if(isTip&&view<4){
                    int finger=List.of("Thumb","Index","Middle","Ring","Little").indexOf(id.substring(oblique[view].length()));
                    float[][][] roots={{{37,49},{55,58},{61,53},{66,47},{69,40}},
                        {{22,36},{38,46},{49,44},{57,41},{64,34}},
                        {{31,49},{47,55},{54,50},{62,45},{66,38}},
                        {{43,51},{59,64},{65,59},{72,53},{77,49}}};
                    float dx=x-153-roots[view][finger][0],dy=y-503-roots[view][finger][1];
                    float curl=v[n-(stretch?2:1)]*clamp(((float)Math.hypot(dx,dy)-3)/12);
                    x-=curl*(dx*.21f+dy*(finger==0?-.12f:.085f));
                    y-=curl*(dy*.27f-dx*.048f);
                }
                if(n==3&&(id.startsWith("FrontPalm")||id.startsWith("PalmR"))){
                    boolean front=id.startsWith("FrontPalm");
                    int finger=List.of("Thumb","Index","Middle","Ring","Little").indexOf(id.substring(front?9:5));
                    float[][] roots=front?new float[][]{{29,34},{43,41},{54,38},{61,32},{67,24}}:
                        new float[][]{{30,46},{44,67},{55,68},{65,64},{74,58}};
                    float dx=x-153-roots[finger][0],dy=y-503-roots[finger][1];
                    float bend=v[2]*clamp((float)(Math.sqrt(dx*dx+dy*dy)-2)/(front?9:17));
                    x-=bend*(dx*.29f+dy*(finger==0?-.14f:.12f));
                    y-=bend*(dy*.35f-dx*.08f);
                }
                switch(style){
                    case "strand"->{
                        float close=clamp(sign*v[0]/16);
                        opacity=(1-.25f*close)*(1-.87f*v[1]);
                    }
                    case "lock"->{
                        float chest=clamp((y-186)/53);
                        float bottom=clamp((y-295)/45);
                        float outer=id.contains("Inner")?.48f:1;
                        float center=sign>0?277:369;
                        x+=v[0]*5*chest+v[1]*bottom*outer*(-sign*1.45f+.08f*(x-center));
                        y+=v[1]*bottom*outer*4.2f;
                    }
                    case "ear"->{
                        y-=v[1]*(14+.06f*(y-154));float turn=sign*v[0]/16;
                        if(turn>0){
                            float u=sign*(x-322);
                            x+=sign*(u+47)*.57f*turn+6.5f*sign*turn;
                            y+=(y-154)*.19f*turn;
                        }else opacity=1+.86f*turn;
                    }
                    case "edge"->opacity=(1-v[0])*(1-clamp(Math.abs(v[1])/3));
                    case "forehead"->opacity=clamp(-v[0]/9);
                    case "temple"->{
                        boolean right=id.endsWith("R");
                        float turn=clamp(v[0]*(right?-1:1)/16);
                        opacity=right?clamp(turn*4):clamp((turn-.59f)/.39f);
                        if(right){
                            float tuck=1-clamp((turn-.25f)/.75f);
                            x+=tuck*(365-x)*.55f;
                            y-=clamp((.52f-turn)/.27f)*clamp((y-110)/26)*5;
                        }else x-=17*(1-turn);
                        y+=-v[1]*.44f+v[2]*(24+.19f*(155-y));
                    }
                    case "lining","dipFringe"->{
                        opacity=v[0]+(1-v[0])*clamp(Math.abs(v[1])/3);
                        if(id.equals("FringeUnder")){
                            y-=v[2]*clamp((y-104)/29)*clamp((323-x)/19)*12;
                            x+=clamp(v[1]/16)*clamp((y-108)/29)*clamp((x-302)/12)*clamp((340-x)/17)*1.2f;
                            y-=clamp(v[1]/16)*clamp((y-110)/32)*clamp((x-300)/10)*clamp((332-x)/12)*20;
                            float opening=clamp((x-290)/25)*clamp((347-x)/22);
                            x-=clamp(-v[1]/16)*opening*clamp((y-72)/27)*clamp((151-y)/26)*(13+6*clamp((139-y)/20));
                        }
                    }
                    case "shorten"->{
                        float u=clamp((y-387)/130),d=Math.abs(v[0]),rawX=x,rawY=y;
                        float axis=320-sign*(90+25*u);
                        if(id.startsWith("Forearm")){
                            float band=clamp((y-382)/38)*clamp((508-y)/42);
                            x-=(x-axis)*band*(.123f*Math.abs(v[2])+.061f*v[3]);
                            if(sign<0){
                                x-=(x-axis)*v[4]*band*(v[4]<0?.153f:.175f);
                                // Ease at mid-forearm, then gather the fabric before the cuff.
                                float ease=clamp((v[4]-.52f)/.41f);
                                float mid=clamp(1-Math.abs(rawY-456)/32);
                                float gather=clamp(1-Math.abs(rawY-480)/16);
                                x+=(rawX-axis)*ease*(.415f*mid-.095f*gather-.065f*clamp((rawY-456)/21)+.095f*clamp(1-Math.abs(rawY-425)/23));
                                float fall=clamp((y-390)/20)*clamp((506-y)/35);
                                x-=fall*v[3]*(1.15f+clamp((429-y)/22)*3.35f);
                            }
                            else{
                                float taper=clamp((y-391)/42)*v[4];
                                float outer=clamp((axis-x+4)/15);
                                float sweep=clamp((y-390)/23)*clamp((489-y)/38);
                                x+=taper*(4-(x-axis)*.08f)-v[4]*outer*sweep*9.4f;
                                float end=clamp((y-427)/45)*clamp((503-y)/20);
                                x-=(x-axis)*v[4]*end*.193f;
                                y+=v[4]*end*3.1f;
                            }
                            if(sign>0){
                                float middle=clamp(1-Math.abs(rawY-454)/42);
                                float raised=clamp((v[1]-102)/33);
                                x-=(rawX-axis)*middle*(.164f*raised-.018f*v[4]);
                            }
                            float curve=clamp((Math.abs(v[1])-25)/112)*clamp((443-y)/48);
                            float radius=clamp(Math.abs(x-axis)/19);
                            x-=(x-axis)*curve*(.21f+.28f*radius);
                            y+=curve*(radius*radius*20-10);
                        }
                        x+=(x-axis)*d*(.18f-.11f*clamp((y-480)/20))+sign*25*.78f*d*u;
                        y=387+(y-387)*(1-.78f*d)+d*(y<497?-9.6f*clamp((y-387)/110):(y-517)*.48f);
                        if(id.startsWith("Cuff")){
                            // The rim follows the translated centre of each sleeve section.
                            float off=rawX-axis;
                            float arch=clamp(1-off*off/200);
                            float outward=clamp((rawY-497)/20);
                            y+=d*((3.6f+1.2f*outward)*arch-1.8f-1.7f*d*outward);
                            x+=d*off*(.06f-.03f*outward);
                            if(id.matches("Cuff(Lip)?_L")){
                                float roll=Math.max(0,-v[1]);
                                x+=off*roll*(.56f-.34f*outward);
                                y+=roll*(arch-.5f)*2;
                            }
                        }
                        if(id.startsWith("Forearm")){
                            x+=(x-axis)*(d*.13f+(d==.4f?-.125f:.08f*d))*clamp((y-387)/14)*clamp((498-y)/16);
                            // Round the loose sleeve gradually up to the cuff, without changing rest.
                            if(sign>0){
                                float offer=clamp((d-.73f)/.27f);
                                float mid=clamp(1-Math.abs(rawY-449)/35);
                                x+=(rawX-axis)*offer*(.165f*clamp((rawY-455)/23)+.16f*mid);
                            }
                            if(sign>0){
                                // Roll the two corners in toward the seam when the cuff turns over.
                                float roll=Math.max(0,-v[5]),turn=roll*.32f, palm=Math.max(0,v[5]);
                                float across=rawX-axis;
                                float rim=clamp((rawY-452)/32)*clamp((506-rawY)/14);
                                float high=clamp((rawY-386)/26)*clamp((458-rawY)/32);
                                x+=across*turn*(high*.12f-.09f*rim)+turn*clamp(-across/16)*rim*6.4f;
                                y-=turn*rim*clamp(across*across/480)*10.2f;
                                float cup=clamp((rawY-391)/33)*clamp((499-rawY)/30);
                                float distal=clamp((rawY-428)/50)*clamp((511-rawY)/21);
                                x+=across*roll*distal*.072f;
                                x+=roll*clamp((rawY-464)/28)*clamp((516-rawY)/15)*(across*.22f+3.8f);
                                // Roll the outer edge under the cuff, keeping the inner fold full.
                                float excess=Math.max(0,axis+19.5f*d-x-16);
                                x+=palm*(excess*1.27f+Math.max(0,across)*.12f*cup);
                                y+=palm*clamp(-across/14)*cup*2.2f;
                                y-=roll*high*clamp(across*across/520)*3.2f;
                                x-=palm*cup*(1.2f-across*.08f);
                                y+=palm*cup*clamp(1-across*across/520)*1.8f;
                                y+=palm*cup*2.2f;
                            }
                            // In deep foreshortening, pull extreme corners onto an oval cap.
                            float fraction=clamp((rawY-387)/115),cross=rawX-axis;
                            float deep=clamp((d-.62f)/.38f);
                            float ridge=clamp(Math.abs(cross)/23);
                            float crown=4*fraction*(1-fraction);
                            x+=deep*cross*(.07f*crown-.26f*ridge*ridge*(1-crown));
                            y+=deep*(.5f-fraction)*ridge*ridge*8;
                            float edge=clamp((rawY-431)/55);
                            float arch=clamp(1-(rawX-axis)*(rawX-axis)/435);
                            y+=d*edge*(4.2f*arch-1.8f);
                            x-=sign*2.1f*clamp((v[1]-25)/105)*clamp((y-387)/16)*clamp((443-y)/24);
                        }

                    }
                    case "nose"->{y+=v[1]*(4-.40f*(y-166));float a=v[0]/16;x+=a*(14+5.5f*clamp((y-162)/5)-4.1f*clamp((y-167)/4));y+=(y-166)*.25f*Math.abs(a)-1.4f*Math.abs(a);}
                    case "thanks"->{opacity=clamp(v[0]*3);y+=v[0]*(y-517)*.072f;}
                    case "spread"->{
                        opacity=v[0]==.5f?1:0;
                        float tip=clamp((y-517)/28);
                        x+=(x-205)*tip*(.18f-.28f*v[1]);
                        y+=(y-517)*tip*(.25f-.30f*v[1]);
                    }
                    case "release"->{
                        opacity=v[0]==.25f?1:0;
                        y+=clamp((y-518)/58)*3.4f;
                    }
                    case "curl"->{
                        opacity=v[0]==.75f?1:0;
                        float tip=clamp((y-517)/24);
                        float open=tip*v[1];
                        y+=(y-517)*open*.29f;
                        x+=open*3;
                        x-=(x-205)*open*.055f;
                    }
                    case "front"->{
                        opacity=v[0]==1?1:0;
                        // Source tile was rotated 90 degrees. Restore the drawing around its wrist.
                        double r=Math.toRadians(18.44f-.08f*(v[1]-23.13f));
                        float ax=(x-205)*1.025f,ay=(y-517)*1.024f;
                        // Ease the base into the rim, keeping the painted fingers in place.
                        float root=clamp((12-ay)/13);
                        ax+=root*5.5f;ay+=root*5.2f;
                        float extend=clamp((ay+4)/20);
                        x=205+(float)(ax*Math.cos(r)-ay*Math.sin(r))+5.2f*extend;
                        y=517+(float)(ax*Math.sin(r)+ay*Math.cos(r))+6.1f*extend;
                    }
                    case "gesture"->{
                        opacity=clamp(4*v[0]-1);
                        if(id.startsWith("OfferPalm")){
                            opacity*=clamp(1-4*v[2]);
                            float fan=v[1], tip=clamp((y-517)/30);
                            x+=(x-205)*fan*tip*.80f;
                            y=517+(y-517)*(1-.30f*fan)+fan*tip*(x-205)*.19f;
                        }
                        if(id.startsWith("PalmR")){
                            float tip=clamp((y-522)/49);
                            x-=(x-205)*v[1]*tip*.73f;
                            y-=(y-517)*v[1]*.011f;
                        }
                        float blend=1-v[0];
                        x=205+(x-205)*(1-.72f*blend*clamp((y-516)/26));
                    }
                    case "brow"->{opacity=id.startsWith("Add")?v[2]:1-v[2];
                        if(id.equals("Brow_R"))opacity*=1-clamp(-v[3]/16);
                        if(id.equals("ArcR"))opacity*=clamp(-v[3]/16);
                        y-=v[0]*4+v[1]*sign*(x-(320-23*sign))*.18f;}
                    case "closed"->{opacity=clamp(1-v[0]*2)*(1-v[4]);float u=(x-(320-sign*24))/16;y-=v[1]*4*(1-u*u);}
                    case "eye","iris","lid"->{
                        if(style.equals("iris")){x+=v[1]*2.4f;y-=v[2]*1.25f;}
                        float close=1-v[0];y=150+(y-150)*(.08f+.92f*v[0]);
                        if(style.equals("lid")){y+=v[1]*close*1.6f;opacity=clamp(v[0]*2);}
                        else opacity=Math.min(1,v[0]*2);
                    }
                    case "dipTuft"->opacity=1-v[0];
                    case "dipBang"->opacity=v[0];
                    case "dipSkin"->opacity=id.equals("DipThroat")?v[0]:clamp(v[0]*1.65f);
                    case "dipLash"->opacity=v[0]*clamp(1-v[1]*2);
                    case "rimBack","rimFront"->{
                        float u=x-(320-sign*115);
                        opacity=v[0]*(style.equals("rimFront")?.90f:.74f);
                        y=517+(y-517)*(.22f+.78f*v[0])+v[1]*u*.23f;
                        x+=u*v[0]*.11f;
                    }
                    case "guard"->opacity=Math.min(1,Math.abs(v[0])/4);
                    case "blend"->{
                        opacity=v[0];
                        // Wrap the cloth around the base of the palm in the foreshortened pose.
                        if(id.equals("BentFold")){
                            x-=clamp((x-226)/24)*13;
                        }
                        if(id.equals("TurnCrease")){
                            float edgeTurn=clamp((y-382)/42);
                            x+=(x-230)*.025f+1.6f;
                            x+=clamp((221-x)/12)*(2.6f*edgeTurn*edgeTurn-1.1f);
                            y+=clamp((y-368)/32)*3.3f;
                        }
                        if(id.equals("RoundCuff")){
                            x-=clamp((516-y)/21)*3.1f;
                            y-=clamp((y-481)/22)*1.8f;
                            x+=(x-205)*.08f*clamp((y-479)/24);
                            y+=clamp((y-489)/20)*.4f;
                        }
                    }
                    case "mouth","inside"->{
                        float edge=Math.min(1,Math.abs(x-322)/9);
                        x+=.23f*(x-322)*v[1];y-=edge*(v[2]*2+v[1]*1.2f);
                        if(style.equals("inside")){
                            opacity=id.equals("Add_Teeth")?.22f*v[0]:v[0];
                            x=322.5f+(x-322.5f)*(1+.15f*v[0]);
                            y=181+(y-181)*(.1f+1.24f*v[0])-2.4f*v[0];
                        }else opacity=1-v[0];
                    }
                    case "rest"->{opacity=clamp(1-4*v[0])*clamp(1-4*v[1])*(sign>0?clamp(1-3*v[2]):1);
                        if(neutral||view>=8){
                            float split=v[sign>0?3:2];
                            opacity*=neutral?1-split:split;
                        }
                        x+=(x-200)*.22f*(v[0]+(sign>0?v[1]:0))*clamp((y-525)/42);}
                    case "opening"->{opacity=clamp(1-4*Math.abs(v[0]-.25f));
                        x-=(x-205)*.035f*clamp((y-523)/38);
                        y-=clamp((y-535)/46)*3;}
                    case "palm"->{opacity=clamp(3*v[0]-2);x-=(x-(sign<0?440:200))*.64f*(1-v[0])*clamp((y-525)/42);}
                }
                if(waist){
                    // Shared curvature through the tuck, waistband and pleat roots.
                    float u=(x-320)/36;
                    float band=clamp((y-320)/60)*clamp((495-y)/85);
                    y+=v[n-1]*band*(2.8f-8.8f*clamp(u*u));
                }
                if(sculpt){
                    float a=clamp((y-257)/43)*clamp((399-y)/51);
                    float along=clamp((y-264)/123);
                    float change=clamp(1-Math.abs(y-326)/28);
                    float low=clamp((y-339)/23)*clamp((404-y)/32);
                    float accent=Math.max(0,v[0]);
                    x+=(x-(391+19*along))*(v[0]*.175f*a+accent*(.165f*low-.33f*change));
                }
                if(seam)x+=v[n-1]*7.1f*clamp((y-223)/32)*clamp((341-y)/67);
                if(stretch){
                    float grow=v[n-1]*clamp((y-517)/21);
                    y+=grow*.39f*(y-517);
                    x+=grow*.055f*(x-204);
                }
                if(style.matches("iris|eye|lid|closed|brow")){
                    float yaw=v[style.equals("brow")?n-1:style.equals("closed")?n-3:n-2]/16,far=clamp(-sign*yaw),near=clamp(sign*yaw);
                    float center=322-sign*22;
                    if(!style.equals("brow")){
                        float eyeScale=sign>0 ? .135f*far-.181f*near : .027f*far;
                        x+=(x-center)*eyeScale;
                    }
                    x+=yaw*(5+near*6)+(x-center)*(.13f*near-.21f*far);
                    float brow=style.equals("brow")?1:0;
                    x+=yaw*(3.8f+brow*(2.4f+near*4.7f))-(x-center)*near*clamp(-yaw)*.18f*(1-brow);
                    if(style.equals("brow")){
                        y+=1.4f*far-.8f*near;
                        if(id.equals("Brow_R")||id.equals("ArcR")){
                            float taper=clamp((x-336)/6)*clamp(-yaw);
                            x+=4*taper;
                            y+=(131.7f-y)*.53f*taper;
                        }
                    }
                    else y+=v[style.equals("closed")?n-2:n-1]-(y-149)*(.24f*near+.32f*far);
                }
                if(style.matches("mouth|inside")){
                    float yaw=v[n-2]/16;
                    y+=v[n-1];
                    x+=yaw*5-(x-323)*.16f*Math.abs(yaw);
                    y-=yaw*(x-323-yaw*6)*.066f;
                    x+=yaw*((yaw<0?-1.8f:.4f)+(x-323-yaw*5)*.14f);
                }
                x=lx(target,x);y=ly(target,y);
                pts[t]=x;pts[t+1]=y;
            }
            int draw=order;
            if(style.equals("shorten")&&id.startsWith("Forearm")&&v[0]<0)draw=order-5;
            if(style.equals("rimFront")&&v[1]<0)draw=order-7;
            forms.add(new Form(pts,draw,opacity,parent==null?CANVAS:LOCAL,idx));
        }
        setKeys(mesh,keys,forms);
    }
    // Small joint overlaps revealed only when the corresponding limb rotates.
    void bridges()throws Exception{
        for(String s:List.of("R","L")){
            art(new String[]{"CapGuard"+s,"Arm"+s,"guard",s,"51","Arm"+s,
                "dacfe3 - 0 M 231 282 Q 229 247 247 244 Q 268 240 269 267 L 258 311 Z"});
            art(new String[]{"ElbowGuard"+s,"Sleeve"+s,"guard",s,"51","Elbow"+s,
                "d7cee0 91869f .65 M 212 387 C 212 363 249 363 249 387 C 249 412 212 412 212 387 Z"});
            art(new String[]{"CuffGuard"+s,"Hand"+s,"guard",s,"51","Wrist"+s,
                "efc2ab - 0 M 197 513 L 214 514 L 213 526 Q 201 531 195 523 Z"});
        }
        art(new String[]{"HairLining","FaceXY","fixed","R","1","-",
             "39374f - 0 M 258 112 Q 263 62 320 55 Q 375 60 381 119 L 375 171 L 346 183 L 298 182 L 263 169 Z"});
    }
    void run()throws Exception{
        com.live2d.graphics.filter.CubismStaticFilterLibrary.INSTANCE.initFilter();
        m.getCanvas().setPixelSize(640,1024);
        for(String s:Files.readAllLines(Path.of("parameters.txt"))){
            String[] a=s.split(" ");param(a[0],num(a[1]),num(a[2]),num(a[3]));
        }
        rig();bridges();
        var lines=Files.readAllLines(Path.of("layers.txt"));
        for(String line:lines){
            var z=line.split(" ");bounds.put(z[0],new int[]{Integer.parseInt(z[2]),Integer.parseInt(z[3]),Integer.parseInt(z[4]),Integer.parseInt(z[5])});
        }
        for(String line:lines)layer(line.split(" "));

        for(String line:Files.readAllLines(Path.of("draw.txt")))art(line.split("\\|"));
        for(String[] z:edges) {
            String id=z[0],s=id.endsWith("_L")||id.endsWith("00")?"R":"L";
            mesh("Edge"+id,id.startsWith("Hair")?"Bend"+id:id.startsWith("Skirt")?"Ground":id.startsWith("Forearm")?"Elbow"+s:"Sleeve"+s,"edge",s,Integer.parseInt(z[6])*2,"Separate,AngleX",Integer.parseInt(z[2]),Integer.parseInt(z[3]),Integer.parseInt(z[4]),Integer.parseInt(z[5]),1);
        }
        art(new String[]{"JawShade","Throat","lining","R","59","Separate,AngleX",
             "daa38e - 0 M 306 191 L 340 191 L 340 202 L 324 213 L 306 202 Z"});
        art(new String[]{"FringeUnder","FaceXY","dipFringe","R","215","Separate,AngleX,HeadDip",
             "39374f - 0 M 279 111 Q 295 73 321 68 Q 351 74 364 125 L 350 105 L 337 94 L 335 127 L 326 141 L 316 151 L 317 105 L 305 123 L 294 137 L 284 142 Z;39374f - 0 M 315 98 Q 311 132 293 143 Q 309 136 316 108 Z M 317 99 L 310 143 L 317 133 Z M 288 111 L 283 137 L 293 123 L 301 104 Z M 323 92 L 316 146 L 328 137 L 335 101 Z M 330 138 L 338 101 Q 339 133 329 145 Z"});
        art(new String[]{"RearSupport","FaceXY","lining","R","1","Separate,AngleX",
             "35344b - 0 M 258 110 Q 265 81 286 70 Q 320 51 354 70 Q 376 83 382 112 L 359 166 L 284 168 Z"});
        mesh("NarrowHand","HandR","opening","R",187,"PalmR",153,503,104,108,1);
        mesh("OpeningOffer","HandR","opening","R",187,"Offer",153,503,104,108,1);
        mesh("SpreadHand","HandR","spread","R",111,"Front,Fan",153,503,104,108,1);
        mesh("PalmR","HandR","gesture","R",111,"PalmR,Fold",153,503,104,108,1);
        mesh("OfferPalm","HandR","gesture","R",111,"Offer,Fan,Front",153,503,104,108,1);
        mesh("TurnCrease","ElbowR","blend","R",114,"TurnCrease",166,323,128,128,1);
        mesh("WaveFold","ElbowR","blend","R",109,"WaveFold",182,339,96,96,1);
        mesh("TuckLine","ArmL","blend","L",117,"TuckLine",356,289,96,96,1);
        mesh("BentFold","ElbowR","blend","R",109,"BentFold",182,339,96,96,1);
        mesh("RoundCuff","HandR","blend","R",113,"RoundCuff",157,469,96,96,1);
        mesh("ReleaseHand","HandR","release","R",111,"Front",153,503,104,108,1);
        mesh("CurlHand","HandR","curl","R",111,"Front,Uncurl",153,503,104,108,1);
        for(String finger:List.of("Thumb","Index","Middle","Ring","Little")){
            mesh("OfferPalm"+finger,"HandR","gesture","R",112,"Offer,Fan,Front,"+finger+"CurlR",153,503,104,108,1);
            mesh("SpreadHand"+finger,"HandR","spread","R",112,"Front,Fan,"+finger+"CurlR",153,503,104,108,1);
            mesh("CurlHand"+finger,"HandR","curl","R",112,"Front,Uncurl,"+finger+"CurlR",153,503,104,108,1);
            mesh("ReleaseHand"+finger,"HandR","release","R",112,"Front,"+finger+"CurlR",153,503,104,108,1);
            mesh("FrontPalm"+finger,"HandR","front","R",116,"Front,WristR,"+finger+"CurlR",153,503,104,108,1);
            mesh("PalmR"+finger,"HandR","gesture","R",112,"PalmR,Fold,"+finger+"CurlR",153,503,104,108,1);
        }
        mesh("FrontPalm","HandR","front","R",115,"Front,WristR",153,503,104,108,1);
        mesh("ThanksR","HandR","thanks","R",111,"BowHand",153,503,104,108,1);
        mesh("ThanksL","HandL","thanks","L",121,"BowHand",383,503,104,108,1);
        // Side-specific underpainting behind the original temple and bang meshes.
        art(new String[]{"TempleFillR","Neck","temple","R","229","AngleX,AngleY,Bow",
            "383650 - 0 M 326 92 Q 346 78 362 100 L 365 141 Q 355 137 348 150 Q 341 142 333 141 Q 333 126 325 118 Z;29283e - 0 M 340 114 Q 348 132 359 137 Q 346 133 340 114 Z M 347 115 Q 350 130 356 134 Q 348 131 347 115 Z"});
        art(new String[]{"TempleFillL","Neck","temple","R","229","AngleX,AngleY,Bow",
            "403e59 - 0 M 292 94 Q 308 87 340 100 Q 337 125 308 146 L 296 134 Z;302d46 - 0 M 308 146 Q 332 126 337 110 Q 334 129 308 146 Z;3b3952 - 0 M 329 109 Q 344 100 347 115 Q 340 129 327 141 Q 334 128 329 109 Z"});
        // The source face includes clipped fringe and brow edges. Cover only the exposed temple under the live brow.
        art(new String[]{"BrowBaseR","FaceXY","forehead","R","187","AngleX",
            "f8d3be - 0 M 324 113 Q 338 109 351 117 L 356 137 Q 341 141 322 139 Z"});
        art(new String[]{"ArcR","FaceXY","brow","L","219","BrowLY,BrowAngle,Reveal,AngleX",
            "524556 - 0 M 302 134.2 Q 291 131 278 133 Q 275 133.5 273 134 Q 290 132.7 302 134.8 Z"});
        // Underpaint sits above the face but below the existing features.
        art(new String[]{"DipThroat","FaceXY","dipSkin","R","177","HeadDip",
            "d59a84 - 0 M 305 182 L 339 182 L 336 201 L 322 216 L 308 201 Z"});
        art(new String[]{"DipSkin","FaceXY","dipSkin","R","187","HeadDip",
            "f8d3c0 - 0 M 285 109 L 359 109 L 359 154 L 354 175 L 330 164 L 312 164 L 291 175 L 284 151 Z"});
        for(String side: List.of("R","L"))
            art(new String[]{"DipLash"+side,"FaceXY","dipLash",side,"229","HeadDip,Eye"+(side.equals("R")?"L":"R")+"Open",
                "292338 - 0 M 333 147 Q 345 152 358 145 Q 353 154 342 153 Q 336 152 333 147 Z"});
        art(new String[]{"DipFringe","FaceXY","dipBang","R","231","HeadDip",
            "393750 - 0 M 277 101 Q 299 79 326 89 Q 316 123 289 147 L 288 136 L 277 125 Z;3e3c57 - 0 M 321 87 Q 355 84 365 127 L 356 143 Q 350 115 321 87 Z"});
        for(String side:List.of("R","L")){
            String key="CuffOpen"+side+",ForeTwist"+side;
            art(new String[]{"InnerCuff"+side,"Hand"+side,"rimBack",side,side.equals("R")?"109":"119",key,
                "897f9d 635973 .6 M 193 517 C 194 507 216 508 217 517 Q 205 524 193 517 Z"});
            art(new String[]{"OuterCuff"+side,"Hand"+side,"rimFront",side,side.equals("R")?"114":"122",key,
                "d7cde3 766d89 .55 M 193 516 Q 205 523 217 516 Q 206 528 193 516 Z"});
        }
        for(String sd:List.of("R","L")){
            boolean r=sd.equals("R");
            String key=(r?"PalmR,Offer,BowHand,":"PalmL,BowHand,")+"SeparateFingers"+sd;
            mesh("Relax"+sd,"Hand"+sd,"rest",sd,r?110:120,key,r?182:425,520,33,80,1);
            for(String digit:List.of("Thumb","Index","Middle","Ring","Little")){
                String ctl=","+digit+"Curl"+sd;
                mesh("Relax"+sd+digit,"Hand"+sd,"rest",sd,r?111:121,key+ctl,r?182:425,520,33,80,1);
                mesh("Thanks"+sd+digit,"Hand"+sd,"thanks",sd,r?112:122,"BowHand"+ctl,r?153:383,503,104,108,1);
                if(r){
                    mesh("NarrowHand"+digit,"HandR","opening","R",188,"PalmR"+ctl,153,503,104,108,1);
                    mesh("OpeningOffer"+digit,"HandR","opening","R",188,"Offer"+ctl,153,503,104,108,1);
                }
            }
        }
        Files.write(Path.of("tree.csv"),tree);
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
    public static void main(String[] args){try{new PsdRig().run();System.exit(0);}catch(Throwable e){e.printStackTrace();System.exit(1);}}
}
