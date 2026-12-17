from pathlib import Path
import csv
import numpy as np
out=Path(__file__).resolve().parents[1]/'preview'
def read(root,name):
 with (root/'hair-recheck'/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def study(root):
 w,s,t=[read(root,k+'.csv') for k in ['width','steps','summary']]
 def series(k):
  by={int(x['F']):float(x[k]) for x in w}
  return np.array([by[n] for n in range(97)])
 def zone(k,c):
  return np.array([float(r[c] or 'nan') for r in s if r['部位']==k])
 data={}
 for tag in ['圧縮前','動画']:
  a=series(tag+'上幅')
  for n in (44,47,51):
   data[tag+' 後髪上幅の前コマ差 F'+str(n)]=a[n]-a[n-1]
  data[tag+' 後髪上幅の最大変化 F41〜53']=abs(np.diff(a[41:54])).max()
  for k in ['前髪中央X','先端X','前髪の最暗境界%','分け目の最暗境界%']:
   a=series(tag+k)
   for n in [1,95,96]:data[f'{tag} {k} 前コマ差 F{n}']=a[n]-a[n-1]
  for part,seq in [('耳と頬左',[15,33]),('耳と頬右',[63,64,82])]:
   for metric in ['色変化%','補正後明度差']:
    a=zone(part,('圧縮前で' if tag=='圧縮前' else '')+'前から'+metric)
    for n in seq:data[f'{tag} {part} {metric} F{n}']=a[n]
    data[f'{tag} {part} {metric} 平均']=a[1:].mean()
 for r in t:
  if r['指標'].endswith('境界%'):
   data[r['部位']+' '+r['指標']+' 原画平均絶対差']=float(r['原画対単体の平均絶対差'])
 return data
a=study(out.parents[1]/out.parent.name.replace('194','193')/'preview')
b=study(out)
with (out/'boundaries.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow(['項目','v193','v194','変化'])
 for k in a:w.writerow([k,*np.round([a[k],b[k],b[k]-a[k]],3)])
