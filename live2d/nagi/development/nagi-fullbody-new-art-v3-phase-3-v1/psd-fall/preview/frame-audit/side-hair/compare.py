from study import *
import subprocess as sp
w,old,ff=map(Path,sys.argv[1:4])
base=out.parents[2]/'psd-strands/preview'
def centers(folder):
 ans=collections.defaultdict(list)
 for line in (folder/'centres.txt').read_text().splitlines():
    if line.startswith('center,'):
        _,n,x,y,o=line.split(',')
        ans[n].append(float(y))
 return ans
a,b=centers(old),centers(w)
top=list(csv.reader((base/'frame-audit/side-hair/frames.csv').open(encoding='utf-8-sig')))[1:]
raw=np.memmap(w/'raw.bin',mode='r',dtype='uint8',shape=(97,4*640*1024))
cap=cv.VideoCapture(str(base/'psd.mp4'))
for i in range(398):assert cap.grab()
oldframes={i:cap.read()[1][80:,:640] for i in frames}
cap.release()
rows=[['F','通し秒','原画F','頭頂前','頭頂後','虹彩L高差','虹彩R高差','上唇高差']+[key+v for key in ['短い横髪周辺RGB差','長い横髪周辺RGB差','長い束の中心X誤差','幅誤差','上部角度差','下部角度差','顔RGB差']for v in ['前','後']]]
def score(im,artwork):
    diff=cv.absdiff(im,artwork)
    delta=np.abs([np.subtract(params(track(im,s)),params(track(artwork,s)))for s in (0,1)])
    return [np.mean([diff[137:196,x:x+70]for x in (246,327)]),np.mean([diff[210:354,x:x+37]for x in (260,350)]),delta[:,:10:2].mean(),delta[:,1:10:2].mean(),*delta[:,10:].mean(0),diff[98:207,244:416].mean()]
font=ImageFont.truetype('meiryo.ttc',19)
enc=sp.Popen([ff,'-v','error','-y','-f','rawvideo','-s','1600x612','-r','30','-pix_fmt','rgb24','-i','-','-an','-c:v','libx264','-crf','14','-pix_fmt','yuv420p','-movflags','+faststart',str(dst/'turn.mp4')],stdin=sp.PIPE)
for i,im in frames.items():
    js=target(i)[1]
    artlist=[(j,source(p))for j in js for _,p in refs[j]]
    scores=np.mean([[score(pic,artwork)for pic in (oldframes[i],im)]for _,artwork in artlist],axis=0)
    mask=raw[i-398,640*1024*3:].reshape(1024,640)[:141,230:416]>64
    rows.append([i,'%.3f'%(i/30),'/'.join(map(str,js)),int(top[i-398][4]),np.flatnonzero(mask.any(1))[0],*[round(b[n][i-398]-a[n][i-398],6)for n in ['Iris_L','Iris_R','Lip_Top']],*scores.T.ravel().round(4)])
    board=Image.new('RGB',(1600,612),'#192235')
    pen=ImageDraw.Draw(board)
    for k,(label,pic) in enumerate([(f'原画 F{artlist[0][0]}',artlist[0][1]),('修正前',oldframes[i]),('横髪垂下版',im),(f'原画 F{artlist[-1][0]}',artlist[-1][1])]):
        pen.text((k*400+11,8),f'{label}    F{i}  {i/30:.3f}秒' if k==2 else label,font=font,fill='#8cf4df' if k==2 else 'white')
        board.paste(Image.fromarray(pic[80:365,222:422,::-1]).resize((400,570)),(k*400,42))
    if i in (421,448,468):board.save(dst/f'f{i}.png')
    enc.stdin.write(board.tobytes())
enc.stdin.close()
assert enc.wait()==0
save('frames.csv',rows)
arr=np.array([r[3:] for r in rows[1:]],float)
print('height',np.max(abs(arr[:,0]-arr[:,1])),abs(arr[:,2:5]).max(0))
print('means',arr[:,5:].mean(0).reshape(-1,2).round(3))
print('improved',(arr[:,5::2]>arr[:,6::2]).sum(0))
print('rest', (base/'rest.png').read_bytes()==(out.parent/'rest.png').read_bytes())
steps=[['F','通し秒','短い束の周辺・前版','短い束の周辺・今回','長い束の周辺・前版','長い束の周辺・今回']]
for i in range(399,495):
    photos=[cv.absdiff(p[i],p[i-1]) for p in [oldframes,frames]]
    steps.append([i,'%.3f'%(i/30),*[round(np.mean([pic[137:196,x:x+70] for x in (246,327)]),3) for pic in photos],*[round(np.mean([pic[210:354,x:x+37] for x in (260,350)]),3) for pic in photos]])
save('steps.csv',steps)
v=np.array(steps[1:],float)[:,2:]
print('step mean,peak,frame',v.mean(0),v.max(0),399+v.argmax(0))
# Fixed evaluation windows at the two deep poses. Compare against the same art.
detail=[['F','範囲','前版差','今回差','原画暗部','前版暗部','今回暗部']]
sheet3=Image.new('RGB',(1128,786),'#192235')
pen3=ImageDraw.Draw(sheet3)
for row,(i,x,branch,join) in enumerate([(421,309,(324,165,333,177),(333,172,360,200)),(468,270,(309,164,320,175),(276,170,307,200))]):
    images=[source(refs[i][0][1]),oldframes[i],frames[i]]
    for col,(title,pic) in enumerate(zip(['原画','前版','今回'],images)):
        pen3.text((col*376+6,row*393+3),f'{title}    {i/30:.3f}秒',font=font,fill='white')
        sheet3.paste(Image.fromarray(pic[131:202,x:x+74,::-1]).resize((370,355),Image.Resampling.NEAREST),(col*376,row*393+31))
    for title,(x0,y0,x1,y1) in [('頬側の枝先',branch),('顎と後ろ髪',join)]:
        pics=[pic[y0:y1,x0:x1]for pic in images]
        detail.append([i,title,*[round(cv.absdiff(pics[0],p).mean(),3)for p in pics[1:]],*[round(np.percentile(cv.cvtColor(p,cv.COLOR_BGR2GRAY),10),1)for p in pics]])
sheet3.save(dst/'edges.png')
save('edges.csv',detail)
def carry(root):
    import json
    curves=json.loads((root/'runtime/motions/Sequence.motion3.json').read_text())['Curves']
    return np.array(next(c['Segments'][1::3] for c in curves if c['Id']=='ParamLockCarry'))*5
before,after=carry(base.parent),carry(out.parents[1])
save('carry.csv',[['F','秒','前版補正px','今回補正px','前版変化px','今回変化px']]+[[i,'%.3f'%(i/30),*np.round([before[i],after[i],before[i]-before[i-1],after[i]-after[i-1]],5)]for i in frames])
board=Image.new('RGB',(5*252,4*202),'#192235')
pen=ImageDraw.Draw(board)
for row,(title,seq)in enumerate([('前版',oldframes),('今回',frames)]):
    for col,i in enumerate(range(444,449)):
        x,y=col*252,row*404
        pen.text((x+6,y+2),f'{title}  {i/30:.3f}秒',font=font,fill='white')
        board.paste(Image.fromarray(seq[i][190:364,260:384,::-1]).resize((248,348),Image.Resampling.NEAREST),(x,y+32))
board.save(dst/'carry.png')
