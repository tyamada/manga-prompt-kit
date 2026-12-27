import numpy as np
def locate(rgb,a,drop):
 h,w=rgb.shape[:2];R,G,B=rgb.transpose(2,0,1)
 mask=G<.69
 rows=np.where(mask.sum(axis=1)>2)[0];t,b=rows[0],rows[-1]
 assert t>0 and b<h-1 and not mask[:,[0,-1]].any(),(t,b,h)
 sc=(b-t)/(930-drop);top=b-930*sc
 sock=np.where(mask[round(b-70*sc)])[0]
 cx=(sock[0]+sock[-1])/2+21.668*np.sin(np.radians(a))*sc
 side='.R' if a>0 else '.L'
 skin=(R>.72)&(R-G>.047)&(R-B>.09)
 y,x=np.where(skin);v=(y-t)/(b-t)
 # Read the lower face edge on the forward side of the face.
 face=(v>.065)&(v<.227)
 xx=x[face]; yy=y[face]
 edge=np.percentile(xx,95 if a>0 else 5)
 face=face&((edge-x)*np.sign(a)<(b-t)*(.04 if abs(a)==90 else .056))
 cy=max(y[face]);ch=np.median(x[face&(y>=cy-2)])
 hand=(v>.39)&(v<.535)
 if abs(a)==45:
  edge=np.percentile(x[hand],7 if a>0 else 93)
  hand&=((x-edge)*np.sign(a)<.042*(b-t))
 wy=min(y[hand]);wx=np.median(x[hand&(y<=wy+4)])
 # Visible lower leg silhouette midpoint at predicted knee height.
 row=round(b-302*sc)
 ix=np.where((R[row]>.55)&(R[row]-B[row]>.06))[0]
 assert len(ix)>0
 knee=((ix.min()+ix.max())/2-cx)/sc
 return cx,top,sc,{'kneeMid':[knee,628],'chin':[(ch-cx)/sc,(cy-top)/sc],'wrist'+side:[(wx-cx)/sc,(wy-top)/sc]}
