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
        # Follow the sewn edge, then pass through empty space below the armpit.
        seam=[(250,298),(258,301),(300,307),(325,312),(350,314),(371,314),
              (389,313),(416,301),(455,288),(497,269),(555,238),(630,220)]
        ys,xs=np.asarray(seam).T
        y,x=np.indices(art.shape[:2])
        matte=(y>=ys[0])&(y<=ys[-1])&(x<np.interp(y,ys,xs))
        # Discard detached specks outside the connected sleeve and hand.
        n,labels,stats,_=cv2.connectedComponentsWithStats(np.uint8(matte&(art[:,:,3]>.05)),8)
        main=1+stats[1:n,cv2.CC_STAT_AREA].argmax()
        attached=cv2.dilate(np.uint8(labels==main),np.ones((3,3),np.uint8))>0
        return art*(matte&attached)[...,None],art*(~matte)[...,None]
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

def clean_arm(arm):
    connected=np.uint8(arm[:,:,3]>.055)
    n,labels,stats,_=cv2.connectedComponentsWithStats(connected,8)
    main=1+stats[1:n,cv2.CC_STAT_AREA].argmax()
    edge=cv2.dilate(np.uint8(labels==main),np.ones((5,5),np.uint8))
    return arm*edge[...,None]

OPEN_HANDS={
    "wave-03":{
        "outline":[(175,175),(278,175),(280,253),(266,279),(264,294),(252,300),
                   (231,300),(221,295),(219,278),(198,267),(175,247)],
        "digits":[((216,249),(192,238),10),((221,240),(202,211),10),
                  ((233,232),(218,196),9),((247,229),(241,194),9),
                  ((255,254),(272,226),10)],
        "flex":[.88,.74,.70,0,.94,.88],
        "shorten":.49,
        "thumb_index":4,
        "thumb_flex":.40,
        "flex_profile":1.20,
        "draw_together":.28,
        "wrist_underlap":0,
    },
    "palm-03":{
        "outline":[(89,372),(177,373),(196,388),(203,399),(204,417),
                   (192,420),(174,432),(89,433)],
        "digits":[((151,389),(115,390),7),((145,401),(99,410),6),
                  ((149,406),(100,415),6),((151,413),(108,419),6),
                  ((156,420),(120,423),6)],
        "flex":[.70,.59,.26,0,.65,.70],
        "shorten":.24,
        "thumb_index":0,
        "thumb_flex":1,
        "flex_profile":1.65,
        "draw_together":.23,
        "wrist_underlap":9,
    },
}

# Painted outline of the curled hand in the registered wave-04 drawing.
WAVE_GRIP=[(169,423),(218,411),(229,417),(238,424),(245,436),(245,446),
           (239,452),(222,461),(215,478),(211,489),(186,493),(172,481),(166,455)]
WAVE_GRIP_WRIST=(235,436)
WAVE_GRIP_PALM=(210,451)
WAVE_REST=[(152,534),(193,526),(209,533),(226,537),(229,568),(224,601),
           (207,632),(153,632)]

