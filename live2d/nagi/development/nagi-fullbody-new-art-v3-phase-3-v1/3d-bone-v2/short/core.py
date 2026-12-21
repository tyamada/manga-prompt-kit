"""Render the approved sequence with premultiplied alpha for the vertical edit."""
from pathlib import Path
import json, numpy as np, subprocess as sp,sys
here=Path(__file__).resolve().parent
w,cub=map(Path,sys.argv[1:3])
w.mkdir(exist_ok=True,parents=True)
base=here.parent/'runtime'
source=here.parents[2]/'nagi-fullbody-new-art-v1/source/RenderComparison.java'
code=source.read_text('utf8').replace('W = 640, H = 960','W = 1280, H = 2048').replace('0xfff4f5f8','0').replace('W*H*3','W*H*4').replace('image[n]=0xff000000|','image[n]=(alpha+((bg>>>24)*inv+127)/255)<<24|').replace('rgb[3*i','rgb[4*i').replace('rgb[4*i+2]=','rgb[4*i+3]=(byte)(image[i]>>>24);rgb[4*i+2]=')
assert 'H = 2048' in code and 'alpha+((bg>>>24)' in code
(w/'RenderComparison.java').write_text(code,'utf8')
jar=cub/'lib/Live2DCubismCore.jar'
sp.run([sys.argv[3],'--release','17','-encoding','UTF-8','-cp',jar,'-d',w,w/'RenderComparison.java'],check=True)
tracks=json.loads((base/'motions/Sequence.motion3.json').read_text())['Curves']
a=np.array([c['Segments'][1::3] for c in tracks]).T
assert len(a)==567
np.savetxt(w/'seq.csv',a,delimiter=',',fmt='%.7g')
with (w/'core.raw').open('wb') as f:
 sp.run([cub/'jre/bin/java.exe','-Xmx2g','-Djava.library.path='+str(cub/'dll64'),'-cp',str(w)+';'+str(jar),'RenderComparison',next(base.glob('*.moc3')),base/'texture_0.png',w/'seq.csv',','.join(c['Id'] for c in tracks)],stdout=f,check=True)
assert (w/'core.raw').stat().st_size==567*1280*2048*4
