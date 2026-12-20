from pathlib import Path
import csv, numpy as np
from PIL import Image, ImageDraw, ImageFont
folder=Path(__file__).resolve().parent
__file__=str(folder.parent/'compare.py')
exec(Path(__file__).read_text(encoding='utf8').split('def write(')[0])
def read(n):return list(csv.reader((folder/(n+'.csv')).read_text(encoding='utf-8-sig').splitlines()))[1:]
hand=read('fingers')
ph=read('segments')
prev=read('../curl-fit/segments')
prevhand=read('../curl-fit/fingers')
x=np.array([r[6:9]for r in read('motion')],float).reshape(567,2,5,3)
old=np.array([r[6:9]for r in read('../curl-fit/motion')],float).reshape(x.shape)
page=Image.new('RGB',(1200,820),'#edf2f7')
draw=ImageDraw.Draw(page)
def label(a,b,t,size=20,color='#193350'):
 draw.text((a,b),t,fill=color,font=ImageFont.truetype('meiryo.ttc',size),anchor='lm')
label(20,30,'瀬尾凪    /    フェーズ3 v1     指節のひねりと前腕の奥行き',26)
label(20,68,'灰  前回の5指の骨格      青緑  今回の骨格      橙の輪  原画の目視点      紫  袖の折れ目',18)
for i,(f,a,b,title) in enumerate([(54,45,244,'手振り 1.300 秒'),(119,80,405,'説明 0.467 秒'),(240,181,334,'お礼 1.400 秒'),(51,45,324,'手振り 1.200 秒'),(122,86,382,'説明 0.567 秒'),(240,190,455,'お礼 1.400 秒')]):
 u=14+395*(i%3);y=120+356*(i//3)
 rf=54 if f==53 else f
 im=Image.fromarray(norm(refs[rf][0][1],phase(rf))[b:b+135,a:a+170,::-1]).resize((374,297),Image.Resampling.LANCZOS)
 page.paste(im,(u,y))
 label(u,y-18,title+('  原画 F54' if f==53 else '   F'+str(f)))
 def xy(pt):return tuple((np.array(pt[:2],float)-[a,b])*2.2+[u,y])
 def circle(pt,c,r=6):
  h,k=xy(pt);draw.ellipse((h-r,k-r,h+r,k+r),outline=c,width=2)
 if i==2:
  r=next(r for r in read('bow-center')if r[0]=='240')
  circle(r[5:7],'#8232aa',10);circle(r[7:9],'#e06b13',9)
  for val,c in [(old,'#798696'),(x,'#008277')]:
   e=val[f,0,1]
   draw.line([xy(e+.4*(v-e))for v in val[f,0,:3]],fill=c,width=3)
   circle(e,c,4)
  continue
 for r in prevhand[f*10:f*10+5]:
  draw.line([xy(old[f,0,2]),xy(r[5:7])]+[xy(w[7:9])for w in prev[f*28:f*28+14] if w[4]==r[4]],fill='#858d98',width=5)
 for r in hand[f*10:f*10+5]:
  draw.line([xy(x[f,0,2]),xy(r[5:7])]+[xy(w[7:9])for w in ph[f*28:f*28+14] if w[4]==r[4]],fill='#007876',width=3)
  circle(r[8:10],'#007876',3)
  if r[-1]:circle(r[-4:-2],'#da6019')
page.save(folder/'hands.png')

page=Image.new('RGB',(1000,640),'#edf2f7')
draw=ImageDraw.Draw(page)
label(20,32,'お礼  1.400 秒     /     正面原画から生成した左右斜めの補助絵',25)
label(20,69,'橙の輪  補助絵の目視点      灰  前回      青緑  調整後     （肩を重ねて比較）',18)
aux=Image.open(folder/'../phalanges/oblique.png').convert('RGB')
for s,(a,c) in enumerate([(165,350),(936,1186)]):
 u=20+490*s;y=100;b=212
 page.paste(aux.crop((a,b,a+470,b+472)),(u,y))
 sel=read('oblique')[s*2:s*2+2]
 for j,color in [(4,'#798696'),(6,'#007876')]:
  points=[(c-a+u,289-b+y)]+[(float(r[j])-a+u,float(r[j+1])-b+y) for r in sel]
  draw.line(points,fill=color,width=4)
  for h,k in points:draw.ellipse((h-4,k-4,h+4,k+4),fill=color)
 for r in sel:
  h,k=float(r[2])-a+u,float(r[3])-b+y
  draw.ellipse((h-9,k-9,h+9,k+9),outline='#da6019',width=3)
 label(u,600,('本人右腕','本人左腕')[s]+'    手首の差   %.1f → %.1f px相当'%(float(sel[1][8]),float(sel[1][9])),18)
page.save(folder/'bow.png')
# Angle and frame-to-frame changes. Solid lines are fitted, dots are the art guide times.
t=read('finger-roll')
page=Image.new('RGB',(1240,765),'#f4f7fa')
draw=ImageDraw.Draw(page)
label(30,38,'瀬尾凪    /    右手の各指の第1節の回転',26)
colors=['#a03a6b','#147670','#3465af','#ba590b','#6948bf']
zz=np.array([w[8] for w in t],float).reshape(567,2,14)[:,0,[0,2,5,8,11]]
for j,title in enumerate(['親指','人差し指','中指','薬指','小指']):
 label(603+j*133,38,title,19,colors[j])
for i,(lo,hi,name) in enumerate([(15,96,'手振り'),(105,189,'説明'),(198,278,'お礼')]):
 y=135+210*i
 label(26,y-43,name,21)
 def xx(f):return 156+1030*(f-lo)/(hi-lo)
 for v0 in [-10,0,10,20]:
  h=y+56-v0*3.3
  draw.line([(145,h),(1190,h)],fill='#9eb0c0' if v0==0 else '#dbe3e8',width=2)
  label(85,h,str(v0)+'°',15)
 for f in range(lo,hi+1,15):
  label(xx(f)-12,y+134,'%.1fs'%((f-lo)/30),14)
 for j in [2,1,3,4,0]:
  pts=[(xx(f),y+56-zz[f,j]*3.3)for f in range(lo,hi+1)]
  draw.line(pts,fill=colors[j],width=3)
  for f in range(lo,hi+1):
   if hand[10*f+j][-1]:
    u,k=pts[f-lo];draw.ellipse((u-4,k-4,u+4,k+4),fill=colors[j])
label(30,736,'根元から数えて第1節。点は指先を読めた時刻。角度は掌を基準にした推定値で、指先から直接測った値ではありません。',17)
page.save(folder/'roll.png')
page=Image.new('RGB',(1130,725),'#f4f7fa')
draw=ImageDraw.Draw(page)
label(30,32,'右手   /   手振りと説明での指節ごとの相対回転',25)
for h,title in enumerate(['付け根側','第2節','第3節']):
 label(743+117*h,32,title,18,colors[h])
val=np.array([r[8] for r in t],float).reshape(567,2,14)
for col,(lo,hi,title) in enumerate([(15,96,'手振り'),(105,189,'説明')]):
 x=114+col*511
 label(x,80,title,20)
 for j,(name,start,ampl) in enumerate(zip(['親指','人差し指','中指','薬指','小指'],[0,2,5,8,11],[21,8,4,6,10])):
  y=150+105*j
  if col==0:label(12,y,name,17)
  for sign in (1,0,-1):
   hgt=y-38*sign
   draw.line([(x+32,hgt),(x+478,hgt)],fill='#afc1d0' if sign==0 else '#dce4eb',width=1)
   label(x-13,hgt,str(ampl*sign)+'°',13)
  for h in range(2 if j==0 else 3):
   pts=[(x+32+446*(f-lo)/(hi-lo),y-38*val[f,0,h+start]/ampl) for f in range(lo,hi+1)]
   draw.line(pts,fill=colors[h],width=2)
 for f in range(lo,hi+1,15):label(x+24+446*(f-lo)/(hi-lo),637,'%.1f'%(float(f-lo)/30),14)
label(26,687,'横軸は動作内の秒数。縦軸の範囲は指ごとに異なります。掌と親の節から受け継いだ向きに対する回転の推定です。',16)
page.save(folder/'joints.png')
page=Image.new('RGB',(1240,1135),'#f4f7fa')
draw=ImageDraw.Draw(page)
label(20,34,'本人右手    /    指の表裏と原画の照合',26)
label(20,77,'＋は爪側が手前、−は指腹側が手前。数値は末節の面の向きの奥行き成分で、角度ではありません。',18)
rows=read('surface')
for i,f in enumerate([39,49,51,54,56,59,62,73,119,122,125,130]):
 sel=[r for r in rows if int(r[0])==f]
 u=20+302*(i%4); y=131+330*(i//4)
 label(u,y,'F%d    %s    %s'%(f,sel[0][6],sel[0][7]),17)
 cx,cy=np.array(hand[10*f+2][5:7],float)
 a=max(0,int(cx)-61);b=int(cy)-48 if f in (119,122,39,49,51) else int(cy)-58
 im=Image.fromarray(norm(refs[f][0][1],phase(f))[b:b+110,a:a+122,::-1]).resize((280,252),Image.Resampling.LANCZOS)
 page.paste(im,(u,y+22))
 r=min(sel,key=lambda t:float(t[8])*(1 if t[6]=='爪' else -1))
 label(u,y+296,'%s   %+.2f → %+.2f'%(r[4],float(r[8]),float(r[10])),17,'#146965')
label(20,1110,'各コマの表示値は、前回の向きと原画の手掛かりの一致が最も弱かった指。重なって読めない指は除外。',17)
page.save(folder/'surface.png')
page=Image.new('RGB',(1210,660),'#f4f7fa')
draw=ImageDraw.Draw(page)
label(32,36,'爪側の向き    /    左右の手を別方向から照合',26)
label(32,82,'補助絵で爪側が見える指のうち、ボーンでも爪側が手前を向く本数。灰は前回、青緑は今回。',18)
aux=Image.open(folder/'../phalanges/oblique.png').convert('RGB')
for i,(name,cx,cy,kind) in enumerate([('right',477,803,'待機側面'),('left',497,806,'待機側面'),('front-right',368,808,'待機斜め'),('front-left',609,811,'待機斜め'),('',352,615,'お礼斜め'),('',1183,615,'お礼斜め')]):
 u=22+i*196
 rows=[r for r in read('nails') if r[4]==kind and r[3]=='RL'[i%2]]
 label(u+10,133,kind+'   本人'+'右左'[i%2],17)
 img=Image.open(folder.parent/'idle-8views'/(name+'.png')) if name else aux
 crop=img.crop((cx-52,cy-20,cx+52,cy+150)).resize((185,302),Image.Resampling.LANCZOS)
 if name:page.paste(crop,(u,168),crop)
 else:page.paste(crop,(u,168))
 for j,c in enumerate(['#677586','#007970']):
  label(u+12,505+j*42,('前回','今回')[j]+'    %d / %d'%(sum(int(r[-2+j])for r in rows),len(rows)),20,c)
label(32,610,'待機は左右の真横と斜め前、お礼は1.400秒の斜め前。生成した補助絵のため、回転角の実測には使えません。',17)
page.save(folder/'nails.png')


# Original hand on a near-neutral background. Measure only the exposed distal area.
import cv2 as cv
edgeRows=[['F','指','前の輪郭外距離','後の輪郭外距離','前の輪郭外点数','後の輪郭外点数']]
for f,left,top,right,bottom in [(51,70,354,154,443),(54,50,266,140,357)]:
 crop=norm(refs[f][0][1],phase(f))[top:bottom,left:right].astype(float)
 fg=np.max(abs(crop-[242,242,242]),axis=2)>18
 outside=cv.distanceTransform((~fg).astype('uint8'),cv.DIST_L2,cv.DIST_MASK_PRECISE)
 for j in range(5):
  data=[]
  for rows,parts in [(prevhand,prev),(hand,ph)]:
   r0=rows[f*10+j]
   points=np.array([r0[5:7]]+[w[7:9]for w in parts[f*28:f*28+14] if w[4]==r0[4]],float)
   samples=np.vstack([np.linspace(a,b,16)for a,b in zip(points,points[1:])])
   u,v=(np.rint(samples).astype(int)-[left,top]).T
   ok=(u>0)&(u<right-left-1)&(v>0)&(v<bottom-top-1)
   ds=outside[v[ok],u[ok]]
   data.append((round(float(ds.max()),2),int(sum(ds>1))))
  edgeRows.append([f,r0[4],*data[0][:1],*data[1][:1],data[0][1],data[1][1]])
with (folder/'outline.csv').open('w',encoding='utf-8-sig',newline='') as fp:csv.writer(fp,lineterminator='\n').writerows(edgeRows)

# Plot forearm vectors after aligning at the elbow.
page=Image.new('RGB',(1160,622),'#f2f6fa')
draw=ImageDraw.Draw(page)
label(28,36,'お礼  1.400 秒    /    肘から手首までの向きと長さ',26)
label(28,80,'正面の肘中心を推定し、斜め45°で照合。手首の印が終点。単位は正面の原画換算 px。',17)
for j0,(text0,c) in enumerate([('正面原画／斜め補助絵','#b05d20'),('今回の3Dボーン','#00786f')]):
 x0=30+300*j0
 draw.line((x0,120,x0+35,120),fill=c,width=5)
 label(x0+46,120,text0,17,c)
for n in range(4):
 k=n//2
 side0='RL'[k]
 data=next(w for w in read('depth') if w[:3]==[side0,'肘中心推定','45'])
 xx=20+284*n
 draw.rounded_rectangle((xx,151,xx+270,516),8,fill='white')
 label(xx+15,177,['本人右','本人左'][k]+'   '+['正面','斜め45°'][n%2],18)
 orig=np.array(data[3+2*(n%2):5+2*(n%2)],float)
 coords=np.array([w[6:9] for w in read('motion')],float).reshape(567,2,5,3)
 dx,dy,dz=coords[240,k,2]-coords[240,k,1]
 model=np.array([(dx+dz*(1-2*k))/np.sqrt(2) if n%2 else dx,dy])
 center=np.array([xx+91+88*k,217])
 for dy0 in range(0,126,25):
  yy=217+dy0*1.8
  draw.line((xx+12,yy,xx+258,yy),fill='#e5edf4')
 for vec,c0,radius in [(orig,'#b05d20',8),(model,'#00786f',4)]:
  p1=center+vec*1.8
  draw.line([tuple(center),tuple(p1)],fill=c0,width=3)
  draw.ellipse((*tuple(p1-radius),*tuple(p1+radius)),outline=c0,width=3)
 draw.ellipse((*tuple(center-5),*tuple(center+5)),fill='#183453')
 label(xx+14,488,'手首の差   %.2f px'%np.linalg.norm(model-orig),17)
label(28,550,'肘を重ねた比較。肩を重ねた比較とは基準点が異なります。',18)
label(28,587,'前腕の縦の長さは正面約98 px、斜め約125 px。水平回転だけではこの差を説明できません。',18)
page.save(folder/'depth.png')

# New supporting views generated from the existing projected skeleton.
# Annotated on the 1568 x 1003 guide; estimates, not independent observations.
newguide=Image.open(folder/'../curl-fit/bow-guide.png').convert('RGB')
assert newguide.size==(1568,1003)
anchor=np.array([[[357,330],[343,538],[434,707],[479,837]],
                 [[1211,330],[1215,539],[1115,707],[1063,837]]],float)
rows=[['本人側','関節','絵X','絵Y','ボーンX','ボーンY','差px相当','前版ボーンの差px相当','上腕高換算率']]
page=Image.new('RGB',(1160,775),'#eef3f8')
draw=ImageDraw.Draw(page)
label(25,37,'お礼  1.400 秒    /    前版の斜め補助原画と3Dボーン',26)
label(25,80,'橙の輪   補助原画の推定関節      青緑   今回の45°投影    灰   前回      肩で位置、上腕の縦成分で倍率を合わせた比較',17)
for k in range(2):
 guide=anchor[k]
 xx=24+k*573
 ox=[125,857][k]
 page.paste(newguide.crop((ox,244,ox+536,861)).resize((514,592),Image.Resampling.LANCZOS),(xx,111))
 def display(vec):return tuple(np.round((vec-[ox,244])*[514/536,592/617]+[xx,111]).astype(int))
 points3=coords[240,k,[0,1,2,4]]
 delta=points3-points3[0]
 factor=delta[1,1]/(guide[1,1]-guide[0,1])
 projected=guide[0]+np.stack([(delta[:,0]+(1-2*k)*delta[:,2])/np.sqrt(2),delta[:,1]],1)/factor
 oldpts=np.array([w[4:6] for w in read('../curl-fit/guide-fit')[k*4:k*4+4]],float)
 draw.line([display(pt) for pt in oldpts],fill='#727284',width=6)
 draw.line([display(pt) for pt in projected],fill='#00766e',width=3)
 for z,part in enumerate(['肩','肘','手首','中指']):
  for pt,color,rad in [(projected[z],'#00766e',4),(guide[z],'#b95410',8)]:
   h0,k0=display(pt)
   draw.ellipse((h0-rad,k0-rad,h0+rad,k0+rad),outline=color,width=3)
  prior=read('../curl-fit/guide-fit')[k*4+z][6]
  rows.append(['RL'[k],part,*np.round([*guide[z],*projected[z],np.linalg.norm(guide[z]-projected[z])*factor],4),prior,round(factor,5)])
 label(xx+6,734,['本人右腕','本人左腕'][k]+'    肘 %.1f px    手首 %.1f px    中指 %.1f px'%tuple(w[6] for w in rows[-3:]),18)
page.save(folder/'guide-fit.png')
with (folder/'guide-fit.csv').open('w',encoding='utf-8-sig',newline='') as fp:csv.writer(fp,lineterminator='\n').writerows(rows)
