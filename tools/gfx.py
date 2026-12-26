# 글자 그림 한글화(2편·스페셜 공용). all_(d) → [(파일, 번호, TIM, 새 그림배열)]
import sys,cv2,numpy as np;sys.path.insert(0,'tools');import psx,tim,draw
from PIL import Image,ImageDraw,ImageFont
EB='C:/claude/utils/font/nanum-gothic/NanumGothicExtraBold.ttf'
VS=[['야아,너를 또 만나다니','정말 기쁜걸!','네 주행에는 사람을','설레게 하는 뭔가가','있어.','어때,나랑 한판','겨뤄 보지 않을래?'],
['아주 조금 내가 더','앞을 내다본 모양이야.','남보다 빨리 달리는','비결은 최고의 주행을','찾는 노력을 아끼지','않는 거야.','그럼,네 도전을','기다리고 있을게……'],
['이야,내가 졌어.','정말 너한테는','놀랄 수밖에 없네.','이 멋진 날의 기념으로','내 카트를 받아 줬으면','좋겠어.','기회가 되면 또','함께 달리자.'],
['야아,축하해.','보고 있자니 정말 멋진','대결이었어.','하지만 내 경험으로 보면','챔피언으로서 네 싸움은','지금부터가 진짜일 거야.','네 이 감각이 진짜라면','넌 내 강적이 될지도','모르겠는걸.']]
CARD=['모드를 선택해 주세요','저장할 파일을 선택해 주세요','저장할까요?','저장이 끝났습니다','로드할 파일을 선택해 주세요','로드가 끝났습니다','포맷되어 있지 않습니다','포맷할까요?','에러가 발생했습니다','빈 블록이 부족합니다','메모리 카드가 없습니다','저장 데이터가 손상되었습니다']
def bits(shape,t,x,y,n):
    a=np.zeros(shape,bool);r=draw.runs(t)
    for i,(c,_) in enumerate(r):
        if c!=' ':
            for p,q in zip(*np.nonzero(draw.glyph(c,n))):
                assert 0<=y+p-1<shape[0] and 0<=x+q<shape[1],(t,c,y+p-1,x+q)
                a[y+p-1,x+q]=1
        x+=draw.adv(c,n,r[i+1][0] if i+1<len(r) else '',r[i-1][0] if i else '')
    return a
dl=lambda a,k=3:cv2.dilate(a.astype('u1'),np.ones((k,k),'u1'))>0
def vs(d,names):
    Q=[[tim.scan(d.get(f))[0] for f in p] for p in names];SH=[0,0,0,4];X=[]
    P=[[tim.c15(t['cl'].ravel()).astype(int) for t in q] for q in Q];R=[np.hstack([p[t['img']] for p,t in zip(pp,q)]) for pp,q in zip(P,Q)]
    al=np.stack([np.roll(r,s,0) for r,s in zip(R,SH)]);M=[]   # 같은 바탕 무늬끼리 맞춤
    for r in al: w=r.min(2)>185;w[:,:182]=0;w[:40]=0;w[215:]=0;M.append(dl(w))
    M=np.stack(M);out=[]
    for k in range(4):
        n=al[k].copy();hole=M[k].copy()
        for j in range(4):
            if j!=k: u=hole&~M[j];n[u]=al[j][u];hole&=~u
        left=hole.sum()
        if left:   # 돌결이라 가까운 깨끗한 점을 골라 메움
            rng=np.random.default_rng(k);src=n.copy();bad=M[k]&hole
            for yy,xx in zip(*np.nonzero(hole)):
                for r in range(200):
                    q=5+r//40;u,v=yy+rng.integers(-q,q+1),xx+rng.integers(-q,q+1)
                    if 0<=u<256 and 184<=v<320 and not hole[u,v]: n[yy,xx]=src[u,v];break
                else: raise SystemExit('메울 점 없음')
        n=np.roll(n,-SH[k],0);y=41-SH[k]+(0)
        ch=np.roll(M[k],-SH[k],0);ys=np.flatnonzero((R[k].min(2)>185)[36:215,184:].any(1))+36;y=int(ys[0])
        T=np.zeros(ch.shape,bool)
        for i,l in enumerate(VS[k]):
            w=draw.width(draw.runs(l),11);assert 184+w<=319,(l,w);T|=bits(ch.shape,l,184,y+16*i,11)
        o=dl(T);n[o]=(8,8,8);n[T]=(255,255,255);ch|=o
        for (t,p,x0) in zip(Q[k],P[k],(0,256)):
            a=t['img'].copy();ok=np.flatnonzero(t['cl'].ravel()!=0);c=ch[:,x0:x0+a.shape[1]]
            for yy,xx in zip(*np.nonzero(c)): a[yy,xx]=ok[np.abs(p[ok]-n[yy,xx0]).sum(1).argmin()] if (xx0:=x0+xx) or 1 else 0
            out.append((names[k][0 if x0==0 else 1],0,t,a))
        print('세나',k+1,'메운 점',int(left),'첫 줄',y)
    return out
