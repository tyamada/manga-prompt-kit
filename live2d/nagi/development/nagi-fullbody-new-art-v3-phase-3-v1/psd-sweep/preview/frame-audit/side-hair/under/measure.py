from pathlib import Path
import numpy as np,sys,csv,cv2 as cv
from PIL import Image,ImageDraw,ImageFont
dst=Path(__file__).resolve().parent
q=Path(sys.argv[1])
sys.path.insert(0,str(dst.parents[5]/'nagi-fullbody-new-art-v3-tracking-v179/preview/continuity-audit'))
from audit import refs,idle,target,art
new,prev=[np.memmap(q/f'{i}.bin',mode='r',dtype=np.uint8,shape=(97,320,240,12))for i in range(2)]
def norm(p):
 if p==idle:
    im=cv.imread(str(p),-1).astype(float)
    im=np.uint8(np.rint(im[:,:,:3]*im[:,:,3:]/255+np.array([248,245,244])*(1-im[:,:,3:]/255)))
 else:im=cv.warpAffine(art(p,4),np.float32([[16/15,0,-64/3],[0,16/15,0]]),(640,1024),borderValue=(248,245,244))
 return im[50:215,231:411,::-1]
def skin(im):
 r,g,b=im.astype(int).transpose(2,0,1)
 return (r>145)&(r-b>17)&(r-g>8)
def box(im,rect):
 x,y,x1,y1=rect
 return im[y-50:y1-50,x-231:x1-231]
zones=[(344,120,361,140),(280,120,297,140),(305,108,344,128),(300,115,330,140)]

def face(stack,i):return stack[i-398,:165,31:211,:3]
def write(name,rows):
 with (dst/name).open('w',encoding='utf-8-sig',newline='')as f:csv.writer(f,lineterminator='\n').writerows(rows)
cache={}
rows=[['F','通し秒','動作秒','原画F','原画','範囲','原画肌色','前肌色','後肌色','前不一致','後不一致']]
summary=[['F','通し秒','照合枚数','長い束マスク差','前肌色不一致','後肌色不一致','前RGB差','後RGB差','前コマからの変化旧','前コマからの変化新']]
def roi(p):return box(p,(278,96,366,146))
for i in range(398,495):
 p,r=face(prev,i),face(new,i)
 vals=[]
 for j in target(i)[1]:
    for label,path in refs[j]:
        if path not in cache:cache[path]=norm(path)
        ref=cache[path]
        masks=[skin(h)for h in (ref,p,r)]
        for k,z in enumerate(zones):
            u,v,w=[box(m,z) for m in masks]
            rows.append([i,round(i/30,3),round((i-398)/30,3),j,label,['画面右耳上','画面左耳上','額右','額左'][k],u.sum(),v.sum(),w.sum(),(u^v).sum(),(u^w).sum()])
        vals.append([*[int((roi(masks[0])^roi(m)).sum())for m in masks[1:]],*[cv.absdiff(roi(ref),roi(h)).mean()for h in (p,r)]])
 alpha=np.count_nonzero(prev[i-398,:,:,6]!=new[i-398,:,:,6])
 steps=[cv.absdiff(roi(face(h,i-1)),roi(face(h,i))).mean() if i>398 else 0 for h in (prev,new)]
 summary.append([i,round(i/30,3),len(vals),alpha,*np.mean(vals,axis=0).round(3),*np.round(steps,3)])
write('regions.csv',rows)
write('temples.csv',summary)
v=np.array(summary[1:],float)
print('pairs, masks, mean, peak, peak frame',v[:,2].sum(),v[:,3].sum(),v[:,4:].mean(0),v[:,8:].max(0),398+v[:,8:].argmax(0))
for col in (4,6):print('better, worse',sum(v[:,col+1]<v[:,col]),sum(v[:,col+1]>v[:,col]))
board=Image.new('RGB',(1092,1070),'#172436')
draw=ImageDraw.Draw(board)
font=ImageFont.truetype('meiryob.ttc',18)
for row,(i,start) in enumerate([(421,302),(468,270)]):
 for col,img in enumerate([cache[refs[i][0][1]],face(prev,i),face(new,i)]):
    left,top=col*364,row*535
    draw.text((left+5,top+3),['原画','修正前','修正後'][col]+f'   F{i}    {(i-398)/30:.3f} 秒',fill='#adf1ed' if col==2 else 'white',font=font)
    board.paste(Image.fromarray(box(img,(start,85,start+71,184))).resize((355,495),0),(left+4,top+34))
board.save(dst/'temples.png')
Image.fromarray(np.vstack([np.hstack(list(t[33:39,40:123,68:182,:3]))for t in (prev,new)])).resize((1368,332),0).save(dst/'return.png')
detail=[['F','対象','原画F','原画','RGB差前','RGB差後','肌色不一致前','肌色不一致後']]
for i in range(398,495):
 p,r=face(prev,i),face(new,i)
 for j in target(i)[1]:
    for name,path in refs[j]:
        for lab,rect in [('眉尻',(303,118,337,139)),('毛先',(300,115,330,140))]:
            x,y,z=[box(h,rect)for h in [cache[path],p,r]]
            detail.append([i,lab,j,name,*[round(cv.absdiff(x,t).mean(),3)for t in [y,z]],*[(skin(x)^skin(t)).sum()for t in [y,z]]])
write('detail.csv',detail)