class ArmRig:
    """Use one painted surface for each part through an entire arm gesture."""
    joints=("shoulder_R","elbow_R","wrist_R")
    strip_x=384
    strip_y=180
    strip_length=320
    strip_half_width=58

    def __init__(self,guide,rest,peak,poses,keys,peak_name,peak_offset,grip=None):
        self.keys=keys
        self.has_grip=grip is not None
        self.points=np.asarray([[m[k] for k in self.joints] for m in poses])
        palms=np.asarray([m["palm_R"]-m["wrist_R"] for m in poses])
        self.angles=np.unwrap(np.arctan2(palms[:,1],palms[:,0]))
        self.hand_lengths=np.linalg.norm(palms,axis=1)
        self.rest=self.points[0]
        self.peak=self.points[3,2]
        self.peak_axis=palms[3]/self.hand_lengths[3]
        sleeve,_=split_hand(rest,poses[0],guide)
        hand_shape=OPEN_HANDS[peak_name]
        cuff_mask=np.zeros(peak.shape[:2],dtype=np.uint8)
        polygon=np.rint(np.asarray(hand_shape["outline"])+peak_offset).astype(np.int32)
        cv2.fillPoly(cuff_mask,[polygon],255,lineType=cv2.LINE_AA)
        # Retain the original alpha, including highlights on fingers that
        # fall outside a skin-color selection.
        hand=peak*(cuff_mask.astype(np.float32)/255)[...,None]
        underlap=hand_shape["wrist_underlap"]
        if underlap:
            along=(guide.x-self.peak[0])*self.peak_axis[0]+(guide.y-self.peak[1])*self.peak_axis[1]
            pull=underlap*np.clip((19-along)/27,0,1)
            hand=guide.warp(hand,guide.x+self.peak_axis[0]*pull,guide.y+self.peak_axis[1]*pull)
        self.hand=hand
        self.digits=[(np.asarray(base)+peak_offset,np.asarray(tip)-base,width)
                     for base,tip,width in hand_shape["digits"]]
        self.curl=np.asarray(hand_shape["flex"])
        self.shorten=hand_shape["shorten"]
        self.thumb_index=hand_shape["thumb_index"]
        self.thumb_flex=hand_shape["thumb_flex"]
        self.flex_profile=hand_shape["flex_profile"]
        self.draw_together=hand_shape["draw_together"]
        self.peak_palm=poses[3]["palm_R"]
        cols=slice(self.strip_x-self.strip_half_width,self.strip_x+self.strip_half_width+1)
        rows=slice(self.strip_y,self.strip_y+self.strip_length+1)
        strip=np.zeros_like(sleeve)
        grid=np.stack((guide.x[rows,cols],guide.y[rows,cols]))
        lookup=self.sleeve_surface(grid,self.rest)
        strip[rows,cols]=guide.warp(sleeve,lookup[:,:,0],lookup[:,:,1])
        self.parts=(
            ("Sleeve",strip),
            ("Hand",self.hand),
        )
        if grip is not None:
            drawing,offset=grip
            shape=np.zeros_like(cuff_mask)
            points=np.rint(np.asarray(WAVE_GRIP)+offset).astype(np.int32)
            cv2.fillPoly(shape,[points],255,lineType=cv2.LINE_AA)
            self.grip_wrist=np.asarray(WAVE_GRIP_WRIST)+offset
            axis=np.asarray(WAVE_GRIP_PALM)-WAVE_GRIP_WRIST
            self.grip_axis=axis/np.linalg.norm(axis)
            closed=clean_arm(drawing*(shape.astype(np.float32)/255)[...,None])
            along=(guide.x-self.grip_wrist[0])*self.grip_axis[0]+(guide.y-self.grip_wrist[1])*self.grip_axis[1]
            extend=7*np.clip((19-along)/27,0,1)
            closed=guide.warp(closed,guide.x+self.grip_axis[0]*extend,guide.y+self.grip_axis[1]*extend)
            shape.fill(0)
            cv2.fillPoly(shape,[np.asarray(WAVE_REST,dtype=np.int32)],255,lineType=cv2.LINE_AA)
            resting=clean_arm(rest*(shape.astype(np.float32)/255)[...,None])
            self.rest_wrist=poses[0]["wrist_R"]
            self.rest_axis=palms[0]/self.hand_lengths[0]
            mask_art=np.zeros_like(closed)
            mask_art[:16,:16]=1
            self.parts+=(("ClosedHand",closed),("RestHand",resting),
                         ("OpenClip",mask_art),("ClosedClip",mask_art),("RestClip",mask_art))

    def sleeve_surface(self,grid,points):
        shoulder,elbow,wrist=points
        upper,lower=elbow-shoulder,wrist-elbow
        along=(grid[1]-self.strip_y)*(2.32/self.strip_length)-.16
        across=grid[0]-self.strip_x
        # Ease the sleeve around a rounded elbow. The same strip is sampled
        # on the rest drawing and deformed through every rendered pose.
        a,b=.57,1.43
        f=np.clip((along-a)/(b-a),0,1)[...,None]
        p0=shoulder+a*upper
        p1=elbow+(b-1)*lower
        path=(1-f)**2*p0+2*f*(1-f)*elbow+f**2*p1
        tangent=(1-f)*(elbow-p0)+f*(p1-elbow)
        path=np.where((along<a)[...,None],shoulder+along[...,None]*upper,path)
        path=np.where((along>b)[...,None],elbow+(along[...,None]-1)*lower,path)
        tangent=np.where((along<a)[...,None],upper,tangent)
        tangent=np.where((along>b)[...,None],lower,tangent)
        normal=tangent[...,::-1]*np.array([-1,1])
        normal/=np.maximum(np.linalg.norm(normal,axis=-1,keepdims=True),1e-6)
        return path+normal*across[...,None]

    @staticmethod
    def transform(grid,origin,old_axis,target,new_axis,length=1,width=1):
        dx,dy=grid[0]-origin[0],grid[1]-origin[1]
        along=(dx*old_axis[0]+dy*old_axis[1])*length
        across=(-dx*old_axis[1]+dy*old_axis[0])*width
        return np.stack((target[0]+along*new_axis[0]-across*new_axis[1],
                         target[1]+along*new_axis[1]+across*new_axis[0]),axis=-1)

    def flex_fingers(self,grid,amount):
        move=np.zeros_like(grid,dtype=np.float64)
        weights=np.zeros(grid.shape[1:],dtype=np.float64)
        for index,(base,vector,width) in enumerate(self.digits):
            offset=grid-base[:,None,None]
            u=np.clip(np.sum(offset*vector[:,None,None],axis=0)/np.dot(vector,vector),0,1.04)
            distance=np.linalg.norm(offset-vector[:,None,None]*u,axis=0)
            weight=np.clip(1-(distance/width)**2,0,1)**2
            across=np.array([-vector[1],vector[0]])/np.linalg.norm(vector)
            inward=np.clip(np.dot(self.peak_palm-base,across)*self.draw_together,-8,8)
            # Bend the distal section. Keep the knuckle and wrist in place.
            u=np.clip((u-.12)/.88,0,1)
            curl=(-self.shorten*vector+inward*across)[:,None,None]*u**self.flex_profile
            move+=curl*weight*(self.thumb_flex if index==self.thumb_index else 1)
            weights+=weight
        return grid+amount*move/np.maximum(weights,1)

    @staticmethod
    def shape_fingertips(grid,wrist,axis,scale):
        along=np.sum((grid-wrist[:,None,None])*axis[:,None,None],axis=0)
        # Keep the wrist and palm widths unchanged near the sleeve opening.
        change=np.maximum(0,along-12)*(scale-1)
        return grid+axis[:,None,None]*change

    def pose(self,part,grid,value):
        points=np.asarray([np.interp(value,self.keys,values)
                           for values in self.points.reshape(len(self.keys),-1).T]).reshape(3,2)
        if part=="Sleeve":
            return self.sleeve_surface(grid,points)
        angle=np.interp(value,self.keys,self.angles)
        axis=np.array([np.cos(angle),np.sin(angle)])
        if self.has_grip:
            lift,grip=self.keys[3:5]
            end=self.keys[-1]
        if part=="ClosedHand":
            length=np.interp(value,[lift,lift+1.8,grip-.25,grip+1.9,grip+3.5,end],
                             [1.10,1.22,1,1,1.12,1.12])
            shaped=self.shape_fingertips(grid,self.grip_wrist,self.grip_axis,length)
            return self.transform(shaped,self.grip_wrist,self.grip_axis,points[2],axis)
        if part=="RestHand":
            length=np.interp(value,[grip+1.8,grip+2.7,grip+3.4,end-.55],[.71,.73,.86,1])
            shaped=self.shape_fingertips(grid,self.rest_wrist,self.rest_axis,length)
            return self.transform(shaped,self.rest_wrist,self.rest_axis,points[2],axis)
        if part.endswith("Clip"):
            # Slow the shared edges where there is painted hand on both
            # sides. Move quickly only beyond the fingers and cuff.
            grip_edge=np.interp(value,[lift+.55,lift+.75,lift+1,lift+1.25,
                                      lift+1.50,lift+1.75,lift+2.08,
                                      lift+2.45,lift+3.10,grip-.95,grip-.55,grip-.15],
                                [110,100,82,80,67,53.3,53,49,34,18,0,-37])
            rest_edge=np.interp(value,[grip+2.15,grip+2.55,grip+3.05,grip+3.60,
                                      grip+4.15,grip+4.70,grip+5.15,grip+5.55,grip+5.90,end],
                                [-58,-27,-7,10,26,41,58,77,98,143])
            across=(grid[1]/16-.5)*160
            # Angle the shared boundary as the hand turns into the grip
            # so the fingertip silhouettes enter the grip on different frames.
            stagger=np.interp(value,[lift+.55,lift+.75,lift+1,lift+1.25,lift+1.50,
                                     lift+1.75,lift+2.08,
                                     lift+3.10,grip-.75,grip-.15],
                              [0,.09,1.12,.96,.83,.59,.63,.42,.42,0])
            # Hold the open outline at the center of the hand as the
            # outside fingers start to fold. Blend back before the grip.
            center_hold=np.interp(value,[lift+.75,lift+1,lift+1.25],[0,22,0])
            grip_edge=grip_edge+center_hold*np.clip(1-np.abs(across)/40,0,1)
            grip_edge=grip_edge+stagger*np.clip(across,-36,36)
            rest_edge=np.maximum(grip_edge,rest_edge)
            lo,hi={"OpenClip":(-58,grip_edge),"ClosedClip":(rest_edge,145),
                   "RestClip":(grip_edge,rest_edge)}[part]
            along=lo+(hi-lo)*grid[0]/16
            # Neighboring masks share moving edges. Each piece of the hand
            # is painted once through the closing and release.
            return points[2]+np.stack((along*axis[0]-across*axis[1],
                                       along*axis[1]+across*axis[0]),axis=-1)
        if part=="Hand":
            width=np.interp(value,self.keys,[.81,.84,.93,1,.85,.81])
            length=np.interp(value,self.keys,self.hand_lengths)/self.hand_lengths[3]
            bend=np.interp(value,self.keys,self.curl)
            if self.has_grip and value>lift:
                bend=np.interp(value,[lift,lift+.60,lift+1.40,lift+2.35,grip],
                               [0,.26,.60,.80,self.curl[4]])
                scale=np.interp(value,[lift,lift+.65,lift+2.15,grip],[1,.97,.84,.84])
                grid=self.shape_fingertips(grid,self.peak,self.peak_axis,scale)
            flex=self.flex_fingers(grid,bend)
            return self.transform(flex,self.peak,self.peak_axis,points[2],axis,
                                  length=np.clip(length,.77,1.12),width=width)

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

