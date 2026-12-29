from render import *
import base64
def binary(x):
    return base64.b64encode(np.asarray(x,dtype='<f4').tobytes()).decode()
q=np.load('clear.npz')['q']
frames=[[] for _ in range(1440)]
labels=names+['scalp','shoulders_collar']
with open('contacts.csv') as fp:
    for row in csv.DictReader(fp):
        frames[int(row['frame240'])].append([labels.index(row['first']),labels.index(row['second']),int(row['triangle1']),int(row['triangle2']),int(row['test']=='lift')])
by_pair={}
for f,rows in enumerate(frames):
    for a,b,c,d,k in rows:by_pair.setdefault((k,a,b),[]).append(f)
write('pairs.csv',[['test','first','second','times','first_yaw','last_yaw']]+[['lift' if k else 'turn',labels[a],labels[b],len(fs),min(fs)/4,max(fs)/4] for (k,a,b),fs in sorted(by_pair.items())])
response=np.load('response.npz')
fit=np.load('fit.npz')
sep=np.load('separation.npz')
data=dict(curves=binary(np.load("curves.npz")["rows"]),indices=list(layers18),visibility=visible.tolist(),route=binary(shifts()),balance=binary(np.load('balance.npz')['delta']),affected=np.load('balance.npz')['ids'].tolist(),weave=binary(np.load('weave.npz')['d']),flow=binary(np.load('flow.npz')['delta']),shift=binary(sep['shift']),edge=binary(sep['edge']),layers=binary(np.load('layers.npz')['mods']),adjustment=binary(fit['mods']),local=binary(response['local']),offset=binary(response['offsets']),back=binary(response['back']),newPatches=load_scene()[3].round(6).tolist(),lift=response['lift'].tolist(),colors=palette,names=labels,xyz=binary(q),skin=V.round(5).tolist(),faces=F.tolist(),records=frames,
          angleOffsets=ribbon_data()[::90].round(6).tolist(),patches=extras and [[i,j,e.round(6).tolist()] for i,j,e in extras],
          rest=np.load('clear.npz')['L'].tolist(),coat=[body(i).round(5).tolist() for i in [0,48]])
Path('viewer.js').write_text('const D='+json.dumps(data,separators=(',',':'))+'\n')
