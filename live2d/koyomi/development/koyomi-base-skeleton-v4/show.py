from guard import *
import base64
a=np.load('poses.npz')
rows=list(csv.DictReader(open('audit.csv')))
idx=[370,367,368,56,26,25,416,417,418,419,420,421,422,423,424,425,426,427,428,429,430,431]
data={}
labels=['右膝 130°','右股関節 前挙 105°','右股関節 外転 43°','右股関節 内寄せ 22°','右肩 内寄せ 25°','右鎖骨 下げ 12°']+['複合限界 '+str(k) for k in range(1,17)]
for i in idx:
    pair=[]
    for j,key in enumerate(['requested','corrected']):
        p,r=fk(unpack(a[key][i:i+1]))
        mesh=garment(p,r) if j else old_cloth(p,r,True)
        xyz=np.concatenate([np.stack(list(p.values()),1)]+[m.reshape(1,-1,3) for m in mesh.values()],1)
        pair.append(base64.b64encode(np.rint(xyz*8).astype('<i2').tobytes()).decode())
    data[str(i)+'p']=pair
notes=[]
for i in idx:
    row=rows[i]
    fmt=lambda p:'格子の辺長比 %.2f〜%.2f ／ 反転 %s 区画'%(float(row[p+'min']),float(row[p+'max']),int(float(row[p+'flip'])))
    notes.append('ID '+str(i)+'　調整前　'+fmt('before_')+'　→　修正後　'+fmt('after_')+'　　角度変更 '+row['adjusted_axes']+' 軸')
payload=[data,{k:v['parent'] for k,v in N.items()},{k:v.shape[1] for k,v in mesh.items()},labels,notes]
Path('viewer.html').write_text(Path('view.template').read_text().replace('/*DATA*/',json.dumps(payload,ensure_ascii=False)))
spec=unpack(a['requested'][419:420])
Path('example.json').write_text(json.dumps({k:x[0].tolist() for k,x in spec.items()},indent=2)+'\n')
model=json.loads((v3/'skeleton.json').read_text())
model.update(version=4,clothing='fitted.py',constraint='guard.py:solve',axisOrder=[[k,v['label']] for k,v in axes],motions={k:'../koyomi-base-skeleton-v3/'+v for k,v in model['motions'].items()})
Path('skeleton.json').write_text(json.dumps(model,ensure_ascii=False,indent=2)+'\n')
