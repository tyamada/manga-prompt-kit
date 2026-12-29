from check import *
from audit import measure,raster,baseline
def runtime(s):
    start=np.cumsum([0]+sizes[:len(draw)],dtype='i')
    offsets=[np.ctypeslib.as_array(positions[j],shape=(sizes[j],2)) for j in range(len(draw))]
    rgba=np.array(colors,'f')
    values[params.index('ParamHairMode')]=s
    for i in range(1441):
        values[params.index('ParamHairTurn')]=i/4
        call('UpdateModel',None,model)
        rgba[:,3]=alpha[:len(draw)]
        points=np.concatenate(offsets)*np.array([512,-512],'f')+512
        order=np.argsort(orders[:len(draw)]).astype('i')
        if i==0:first=raster(start,points,rgba,order)
        if i==1440:assert np.array_equal(first,raster(start,points,rgba,order))
        yield start,points,rgba,order
for s in range(3):
    measure(runtime(s),'after',s)
from PIL import ImageFont
font=ImageFont.truetype('/System/Library/Fonts/Helvetica.ttc',22)
pic=Image.new('RGB',(1440,818),'#f5f6fc')
pen=ImageDraw.Draw(pic)
for j,seq in enumerate([baseline(0),runtime(0)]):
    for i,state in enumerate(seq):
        if i not in (658,659,452,453):continue
        x=[658,659,452,453].index(i)*360
        pic.paste(Image.fromarray(raster(*state,w=720)).resize((360,360),Image.Resampling.LANCZOS),(x,j*410+42))
        pen.text((x+80,j*410+12),f'v{24+j}    /    {i/4}°',fill='#273557',font=font)
pic.save('switch.png')
with open('color.csv','w') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['mode','angle','old_order_px','old_order_rgb','old_total_px','old_total_rgb','new_order_px','new_order_rgb','new_total_px','new_total_rgb'])
    for s in range(3):
        a,b=[np.loadtxt(D/f'{k}{s}.csv',delimiter=',') for k in ['before','after']]
        assert np.array_equal(a[:,:2],b[:,:2])
        for u,v in zip(a,b):writer.writerow([s,u[1],*map(int,u[2:]),*map(int,v[2:])])
        print(s,a.max(0),b.max(0),a[:,5].mean(),b[:,5].mean())