BOW_HANDS={
    "neutral":(
        [(162,472),(240,472),(229,527),(209,543),(201,564),(201,586),(187,617),(167,615),(159,583)],
        [(529,472),(605,472),(614,579),(602,618),(580,620),(568,599),(551,555),(536,533)]),
    "bow-01":(
        [(258,467),(333,467),(340,555),(339,598),(329,637),(320,640),(304,625),(289,598),(280,565),(263,516)],
        [(429,467),(512,467),(512,518),(489,558),(482,600),(457,639),(435,639),(427,624),(425,591),(436,548)]),
    "bow-02":(
        [(254,467),(338,467),(339,549),(337,582),(347,637),(345,662),(333,664),(314,644),(298,605),(287,568),(265,530)],
        [(426,467),(504,467),(503,532),(477,566),(472,602),(454,646),(437,664),(422,663),(411,645),(412,609),(424,569)]),
    "bow-03":(
        [(260,467),(344,467),(365,562),(367,598),(380,640),(379,678),(367,682),(350,667),(328,632),(317,592),(303,556),(278,529)],
        [(428,467),(513,467),(501,529),(480,553),(466,590),(461,630),(437,672),(417,682),(404,676),(397,654),(400,618),(414,573)]),
    "bow-04":(
        [(250,467),(329,467),(345,536),(344,567),(353,598),(360,645),(354,667),(338,665),(317,642),(300,608),(293,569),(275,531)],
        [(426,467),(501,467),(498,529),(477,559),(469,593),(458,626),(443,650),(430,666),(416,662),(407,645),(410,602),(424,565)]),
}


