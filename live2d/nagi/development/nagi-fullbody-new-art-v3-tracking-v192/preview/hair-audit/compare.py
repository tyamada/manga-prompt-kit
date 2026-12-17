from pathlib import Path
import numpy as np,csv
p=Path(__file__).resolve().parent
old=p.parents[2]/'nagi-fullbody-new-art-v3-tracking-v191/preview/hair-audit'
def data(folder,name):
 with (folder/(name+'.csv')).open(encoding='utf-8-sig') as f:
  return list(csv.DictReader(f))
def values(rows,tag):
 return np.array([float(r[tag] or 'nan') for r in rows])
def exact(rows):
 return [r for r in rows if r['F']==r['原画F'] and '112' not in r['原画'] and r['F']!='96']
r,s=[exact(data(f,'pairs')) for f in [old,p]]
assert len(r)==len(s)==34
a,b=[data(f,'frames') for f in [old,p]]
names=list(r[0])[4:14]+list(r[0])[64:]
with (p/'compare.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['項目','原画時刻数','v191平均絶対差','v192平均絶対差','v192−v191'])
 for name in names:
  x=abs(values(r,name));y=abs(values(s,name));good=np.isfinite(x+y)
  m,n=x[good].mean(),y[good].mean()
  w.writerow([name,sum(good),round(m,3),round(n,3),round(n-m,3)])
  if '輪郭' in name or name[3:] in ['頭頂Y','前髪先X','前髪先Y','前髪中央X','左襟X','右襟X','後髪上左X','後髪上右X','頬下左X','頬下右X']:print(name,round(m,2),round(n,2))
for z in [a,b]:
 print('steps',[(int((values(z,'単体後髪'+k+'段差')>=12).sum()),int(np.max(abs(np.diff(values(z,'単体後髪上'+k+'X')))))) for k in '左右'])
 print('locks',[np.ptp(values(z,'単体'+k+'襟X')) for k in '左右'])
for n in (23,26,35,50,56,64,67,72,75,78,80,82,83,85,88,94):
 print(n,*(b[n]['差'+k] for k in ['前髪先X','左襟X','右襟X','後髪上左X','後髪上右X']),b[n]['単体後髪右段差'])
