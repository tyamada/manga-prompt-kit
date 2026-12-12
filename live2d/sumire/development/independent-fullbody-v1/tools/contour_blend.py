"""Make correspondence-guided in-betweens for the original Sumire drawings."""
import cv2
import numpy as np
from PIL import Image, ImageDraw

# Points picked on the original, uncropped animation sheets. Finger direction
# is free to change between drawings; the palm and distal extent guide position.
HAND_MARKS={
    "wave-01":((306,253),(298,273)),
    "wave-02":((1084,148),(1090,128)),
    "wave-03":((322,625),(316,600)),
    "wave-04":((1076,714),(1066,725)),
    "palm-01":((202,299),(215,325)),
    "palm-02":((645,295),(622,322)),
    "palm-03":((110,1037),(67,1038)),
    "palm-04":((679,1118),(689,1148)),
    "bow-01":((330,276),(337,298)),
    "bow-02":((1059,284),(1067,309)),
    "bow-03":((345,844),(351,869)),
    "bow-04":((1064,829),(1069,855)),
}
BASE_MARKS={
    "shoulder_R":(398,352),"elbow_R":(352,531),"wrist_R":(278,715),
    "shoulder_L":(624,352),"elbow_L":(670,531),"wrist_L":(743,715),
    "waist":(512,650),"knee_R":(454,1000),"knee_L":(568,1000),
    "palm_R":(257,759),"tip_R":(234,813),
    "palm_L":(766,759),"tip_L":(788,813),
}
BASE_FACE={
    "collar":(384,273.75),"glasses_bridge":(383,157),
    "eye_screen_left":(355,153),"eye_screen_right":(411,153),
    "nose":(383,174),"mouth":(383,192),"jaw":(384,216),
}
ARM_OUTLINES={
    "neutral": [(390,340),(410,343),(415,371),(414,420),(412,475),(395,523),
                (367,589),(351,650),(325,683),(305,724),(286,719),(280,775),
                (256,837),(215,837),(216,748),(238,704),(251,669),(272,612),
                (300,559),(330,510),(351,428),(371,368)],
    "wave-01": [(345,109),(355,112),(354,155),(346,174),(340,200),(333,218),
                (322,240),(320,261),(309,282),(288,278),(288,246),(303,227),
                (305,209),(317,188),(329,153),(336,122)],
    "wave-02": [(1110,108),(1122,112),(1124,147),(1120,174),(1113,191),
                (1098,196),(1077,184),(1067,165),(1067,127),(1096,122),
                (1101,145),(1106,127)],
    "wave-03": [(346,620),(356,622),(358,652),(350,682),(340,699),(325,704),
                (309,692),(308,653),(294,623),(293,594),(336,591),(339,638),
                (340,652),(343,632)],
    "wave-04": [(1111,620),(1122,622),(1124,655),(1117,695),(1108,710),
                (1095,717),(1085,729),(1061,735),(1056,707),(1073,695),(1088,677),
                (1101,645)],
    "palm-01": [(196,157),(207,159),(209,211),(212,252),(205,265),(206,291),
                (216,296),(220,329),(197,334),(176,306),(174,292),(159,282),
                (153,258),(162,238),(173,215),(181,183)],
    "palm-02": [(706,157),(718,159),(722,211),(727,250),(723,273),(702,293),
                (669,297),(651,309),(622,331),(610,319),(624,289),(652,269),
                (677,250),(688,240),(693,198)],
    "palm-03": [(196,925),(207,927),(209,979),(212,1018),(214,1043),(198,1051),
                (158,1057),(126,1052),(61,1056),(58,1016),(121,1014),(148,1017),
                (174,1008),(180,986),(186,955)],
    "palm-04": [(705,924),(718,926),(722,966),(720,1009),(709,1054),(688,1087),
                (684,1103),(688,1120),(698,1156),(675,1159),(657,1129),(658,1085),
                (660,1056),(681,1006),(693,969)],
}

def over(background,foreground):
    return foreground+background*(1-foreground[:,:,3:4])

