"""Replay the distributed model with the same curves; keep composited opacity separately."""
from pathlib import Path
import sys,json,subprocess as sp,numpy as np
out=Path(__file__).resolve().parent
dev=out.parents[3]
run=out.parents[1]/'runtime'
w,cub,jdk=[Path(p).resolve() for p in sys.argv[1:4]]
w.mkdir(exist_ok=True)
src=(dev/'nagi-fullbody-new-art-v1/source/RenderComparison.java').read_text('utf-8-sig').replace('H = 960','H = 1024')
src=src.replace('Arrays.fill(image,BG);','Arrays.fill(image,BG);byte[] cov=new byte[W*H];').replace('int bg=image[n], inv=255-alpha;', 'int bg=image[n], inv=255-alpha;cov[n]=(byte)(alpha+((cov[n]&255)*inv+127)/255);').replace('output.write(rgb);','output.write(rgb);output.write(cov);')
src=src.replace('var vertices = draw.getVertexPositions();','''var vertices = draw.getVertexPositions();
for(int ii=0;ii<vertices.length;ii++){
 String idd=draw.getIds()[ii];
 if(!idd.matches("Face|Nose|Lip_Top|Iris_L|Iris_R|Hair_Crown|Hair_Bang_Center|Shoulder_L|Sleeve_L|Forearm_L|Cuff_L|Hand_L|PalmR|OfferPalm|Shirt"))continue;
 double sx=0,sy=0;float[] coords=vertices[ii];
 for(int vj=0;vj<coords.length;vj+=2){sx+=coords[vj];sy+=coords[vj+1];}
 System.err.println("center,"+idd+","+(centerX+sx*2*scale/coords.length)+","+(centerY-sy*2*scale/coords.length)+","+draw.getOpacities()[ii]);
}''')
(w/'RenderComparison.java').write_text(src,encoding='utf8')
lib=cub/'lib/Live2DCubismCore.jar'
sp.run([jdk,'--release','17','-encoding','UTF-8','-cp',lib,'-d',w,w/'RenderComparison.java'],check=True)
cs=json.loads((run/'motions/Sequence.motion3.json').read_text())['Curves']
np.savetxt(w/'seq.csv',np.array([c['Segments'][1::3] for c in cs]).T[398:495],delimiter=',',fmt='%.7g')
with (w/'raw.bin').open('wb') as f,(w/'centres.txt').open('wb') as log:
 sp.run([cub/'jre/bin/java.exe','-Xmx2g','-Djava.library.path='+str(cub/'dll64'),'-cp',str(w)+';'+str(lib),'RenderComparison',next(run.glob('*.moc3')),','.join(str(p) for p in sorted(run.glob('texture_*.png'))),w/'seq.csv',','.join(c['Id'] for c in cs)],stdout=f,stderr=log,check=True)
assert (w/'raw.bin').stat().st_size==97*640*1024*4
