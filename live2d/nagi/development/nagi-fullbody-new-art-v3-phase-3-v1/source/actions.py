from package_rig import *
from PIL import Image
attrs=[c['Id'] for c in read(run/'motions/ContinuityCheck.motion3.json')['Curves']]
a=np.loadtxt(w/'c1.csv',delimiter=',')[[45,144,241,350,453,531]]
assert attrs[2:4]==['ParamAngleY','ParamAngleZ']
samples=np.repeat(a,5,axis=0)
samples[:,2:4]=np.tile([[0,0],[7,0],[0,7],[7,7],[-7,-7]],(len(a),1))
frames=list(render(run,attrs,samples,'gestures'))
sheet=np.vstack([np.hstack([im[24:284,210:430] for im in frames[i:i+5]]) for i in range(0,len(frames),5)])
Image.fromarray(sheet).save(p/'actions.png')
# Monitor the torso under the head as well as the face itself.
with (p/'actions.csv').open('w',newline='') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['source_frame','Y','Z','face_pixels_over8','torso_pixels_over8'])
    for i,im in enumerate(frames):
        diff=np.abs(im.astype(np.int16)-frames[i-i%5]).max(2)
        writer.writerow([[45,144,241,350,453,531][i//5],*samples[i,2:4],
                         int((diff[40:210,210:430]>8).sum()),int((diff[245:400,160:480]>8).sum())])
