# 이어진 그림들을 이음선(텍스처 페이지 마지막 줄·칸) 빼고 한 장으로 붙이고, 고친 뒤 제자리로 되돌림
import sys,numpy as np;sys.path.insert(0,'tools');import tim
def seam(t):
    I=t['img'];H,W=I.shape;b=16//t['bpp'];base=(t['xy'][0]%64)*b;pw=64*b
    X=[x for x in range(W-1) if (base+x)%pw==pw-1 and len(set(I[:,x].tolist()))==1];Y=[y for y in range(H) if (t['xy'][1]+y)%256==255 and len(set(I[y].tolist()))==1]
    return X,Y
class Canvas:
    def __init__(s,ts,dropx=True):
        s.ts=ts;s.m=[];P=[]
        for t in ts:
            X,Y=seam(t);xs=[x for x in range(t['img'].shape[1]) if x not in X or not dropx];ys=[y for y in range(t['img'].shape[0]) if y not in Y or not dropx];s.m.append((np.array(ys),np.array(xs)));P.append(t['img'][np.ix_(ys,xs)])
        assert len({p.shape[1] for p in P})==1,[p.shape for p in P]
        s.h=[p.shape[0] for p in P];s.I=np.vstack(P).copy();s.O=s.I.copy();p=tim.c15(ts[0]['cl'].reshape(-1)).astype(int);s.p=p
        for t in ts[1:]:
            q=tim.c15(t['cl'].reshape(-1)).astype(int)
            if not np.array_equal(q,p): s.multi=True
    def back(s):
        y=0;R=[]
        for t,(ys,xs),h in zip(s.ts,s.m,s.h):
            a=t['img'].copy();a[np.ix_(ys,xs)]=s.I[y:y+h];y+=h;R.append(a)
        return R
def pack(a,bpp):
    a=a.astype('u1');return (a[:,::2]|a[:,1::2]<<4).tobytes() if bpp==4 else a.tobytes()
