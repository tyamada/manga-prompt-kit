from run import *
import base64
def build():
    labels=['おじぎ','しゃがみ','顔に手を寄せる','両手を寄せる','両腕を上げる','前伸ばし','着座','片脚上げ','ひねり','手振り','腕を交差する入力','深い屈曲','顔と右腕の接近','ひねりと脚上げ','腕振りと脚上げ','指の握り込み']
    tips=[];data={};alerts={}
    audit=list(csv.DictReader((base/'audit.csv').open()))
    for row in csv.DictReader((base/'smoothness.csv').open()):
        k=row['name']
        arr=np.load(base/'tracks'/(k+'.npz'))
        rows=[q for q in audit if q['motion']==k]
        data[k]=[];alerts[k]=[]
        for ver,fn in [('v4',garment),('v5',dress)]:
            p,r=fk(unpack(arr[ver][::3]))
            mesh=fn(p,r)
            v=np.concatenate([np.stack(list(p.values()),1)]+[m[:,:,::2].reshape(41,-1,3) for m in mesh.values()],1)
            v+=arr['translation'][::3,None]
            data[k].append(base64.b64encode(np.rint(v*8).astype('<i2').tobytes()).decode())
            flags=[]
            for i in range(0,481,12):
                part=rows[max(0,i-6):i+7]
                flags.append('・'.join(label for label,col,sign in [('身体','body',-1),('貫通','cloth',-1),('布交差','cross',1)] if any(sign*float(q[ver+'_'+col])>0 for q in part)))
            alerts[k].append(flags)
        tips.append('最大角度変化　%s° → %s° ／ フレーム　　角度の二階差分の最大値　%s° → %s°'%(row['step4'],row['step5'],row['second4'],row['second5']))
    payload=[data,{k:n['parent'] for k,n in N.items()},{k:a.shape[1] for k,a in mesh.items()},alerts,labels,tips]
    (base/'viewer.html').write_text((base/'view.template').read_text().replace('/*DATA*/',json.dumps(payload,ensure_ascii=False)))
if __name__=='__main__':build()
