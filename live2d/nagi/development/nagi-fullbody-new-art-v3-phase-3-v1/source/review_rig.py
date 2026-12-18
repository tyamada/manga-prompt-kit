from package_rig import *
from PIL import Image, ImageFont, ImageDraw
import cv2
axes=['ParamAngleX','ParamAngleY','ParamAngleZ']
expressions={f.name.split('.')[0]:read(f)['Parameters'] for f in sorted((run/'expressions').glob('*.json'))}
attrs=axes+['ParamEyeLOpen','ParamEyeROpen']+sorted({v['Id'] for e in expressions.values() for v in e})
def parameters(x,y,z,name='Neutral',opening=1.0,talk=0.0):
    a={k['Id']:k['Value'] for k in expressions[name]}
    a['ParamMouthOpenY']=max(talk,a.get('ParamMouthOpenY',0))
    return [x,y,z,opening,opening]+[a.get(k,0) for k in attrs[5:]]
def verify():
    samples=[];desc=[]
    for name in expressions:
        for x in [0,-16,-12,-6,6,12,16]:
            for y,z in [(0,0),(7,0),(-7,0),(0,7),(0,-7),(7,7),(-7,7),(7,-7),(-7,-7)]:
                desc.append([name,x,y,z]);samples.append(parameters(x,y,z,name))
    np.savetxt(w/'follow.csv',samples,delimiter=',',fmt='%.9g')
    raw=sp.check_output(java+['Follow',str(next(run.glob('*.moc3'))),str(w/'follow.csv'),','.join(attrs)])
    rows=[]
    for l in raw.decode().splitlines():
        n,id,shift,error=l.split(',')
        rows.append([*desc[int(n)],id,float(shift),float(error)])
    with (p/'follow.csv').open('w',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows([['expression','X','Y','Z','part','max_shift_px','max_error_px'],*rows])
    print('max errors',sorted(rows,key=lambda x:-x[-1])[:3],flush=True)
    for name,x,y,z in desc:
        found={r[4] for r in rows if r[:4]==[name,x,y,z] and r[5]>.01}
        if y or z:
            assert {'IrisR','IrisL'} <= found and found & {'Lip','OriginalRoundMouth','SpeechUpperLip','SpeechLowerLip'},(name,x,y,z,found)
            assert {'BrowR','BrowL'} <= found or {'ThinkingBrowR','ThinkingBrowL'} <= found,(name,found)
    assert max(r[-1] for r in rows)<.01
    print('front',[r for r in rows if r[0]=='Neutral' and r[1]==0 and (r[2:4] in [[7,0],[0,7]])],flush=True)
def contact():
    samples=[parameters(x,y,z) for x in (0,-12,12) for y,z in ((0,0),(-7,0),(7,0),(0,-7),(0,7),(-7,7),(7,-7))]
    frames=list(render(run,attrs,samples,'poses'))
    img=Image.new('RGB',(7*220,3*260+44),'#16233a')
    draw=ImageDraw.Draw(img)
    for j,t in enumerate(['Y 0   Z 0','Y -7','Y +7','Z -7','Z +7','Y -7   Z +7','Y +7   Z -7']):
        draw.text((j*220+110,22),t,anchor='mm',fill='white',font_size=18)
    for j,frame in enumerate(frames):
        x=220*(j%7);y=44+260*(j//7)
        img.paste(Image.fromarray(frame[24:282,210:430]),(x,y))
        draw.text((x+6,y+6),'X '+str(samples[j][0]),fill='#16233a',font_size=15)
    img.save(p/'poses.png')
def movie():
    ff=sys.argv[3]
    movie=p/'face-yz.mp4'
    fps=30
    samples=[]
    for n in range(361):
        phase=n//90
        q=(n%90)/90
        v=7*np.sin(2*np.pi*q)
        x,y,z=[(0,v,0),(0,0,v),(-12*np.sin(np.pi*q)**2,v,-v),(12*np.sin(np.pi*q)**2,v,v),(0,0,0)][phase]
        blink=min(1,abs(n%90-68)/2)
        talk=.75*np.sin(6*np.pi*q)**2 if phase>=2 else 0
        samples.append(parameters(x,y,z,opening=blink,talk=talk))
    enc=sp.Popen([ff,'-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x648','-r','30','-i','-','-an','-c:v','libx264','-crf','14','-pix_fmt','yuv420p','-movflags','+faststart',str(movie)],stdin=sp.PIPE)
    panel=Image.new('RGB',(1080,648),'#16233a')
    font=ImageFont.truetype('meiryob.ttc',24)
    small=ImageFont.truetype('meiryo.ttc',18)
    draw=ImageDraw.Draw(panel)
    for x,t in [(270,'フェーズ2.5   v195'),(810,'フェーズ3   v1')]:
        draw.text((x,32),t,font=font,anchor='mm',fill='#91eed7' if x>540 else 'white')
    draw.text((24,619),'瀬尾凪  /  こまいろ日和・校内くらし試作部  /  CC BY 4.0',font=small,anchor='lm',fill='white')
    for k,(a,b) in enumerate(zip(render(base,attrs,samples,'old'),render(run,attrs,samples,'new'),strict=True)):
        board=np.array(panel)
        for i,im in enumerate([a,b]):
            board[64:592,6+i*540:534+i*540]=cv2.resize(im[20:284,188:452],(528,528),interpolation=cv2.INTER_CUBIC)
        cv2.putText(board,'X %+05.1f    Y %+04.1f    Z %+04.1f'%tuple(samples[k][:3]),(665,627),cv2.FONT_HERSHEY_SIMPLEX,.65,(145,238,215),1,cv2.LINE_AA)
        enc.stdin.write(board.tobytes())
    enc.stdin.close()
    assert enc.wait()==0
    sp.run([ff,'-loglevel','error','-xerror','-i',str(movie),'-f','null','-'],check=True)
verify()
contact()
movie()
