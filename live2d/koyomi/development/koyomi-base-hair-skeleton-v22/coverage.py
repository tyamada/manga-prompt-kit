import runpy
d=runpy.run_path('all-hair.py')
from model import *
frame=d['frame']
state=frame.__globals__
pic=d['template'](0)
state['colors'][:]=255
state['colors'][21]=0
report=[['angle','without_underlayer_px','visible_skin_px']]
for i in range(480,961,12):
    pair=[]
    for use in [False,True]:
        state['cap_mask']=cap_mask if use else lambda:np.zeros(len(F),bool)
        canvas,_=frame(0,i,pic,view[i],0,d['q'][i],d['h'][i,9])
        x=canvas[173+150:173+480,44+280:44+616].astype(float)
        mask=x[:,:,0]<95
        pair.append(int(mask.sum()))
    report.append([yaw[i],*pair])
write('coverage.csv',report)
print(report[6],report[36],max(v[2] for v in report[1:]))
