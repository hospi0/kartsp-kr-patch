# 세나 동영상 자막 바꿔 굽기: movie.py SENNA1|SENNA2 (먼저 mvsheet.py 로 work/이름.str·npy 준비) → work/mv/이름_kr.str
import sys,os,struct,subprocess,numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
FF='C:/claude/utils/ps1/ffmpeg.exe';ENC='C:/claude/utils/ps1/psxavenc.exe';NG='C:/claude/utils/font/nanum-gothic/NanumGothicBold.ttf';W,H=320,240
CU={'SENNA1':(208,209,[(184,214,['잠깐 앉아 볼게.']),(482,511,['가자.']),(877,972,['멈칫했다가 나가고, 그다음에 쭉 뻗어.']),(993,1039,['속도를 줄이고 줄였다가 다시 올리면,']),(1040,1080,['다음 터치에서 빡빡해져.']),(1447,1477,['나니뉴.']),(1478,1528,['잘 봐, 로프가 팽팽해질 때까지는 천천히 가다가']),(1529,1561,['내가 신호하면 출발하는 거야.']),(1570,1600,['좋아.'])]),
'SENNA2':(188,196,[(14,87,['포뮬러 원은 아주 특별해.']),(111,194,['두 시간 가까이 혹독한 조건에서','레이스를 하니까.']),(195,271,['늘 갖가지 스트레스가 따라다니지.']),(294,339,['그건 저마다 짊어진 책임의 무게 때문이야.']),(340,380,['거기에 대처해 나가기란 무척 어려워.']),(413,573,['체력적으로도 정신적으로도 강해야만 해.']),(586,660,['얼마나 힘들게 많은 일을','할 수 있느냐만이 아니야.']),(669,875,['쉬는 시간에 어떻게 긴장을 풀고','또 운동할 수 있는지가 중요하지.']),(888,979,['몸과 마음을 얼마나 가라앉힐 수 있는지','특별히 신경 써야 해.']),(980,1039,['그리고 레이스로 돌아가','가진 힘을 발휘할 수 있도록 말이야.']),(1047,1072,['차는 드라이버의 일부야.']),(1073,1107,['드라이버 몸의 일부지.']),(1108,1371,['몸의 일부가 되면 차의 움직임과 반응을','더 민감하게 느낄 수 있어.']),(1372,1416,['그걸 살리면 되는 거야.'])])}
def dec(p):
    r=subprocess.run([FF,'-v','error','-f','psxstr','-i',p,'-map','0:v','-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE).stdout
    return np.frombuffer(r,'u1').reshape(-1,H,W,3)
def index(d):
    F={}
    for i in range(len(d)//2352):
        if struct.unpack_from('<I',d,i*2352+24)[0]==0x80010160: k,t,f=struct.unpack_from('<2HI',d,i*2352+28);F.setdefault(f,[]).append(i)
    return F
def ink(L,y,px=14,lh=17,S=4):
    f=ImageFont.truetype(NG,px*S);im=Image.new('L',(W*S,H*S));d=ImageDraw.Draw(im)
    for k,l in enumerate(L):
        w=f.getlength(l);assert w<=300*S,(l,w/S);d.text(((W*S-w)/2,(y-1+k*lh)*S),l,font=f,fill=255)
    return np.asarray(im.resize((W,H),Image.BOX),'f4')/255
def main(n):
    d=bytearray(open(f'work/{n}.str','rb').read());F=index(d);fr=np.load(f'work/{n}.npy');assert len(fr)==len(F);y0,y1,C=CU[n];ks=sorted(F);out={};lv=np.sort(fr[:,y0+2:].max(3).reshape(len(fr),-1),1)[:,-40:].mean(1);cov=np.zeros(len(fr),bool);S=[]
    for a,b,L in C:
        A=ink(L,y1 if n=='SENNA1' or len(L)==1 else 190);mx=lv[a:b+1].max();cov[a:b+1]=1;S.append((a+b)//2)
        for f in range(a,b+1):
            g=fr[f].astype('f4').copy();g[y0:]=0;out[f]=np.clip(g+(A*min(1,lv[f]/mx)*248)[...,None],0,255).astype('u1')
    left=[f for f in range(len(fr)) if lv[f]>25 and not cov[f]];print(n,'자막 밖에 남은 글자 프레임',left[:20])
    fs=sorted(out);N=8;cs=np.array_split(np.arange(len(fs)),N);maxw=max(struct.unpack_from('<H',d,s[0]*2352+44)[0] for s in F.values())
    def job(p):
        ids=cs[p];tmp=f'work/mv/{n}_{p}';q=subprocess.Popen([FF,'-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','320x240','-r','15','-i','-','-c:v','ffv1','-pix_fmt','bgr0',tmp+'.avi'],stdin=subprocess.PIPE)
        for i in list(ids)+[ids[-1]]*2: q.stdin.write(out[fs[i]].tobytes()*4)
        q.stdin.close();q.wait();R={}
        for ns in sorted({len(F[ks[fs[i]]]) for i in ids}):
            for r in (1,.85,.7,.55):
                if all(fs[i] in R for i in ids if len(F[ks[fs[i]]])==ns): break
                sz=int(ns*2016*r)//16*16;subprocess.run([ENC,'-q','-t','sbs','-v','v2','-s','320x240','-a',str(sz),tmp+'.avi',tmp+'.sbs'],check=True);b=open(tmp+'.sbs','rb').read()
                for k,i in enumerate(ids):
                    if len(F[ks[fs[i]]])==ns and fs[i] not in R:
                        z=b[(4*k+2)*sz:(4*k+3)*sz]
                        if len(z)==sz and struct.unpack_from('<H',z)[0]<=maxw: R[fs[i]]=z.ljust(ns*2016,b'\0')
        os.remove(tmp+'.avi');os.remove(tmp+'.sbs');return R
    with ThreadPoolExecutor(8) as ex: R={k:v for r in ex.map(job,range(N)) for k,v in r.items()}
    assert len(R)==len(fs),[f for f in fs if f not in R]
    for f,q in R.items():
        hw,mg,qs,ver=struct.unpack_from('<4H',q);assert mg==0x3800 and ver==2;e=len(q.rstrip(b'\0'));z=min(len(q),(e+7)//4*4)
        for j,i in enumerate(F[ks[f]]):
            o=i*2352+24;assert struct.unpack_from('<H',d,o+4)[0]==j;struct.pack_into('<I',d,o+12,z);d[o+20:o+28]=q[:8];d[o+32:o+2048]=q[j*2016:j*2016+2016].ljust(2016,b'\0')
    open(f'work/mv/{n}_kr.str','wb').write(d);g=dec(f'work/mv/{n}_kr.str');assert len(g)==len(fr)
    ps=np.array([10*np.log10(65025/max(.01,((g[f].astype('f4')-out[f])**2).mean())) for f in fs]);same=all((g[i]==fr[i]).all() for i in range(len(fr)) if i not in out)
    print(n,'바꾼 프레임',len(fs),'화질 최저 %.1f 평균 %.1f'%(ps.min(),ps.mean()),'나머지 같음',same)
    sh=Image.new('RGB',(4*320,-(-len(S)//4)*240))
    for k,f in enumerate(S): sh.paste(Image.fromarray(g[f]),(k%4*320,k//4*240))
    sh.save(f'미리보기/동영상_{n}.png')
if __name__=='__main__': main(sys.argv[1])
