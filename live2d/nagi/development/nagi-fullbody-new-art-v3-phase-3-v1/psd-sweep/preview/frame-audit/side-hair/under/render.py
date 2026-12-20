from pathlib import Path
import sys,subprocess as sp,json,numpy as np
out=Path(__file__).resolve().parent
root=out.parents[3]
w,cub,jdk=map(Path,sys.argv[1:4])
w.mkdir(exist_ok=True,parents=True)
run=root/'runtime'
src=(root.parents[1]/'nagi-fullbody-new-art-v1/source/RenderComparison.java').read_text('utf-8-sig').replace('H = 960','H = 1024')
src=src.replace('RenderComparison','UnderLocks').replace('Arrays.fill(image,BG);','Arrays.fill(image,BG);byte[] data=new byte[240*320*12];')
src=src.replace('for (int i : order) {','''for (int i : order) {
                    String id=draw.getIds()[i];
                    int kind=id.startsWith("Hair_Temple")?1:id.startsWith("Hair_Cheek")?2:id.startsWith("Hair_Fall")||id.startsWith("Add_LockJoin")?3:id.startsWith("Hair_Bang")?4:id.equals("Face")||id.equals("Add_Skin")||id.equals("Add_ForeheadBlend")?5:id.startsWith("Ear_")||id.startsWith("Add_Ear")?6:id.equals("Neck")||id.equals("Add_UnderJaw")?7:id.startsWith("Hair_Back")||id.startsWith("Add_Back")||id.equals("HairLining")||id.equals("RearSupport")?8:(id.equals("FringeUnder")||id.startsWith("TempleFill"))?9:10;
                    int hide=Integer.parseInt(args[4]);
                    if(((hide&1)!=0&&kind<=2)||((hide&2)!=0&&kind==3))continue;''')
src=src.replace('int n=y*W+x;', 'if(x<200||x>=440||y<50||y>=370)continue;int n=y*W+x;')
src=src.replace('if(alpha==0)continue;', '''if(alpha==0)continue;
                            int at=((y-50)*240+x-200)*12;
                            if(alpha>=128)data[at+3]=(byte)kind;
                            if(kind<=7)data[at+3+kind]=(byte)Math.max(alpha,data[at+3+kind]&255);
                            data[at+11]=(byte)(alpha+((data[at+11]&255)*(255-alpha)+127)/255);''')
src=src.replace('output.write(rgb);','''for(int y=50;y<370;y++)System.arraycopy(rgb,(y*W+200)*3,rgb,(y-50)*240*3,720);
                for(int i=0;i<240*320;i++)System.arraycopy(rgb,i*3,data,i*12,3);
                output.write(data);''')
(w/'UnderLocks.java').write_text(src,encoding='utf8')
lib=cub/'lib/Live2DCubismCore.jar'
sp.run([jdk,'--release','17','-encoding','UTF-8','-cp',lib,'-d',w,w/'UnderLocks.java'],check=True)
cs=json.loads((run/'motions/Sequence.motion3.json').read_text())['Curves']
np.savetxt(w/'seq.csv',np.array([c['Segments'][1::3] for c in cs]).T[398:495],delimiter=',',fmt='%.7g')
for mode in range(2):
 if mode:run=root.parent/'psd-temple/runtime'

 path=w/f'{mode}.bin'
 with path.open('wb')as f:
    sp.run([cub/'jre/bin/java.exe','-Xmx1g','-Djava.library.path='+str(cub/'dll64'),'-cp',str(w)+';'+str(lib),'UnderLocks',next(run.glob('*.moc3')),','.join(str(p)for p in sorted(run.glob('texture_*.png'))),w/'seq.csv',','.join(c['Id'] for c in cs),'0'],stdout=f,check=True)
 assert path.stat().st_size==97*320*240*12
