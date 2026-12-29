from build import *
import base64
data={};info={}
labels=['両腕交差','着座','しゃがみ']
tips=['右前腕が手前、左前腕が奥。正面で前腕が交差するのは41〜82フレームです。','腰帯に対する裾の動きに注目してください。表示値は全身移動を含む裾の二階差分です。','関節角度はv5と共通です。表示値は全身移動を含む裾の二階差分です。']
for k in ['crossArms','sit','crouch']:
    track=read(k)
    p,r=fk(unpack(track['v5']))
    old=(p,dress(p,r))
    y,p,r,m,d=sample(k,np.arange(121))
    data[k]=[];info[k]=[]
    for points,mesh in [old,(p,m)]:
        v=np.concatenate([np.stack(list(points.values()),1)]+[z[:,:,::2].reshape(121,-1,3) for z in mesh.values()],1)
        v+=d[:,None]
        data[k].append(base64.b64encode(np.rint(v*8).astype('<i2').tobytes()).decode())
        if k=='crossArms':
            gap=points['Wrist.R'][:,0]-points['Wrist.L'][:,0]
            info[k].append([('手首の左右逆転幅 ' if g>0 else '手首の左右間隔 ')+'%.0f px'%abs(g) for g in gap])
        else:
            delta=norm(np.diff(mesh['shirt'][:,-1]+d[:,None],2,axis=0)).max(1)
            info[k].append(['']+['裾 %.3f px/frame²'%a for a in delta]+[''])
payload=[data,{k:n['parent'] for k,n in N.items()},{k:a.shape[1] for k,a in m.items()},info,labels,tips]
(root6/'viewer.html').write_text((root6/'compare.template').read_text().replace('/*DATA*/',json.dumps(payload,ensure_ascii=False)))
