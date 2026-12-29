"""Read-only pixel checks and documentation for the 40 reference drawings."""
import csv,hashlib,json,re
from pathlib import Path
from PIL import Image
import numpy as np
base=Path('../koyomi-base-art-v1')
palette=json.loads(Path('palette.json').read_text())
assert len(set(palette.values()))==len(palette)==21
rows=list(csv.reader((base/'markers.csv').read_text(encoding='utf-8-sig').splitlines()))[1:]
assert len(rows)==100
layers={};marks={};report=[]
for num in range(0,360,45):
    k=f'{num:03}'
    target=np.array(Image.open(base/'art'/f'{k}.png').convert('RGB'))
    marks[k]=[[s,part,int(x),int(y)] for deg,s,part,x,y in rows if deg==k]
    layers[k]={}
    for mode in ['bangs','short','long','back','all']:
        png=Path('art',mode,k+'.png')
        art=np.array(Image.open(png).convert('RGB'))
        svg=Path('locks',mode,k+'.svg').read_text()
        assert 'undefined' not in svg
        assert art.shape==target.shape==(1536,1024,3)
        assert np.array_equal(art[300:],target[300:]),(mode,k)
        for s,part,x,y in marks[k]:
            assert np.array_equal(art[y-10:y+11,x-10:x+11],target[y-10:y+11,x-10:x+11])
        assert np.array_equal(art[:10],target[:10])
        diff=np.any(art!=target,axis=2)
        assert bool(diff.any())!=(k=='180' and mode in ['short','bangs'])
        ids=sorted(set(re.findall('data-lock="([^"]+)"',svg)))
        assert all(i in palette for i in ids)
        report.append([k,mode,len(marks[k]),int(diff.sum()),' '.join(ids),hashlib.sha256(png.read_bytes()).hexdigest()])
        layers[k][mode]=svg
with open('verification.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['angle','mode','verified_markers','different_pixels','drawn_ids_including_occluded','sha256'])
    w.writerows(report)
print(len(report),sum(r[2] for r in report))
doc=Path('gallery.template').read_text().replace('/*DATA*/',json.dumps([layers,marks,palette],ensure_ascii=False))
Path('index.html').write_text(doc)
