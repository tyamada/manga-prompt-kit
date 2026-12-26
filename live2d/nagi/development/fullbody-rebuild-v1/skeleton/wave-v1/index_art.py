from pathlib import Path
import csv,re,hashlib
D=Path(__file__).resolve().parent
A=D/'../../artwork/wave-v1'
B=D/'../../../nagi-fullbody-new-art-v3-wave-midpoints-v3'
db={r[4]:r[0] for r in list(csv.reader((D/'../../../../docs/fullbody-phase3-bone-rebuild-v1-art.csv').open(encoding='utf-8-sig')))[1:]}
rs=[]
for line in (B/'README.md').read_text(encoding='utf8').splitlines():
 if not line.startswith('| ') or '.png)' not in line:continue
 f=int(line.split('|')[2])-15
 for src in re.findall(r'\]\(([^)]+png)\)',line):
  p=(B/src).resolve();h=hashlib.sha256(p.read_bytes()).hexdigest()
  rs.append([db[h],f,round(float(line.split("|")[1])-.5,3),15+f,'../../../'+p.relative_to((D/'../../..').resolve()).as_posix(),h])
for r in list(csv.reader((D/'../../../../docs/fullbody-phase3-bone-rebuild-v1-art.csv').open(encoding='utf-8-sig')))[1:]:
 if r[0] in ('N0193','N0194','N0195'):
  f=int(r[1][-7:-4]);rs.append([r[0],f,round(f/30,3),f+15,'../../../../'+r[1],r[4]])
rs.sort(key=lambda r:r[1])
with (A/'front.csv').open('w',encoding='utf8',newline='') as fp:csv.writer(fp,lineterminator='\n').writerows([['id','frame','seconds','combined','path','hash']]+rs)
print(len(rs),len(set(r[0] for r in rs)))
