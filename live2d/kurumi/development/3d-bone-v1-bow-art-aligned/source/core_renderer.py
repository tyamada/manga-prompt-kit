"""Render the two checked motions side by side using Cubism Core mesh data."""
import ctypes as ct
import json
from pathlib import Path
import subprocess
import sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from core_model import CORE, Model, value_at

SCALE=.55

class Renderer(Model):
    def __init__(self,directory,*,fixed_raster_origin=False):
        self.fixed_raster_origin=fixed_raster_origin
        super().__init__(CORE,next(directory.glob('*.moc3')))
        ptr=ct.POINTER
        self.uv=self.read('GetDrawableVertexUvs',ptr(ptr(ct.c_float)))
        self.index_counts=self.read('GetDrawableIndexCounts',ptr(ct.c_int))
        self.indices=self.read('GetDrawableIndices',ptr(ptr(ct.c_ushort)))
        self.order=self.read('GetRenderOrders',ptr(ct.c_int))
        texture_indices=self.read('GetDrawableTextureIndices',ptr(ct.c_int))
        self.texture_indices=list(texture_indices[:len(self.ids)])
        self.mask_counts=self.read('GetDrawableMaskCounts',ptr(ct.c_int))
        self.masks=self.read('GetDrawableMasks',ptr(ptr(ct.c_int)))
        self.flags=self.read('GetDrawableConstantFlags',ptr(ct.c_ubyte))
        xy,origin,ppu=(ct.c_float*2)(),(ct.c_float*2)(),ct.c_float()
        self.call('ReadCanvasInfo',None,(ct.c_void_p,ptr(ct.c_float),ptr(ct.c_float),ptr(ct.c_float)),
                  self.model,xy,origin,ct.byref(ppu))
        self.size=tuple(round(i*SCALE) for i in xy)
        self.origin=np.array(origin[:])*SCALE
        self.unit=ppu.value*SCALE
        refs=json.loads(next(directory.glob('*.model3.json')).read_text())['FileReferences']
        self.atlases=[np.array(Image.open(directory/p).convert('RGBA')) for p in refs['Textures']]
        self.cached={}

    def raster(self,i):
        coords=tuple(self.positions[i][:self.counts[i]*2])
        if i in self.cached and self.cached[i][0]==coords:
            return self.cached[i][1]
        point=np.float32(coords).reshape(-1,2)*[self.unit,-self.unit]+self.origin
        tex=self.atlases[self.texture_indices[i]]
        uv=np.float32(self.uv[i][:len(coords)]).reshape(-1,2)
        uv[:,1]=1-uv[:,1]
        uv=uv*np.float32(tex.shape[1::-1])-.5
        low=np.maximum(0,np.floor(point.min(axis=0)).astype(int)-2)
        if self.fixed_raster_origin:
            low=np.zeros(2,dtype=int)
        high=np.minimum(self.size,np.ceil(point.max(axis=0)).astype(int)+2)
        w,h=high-low
        if min(w,h)<=0:
            return None
        out=np.zeros((h,w,4),np.uint8)
        for j in range(0,self.index_counts[i],3):
            tri=np.asarray(self.indices[i][j:j+3])
            dst=np.float32(point[tri]-low)
            if abs(cv2.contourArea(dst))<1e-6:
                continue
            affine=cv2.getAffineTransform(np.float32(uv[tri]),dst)
            x0,y0=np.maximum(0,np.floor(dst.min(axis=0)-1).astype(int))
            x1,y1=np.minimum((w,h),np.ceil(dst.max(axis=0)+1).astype(int))
            if x1<=x0 or y1<=y0:
                continue
            affine[:,2]-=[x0,y0]
            size=(x1-x0,y1-y0)
            patch=cv2.warpAffine(tex,affine,size)
            matte=np.zeros(size[::-1],np.uint8)
            cv2.fillConvexPoly(matte,np.int32(np.round((dst-[x0,y0])*256)),1,shift=8)
            out[y0:y1,x0:x1][matte!=0]=patch[matte!=0]
        result=(tuple(low),out)
        self.cached[i]=(coords,result)
        return result

    def render(self,values):
        self.pose(values)
        frame=Image.new('RGBA',self.size)
        for i in sorted(range(len(self.ids)),key=lambda i:self.order[i]):
            opacity=self.opacity[i]
            if opacity<.002:
                continue
            raster=self.raster(i)
            if raster is None:
                continue
            loc,rgba=raster
            image=Image.fromarray(rgba)
            alpha=image.getchannel('A')
            if self.mask_counts[i]:
                combined=np.zeros(rgba.shape[:2],np.uint8)
                for source in self.masks[i][:self.mask_counts[i]]:
                    mask=self.raster(source)
                    if mask is None:
                        continue
                    (x,y),part=mask
                    dx,dy=x-loc[0],y-loc[1]
                    a,b=max(0,dx),max(0,dy)
                    c,d=min(combined.shape[1],dx+part.shape[1]),min(combined.shape[0],dy+part.shape[0])
                    if c>a and d>b:
                        np.maximum(combined[b:d,a:c],part[b-dy:d-dy,a-dx:c-dx,3],out=combined[b:d,a:c])
                if self.flags[i]&8:
                    combined=255-combined
                alpha=Image.fromarray((np.asarray(alpha,dtype=np.uint16)*combined//255).astype(np.uint8))
            if opacity<.999:
                alpha=alpha.point(lambda p:round(p*opacity))
            image.putalpha(alpha)
            frame.alpha_composite(image,loc)
        return frame
