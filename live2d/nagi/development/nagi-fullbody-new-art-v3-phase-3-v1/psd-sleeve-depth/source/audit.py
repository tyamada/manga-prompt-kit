from render import *
import csv,json,hashlib,zipfile
from PIL import ImageDraw,ImageFont
from psd_tools import PSDImage
root=Path(__file__).resolve().parents[1]
out=root/'preview'
psd=root.parent/'original/parts-v3-fill/nagi-v3-underpaint.psd'
ref=root.parents[1]/'nagi-fullbody-new-art-v3/art/idle.png'
bg=(244,245,248)
def flat(f):
    return np.array(Image.alpha_composite(Image.new('RGBA',(640,1024),bg+(255,)),Image.open(f)).convert('RGB'))
a=flat(ref)
b=render(['AngleX'],[[0]])[0]
c=flat(psd.parent/'on.png')
Image.fromarray(b).save(out/'rest.png')
def compare(x,y):
    d=abs(x.astype(int)-y)
    return dict(mean=float(d.mean()),maximum=int(d.max()),changed=int((d.max(2)>0).sum()),over10=int((d.max(2)>10).sum()))
report={'art_vs_model':compare(a,b),'filled_vs_model':compare(c,b)}
for name,(x,y,r,t) in dict(face=(264,110,378,203),eyes=(280,130,364,160),head=(240,48,400,207),shirt=(225,219,415,390),legs=(210,570,428,985)).items():
    report[name]=compare(a[y:t,x:r],b[y:t,x:r])
def stats(im,dy):
    r,g,bl=im.astype(float).transpose(2,0,1)
    yy,xx=np.indices(g.shape)
    fg=np.max(np.abs(im.astype(float)-bg),axis=2)>17
    skin=(r>175)&(r-g>16)&(r>bl+16)
    dark=(r<100)&(g<100)
    data={}
    def bounds(key,m):
        y,x=np.where(m)
        data[key]=[x.min(),x.max(),y.min(),y.max(),np.mean(x),np.mean(y)]
    bounds('body',fg)
    for y in [75,100,125,150,190,220,245,300,380,400,431,500,760,960]:
        bounds('outer_'+str(y),fg&(yy==y))
    for y in [175,180,185,190]:
        bounds('cheek_'+str(y),skin&(yy==y)&(xx>270)&(xx<370))
    bounds('ribbon',(g>r+14)&(bl>r+20)&(yy>225)&(yy<290))
    for side,x0,x1 in [('left',289,309),('right',335,353)]:
        bounds('iris_'+side,(bl-r>34)&(bl-g>26)&(xx>=x0)&(xx<x1)&(yy>=144+dy)&(yy<157+dy))
    bounds('nose',(r<209)&(yy>=161+dy)&(yy<=173+dy)&(xx>=317)&(xx<=326))
    bounds('mouth',(r<205)&(yy>176+dy)&(yy<186+dy)&(xx>=310)&(xx<=332))
    for side,x0,x1 in [('left',160,222),('right',418,480)]:
        bounds('hand_'+side,skin&(yy>=510)&(yy<615)&(xx>=x0)&(xx<x1))
    for y in [620,665]:
        bounds('leg_left_'+str(y),skin&(yy==y)&(xx<320))
        bounds('leg_right_'+str(y),skin&(yy==y)&(xx>=320))
    for side,x0,x1 in [('left',220,320),('right',320,420)]:
        bounds('shoe_'+side,fg&(yy==960)&(xx>=x0)&(xx<x1))
    wide=(dark[:,232:408].sum(1)>=8)[:,None]
    bounds('hem',dark&wide&(yy>=545)&(yy<=590)&(xx>=219)&(xx<=420))
    chin=dark&(yy>=194+dy)&(yy<=204+dy)&(xx>=311)&(xx<=331)
    bounds('chin',chin&(yy==np.where(chin)[0].max()))
    strand=dark&(yy>=143+dy)&(yy<=159+dy)&(xx>=307)&(xx<=327)
    bounds('fringe_end',strand&(yy==np.where(strand)[0].max()))
    return data

with (out/'landmarks.csv').open('w',newline='',encoding='utf8') as file:
    wr=csv.writer(file,lineterminator='\n')
    wr.writerow(['source','feature','left','right','top','bottom','mean_x','mean_y'])
    for n,im in [('reference',a),('core',b)]:
        for key,vals in stats(im,0).items():wr.writerow([n,key,*vals])