def card(t,s,fg,bg):
    a=np.full_like(t['img'],bg);L=s.split('|')
    for i,l in enumerate(L): assert draw.width(draw.runs(l),11)<=175,l;a[bits(a.shape,l,0,2+16*i,11)]=fg
    return a
def grad(t,s,box,px,y,bg,ol=None,x=None,al='c'):
    # 줄마다 원래 글자가 쓰던 색을 물려받아 굵은 글자로 다시 씀
    x0,y0,x1,y1=box;I=t['img'];a=I.copy();R=I[y0:y1,x0:x1];f=ImageFont.truetype(EB,px*4);w=f.getlength(s)/4;sx=min(1,(x1-x0-2)/w);w*=sx
    im=Image.new('L',(int(I.shape[1]*4/sx)+8,I.shape[0]*4));xx=(x0+x1-w)/2 if al=='c' else x0+1;ImageDraw.Draw(im).text((xx*4/sx,y*4),s,font=f,fill=255);m=np.asarray(im.resize((I.shape[1],I.shape[0]),Image.BOX,box=(0,0,I.shape[1]*4/sx,I.shape[0]*4)))>120
    G=[];p=tim.c15(t['cl'].ravel()[:16]).astype(int)
    for r in R:
        q=r[(r!=bg)&(p[r].max(1)>185)];G.append(int(np.bincount(q).argmax()) if len(q) else -1)
    v=[k for k,g in enumerate(G) if g>=0];G=[G[min(v,key=lambda z:abs(z-k))] for k in range(len(G))]
    a[y0:y1,x0:x1]=bg
    if ol:
        o=dl(m)
        a[o]=ol[0]
    ys=np.nonzero(m)[0];print(s,'행',ys.min(),ys.max(),'열',np.nonzero(m)[1].min(),np.nonzero(m)[1].max(),'눌림 %.2f'%sx)
    for p,q in zip(*np.nonzero(m)): a[p,q]=G[min(max(p-y0,0),len(G)-1)]
    return a
def all2(d):
    R=vs(d,[(f'TIM/SPRITE2/VS{k}_00.TIM',f'TIM/SPRITE2/VS{k}_01.TIM') for k in range(1,5)])
    for i in range(11):
        f=f'TIM/SPRITE/CARD{i}.TIM';t=tim.scan(d.get(f))[0];R.append((f,0,t,card(t,CARD[i],1,13)))
    A,B=[tim.scan(d.get(f'YAMAHA/YAMAHA{i}.BLK')) for i in(0,1)];F0,F1='YAMAHA/YAMAHA0.BLK','YAMAHA/YAMAHA1.BLK'
    N=('숍 리스트','파츠 데이터베이스','라이선스 문제집')
    for i,s in enumerate(N):
        t=A[3+i];bg=int(np.bincount(t['img'].ravel()).argmax());R.append((F0,3+i,t,grad(t,s,(4,1,172,23),19,2,bg)))
        t=B[12+i];sub=t['img'][:, 60:150];bg=int(t['img'][2,(52,38,38)[i]]) if 0 else int(np.bincount(sub.ravel()).argmax());bx=((51,0,165,22),(38,0,177,22),(38,0,177,22))[i];R.append((F1,12+i,t,grad(t,s,bx,19,1,bg)))
    for i,s in enumerate(('킨키','칸토','홋카이도·토호쿠','츄고쿠·시코쿠·큐슈','츄부')):
        t=A[6+i];bg=int(np.bincount(t['img'].ravel()).argmax());R.append((F0,6+i,t,region(t,s,bg)))
    t=B[11];R.append((F1,11,t,db(t)))
    t=B[19];R.append((F1,19,t,flag(t)))
    R.append(title(d));return R
def region(t,s,bg):
    a=t['img'].copy();x1=121 if '큐슈' in s else 116;R=a[:,:x1].copy();a[:,:x1]=bg;p=tim.c15(t['cl'].ravel()[:16]).astype(int);n=14
    if draw.width(draw.runs(s),n)>x1-4: n=11
    m=bits(a.shape,s,2,3 if n==11 else 1,n);G=[]
    for r in R:
        q=r[r!=bg];br=[int(v) for v in q if p[v][0]>190];G.append(int(np.bincount(br).argmax()) if br else -1)
    v=[k for k,g in enumerate(G) if g>=0];G=[G[min(v,key=lambda z:abs(z-k))] for k in range(16)];q=R[R!=bg];dk=[int(v) for v in q if 60<p[v][0]<170];o=int(np.bincount(dk).argmax())
    a[dl(m)]=o
    for y,x in zip(*np.nonzero(m)): a[y,x]=G[y]
    return a
