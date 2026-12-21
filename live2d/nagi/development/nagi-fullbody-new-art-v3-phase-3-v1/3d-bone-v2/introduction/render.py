from pathlib import Path
import sys,json,subprocess as sp,numpy as np
here=Path(__file__).resolve().parent
dev=here.parents[2]
voice=dev/'nagi-fullbody-new-art-v3-tracking-v19/preview/nagi-v19-introduction-ritsu.mp4'
N=1098
def timeline():
    f=np.arange(N)
    idx=np.zeros(N,int)
    for onset,a,b in [(14.83,15,96),(19.1,105,189),(23.45,198,278),(27.86,287,389),(32.36,398,494)]:
        j=round(onset*30)
        idx[j:j+b-a+1]=np.arange(a,b+1)
    return idx
if __name__=='__main__':
 w,cub=map(Path,sys.argv[1:3])
 base=here.parent/'runtime'
 source=dev/'nagi-fullbody-new-art-v1/source/RenderComparison.java'
 code=source.read_text('utf8').replace('W = 640, H = 960','W = 1280, H = 2048').replace('0xfff4f5f8','0').replace('W*H*3','W*H*4').replace('image[n]=0xff000000|','image[n]=(alpha+((bg>>>24)*inv+127)/255)<<24|').replace('rgb[3*i','rgb[4*i').replace('rgb[4*i+2]=','rgb[4*i+3]=(byte)(image[i]>>>24);rgb[4*i+2]=')
 code=code.replace('var indices =','Files.write(Path.of(args[4]),Arrays.asList(draw.getIds())); byte[] ids=new byte[W*H]; var indices =').replace('Arrays.fill(image,BG);','Arrays.fill(image,BG);Arrays.fill(ids,(byte)0);').replace('int bg=image[n]', 'if(alpha>=90)ids[n]=(byte)(i+1); int bg=image[n]').replace('output.write(rgb);','output.write(rgb);output.write(ids);')
 (w/'RenderComparison.java').write_text(code,'utf8')
 jar=cub/'lib/Live2DCubismCore.jar'
 sp.run([sys.argv[3],'--release','17','-encoding','UTF-8','-cp',jar,'-d',w,w/'RenderComparison.java'],check=True)
 tracks=json.loads((base/'motions/Sequence.motion3.json').read_text())['Curves']
 idx=timeline()
 vals={c['Id'][5:]:np.array(c['Segments'][1::3],float)[idx] for c in tracks}
 t=np.arange(N)/30
 signal=np.frombuffer(sp.check_output([sys.argv[4],'-loglevel','error','-i',voice,'-f','f32le','-']),'<f4')
 rms=np.array([np.mean(signal[max(0,i*800-180):i*800+620]**2)**.5 for i in range(N)])
 lip=np.clip((rms-.004)/np.percentile(rms,94),0,1)**.68
 form=lip*.26
 q=json.loads((dev/'nagi-angle-xyz-v30/narration-v2-accent-preview-3-query.json').read_text('utf8'))
 z=.24+q['prePhonemeLength']
 for phrase in q['accent_phrases']:
    for m in phrase['moras']+([phrase['pause_mora']] if phrase['pause_mora'] else []):
        z+=(m['consonant_length'] or 0)/q['speedScale']
        end=z+m['vowel_length']/q['speedScale']
        mask=(t>=z)&(t<end)
        a,b={'a':(1,.18),'i':(.48,.54),'u':(.42,-.4),'e':(.77,.38),'o':(.87,-.53),'N':(.13,-.15)}.get(m['vowel'],(.22,0))
        lip[mask]*=a;form[mask]=b
        z=end
 vals['MouthOpenY']=np.convolve(lip,[.19,.62,.19],'same')
 vals['MouthForm']=np.convolve(form,[.25,.5,.25],'same')
 vals['Breath']=.5-.49*np.cos(t*1.7)
 fade=np.clip((13.8-t)/1.4,0,1)
 vals['AngleX']+=fade*4*np.sin(t*1.07)
 vals['AngleY']+=fade*1.9*np.sin(t*2)
 vals['AngleZ']+=fade*1.8*np.sin(t*1.25)
 vals['EyeBallX']+=fade*.23*np.sin(t*1.62)
 vals['MouthSmile']=np.maximum(vals['MouthSmile'],.32*fade)
 for sec in [1.92,5.34,8.93,12.98,18.15,22.51,27.06,31.34,35.95]:
    for s in 'RL':vals['Eye'+s+'Open']*=np.clip((abs(t-sec)-.029)/.093,0,1)
 np.savetxt(w/'seq.csv',np.array(list(vals.values())).T,delimiter=',',fmt='%.7g')
 with (w/'core.raw').open('wb') as f:
    sp.run([cub/'jre/bin/java.exe','-Xmx2g','-Djava.library.path='+str(cub/'dll64'),'-cp',str(w)+';'+str(jar),'RenderComparison',next(base.glob('*.moc3')),base/'texture_0.png',w/'seq.csv',','.join('Param'+k for k in vals),w/'ids.txt'],stdout=f,check=True)
 assert (w/'core.raw').stat().st_size==N*1280*2048*5