def panel(name,box,zoom):
    l,t,r,k=box
    width=(r-l)*zoom
    z=Image.new('RGB',(width*3,(k-t)*zoom+54),bg)
    dr=ImageDraw.Draw(z)
    for j,(label,im) in enumerate([('全身原画 v3',a),('フェーズ3 v1 ／ Cubism Core',b),('RGB差分 × 20',np.minimum(abs(a.astype(int)-b)*20,255).astype('uint8'))]):
        dr.text((width*(j+.5),28),label,fill='#232039',font=ImageFont.truetype('meiryo.ttc',17),anchor='mm')
        z.paste(Image.fromarray(im[t:k,l:r]).resize((width,(k-t)*zoom),Image.Resampling.NEAREST),(j*width,54))
    z.save(out/name)
panel('comparison.png',(156,0,484,1024),1)
panel('face.png',(238,42,405,215),3)
# Collect actual Core drawable centres, not just configured relationships.
java_src=(w/'RenderComparison.java').read_text('utf-8-sig')
snippet="""var vertices = draw.getVertexPositions();
for (int ix=0;ix<vertices.length;ix++){
    float[] xy=vertices[ix];double sx=0,sy=0;
    for(int j=0;j<xy.length;j+=2){sx+=xy[j];sy+=xy[j+1];}
    System.err.println("POS,"+draw.getIds()[ix]+","+(centerX+sx*2*scale/xy.length)+","+(centerY-sy*2*scale/xy.length)+","+draw.getOpacities()[ix]);
}"""
(w/'Probe.java').write_text(java_src.replace('RenderComparison','Probe').replace('var vertices = draw.getVertexPositions();',snippet),encoding='utf8')
sp.run([sys.argv[3],'--release','17','-encoding','UTF-8','-cp',cub/'lib/Live2DCubismCore.jar','-d',w,w/'Probe.java'],check=True)
angles=[(x,0,0) for x in range(-16,17,4)]+[(0,-7,0),(0,7,0),(0,0,-7),(0,0,7),(-12,7,7),(12,-7,-7)]
np.savetxt(w/'probe.csv',angles,delimiter=',')
res=sp.run(java+['Probe',str(next(w.glob('*.moc3'))),','.join(str(x) for x in sorted(w.glob('texture_*.png'))),str(w/'probe.csv'),'ParamAngleX,ParamAngleY,ParamAngleZ'],stdout=sp.DEVNULL,stderr=sp.PIPE,check=True)
rows=[s.split(',')[1:] for s in res.stderr.decode(errors='replace').splitlines() if s.startswith('POS,')]
assert len(rows)==len(angles)*174,len(rows)
positions=[]
with (out/'probe.csv').open('w',encoding='utf8',newline='') as file:
    wr=csv.writer(file,lineterminator='\n')
    wr.writerow(['X','Y','Z','mesh','x','y','opacity'])
    for i,angle in enumerate(angles):
        poses={n:np.array([float(x),float(y),float(o)]) for n,x,y,o in rows[174*i:174*i+174]}
        assert len(poses)==174
        for n,values in poses.items():wr.writerow([*angle,n,*values.round(4)])
        positions.append(poses)
doc=PSDImage.open(psd)
for p in doc:
    assert positions[4][p.name][2]==int(p.visible),p.name
for n in ['Iris_L','Iris_R','Brow_L','Brow_R','Nose','Lip_Top','Ear_L','Ear_R']:
    for i in [0,8,9,10,11,12]:
        assert np.linalg.norm((positions[i][n]-positions[4][n])[:2])>.2,(n,i)
report.update(psd_layers=len(doc),mesh_count=len(positions[4]),psd_sha256=hashlib.sha256(psd.read_bytes()).hexdigest())
assert len(doc)==131
with zipfile.ZipFile(next(root.glob('*.zip'))) as z:
    data=[f for f in (root/'runtime').rglob('*') if f.is_file()]
    assert len(data)==len(z.namelist())
    for f in data:assert f.read_bytes()==z.read('nagi-phase3-v1-sleeve-depth/'+f.relative_to(root/'runtime').as_posix())
(out/'tree.csv').write_text('type,name,parent,controls,grid\n'+(w/'tree.csv').read_text(),encoding='utf8')
(out/'comparison.json').write_text(json.dumps(report,indent=2)+'\n')
print(report)