def db(t):
    a=t['img'].copy();p=tim.c15(t['cl'].ravel()[:16]).astype(int);x0=102;bg=int(a[0,x0+60]);print('DB 색',[(int(v),tuple(p[v].tolist()),int((a==v).sum())) for v in np.unique(a)],'바탕',bg);a[:,x0:]=bg
    L=p.sum(1);used=[int(v) for v in np.unique(t['img'])];fg=2
    f=ImageFont.truetype(EB,25*4);s='데이터베이스';w=f.getlength(s)/4;sx=min(1,148/w);im=Image.new('L',(int(256*4/sx)+8,128));ImageDraw.Draw(im).text((104*4/sx,1.5*4),s,font=f,fill=255);m=np.asarray(im.resize((256,32),Image.BOX,box=(0,0,1024/sx,128)))/255.
    c=m>.5;blue=sorted([v for v in used if p[v][2]>p[v][0]+40 and v!=fg],key=lambda v:-L[v]);k1=dl(c);k2=cv2.dilate(c.astype('u1'),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))>0
    a[k2&(np.arange(256)>=x0)]=blue[-1] if len(blue)>1 else blue[0];a[k1]=blue[0];sh=np.roll(np.roll(c,1,0),1,1)&~c;dkk=min(used,key=lambda v:L[v]+(999 if v==bg else 0));a[sh]=dkk;a[c]=fg;hi=c&~np.roll(c,1,0)&~np.roll(c,1,1);a[hi]=1;return a
def flag(t):
    a=t['img'].copy();p=tim.c15(t['cl'].ravel()[:16]).astype(int);g=a[1:4,60:110];rng=np.random.default_rng(3);pat=t['img'][52:62,2:18]
    ink=int(np.bincount(a[1:14,1:48][p[a[1:14,1:48]].sum(1 if 0 else 2)<150]).argmax())
    for (x0,y0,x1,y1),s,x,y in (((0,1,49,14),'황기 고정',2,3),((117,1,142,13),'멈춘',119,1),((129,12,160,22),'카트',133,11),((66,37,119,50),'황기 흔듦',69,39)):
        blk=a[y0:y1,x0:x1];gr=(p[blk][...,1]>p[blk][...,0]+30)&(p[blk][...,1]>110);src=blk[gr];dkm=~gr
        rd=(abs(p[blk][...,0]-p[blk][...,1])<25)&(p[blk].sum(2)>240)   # 길 그림은 둠
        z=dkm&~rd;blk[z]=rng.choice(src,z.sum());a[bits(a.shape,s,x,y,11)]=ink
    return a
def title(d):
    f='TIM/SPRITE2/TITLE0.TIM';t=tim.scan(d.get(f))[0];p=tim.c15(t['cl'].ravel()).astype(int);r=p[t['img']].astype('u1');x0,x1,y0,y1=139,223,203,214
    w=np.zeros(r.shape[:2],bool);w[y0:y1,x0:x1]=r[y0:y1,x0:x1].min(2)>120;m=dl(w)
    m[:,:138]=0;n=cv2.inpaint(r,m.astype('u1'),3,cv2.INPAINT_TELEA).astype(int);T=bits(m.shape,'아일톤 세나 재단 공인',139,203,10);print('제목 끝 열',np.nonzero(T)[1].max());o=dl(T);n[o]=(8,8,8);n[T]=(255,255,255);ch=m|o;ch[:,224:]=0;a=t['img'].copy();ok=np.flatnonzero(t['cl'].ravel()!=0)
    for y,x in zip(*np.nonzero(ch)): a[y,x]=ok[np.abs(p[ok]-n[y,x]).sum(1).argmin()]
    return (f,0,t,a)
def allsp(d):
    R=vs(d,[(f'SPR2/VS{k}0.TIM',f'SPR2/VS{k}1.TIM') for k in range(1,5)]);C=list(CARD);C[6]='메모리 카드가 포맷되어|있지 않습니다.'
    for i,t in enumerate(tim.scan(d.get('SPR1/CARD.BLK'))): R.append(('SPR1/CARD.BLK',i,t,card(t,C[i],0,1)))
    return R
all_=lambda d:all2(d) if any(f.startswith('YAMAHA/') for f in d.files) else allsp(d)
if __name__=='__main__':
    d=psx.Disc();S=Image.new('RGB',(1960,2200),(90,0,90));x=y=h=0
    for f,i,t,a in all_(d):
        im=Image.fromarray(tim.rgb(dict(t,img=a)).astype('u1'));z=3
        if 'TITLE' in f: im=im.crop((130,190,256,225))
        if '/VS' in f: im=im.crop((176,30,256,200)) if im.width==256 else im.crop((0,30,64,200));z=4 if 0 else 3
        im=im.resize((im.width*z,im.height*z),0)
        if x+im.width>1960: x=0;y+=h+4;h=0
        S.paste(im,(x,y));x+=im.width+(0 if '/VS' in f and im.width==240 else 4);h=max(h,im.height)
    S=S.crop((0,0,1960,min(2200,y+h)));S.save('미리보기/글자그림.png');S.save('work/v1.png')