def separate_arm(id,art,registers,ground):
    if id=="neutral":
        points=[(round(x*.75),round(y*.75)) for x,y in ARM_OUTLINES[id]]
    else:
        row=registers[id]
        scale=float(row["scale"])*.75
        fx,fy=float(row["sheet_floor_x"]),float(row["sheet_floor_y"])
        points=[(round(384+(x-fx)*scale),round(ground+(y-fy)*scale)) for x,y in ARM_OUTLINES[id]]
    shape=Image.new("1",(art.shape[1],art.shape[0]))
    ImageDraw.Draw(shape).polygon(points,fill=1)
    mat=np.asarray(shape)
    return art*mat[...,None],art*~mat[...,None]

def split_hand(arm,marks,guide):
    wrist=marks["wrist_R"]
    palm=marks["palm_R"]
    tip=marks["tip_R"]
    reach=max(np.linalg.norm(tip-wrist)*1.32,36)
    distance=np.hypot(guide.x-wrist[0],guide.y-wrist[1])
    alpha=arm[:,:,3]
    rgb=np.divide(arm[:,:,:3],alpha[...,None],out=np.zeros_like(arm[:,:,:3]),
                  where=alpha[...,None]>.025)
    r,g,b=rgb.transpose(2,0,1)
    skin=((r-g>.048)&(r-b>.075)&(g-b>.020)&(r>.27)&(alpha>.25)&(distance<reach)).astype(np.uint8)
    skin=cv2.morphologyEx(skin,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
    n, labels, stats, centroids=cv2.connectedComponentsWithStats(skin,8)
    candidates=[i for i in range(1,n) if stats[i,cv2.CC_STAT_AREA]>=18]
    if not candidates:
        raise ValueError(f"Unable to isolate the painted fingers near {palm}")
    hand=min(candidates,key=lambda i:np.linalg.norm(centroids[i]-palm))
    mask=cv2.dilate(np.uint8(labels==hand),np.ones((5,5),np.uint8)).astype(bool)
    # Erase cloth from behind the hand when a source palm overlaps its skirt.
    # Dark edge ink immediately adjacent to the skin stays on the hand.
    skirt=(b-r>.038)&(r<.27)&(distance<reach)
    return arm*(~mask & ~skirt)[...,None],arm*mask[...,None]

def rotate_hand(donor,marks,desired,guide):
    wrist,palm=marks["wrist_R"],marks["palm_R"]
    center,aim=desired
    a=palm-wrist
    b=aim-center
    theta=np.arctan2(b[1],b[0])-np.arctan2(a[1],a[0])
    cos,sin=np.cos(theta),np.sin(theta)
    dx,dy=guide.x-center[0],guide.y-center[1]
    return guide.warp(donor,wrist[0]+dx*cos+dy*sin,wrist[1]-dx*sin+dy*cos)

def arm_between(guide,a,b,count,left,right):
    sleeve_a,hand_a=split_hand(a,left,guide)
    sleeve_b,hand_b=split_hand(b,right,guide)
    for i,sleeve in enumerate(guide.between(sleeve_a,sleeve_b,count,left,right),1):
        t=i/(count+1)
        wrist=left["wrist_R"]*(1-t)+right["wrist_R"]*t
        va=left["palm_R"]-left["wrist_R"]
        vb=right["palm_R"]-right["wrist_R"]
        angle_a,angle_b=np.arctan2(va[1],va[0]),np.arctan2(vb[1],vb[0])
        difference=(angle_b-angle_a+np.pi)%(2*np.pi)-np.pi
        theta=angle_a+difference*t
        palm=wrist+np.array([np.cos(theta),np.sin(theta)])*max(np.linalg.norm(va),np.linalg.norm(vb))
        hand=rotate_hand(hand_a if t<.5 else hand_b,left if t<.5 else right,(wrist,palm),guide)
        yield over(sleeve,hand)

def body_marks(images,landmarks,registers,ground):
    result={"neutral":{k:np.asarray(v,dtype=np.float32)*.75 for k,v in BASE_MARKS.items()}}
    for id,a in images.items():
        marks=result.setdefault(id,{})
        for part in BASE_MARKS:
            if (id,part) in landmarks:
                marks[part]=np.asarray(landmarks[(id,part)],dtype=np.float32)*.75
        if id in HAND_MARKS:
            row=registers[id]
            scale=float(row["scale"])*.75
            for name,(x,y) in zip(("palm_R","tip_R"),HAND_MARKS[id]):
                marks[name]=np.array([384+(x-float(row["sheet_floor_x"]))*scale,
                                      ground+(y-float(row["sheet_floor_y"]))*scale])
        elif id!="neutral":
            wrist=marks["wrist_R"]
            marks["palm_R"]=wrist+[-10,23]
            marks["tip_R"]=wrist+[-20,48]
        if id!="neutral":
            wrist=marks["wrist_L"]
            marks["palm_L"]=wrist+([4,19] if id.startswith("bow") else [10,23])
            marks["tip_L"]=wrist+([5,35] if id.startswith("bow") else [19,48])
        # Register crown, hair sides and chin against the jacket pivot without
        # reintroducing a previous rig. The row profiles also follow deep bows.
        yy,xx=np.where(a[:320,:,3]>.70)
        y=int(yy.min())
        crown=xx[(yy<y+15)]
        x=float(np.median(crown))
        for dy,label in ((0,"Crown"),(35,"Temple"),(79,"HairWing"),(125,"HairTip")):
            y0=y+dy
            xs=xx[(yy>=y0-2)&(yy<=y0+2)&(abs(xx-x)<153)]
            if len(xs)>10:
                marks[label+"A"]=np.array([float(np.percentile(xs,5)),y0])
                marks[label+"B"]=np.array([float(np.percentile(xs,95)),y0])
        marks["head_center"]=np.array([x,y+54])
    return result

def face_marks(id,landmarks):
    if id=="neutral":
        return BASE_FACE.copy()
    return {key:(384+(x-320)*.69,273.75+(y-420)*.69)
            for (pose,key),(x,y) in landmarks.items() if pose==id and key in BASE_FACE}

def gaussian(a,b,width):
    return np.exp(-((a[:,None,:]-b[None,:,:])**2).sum(axis=2)/(2*width**2))

class Guide:
    def __init__(self,shape,face=False,arm=False):
        self.h,self.w=shape
        self.y,self.x=np.indices(shape,dtype=np.float32)
        self.hw=(self.w,self.h)
        self.face=face
        self.arm=arm
        xs=np.linspace(0,self.w-1,(self.w+11)//12,dtype=np.float32)
        ys=np.linspace(0,self.h-1,(self.h+11)//12,dtype=np.float32)
        gx,gy=np.meshgrid(xs,ys)
        self.grid=np.column_stack((gx.ravel(),gy.ravel()))
        self.grid_shape=gx.shape
        self.fixed=np.asarray([(0,0),(self.w-1,0),(0,self.h-1),(self.w-1,self.h-1),
                               (120,515),(650,515),(170,800),(580,800),
                               (290,965),(460,965),(350,1006),(420,1006)],dtype=np.float32)
        if face:
            self.fixed=np.vstack((self.fixed,[(282,243),(487,243),(385,276)]))

    def fields(self,src,other,t):
        keys=sorted(src.keys()&other.keys())
        a=np.asarray([src[k] for k in keys],dtype=np.float32)
        b=np.asarray([other[k] for k in keys],dtype=np.float32)
        mid=a*(1-t)+b*t
        samples=np.vstack((mid,self.fixed))
        width=41 if self.face else 64 if self.arm else 86
        kernel=gaussian(samples,samples,width)
        kernel.flat[::len(samples)+1]+=.021
        offset=np.vstack((b-a,np.zeros_like(self.fixed)))
        weights=np.linalg.solve(kernel,offset)
        dense=(gaussian(self.grid,samples,width)@weights).reshape(*self.grid_shape,2)
        field=cv2.resize(dense.astype(np.float32),self.hw,interpolation=cv2.INTER_CUBIC)
        field*=np.clip((1006-self.y)/80,0,1)[...,None]
        return field,mid,keys

    def warp(self,image,x,y):
        return cv2.remap(image,x.astype(np.float32),y.astype(np.float32),cv2.INTER_LINEAR,
                         borderMode=cv2.BORDER_CONSTANT)

    def distance(self,alpha):
        mask=(alpha>.49).astype(np.uint8)
        return cv2.distanceTransform(mask,cv2.DIST_L2,3)-cv2.distanceTransform(1-mask,cv2.DIST_L2,3)

    def grey(self,image):
        rgb=np.uint8(np.clip((image[:,:,:3]+1-image[:,:,3:4])*255,0,255))
        return cv2.resize(cv2.cvtColor(rgb,cv2.COLOR_RGB2GRAY),(self.w//3,self.h//3),
                          interpolation=cv2.INTER_AREA)

    def recover(self,a,b,count,left_marks,right_marks):
        """Register silhouette and paint separately as the body straightens."""
        dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
        fade=np.clip((1006-self.y)/80,0,1)[...,None]
        for step in range(1,count+1):
            t=step/(count+1)
            field,mid,names=self.fields(left_marks,right_marks,t)
            left=self.warp(a,self.x-field[:,:,0]*t,self.y-field[:,:,1]*t)
            right=self.warp(b,self.x+field[:,:,0]*(1-t),self.y+field[:,:,1]*(1-t))
            gl,gr=self.grey(left),self.grey(right)
            forward=np.clip(cv2.resize(dis.calc(gl,gr,None),self.hw)*3,-31,31)*fade
            reverse=np.clip(cv2.resize(dis.calc(gr,gl,None),self.hw)*3,-31,31)*fade
            left=self.warp(left,self.x-forward[:,:,0]*t,self.y-forward[:,:,1]*t)
            right=self.warp(right,self.x-reverse[:,:,0]*(1-t),self.y-reverse[:,:,1]*(1-t))
            dl,dr=self.distance(left[:,:,3]),self.distance(right[:,:,3])
            alpha=np.clip(.5+(dl*(1-t)+dr*t)/1.4,0,1)
            # The return drawing takes over at the collar first, then over
            # the vest, wrists and hem as the weight comes back over the feet.
            # Use the local ink of one registered source where the colors
            # disagree, with a short spatial transition at each boundary.
            threshold=.35+.28*np.clip((self.y-230)/430,0,1)
            confidence=np.clip((dr-dl)/96,-.2,.2)
            pick=np.clip((t-threshold+confidence+.035)/.07,0,1)
            disagreement=np.clip((np.max(np.abs(left[:,:,:3]-right[:,:,:3]),axis=2)-.045)/.10,0,1)
            weight=(t*(1-disagreement)+pick*disagreement)[...,None]
            color=left*(1-weight)+right*weight
            # When only one source has ink at the interpolated contour, its
            # edge color supplies the silhouette instead of a transparent halo.
            both=(left[:,:,3]>.06)&(right[:,:,3]>.06)
            fallback=np.where((dl>dr)[...,None],left,right)
            color=np.where((both|(color[:,:,3]>.6))[...,None],color,fallback)
            scale=np.divide(alpha,color[:,:,3],out=np.zeros_like(alpha),where=color[:,:,3]>.025)
            output=np.dstack((np.minimum(color[:,:,:3]*scale[...,None],alpha[...,None]),alpha))
            # A face cannot borrow individual lines from each projection.
            # Carry one complete face down to the soft boundary at the collar.
            center_y=mid[names.index("head_center"),1]
            head_weight=np.clip((center_y+150-self.y)/20,0,1)[...,None]
            head=left if t<.46 else right
            output=output*(1-head_weight)+head*head_weight

            # The changing split between the wrists and hem can enclose a
            # small gap in the interpolated silhouette. Fill only newly
            # enclosed gaps; leave the open space between the legs intact.
            material=(output[:,:,3]>.5).astype(np.uint8)
            n,labels,stats,centroids=cv2.connectedComponentsWithStats(1-material,8)
            holes=[index for index in range(1,n)
                   if 13<=stats[index,cv2.CC_STAT_AREA]<=4000
                   and 430<centroids[index,1]<810
                   and not np.any((left[:,:,3]<.5)&(right[:,:,3]<.5)&(labels==index)
                                  & (self.y>760))]
            if holes:
                opening=np.isin(labels,holes).astype(np.uint8)
                rgb=output[:,:,:3]
                red,green,blue=rgb.transpose(2,0,1)
                skin=(output[:,:,3]>.98)&(red>.62)&(red-green>.05)&(green-blue>.02)&(self.y>430)&(self.y<810)
                _,nearest=cv2.distanceTransformWithLabels(
                    np.uint8(~skin),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
                pixels=np.zeros((nearest.max()+1,3),dtype=np.float32)
                pixels[nearest[skin]]=rgb[skin]
                close=cv2.dilate(skin.astype(np.uint8),np.ones((25,25),np.uint8))
                target=(opening>0)&(close>0)
                output[target,:3]=pixels[nearest[target]]
                output[target,3]=1
            output[1006:]=a[1006:]
            yield output

    def between(self,a,b,count,left_marks,right_marks):
        dis=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST)
        for step in range(1,count+1):
            t=step/(count+1)
            f,mid,names=self.fields(left_marks,right_marks,t)
            left=self.warp(a,self.x-f[:,:,0]*t,self.y-f[:,:,1]*t)
            right=self.warp(b,self.x+f[:,:,0]*(1-t),self.y+f[:,:,1]*(1-t))
            # Only correct small residuals in the registered silhouettes, rather
            # than asking optical flow to guess the entire wrist or face motion.
            gl,gr=self.grey(left),self.grey(right)
            fl=cv2.resize(dis.calc(gl,gr,None),self.hw)*3
            fr=cv2.resize(dis.calc(gr,gl,None),self.hw)*3
            lim=11 if self.face else 19
            fl=np.clip(fl,-lim,lim)
            fr=np.clip(fr,-lim,lim)
            fade=np.clip((1006-self.y)/80,0,1)[...,None]
            fl*=fade
            fr*=fade
            left=self.warp(left,self.x-fl[:,:,0]*t,self.y-fl[:,:,1]*t)
            right=self.warp(right,self.x-fr[:,:,0]*(1-t),self.y-fr[:,:,1]*(1-t))
            dl,dr=self.distance(left[:,:,3]),self.distance(right[:,:,3])

            # A single registered palm topology supplies the edge when fingers
            # uncurl or rotate past each other. Keep the outline fully opaque;
            # mix color where both corresponding shapes have coverage.
            near=np.zeros_like(self.x)
            for hand in ("R","L"):
                key="palm_"+hand
                if key not in names: continue
                px,py=mid[names.index(key)]
                radius=60 if hand=="R" else 44
                near=np.maximum(near,np.exp(-((self.x-px)**2+(self.y-py)**2)/(2*radius**2)))
            weight=np.clip(t+(t-.5)*1.28*near,0,1)
            signed=dl*(1-weight)+dr*weight
            alpha=np.clip(.5+signed/1.4,0,1)
            # Double ink lines remain where two projected surfaces overlap but
            # disagree. Use one source for those pixels and transition near the
            # actual key change. The registered geometry still moves continuously.
            both=(left[:,:,3]>.60)&(right[:,:,3]>.60)
            difference=np.max(np.abs(left[:,:,:3]-right[:,:,:3]),axis=2)
            disagreement=np.clip((difference-.06)/.13,0,1)*both
            disagreement=cv2.GaussianBlur(disagreement,(5,5),1.1)
            select=np.clip((t-.43)/.14,0,1)
            ink=weight*(1-disagreement)+select*disagreement
            ac=left[:,:,3]*(1-ink)+right[:,:,3]*ink
            rgb=left[:,:,:3]*(1-ink[...,None])+right[:,:,:3]*ink[...,None]
            multiplier=np.divide(alpha,ac,out=np.zeros_like(alpha),where=ac>.025)
            rgb*=multiplier[...,None]
            output=np.dstack((np.minimum(rgb,alpha[...,None]),alpha))
            output[1006:]=a[1006:]
            yield output
