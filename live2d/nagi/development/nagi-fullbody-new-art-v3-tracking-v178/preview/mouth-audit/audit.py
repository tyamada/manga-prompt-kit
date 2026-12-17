from pathlib import Path
import re,cv2 as cv,numpy as np,csv
base=Path(__file__).resolve().parent
dev=base.parents[2]
mid=dev/'nagi-fullbody-new-art-v3-mouth-midpoints-v1'
refs={}
for line in (mid/'README.md').read_text('utf8').splitlines():
 if line.startswith('| 0.') or line.startswith('| 1.') or line.startswith('| 2.'):
  refs[int(line.split('|')[2])]=[(mid/p).resolve() for p in re.findall(r'\]\((.*?png)\)',line)]
cap=cv.VideoCapture(str(base.parent/'mouth-v178.mp4'))
assert cap.get(cv.CAP_PROP_FPS)==30
v=np.array([cap.read()[1] for i in range(63)])
assert not cap.read()[0] and v.shape==(63,768,640,3)
paths=list(dict.fromkeys(sum(refs.values(),[])))
def art(p):
 im=cv.imread(str(p))
 if im.shape[1]==1145:return cv.resize(im,(640,768),interpolation=cv.INTER_AREA)
 s,x,y=(1,66,82) if im.shape[1]==520 else (1.16,-254,15)
 return cv.warpAffine(im,np.float32([[s,0,x],[0,s,y]]),(640,768))
a=np.array(list(map(art,paths)))
def stamp(im,label):
 im=im.copy()
 cv.putText(im,str(label),(3,16),0,.48,(255,125,0),1,cv.LINE_AA)
 return im
def grid(ims,n):
 return np.vstack([np.hstack(ims[i:i+n]) for i in range(0,len(ims),n)])
cv.imwrite(str(base/'arts.png'),grid([stamp(im[232:378,236:416],i) for i,im in enumerate(a)],7))
cv.imwrite(str(base/'all.png'),grid([stamp(cv.resize(im[318:364,296:356],(150,115)),i) for i,im in enumerate(v)],9))
cv.imwrite(str(base/'blink.png'),grid([stamp(cv.resize(im[231:297,241:411],(340,132)),i) for i,im in enumerate(v) if 6<=i<=17],3))
def lip(im):
 y,x=np.where(im[326:361,302:350,1]<185)
 if not len(x):return (0,0,0,0)
 return (int(x.max()-x.min()+1),int(y.max()-y.min()+1),int(y.min()+326),len(x))
def eye(im,x):
 g=im[263:300,x:x+24,1].astype(float)
 return np.argmax((180-g).clip(0).sum(1))+263
def delta(im,old):
 return [round(float(cv.absdiff(im[sl],old[sl]).mean()),2) for sl in [np.s_[326:361,302:350],np.s_[263:300,255:397],np.s_[233:263,255:397]]]
assert len(paths)==21 and len(refs)==25
def face(im):
 return im[226:386,226:426]
cv.imwrite(str(base/'frames.png'),grid(list(map(face,v)),7))
cv.imwrite(str(base/'originals.png'),grid(list(map(face,a)),7))
def tile(i,orig=False):
 return f'<div class="{"ref" if orig else "frame"}" style="background-position:{-200*(i%7)}px {-160*(i//7)}px"></div>'
def display(f,p):
 i=paths.index(p)
 name=('中間原画' if mid in p.parents else ('v112' if i in (7,17) else 'v2')+('・目' if 'blink' in p.name else '・口'))
 return f'<figure>{tile(i,True)}<a href="../../../{p.relative_to(dev).as_posix()}">F{f}　{name}</a></figure>'
