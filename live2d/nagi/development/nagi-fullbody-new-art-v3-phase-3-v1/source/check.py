from pathlib import Path
import csv, json, subprocess, sys, time
import numpy as np
from PIL import Image, ImageDraw

work, cub = (Path(v).resolve() for v in sys.argv[1:])
dest = Path(__file__).resolve().parents[1]
out = dest / 'preview'
out.mkdir(exist_ok=True)
java = [str(cub/'jre/bin/java.exe'), '-Xmx3g', '-Djava.library.path='+str(cub/'dll64'),
        '-cp', str(work)+';'+str(cub/'lib/Live2DCubismCore.jar')]
labels = ['neutral','Y-7','Y+7','Z-7','Z+7','X+12']
samples = ['0,0,0','0,-7,0','0,7,0','0,0,-7','0,0,7','12,0,0']
cases = {183:[],184:['base','noLead','leadWide','noDepth','bothWide','noBoth','depthWide'],
         195:['base','firstTwo','allWide','noAll']}
rows, vertices, panels = [], [], []
def count(a,b):
    return int(np.any(a != b, axis=2).sum())

def test(v,variant):
    src = dest.parent / f'nagi-fullbody-new-art-v3-tracking-v{v}' / 'runtime'
    refs = json.loads(next(src.glob('*.model3.json')).read_text('utf-8-sig'))['FileReferences']
    name = f'v{v}-{variant}'
    moc = src/refs['Moc'] if variant=='original' else work/(name+'.moc3')
    for _ in range(240):
        if moc.exists() and moc.stat().st_size>100000000:
            time.sleep(0.5)
            break
        time.sleep(1)
    else:
        raise FileNotFoundError(moc)
    controls = ['ParamAngleX','ParamAngleY','ParamAngleZ']
    if v>=184:
        controls += ['ParamNagiTurnLead','ParamNagiJawDepth','ParamNagiJawShape']
    if v>=185:
        controls += ['ParamNagiChinSlide']
    path = work/'axes.csv'
    path.write_text(''.join(s+',0'*(len(controls)-3)+'\n' for s in samples),encoding='ascii')
    args = [str(path),','.join(controls)]
    tex = ','.join(str(src/file) for file in refs['Textures'])
    vs = subprocess.check_output(java+['Inspect',str(moc)]+args).decode().splitlines()
    for line in vs:
        k,part,dist = line.split(',')
        vertices.append([name,labels[int(k)],part,dist])
    raw = subprocess.check_output(java+['RenderComparison',str(moc),tex]+args)
    frames = np.frombuffer(raw,np.uint8).reshape(len(samples),960,640,3)
    if variant=='base':
        assert np.array_equal(frames,orig[v]),name
    delta = [count(frame,frames[0]) for frame in frames[1:]]
    row = [name,*delta,count(frames[0],orig.get(v,frames)[0])]
    print(row,flush=True)
    rows.append(row)
    panels.append((name,frames[:,35:235,205:435].copy()))
    return frames

orig = {}
for v in cases:
    orig[v] = test(v,'original')
for v,variants in cases.items():
    for variant in variants:
        test(v,variant)
for file,header,values in [('axes',['case',*labels[1:],'neutral_vs_original'],rows),
                           ('vertices',['case','input','drawable','max_canvas_px'],vertices)]:
    with (out/(file+'.csv')).open('w',encoding='utf-8',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows([header,*values])

pick = ['v183-original','v184-base','v184-noLead','v184-noDepth','v184-bothWide','v195-firstTwo','v195-allWide']
sheet = Image.new('RGB',(145+230*5,32+201*len(pick)),'#203042')
draw = ImageDraw.Draw(sheet)
for i,label in enumerate(['neutral','Y+7','Z+7','Y+7 abs diff','Z+7 abs diff']):
    draw.text((154+230*i,8),label,fill='white',font_size=16)
for r,name in enumerate(pick):
    y = 32+201*r
    draw.text((6,y+90),name,fill='white',font_size=15)
    f = dict(panels)[name]
    for i,j in enumerate([0,2,4,2,4]):
        pic = f[j] if i<3 else np.abs(f[j].astype(int)-f[0]).astype('uint8')
        sheet.paste(Image.fromarray(pic),(145+230*i,y))
sheet.save(out/'comparison.png')
