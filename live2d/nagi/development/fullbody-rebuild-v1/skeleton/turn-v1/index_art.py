from pathlib import Path
import csv,re,hashlib
D=Path(__file__).resolve().parent
A=D/'../../artwork/turn-v1'
B=D/'../../../nagi-fullbody-new-art-v3-turn-midpoints-v1'
db={r[4]:r[0] for r in list(csv.reader((D/'../../../../docs/fullbody-phase3-bone-rebuild-v1-art.csv').open(encoding='utf-8-sig')))[1:]}
rs=[]
for line in (B/'README.md').read_text(encoding='utf8').splitlines():
 if not line.startswith('| ') or '.png)' not in line:continue
 f=int(line.split('|')[2])
 for src in re.findall(r'\]\(([^)]+png)\)',line):
  p=(B/src).resolve();h=hashlib.sha256(p.read_bytes()).hexdigest()
  rs.append([db[h],float(line.split('|')[6]),f,round(f/30,3),398+f,'../../../'+p.relative_to((D/'../../..').resolve()).as_posix(),h])
with (A/'front.csv').open('w',encoding='utf8',newline='') as fp:csv.writer(fp,lineterminator='\n').writerows([['id','input','frame','seconds','combined','path','hash']]+rs)
print(len(rs),len(set(r[0] for r in rs)))