html=['''<!doctype html><html lang="ja"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>瀬尾凪｜口の開閉 v178</title>
<style>body{background:#f1f5fa;color:#192d49;font:16px/1.6 system-ui;margin:auto;padding:16px;max-width:1100px}section,nav{display:flex;flex-wrap:wrap;gap:8px}article{background:white;padding:14px;margin:18px 0;border-radius:12px}figure{margin:0;text-align:center}b{color:#a13f25}a{color:#145582}nav a{padding:4px 7px;background:white}figure div{width:200px;height:160px}.ref{background:url(originals.png)}.frame{background:url(frames.png)}article:target{outline:3px solid #189984}</style>
<h1>瀬尾凪　口の開閉 v178</h1><p>左端が動画。原画は同時刻、指定のないコマは前後の指定時刻を表示。v2・v112は目か口だけを参照。原画名から元画像を開けます。</p>
<p><a href="../mouth-v178.mp4">動画</a>　<a href="frames.csv">計測表</a>　<a href="all.png">口元一覧</a>　<a href="blink.png">まばたき</a></p><nav>'''+''.join(f'<a href="#f{i}">{i:02}</a>' for i in range(63))+'</nav>']
rows=[]
for i,im in enumerate(v):
 l=max(n for n in refs if n<=i)
 r=min(n for n in refs if n>=i)
 targets=[(f,p) for f in sorted({l,r}) for p in refs[f]]
 tag='指定' if l==r else '前後参照'
 note=('閉じた線と薄い目が重なる' if i==14 else '最大開口を保持。v2より小さい' if 28<=i<=36 else '口中央の下に濃い点' if i==48 else '口の色が急に薄くなる' if i==49 else '閉口を保持' if i>=53 else '両目を閉じる' if 11<=i<=13 else '')
 html.append(f'<article id="f{i}"><strong>F{i}　{i/30:.3f} 秒　{tag}</strong>　<b>{note}</b><section><figure>{tile(i)}動画 v178</figure>'+''.join(display(f,p) for f,p in targets)+'</section><a href="#top">一覧へ</a></article>')
 w,h,y,count=lip(im)
 rows.append([i,f'{i/30:.3f}',504+i,f'{(504+i)/30:.3f}',tag,l,r,' / '.join(f'F{f} #{paths.index(p)}' for f,p in targets),w,h,y,count,eye(im,273),eye(im,358),*(delta(im,v[i-1]) if i else ['']*3),note])
html.append('<footer>瀬尾凪 ／ こまいろ日和（Komairo Hiyori） ／ <a href="../../../../LICENSE.md">CC BY 4.0</a></footer></html>')
(base/'index.html').write_text('\n'.join(html),encoding='utf8')
def save(name,values):
 with (base/name).open('w',encoding='utf-8-sig',newline='') as fp:
  csv.writer(fp,lineterminator='\n').writerows(values)
save('frames.csv',[['F','秒','通しF','通し秒','比較','前F','後F','原画番号','口幅','口高さ','口上端Y','口画素数','左目濃線Y','右目濃線Y','口前コマ差','目前コマ差','眉前コマ差','観察']]+rows)
save('refs.csv',[['番号','原画','口幅','口高さ','口上端Y','口画素数','左目濃線Y','右目濃線Y']]+[[i,p.relative_to(dev).as_posix(),*(lip(a[i]) if 'mouth' in p.name else ['']*4),*([eye(a[i],x) for x in (273,358)] if 'blink' in p.name or mid in p.parents else ['']*2)] for i,p in enumerate(paths)])
for href in re.findall('href="([^"#]+)"',''.join(html)):assert (base/href).exists(),href
print('max',*[max((row[k],row[0]) for row in rows[1:]) for k in (14,15,16)])
print('holds',*[max(row[14] for row in part) for part in (rows[29:37],rows[54:])])
def detail(im,label,blink):
 crop=im[233:301,248:404] if blink else im[324:363,296:356]
 return stamp(cv.copyMakeBorder(cv.resize(crop,(312,136 if blink else 203)),23,0,0,0,cv.BORDER_CONSTANT,value=(255,250,240)),label)
panels=[]
for sequence,blink in [([(v[13],'F13'),(v[14],'F14'),(v[15],'F15')],True), ([(a[15],'Art F26'),(v[28],'F28'),(a[16],'Art v2 100%')],False), ([(v[47],'F47'),(v[48],'F48'),(v[49],'F49')],False)]:
 panels.append(np.hstack([detail(im,label,blink) for im,label in sequence]))
cv.imwrite(str(base/'focus.png'),np.vstack(panels))

assert len(rows)==63 and sum(row[4]=='指定' for row in rows)==25
for file,ims in [('frames',v),('originals',a)]:
 sheet=cv.imread(str(base/(file+'.png')))
 for i,im in enumerate(ims):
  y,x=i//7*160,i%7*200
  assert np.array_equal(sheet[y:y+160,x:x+200],face(im))
for href in re.findall(r'\]\((.*?)\)',(base/'README.md').read_text('utf8')):assert (base/href).exists(),href
print('verified')
