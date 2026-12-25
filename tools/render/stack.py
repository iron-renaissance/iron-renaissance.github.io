# stack pngs vertically on green: args out in...
import bpy, sys, numpy as np
a=sys.argv[sys.argv.index('--')+1:]; L=[]
for f in a[1:]:
    i=bpy.data.images.load(f); w,h=i.size; p=np.empty(w*h*4,np.float32); i.pixels.foreach_get(p); p=p.reshape(h,w,4); q=p[...,3:]; L.append(np.concatenate([p[...,:3]*q+np.array([.30,.36,.17])*(1-q),np.ones((h,w,1))],2))
W=max(x.shape[1] for x in L); L=[np.pad(x,((0,0),(0,W-x.shape[1]),(0,0)),constant_values=1) for x in L]; m=np.concatenate(L[::-1],0).astype(np.float32)
o=bpy.data.images.new('o',W,m.shape[0]); o.pixels.foreach_set(m.ravel()); o.filepath_raw=a[0]; o.file_format='PNG'; o.save()
