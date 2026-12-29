from check import *
from audit import raster
# Keep the same pose while comparing neighbouring frames' full colour states.
start=np.cumsum([0]+sizes[:len(draw)],dtype='i')
col=np.array(colors,'f')
offsets=[np.ctypeslib.as_array(positions[j],shape=(sizes[j],2)) for j in range(len(draw))]
with open('opacity.csv','w') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['mode','angle','changed_pixels','max_channel','rgb_sum'])
    for s in range(3):
        values[params.index('ParamHairMode')]=s
        for i in range(1441):
            values[params.index('ParamHairTurn')]=i/4
            call('UpdateModel',None,model)
            col[:,3]=alpha[:len(draw)]
            order=np.argsort(orders[:len(draw)]).astype('i')
            if i:
                points=np.concatenate(offsets)*np.array([512,-512],'f')+512
                d=np.abs(raster(start,points,col,order).astype('i')-raster(start,points,prior,prev))
                writer.writerow([s,i/4,(d.max(2)>20).sum(),d.max(),d.sum()])
            prior=col.copy()
            prev=order
