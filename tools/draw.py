# 색번호 그림에 한글 쓰기: 원문 지우기·낱말 줄바꿈·테두리
import re,functools,numpy as np
from PIL import Image,ImageDraw,ImageFont
G='C:/claude/utils/font/Galmuri-v2.40.3/'
FT={11:(G+'Galmuri11.ttf',12),9:(G+'Galmuri9.ttf',10),7:(G+'Galmuri7.ttf',8),14:(G+'Galmuri14.ttf',15),10:(G+'Galmuri11-Condensed.ttf',12)}
@functools.lru_cache(None)
def font(n): return ImageFont.truetype(*FT[n])
@functools.lru_cache(None)
def glyph(c,n):
    f=font(n);s=FT[n][1];im=Image.new('L',(s*2,s+4));d=ImageDraw.Draw(im);d.fontmode='1';d.text((0,0),c,255,font=f);return np.array(im)>0
OVER=[] # 넘침 기록
def adv(c,n,nx='',pv=''):
    if c==' ': return {11:5,9:4,7:2,14:6,10:4}[n]
    a=int(font(n).getlength(c))
    if c in '.,' and nx and nx not in ' )."\'' and not(nx.isdigit() and pv.isdigit()): a+=4   # 부호 뒤 공백은 자료에서 빼고 폭만 넉넉히
    if c in '?!' and nx and nx not in ' ?!)': a+=3
    return a
def runs(s): # {g:글} 색 표시
    o=[]
    for m in re.finditer(r'\{(\w):([^}]*)\}|([^{]+)',s):
        o+=[(c,m[1] or 'w') for c in (m[2] if m[1] else m[3])]
    return o
def width(r,n):
    if not r: return 0
    return sum(adv(c,n,r[i+1][0] if i+1<len(r) else '',r[i-1][0] if i else '') for i,(c,_) in enumerate(r))-1
def wrap(s,w,n=11,first=0):
    out=[]
    for pi,para in enumerate(s.split('\n')):
        r=runs(para);ind=first if pi==0 else 0;cur=[];k=0
        # 낱말 단위: 공백 앞, 또는 부호 뒤
        words=[];x=[]
        for i,(c,k_) in enumerate(r):
            if c==' ' and x and not all(q[0]==' ' for q in x): words.append(x);x=[(c,k_)]
            else:
                x.append((c,k_))
                if c in '.,?!' and i+1<len(r) and r[i+1][0] not in ' ).,?!0123456789' and not(c=='.' and r[i-1][0].isascii() and r[i-1][0].isalnum()): words.append(x);x=[]
        if x: words.append(x)
        for wd in words:
            t=cur+wd
            if cur and width(t,n)+(ind if not out or not cur_started(out,pi) else 0)>w:
                out.append((pi,cur));cur=[q for q in wd]
                while cur and cur[0][0]==' ': cur=cur[1:]
            else: cur=t
        out.append((pi,cur))
    return [c for _,c in out]
def cur_started(out,pi): return any(p==pi for p,_ in out)
class Pen:
    def __init__(s,I,pal,name=''): # pal: 행마다 (팔레트 배열) 함수 또는 배열
        s.I=I;s.pal=pal;s.name=name;s.over=[]
    def P(s,y): return s.pal(y) if callable(s.pal) else s.pal
    def ix(s,rgb,y):
        p=s.P(y).astype(int);return int(np.abs(p-np.array(rgb)).sum(1).argmin())
    def erase(s,x0,y0,x1,y1,cols=(),bg=None,tol=14):
        # 흰 글·테두리·색 글 번호를 바탕 번호로
        for y in range(y0,y1):
            p=s.P(y).astype(int);row=s.I[y,x0:x1];bad=set()
            for c in ((255,255,255),(8,8,8))+tuple(cols): bad|=set(np.flatnonzero(np.abs(p-np.array(c)).max(1)<=tol).tolist())
            blk=[int(v) for v in bad if (p[v]==0).all()];bad-=set(blk)
            m=np.isin(row,list(bad))
            if bg is None:
                q=row[~m]
                if len(q)==0: q=s.I[max(0,y-3):y+4,x0:x1].ravel();q=q[~np.isin(q,list(bad))]
                b=int(np.bincount(q).argmax())
            else: b=s.ix(bg,y)
            row[m]=b
    def put(s,r,x,y,cmap,n=11,out=(8,8,8),lim=None):
        H,W=s.I.shape;M=np.zeros((H+4,W+4),bool);C=np.zeros((H+4,W+4),int);keys=list(cmap);x0=x;tx=''.join(c for c,_ in r)
        for i,(c,k) in enumerate(r):
            if c!=' ':
                g=glyph(c,n);yy,xx=np.nonzero(g);a=yy+y-1+2;b=xx+x+2;ok=(a>=0)&(a<H+4)&(b>=0)&(b<W+4)
                if not ok.all() or (len(b) and b.max()-2>=W): s.over.append(('밖',tx,x))
                a=a[ok];b=b[ok];M[a,b]=True;C[a,b]=keys.index(k)
            x+=adv(c,n,r[i+1][0] if i+1<len(r) else '',r[i-1][0] if i else '')
        if lim is not None and x-1>lim: s.over.append(('폭',tx,x-1-lim))
        if out is not None:
            D=np.zeros_like(M)
            for dy in(-1,0,1):
                for dx in(-1,0,1): D|=np.roll(np.roll(M,dy,0),dx,1)
            D&=~M
            for a,b in zip(*np.nonzero(D[2:-2,2:-2])): s.I[a,b]=s.ix(out,a)
        for a,b in zip(*np.nonzero(M[2:-2,2:-2])): s.I[a,b]=s.ix(cmap[keys[C[a+2,b+2]]],a)
        return x
    def text(s,t,x,y,x1,cmap,n=11,first=0,pitch=16,maxl=99,out=(8,8,8),center=False,right=False):
        L=[]
        # 문단마다 앞 공백 하나 = 들여쓰기 12
        k=0
        for pi,para in enumerate(t.split('\n')):
            ind=(first if pi==0 else 0)+(12 if para.startswith(' ') else 0);para=para.strip(' ')
            R=wrap(para,x1-x,n,ind);w0=x1-x
            while len(R)>1 and width(R[-1],n)<40 and w0>(x1-x)*.6:   # 꼬리 낱말 혼자 남지 않게
                w0-=3;R2=wrap(para,w0,n,ind)
                if len(R2)>len(R): break
                if width(R2[-1],n)>=40 or w0<=(x1-x)*.6+3: R=R2;break
            for li,r in enumerate(R):
                xx=x+(ind if li==0 else 0);w=width(r,n)
                if center: xx=x+(x1-x-w)//2
                if right: xx=x1-w
                s.put(r,xx,y+k*pitch,cmap,n,out,x1);k+=1
        if k>maxl: s.over.append(('줄',t[:20],k-maxl))
        return k
