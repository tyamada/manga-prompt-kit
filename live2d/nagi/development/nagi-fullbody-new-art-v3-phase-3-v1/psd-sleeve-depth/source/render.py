from pathlib import Path
import sys,numpy as np,subprocess as sp
from PIL import Image
w,cub=map(Path,sys.argv[1:3])
java=[str(cub/'jre/bin/java.exe'),'-Xmx2g','-Djava.library.path='+str(cub/'dll64'),'-cp',str(w)+';'+str(cub/'lib/Live2DCubismCore.jar')]
def render(keys,rows):
    np.savetxt(w/'sample.csv',rows,delimiter=',',fmt='%.7g')
    a=sp.check_output(java+['RenderComparison',str(w/'nagi-phase3-v1-sleeve-depth.moc3'),','.join(str(x) for x in sorted(w.glob('texture_*.png'))),str(w/'sample.csv'),','.join('Param'+k for k in keys)])
    return np.frombuffer(a,np.uint8).reshape(-1,1024,640,3)
