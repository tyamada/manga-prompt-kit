from source8 import *
def arrange(meshes):
    # Rear layers follow the order of the last painted occurrence in each source view.
    az=np.arange(1440)/4
    def ramp(a,b):
        t=np.clip((az-a)/(b-a),0,1)
        return t*t*(3-2*t)
    strength=ramp(95,121)*ramp(265,239)
    for j,n in enumerate(names):
        a=meshes[n+'Band0'][1];b=meshes[n+'Band1'][1]
        # Continuous three-column strip with one shared middle row.
        geom=np.column_stack([a,b[:,7:]]).astype('>f4')
        z=.4*a[:,0]+.6*b[:,0]
        del meshes[n+'Band0'],meshes[n+'Band1']
        meshes[n+'Strip']=(palette[n],geom)
        if n.startswith('B'):
            rank=[]
            for k in (135,180,225):
                layers=[g.get('data-lock') for g in ET.parse(art/'locks/all'/f'{k}.svg').iter() if 'data-lock' in g.attrib]
                rank.append(950-12*layers[::-1].index(n))
            rear=rank[0]+(rank[1]-rank[0])*ramp(149,179)+(rank[2]-rank[1])*ramp(181,211)
            z=z*(1-strength)+strength*rear
        for key,(c,arr) in meshes.items():
            if key.startswith(n):
                order=z
                if 'Fan' in key:
                    # Repeated colours in the rear artwork represent distinct surfaces.
                    k,_,_=extras[int(key.split('Fan')[1])]
                    if k in (3,4,5):
                        slot=[t for t,(angle,l,_) in enumerate(extras) if angle==k and l==j].index(int(key.split('Fan')[1]))
                        layers=[g.get('data-lock') for g in ET.parse(art/'locks/all'/f'{45*k}.svg').iter() if 'data-lock' in g.attrib]
                        hits=[r for r,l in enumerate(layers) if l==n]
                        if (k,n) in [(3,'B8'),(5,'B1')]:slot+=1
                        order=z-12*(hits[-1]-hits[slot])*strength
                arr[:,0]=np.rint(order)
