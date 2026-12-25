import OpenImageIO as o,numpy as np,sys
out,cols=sys.argv[1],int(sys.argv[2]); T=[]
for f in sys.argv[3:]:
  a=o.ImageBuf(f); s=a.spec(); w=900; h=int(s.height*w/s.width); T.append(o.ImageBufAlgo.resize(a,roi=o.ROI(0,w,0,h,0,1,0,3)).get_pixels(o.FLOAT))
while len(T)%cols: T.append(np.zeros_like(T[0]))
g=np.concatenate([np.concatenate(T[i:i+cols],1) for i in range(0,len(T),cols)],0); o.ImageBuf(np.ascontiguousarray(g)).write(out,'uint8')