class BowLower:
    """Composite distinct foreground hands, skirt and planted legs."""

    def __init__(self,guide,drawings,marks):
        self.guide=guide
        self.x,self.y=guide.x,guide.y
        self.marks=marks
        self.hands={}
        hand_colors={}
        for name,drawing in drawings.items():
            mask=np.zeros(self.x.shape,dtype=np.uint8)
            for polygon in BOW_HANDS[name]:
                cv2.fillPoly(mask,[np.asarray(polygon,dtype=np.int32)],255,lineType=cv2.LINE_AA)
            alpha=drawing[:,:,3]
            color=np.divide(drawing[:,:,:3],alpha[...,None],out=np.zeros_like(drawing[:,:,:3]),
                            where=alpha[...,None]>.04)
            r,g,b=color.transpose(2,0,1)
            skin=(r>.55)&(r-g>.049)&(g-b>.016)
            cuff=(r>.44)&(g>.41)&(b>.48)&(r-g<.13)&(b-r<.23)
            solid=np.uint8((skin|cuff)&(mask>128)&(alpha>.50))
            solid=cv2.morphologyEx(solid,cv2.MORPH_OPEN,np.ones((3,3),np.uint8))
            solid=cv2.morphologyEx(solid,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
            contours,_=cv2.findContours(solid,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
            shapes=np.zeros_like(solid)
            cv2.drawContours(shapes,[c for c in contours if cv2.contourArea(c)>35],-1,1,cv2.FILLED)
            # Allow the ink just outside the opaque cuff or hand, without
            # carrying any of the original navy skirt around either wrist.
            edge=cv2.dilate(shapes,np.ones((3,3),np.uint8))
            navy=(b-r>.026)&(b-g>.017)&(r<.44)
            matte=(mask.astype(np.float32)/255)*edge*(1-np.uint8(navy&~shapes.astype(bool)))
            matte=cv2.GaussianBlur(matte,(3,3),.55)
            hand_colors[name]=(r>.68)&(r-g>.085)&(g-b>.029)&(alpha>.98)&(matte>.9)
            self.hands[name]=drawing*matte[...,None]
        reference_skin=np.median(self.hands["neutral"][hand_colors["neutral"],:3],axis=0)
        for name,hand in self.hands.items():
            skin=hand_colors[name]
            offset=np.clip(reference_skin-np.median(hand[skin,:3],axis=0),-.04,.04)
            weight=cv2.GaussianBlur(skin.astype(np.float32),(9,9),2)
            hand[:,:,:3]=np.clip(hand[:,:,:3]+offset*weight[...,None],0,hand[:,:,3:4])

        neutral=drawings["neutral"]
        r,g,b=neutral[:,:,:3].transpose(2,0,1)
        navy=(b-r>.018)&(b-g>.009)&(r<.35)&(neutral[:,:,3]>.55)&(self.y>=492)&(self.y<650)
        hem=np.where(navy,self.y,0).max(axis=0)
        skirt=(self.x>=247)&(self.x<=522)&(self.y>=487)&(self.y<=hem[None,:]+1)
        self.skirt=neutral*skirt[...,None]
        self.hem=np.maximum(hem,595).astype(np.float32)[None,:]
        # Extend the registered thigh paint under the lifted skirt hem.
        thigh_y=np.maximum(self.y,646+(self.y-646)*.12)
        legs=guide.warp(neutral,self.x,thigh_y)
        self.legs=legs*((self.y>=562)&(self.x>266)&(self.x<502))[...,None]
        self.rest=neutral

    def stitch(self,upper,start,end,t):
        guide=self.guide
        left,right=self.marks[start],self.marks[end]
        waist=left["waist"]*(1-t)+right["waist"]*t
        bow=(start!="neutral")*(1-t)+(end!="neutral")*t
        skirt_x=384+(self.x-waist[0])/(1-.065*bow)
        hem=np.interp(skirt_x,np.arange(guide.w),self.hem[0]).astype(np.float32)
        # The waistband follows the bow. Each column keeps its original
        # hem height, so bending at the waist cannot pull the skirt upward.
        skirt_y=487.5+(self.y-waist[1])*(hem-487.5)/(hem-waist[1])
        skirt=guide.warp(self.skirt,skirt_x,skirt_y)
        fade=np.clip((1006-self.y)/176,0,1)
        side=np.clip((self.x-374)/20,0,1)
        knees=[]
        for name in ("knee_R","knee_L"):
            target=left[name]*(1-t)+right[name]*t
            knees.append(np.clip(target-self.marks["neutral"][name],[-7,-5],[7,5]))
        dx=(knees[0][0]*(1-side)+knees[1][0]*side)*fade
        dy=(knees[0][1]*(1-side)+knees[1][1]*side)*fade
        legs=guide.warp(self.legs,self.x-dx,self.y-dy)
        lower=over(legs,skirt)

        # Carry one hand drawing to the common wrist position so its color
        # follows the hand, independent of what passes underneath.
        field,_,_=guide.fields(left,right,t)
        donor,amount=(start,-t) if t<.5 else (end,1-t)
        hands=guide.warp(self.hands[donor],self.x+field[:,:,0]*amount,
                         self.y+field[:,:,1]*amount)
        lower=over(lower,hands)
        alpha=upper[:,:,3]
        color=np.divide(upper[:,:,:3],alpha[...,None],out=np.zeros_like(upper[:,:,:3]),
                        where=alpha[...,None]>.04)
        r,g,b=color.transpose(2,0,1)
        # The upper original still includes the high outer pleats behind the
        # forearms. From here down the separate skirt owns those pixels.
        sides=(self.y>waist[1]-64)&(self.y<waist[1]+28)&(np.abs(self.x-waist[0])>80)
        old_skirt=sides&(r<.45)&(b-r>.018)&(b-g>.012)&(alpha>.10)
        fringe=cv2.dilate(np.uint8(old_skirt),np.ones((5,5),np.uint8))>0
        upper=upper*(~(sides&fringe&(r<.56)))[...,None]
        mix=np.clip((self.y-(waist[1]+1))/27,0,1)[...,None]
        mix=mix*mix*(3-2*mix)
        result=upper*(1-mix)+lower*mix
        # A faded pleat edge can detach only after the waistband layers are
        # composed. Clean it on the result, above the painted palms.
        n,labels,stats,_=cv2.connectedComponentsWithStats(np.uint8(result[:,:,3]>.047),8)
        specks=[i for i in range(1,n) if stats[i,cv2.CC_STAT_AREA]<240]
        if specks:
            tiny=cv2.dilate(np.uint8(np.isin(labels,specks)),np.ones((5,5),np.uint8))>0
            result=result*(~(sides&tiny))[...,None]
        result[1006:]=self.rest[1006:]
        return result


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

    def pose_grid(self,coords,start,end):
        field,_,_=self.fields(start,end,0)
        x,y=coords[0].astype(np.float32),coords[1].astype(np.float32)
        offset=cv2.remap(field,x,y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        # The skirt follows the waist laterally. Grade out the vertical
        # displacement above the side hems and restore it below the skirt.
        hem_hold=np.minimum(np.clip((y-548)/49,0,1),np.clip((733-y)/70,0,1))
        offset[:,:,1]*=1-hem_hold*hem_hold*(3-2*hem_hold)
        return np.moveaxis(coords,0,-1)+offset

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
