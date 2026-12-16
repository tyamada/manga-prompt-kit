from render import *
from PIL import ImageDraw,ImageFont
def read(n):return list(csv.DictReader((out/n/'measure.csv').open()))
def sheet(name,items):
    board=Image.new('RGB',(4*324,((len(items)+3)//4)*408),'#f7f5f1')
    draw=ImageDraw.Draw(board)
    font=ImageFont.truetype('/System/Library/Fonts/ヒラギノ角ゴシック W5.ttc',16)
    for k,r in enumerate(items):
        n=r['motion']; i=r['id']; x=k%4*324;y=k//4*408
        box=(125,180,505,940)
        if n in ('idle-weight','idle-breath') or (n=='gestures-showcase' and float(r['sec'])>5):box=(168,270,848,1450)
        if n=='gesture-thanks':box=(200,270,820,995)
        draw.text((x+5,y+3),names[n]+'  '+r['sec']+' s',fill='#25384e',font=font)
        for pos,key in enumerate(['r','m']):
            im=Image.open(out/n/(key+i+'.png')).crop(box)
            im.thumbnail((160,358))
            board.paste(im,(x+pos*161+80-im.width//2,y+34),im)
        draw.text((x+10,y+374),'原画   /   v55      輪郭差 '+r['before_whole_xor_pct']+'%',fill='#25384e',font=font)
    board.save(out/(name+'.jpg'),quality=93)
if __name__=='__main__':
    items=[]
    for n in names:
        rr=read(n)
        ex=[r for r in rr if r['kind']=='exact']
        b=[r for r in ex if r['before_art'].startswith('pose-') and (n!='introduction' or float(r['sec']) in [.18,1.35,3.6,6.23,8.93])]
        if n=='idle-breath':b=[r for r in rr if r['before']==r['id']]
        print(n,len(rr),len(ex),sum(bool(r['frame60']) for r in rr),len(b),round(np.mean([float(r['before_whole_xor_pct']) for r in b]),2))
        for r in b:
            print(r['sec'],r['before_whole_xor_pct'],r['before_elbow_band_xor_pct'],*[r[s+'_'+k] or '-' for k in ['hand_x','hand_y','palm_diameter','line_equiv'] for s in ['before','model']])
        items.extend(b)
    for i in range(0,len(items),16):sheet('key'+str(i//16),items[i:i+16])
    for n in ['wave','point','introduction','gestures-showcase']:
        z=sorted([r for r in read(n) if r['kind']=='exact'],key=lambda r:-float(r['before_whole_xor_pct']))
        sheet('peak-'+n,z[:8])
