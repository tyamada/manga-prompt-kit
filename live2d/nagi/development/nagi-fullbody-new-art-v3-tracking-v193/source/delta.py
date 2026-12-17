from pathlib import Path
import csv,numpy as np
p=Path(__file__).resolve().parents[1]/'preview'
base=p.parents[1]/p.parent.name.replace('193','192')/'preview'
def data(path):
 with path.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def stats(root):
 d=root/'hair-lines'
 parts=data(d/'parts.csv');h=data(d/'highlights.csv');s=data(d/'summary.csv')
 f=data(root/'hair-audit/frames.csv')
 def col(r,key):return np.array([float(z[key] or 'nan') for z in r])
 def resid(name):return col([r for r in parts if r['部位']==name],'前コマ補正残差')
 result={}
 for part in ('長い横髪左','長い横髪右','毛先左','毛先右','耳と頬左','耳と頬右','前髪','光沢左','光沢右','分け目','後髪左','後髪右'):
  a=resid(part)
  result[part+' 残差平均']=np.nanmean(a)
  result[part+' 残差最大']=np.nanmax(a)
 for part,frames in [('耳と頬右',[15,33,82]),('前髪',[53]),('光沢左',[63,82,83])]:
  for n in frames:result[f'{part} 残差 F{n}']=resid(part)[n]
 for n in [62,63,81,82,83]:result[f'左光沢面積 F{n}']=col(h,'動画左光沢面積')[n]
 for k in ('頭頂Y','前髪先X','前髪先Y','後髪上左X','後髪上右X','後髪接続左X','後髪接続右X','頬下左X','頬下右X'):
  result[k+' 全幅']=np.ptp(col(f,'単体'+k))
  result[k+' F46→47']=col(f,'前コマ比'+k)[47]
  result[k+' 原画平均絶対差']=float(next(z['平均絶対差'] for z in data(root/'hair-audit/summary.csv') if z['項目']==k))
 for z in s:
  if z['指標'] in ['影境界%','光沢境界%']:
   result[z['部位']+' '+z['指標']+' 原画平均絶対差']=float(z['平均絶対差'])
 return result
a,b=stats(base),stats(p)
with (p/'delta.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['指標','v192','v193','変化'])
 for k in a:w.writerow([k,*np.round([a[k],b[k],b[k]-a[k]],3)])
