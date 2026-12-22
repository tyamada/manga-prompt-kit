from pathlib import Path
import json,hashlib,csv,math,bpy
import numpy as np
D=Path(__file__).resolve().parent
ledger=D/'../../../../docs/fullbody-phase3-bone-rebuild-v1-art.csv'
read=lambda p:list(csv.reader(p.open(encoding='utf-8-sig')))
catalog=read(ledger)
db={row[0]:row for row in catalog[1:]}
source=D/'../../skeleton/common-v6'
ref=json.loads((source/'skeleton.json').read_text(encoding='utf8'))['poses']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(file,rows):
 with (D/file).open('w',encoding='utf-8-sig',newline='') as h:csv.writer(h,lineterminator='\n').writerows(rows)
seq=[];manifest=[['id','motionFrame','motionSeconds','combinedFrame','combinedSeconds','oldVideoSeconds','angle','path','hash','cx','top','scale','crownDelta930','floorDelta930','elbow','wrist','middleTip','scope']]
audit=[['id','frame','seconds','elbowFit','wristFit','middleFit','maxTop930','maxFloor930','colorMatchedPoints','occludedArmPoints','review']]
hashes=set()
arm={}
for key,f,k,*v in read(D/'arm.csv')[1:]:arm.setdefault(key,{})[k]=list(map(float,v))
def image(p):
 im=bpy.data.images.load(str(p.resolve()),check_existing=False)
 w,h=im.size
 buf=np.empty(w*h*4,dtype='f')
 im.pixels.foreach_get(buf);bpy.data.images.remove(im)
 return buf.reshape(h,w,4)[::-1]
opaque=image(D/'../explain-v1/plate.png')[:,:,:3].min(axis=2)<.89
cuffs=read(D/'cuff.csv')[1:]
previous=read(D/'../explain-v2/views.csv')[1:]
checks=[['id','frame','angle','headV2','headV3','legsV2','legsV3','skirtV2','skirtV3']]
def sample(im,x,y,s,start,end):
 yy=np.rint(y+np.arange(start,end)*s).astype(int)
 xx=np.rint(x+np.arange(-135,135)*s).astype(int)
 a=im[yy[:,None],xx]
 return a[:,:,:3]*a[:,:,3:]+1-a[:,:,3:]
