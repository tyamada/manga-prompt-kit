from pathlib import Path
import csv, sys, subprocess
from psd_tools import PSDImage
root=Path(__file__).resolve().parents[2]/'original'
w=Path(sys.argv[1])
# Reuse only parameter definitions and the three gesture hands from this phase.
subprocess.run([sys.executable,'-B',root/'source/art.py',w],check=True)
rows=[s for s in (w/'draw.txt').read_text().splitlines() if s.split('|')[2]=='palm']
assert len(rows)==3
(w/'draw.txt').write_text('\n'.join(rows))
fill=root/'parts-v3-fill'
with (fill/'supplements.csv').open() as f:owner={r['layer']:r['moves_with'] for r in csv.DictReader(f)}
psd=PSDImage.open(fill/'nagi-v3-underpaint.psd')
assert len(psd)==131 and len(owner)==52
data=[]
for i,p in enumerate(psd,1):
    n=p.name
    tile=p.topil()
    tile.save(w/(n+'.png'))
    data.append(f'{n} {owner.get(n,n)} {p.left} {p.top} {tile.width} {tile.height} {i} {int(p.visible)}')
(w/'layers.txt').write_text('\n'.join(data))
with (w/'parameters.txt').open('a') as f:f.write('\nReveal 0 1 0\n')
with (w/'parameters.txt').open('a') as f:f.write('DepthR 0 1 0\nDepthL 0 1 0\nSeparate 0 1 0\n')
