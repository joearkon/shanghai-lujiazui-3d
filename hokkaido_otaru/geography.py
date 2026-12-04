"""Shared WGS-84 local meters and Japan GSI DEM decoding (no height exaggeration)."""
import math
import numpy as np
LAT0, LON0 = 43.1977, 141.0018
MX, MY = 111320.0 * math.cos(math.radians(LAT0)), 110540.0
def project(lat, lon): return ((lon-LON0)*MX, (lat-LAT0)*MY)
def unproject(x, y): return (LAT0+y/MY, LON0+x/MX)
def decode_dem(rgb):
    a = np.asarray(rgb, dtype=np.int32)
    v = a[...,0]*65536+a[...,1]*256+a[...,2]
    return np.where(v==8388608, np.nan, np.where(v>8388608, v-16777216, v)*0.01)
def tilexy(lat,lon,z=13):
    return ((lon+180)/360*2**z, (1-math.asinh(math.tan(math.radians(lat)))/math.pi)/2*2**z)
class HeightField:
    def __init__(self,data):
        self.x0,self.y0,self.step=data['x0'],data['y0'],data['step']
        self.values=np.asarray(data['values'], dtype=float)
    def at(self,x,y):
        ny,nx=self.values.shape
        u=np.clip((x-self.x0)/self.step,0,nx-1)
        v=np.clip((y-self.y0)/self.step,0,ny-1)
        i,j=min(int(u),nx-2),min(int(v),ny-2); a,b=u-i,v-j
        return float((1-b)*((1-a)*self.values[j,i]+a*self.values[j,i+1])+b*((1-a)*self.values[j+1,i]+a*self.values[j+1,i+1]))