anchors={}
angles=[90,45,0,-45,-90]
for i,(row,fit) in enumerate(zip(read(D/'observations.csv')[1:],read(D/'fit.csv')[1:])):
 key,f=row[:2];f=int(f)
 assert key==fit[0] and f==int(fit[1])
 base=key in ('N0275','N0278')
 pose=ref[int(key=='N0275')]
 info=dict(id=key,f=f,art=[],arm=arm[key],fit=list(map(float,fit[-3:])),mouth=int(row[8]))
 topdiff=[];floordiff=[];vis=[]
 for ang,ix in zip(angles,[1,3,0,4,2]):
  v=pose['views'][ix]
  if base:path='../../skeleton/common-v6/'+v['src']
  elif ang==0:path='../../../../'+db[key][1]
  else:path='art/'+key+'-'+('right' if ang>0 else 'left')+str(abs(ang))+'.png'
  file=D/path
  hash0=sha(file)
  old=previous[len(manifest)-1]
  assert old[0]==key and int(old[6])==ang
  if not ang or base:assert old[8]==hash0
  if ang==0:assert hash0==db[key][4]
  if base:assert hash0==v['sha256']
  if not base and ang:
   assert hash0 not in hashes
   hashes.add(hash0)
  rgba=image(file)
  h,w=rgba.shape[:2]
  ink=(rgba[:,:,3]>.59)&(rgba[:,:,0]<.31)&(rgba[:,:,1]<.24)
  yy,xx=np.where(ink)
  head=yy.min();foot=yy.max()
  if base:cx,t,scale=v['cx'],v['top'],v['scale']
  elif ang==0:
   l=xx[yy>foot-32]
   cx=int((min(l)+max(l))/2)
   t=int(head);scale=float(foot-head)/930
  else:
   assert (w,h)==(960,1515)
   cx,t,scale=480,60,1.5
  if base and ang:
   anchors[ang,key]=[sample(rgba,cx,t,scale,l,h) for l,h in [(0,152),(611,931),(380,525)]]
  if not base and ang and f in [3,23,27,81]:
   other=image(D/'../explain-v2'/path)
   refid='N0278' if f in (3,81) else 'N0275'
   if (ang,refid) not in anchors:
    vv=ref[1]['views'][ix]
    refim=image(source/vv['src'])
    anchors[ang,refid]=[sample(refim,vv['cx'],vv['top'],vv['scale'],l,h) for l,h in [(0,152),(611,931),(380,525)]]
   checks.append([key,f,ang,*[round(float(np.mean(abs(sample(pic,cx,t,scale,l,h)-anchor)))*255,3) for (l,h),anchor in zip([(0,152),(611,931),(380,525)],anchors[ang,refid]) for pic in (other,rgba)]])
  topdiff.append(round((head-t)/scale,2));floordiff.append(round((foot-t)/scale-930,2))
  rad=math.radians(ang)
  points={};state=[]
  for k,(x,y,z) in arm[key].items():
   u=-x*math.cos(rad)+z*math.sin(rad)
   px=round(cx+u*scale);py=round(t+y*scale)
   assert 0<px<w and 0<py<h
   points[k]=[round(u,3),y]
   if k not in ('elbow','wrist','middleTip'):continue
   region=rgba[py-4:py+5,px-4:px+5]
   a,b,c,d=region.transpose(2,0,1)
   skin=(a>b*1.1)&(a>c*1.15)&(a>.36)&(d>.5)
   sleeve=(c>a)&(b>.24)&(d>.5)
   hit=(sleeve if k=='elbow' else skin).mean()>.15
   hidden=(ang<0 and not hit)
   if ang<0 and not base:
    ax,ay,by=(1150,43,815) if ang==-45 else (1618,41,810)
    hidden=bool(opaque[round(ay+y*(by-ay)/930),round(ax+u*(by-ay)/930)])
    if hidden:hit=False
   code='遮蔽候補' if hidden else '色域内' if hit else '要目視'
   state.append(code)
   if ang and not base:vis.append(code)
  info['art'].append(dict(path=path,w=w,h=h,cx=cx,t=t,s=scale,a=ang,p=points,status=state))
  manifest.append([key,f,round(f/30,3),105+f,round((105+f)/30,3),round((6+f)/30,3),ang,path,hash0,cx,t,round(scale,6),topdiff[-1],floordiff[-1],*state,'基準' if base else '原画' if ang==0 else '追加v3・推定'])
 info['note']='待機を共用' if key=='N0278' else 'v6基準・作画対象外' if base else '中指先の差が大きい' if info['fit'][2]>10 else '手の長さ・傾きに差' if info['fit'][2]>6 else '肘位置を要確認' if info['fit'][0]>6 else '同時刻の別原画あり' if f in [23,36] else '右眼の閉眼' if f==75 else '投影と照合'
 info['cuff']=float(cuffs[i][5])
 if f in (11,14,17,60,63,66):info['note']='袖口と手首中心を別に推定' if f!=14 else '袖口から手首中心の推定量が大きい。指先の差も残る'
 if f==63:info['note']='鎖骨・肩・肘・手首の連鎖を再推定'
 seq.append(info)
 audit.append([key,f,round(f/30,3),*fit[-3:],max(map(abs,topdiff)),max(map(abs,floordiff)),vis.count('色域内'),vis.count('遮蔽候補'),info['note']])
assert len(hashes)==124==len(list((D/'art').glob('*.png')))
write('anchors.csv',checks);write('views.csv',manifest);write('audit.csv',audit)
(D/'sequence.json').write_text(json.dumps(seq,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
print('checked',len(seq),len(hashes))

template=(D/'viewer.tpl').read_text(encoding='utf-8-sig')
(D/'index.html').write_text(template.replace('/*DATA*/',(D/'sequence.json').read_text(encoding='utf-8').strip()),encoding='utf8')
