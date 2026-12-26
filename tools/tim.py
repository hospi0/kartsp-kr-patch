import struct,numpy as np
def parse(b,o=0):
    "TIM → dict(bpp,cl(팔레트 배열 h×w u16),cxy,cpos,img(h×w 값),xy,pos,end); 아니면 None"
    if b[o:o+4]!=b'\x10\0\0\0' or o+20>len(b): return None
    f,=struct.unpack('<I',b[o+4:o+8])
    if f&~0xf or (f&7)>3: return None
    p=o+8;r=dict(o=o,bpp=(4,8,16,24)[f&7],cl=None)
    if f&8:
        n,x,y,w,h=struct.unpack('<IHHHH',b[p:p+12])
        if n!=12+w*h*2 or p+n>len(b) or not w*h: return None
        r['cl']=np.frombuffer(b[p+12:p+n],'<u2').reshape(h,w).astype(int);r['cxy']=(x,y);r['cpos']=p+12;p+=n
    n,x,y,w,h=struct.unpack('<IHHHH',b[p:p+12])
    if n<12+w*h*2 or n>14+w*h*2+4 or not w*h or p+12+w*h*2>len(b): return None
    d=np.frombuffer(b[p+12:p+12+w*h*2],'u1');r['xy']=(x,y);r['pos']=p+12;r['w16']=w
    if r['bpp']==4: d=np.stack([d&15,d>>4],1).reshape(h,w*4)
    elif r['bpp']==8: d=d.reshape(h,w*2)
    elif r['bpp']==16: d=np.frombuffer(d.tobytes(),'<u2').reshape(h,w)
    else: d=d[:h*(w*2//3*3)].reshape(h,-1,3) if (w*2)%3==0 else d.reshape(h,w*2)[:,:w*2//3*3].reshape(h,-1,3)
    r['img']=d;r['end']=p+n;return r
def c15(v): v=np.asarray(v);return np.stack([(v&31)*255//31,(v>>5&31)*255//31,(v>>10&31)*255//31],-1).astype('u1')
def rgb(t,k=0):
    if t['bpp']==24: return t['img']
    if t['bpp']==16: return c15(t['img'])
    if t['cl'] is None: g=t['img'];return np.repeat((g*(255//g.max() if g.max() else 1)).astype('u1')[...,None],3,2)
    c=t['cl'].reshape(-1);n=1<<t['bpp'];c=c[k*n:k*n+n];c=np.pad(c,(0,n-len(c)));return c15(c)[t['img']]
def scan(b):
    o=0;L=[]
    while True:
        o=b.find(b'\x10\0\0\0',o)
        if o<0: return L
        t=parse(b,o)
        if t: L.append(t);o=t['end']
        else: o+=4
