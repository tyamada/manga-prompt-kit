from pathlib import Path
import csv,sys,numpy as np,json
folder=Path(__file__).resolve().parent
old=folder.parents[2]/'nagi-fullbody-new-art-v3-tracking-v190/preview/line-audit'
def load(p):
 rows=list(csv.DictReader((p/'frames.csv').open(encoding='utf-8-sig')))
 assert len(rows)==194
 return np.array([[float(v or 'nan') for v in list(row.values())[6:]] for row in rows]).reshape(97,2,-1),np.array(['/' not in r['参照F'] and r['F']!='96' for r in rows[::2]])
a,exact=load(old)
b,same=load(folder)
assert np.array_equal(exact,same) and exact.sum()==34 and np.allclose(a[:,:,12:24],b[:,:,12:24],equal_nan=True)
ref=a[:,:,12:24]
wide=(ref[:,:,0]>=40)&(a[:,:,0]>=40)&(b[:,:,0]>=40)&exact[:,None]
focus=[32,34,67,78,80,95]
def evaluate(x):
 d=x[:,:,:12]-ref
 speed=np.diff(x[:,:,0],axis=0)
 err=speed-np.diff(ref[:,:,0],axis=0)
 return dict(exact_mae=np.nanmean(abs(d[exact]),axis=(0,1)).round(3).tolist(),
  exact_signed=np.nanmean(d[exact],axis=(0,1)).round(3).tolist(),
  all_mae=np.nanmean(abs(d),axis=(0,1)).round(3).tolist(),
  wide_count=int(wide.sum()),wide_median=np.nanmedian(x[wide][:,:12],axis=0).tolist(),
  wide_mae=np.nanmean(abs(d[wide]),axis=0).round(3).tolist(),
  width_velocity_mae=round(float(abs(err).mean()),3),peak_change=float(abs(speed).max()),
  changes_at_least_5=int((abs(speed)>=5).sum()),
  mesh_peak_change=round(float(np.max(abs(np.diff(x[:,:,37],axis=0)))),3),
  focus=[float(speed[i-1,int(i>=80)]) for i in focus])
result={v:evaluate(x) for v,x in [('v190',a),('v191',b)]}
result['wide_art']=np.nanmedian(ref[wide],axis=0).tolist()
result['columns']=['上横幅','上中央80%弧長','上角度','下境界角度','縦開き','内側暗線厚','外側暗線厚','末端暗線厚','外側から末端の細り','末端上昇','目頭X','目尻X']
result['focus_end_frames']=focus
(folder/'comparison.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf8')
for tag in ['exact_mae','wide_median','width_velocity_mae','peak_change','changes_at_least_5','focus']:
 print(tag,*[result[v][tag] for v in ('v190','v191')])
print('wide',wide.sum(),result['wide_art'])
for n in [0,12,23,44,67,70,72,80,94]:
 print(n,np.array([r[n,:,:3:2].flatten() for r in (ref,a,b)]).flatten().round(1))
print('peak',[(int(i+1),int(s),int(b[i+1,s,0]-b[i,s,0])) for i,s in zip(*np.where(abs(np.diff(b[:,:,0],axis=0))>=5))])
