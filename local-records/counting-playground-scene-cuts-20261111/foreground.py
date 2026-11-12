"""Foreground protection within clear green-lawn areas, independent of crop edge."""
import numpy as np
from scipy import ndimage as ndi
H,W=240,570
def matte(rgb):
 f=rgb.astype(np.float32);r,g,b=np.moveaxis(f,-1,0)
 score=(2*g-r-b)/(r+g+b+1)
 raw=score<.24
 candidate=ndi.binary_closing(raw,structure=np.ones((3,3)),border_value=0)
 # Preserve foreground at every crop boundary, and inside the crop.
 candidate[:2,:]=raw[:2,:];candidate[-2:,:]=raw[-2:,:]
 candidate[:,:2]=raw[:,:2];candidate[:,-2:]=raw[:,-2:]
 labels,n=ndi.label(candidate)
 sizes=np.bincount(labels.ravel())
 eligible=np.flatnonzero(sizes>=50);eligible=eligible[eligible!=0]
 if not len(eligible):return np.zeros(rgb.shape[:2],np.float32)

 fg=np.isin(labels,eligible)
 fg=ndi.binary_fill_holes(fg)
 return ndi.gaussian_filter(fg.astype(np.float32),.5)
