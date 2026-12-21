from pathlib import Path
import sys,hashlib,json,zipfile,shutil,csv
import numpy as np
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,sys.argv[1])
import check_core as core
prev,out=map(Path,sys.argv[2:4])
name='koyomi-bone-v1-integrated'
old=prev/'expanded'/name
work=out/'work'
dst=out/'expanded'/name
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def manifest(folder):return {p.name:sha(p) for p in sorted(folder.iterdir())}
assert manifest(old)==json.load(open('../outline2/archive.json'))['members']
for f in old.glob('texture_*.png'):assert sha(f)==sha(work/f.name)
assert sha(old/(name+'.cdi3.json'))==sha(work/(name+'.cdi3.json'))
shutil.copyfile(work/(name+'.cmo3'),out/(name+'.cmo3'))
file=out/(name+'.zip')
with zipfile.ZipFile(file,'w',zipfile.ZIP_DEFLATED) as z:
    for f in sorted(old.iterdir()):
        z.write(work/f.name if f.suffix=='.moc3' else f,name+'/'+f.name)
with zipfile.ZipFile(file) as z:
    assert z.testzip() is None
    z.extractall(dst.parent)
assert manifest(old).keys()==manifest(dst).keys()
assert [f for f,s in manifest(dst).items() if sha(old/f)!=s]==[name+'.moc3']
assert sha(dst/(name+'.moc3'))==sha(work/(name+'.moc3'))
Path('archive.json').write_text(json.dumps(dict(archive=sha(file),members=manifest(dst)),indent=2)+'\n')
a,b=core.Model(old),core.Model(dst)
assert a.names==b.names and a.pids==b.pids
doc=json.loads((dst/'point.motion3.json').read_text())
curves={z['Id']:core.curve(z['Segments']) for z in doc['Curves']}
def pose(ms):return {k:f(ms/1000) for k,f in curves.items()}
parts=['ElbowUnderR','UpperSleeveR','HandR','ForeSleeveR','CuffR']
ids=[b.names.index('PointArm'+n) for n in parts]
def verify(p):
    b.update(p)
    v=[b.orders[j] for j in ids]
    assert all(x<y for x,y in zip(v,v[1:]))
    return b.opac[ids[0]]>.001
visible=[i for i in range(2861) if verify(pose(i))]
assert 2848 in visible
for t in np.linspace(-1,1,2001):verify({'ParamArmPoint':t})
print('visible',len(visible),[i for i in visible if i>2800])
with open('orders.csv','w') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['ms','version','opacity',*parts])
    for ms in range(2800,2861):
        for m,version in [(a,'before'),(b,'after')]:
            m.update(pose(ms))
            writer.writerow([ms,version,round(m.opac[ids[0]],5),*[m.orders[j] for j in ids]])
paper='#f7f5f0'
im=Image.new('RGB',(1110,704),paper)
def text(x,y,s,size):
    ImageDraw.Draw(im).text((x,y),s,font=ImageFont.truetype('/System/Library/Fonts/ヒラギノ角ゴシック W4.ttc',size),fill='#193346')
text(32,18,'小坂こよみ    /    指立て終了時の右ひじと袖口',31)
for j,(m,t,label) in enumerate([(a,2848,'修正前   2.848 秒'),(b,2848,'修正後   2.848 秒'),(b,2860,'待機姿勢   2.860 秒')]):
    text(38+j*357,85,label,23)
    pic=m.draw(pose(t),(1024,1536),(512,768),512)
    im.paste(pic.crop((195,365,528,910)),(32+357*j,135))
im.save('comparison.png')
