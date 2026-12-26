# 스페셜 트랙 1 한글판 만들기 → build/kr.bin (원본은 읽기만). python tools/build.py [null=무변경 왕복 검사]
import sys,os,hashlib;sys.path.insert(0,'tools')
import psx,canvas,gfx;from form1 import fix
ORG='0fa07cb39d0599e105cfd42d95d42b55';MV=('SENNA1','SENNA2')
if __name__=='__main__':
    raw=bytearray(open(psx.P,'rb').read());assert hashlib.md5(raw).hexdigest()==ORG;d=psx.Disc();ns=0;B={}
    def wsec(l,data):
        global ns
        o=l*2352;s=bytearray(raw[o:o+2352]);assert not s[18]&0x20,('form2',l)
        if s[24:2072]!=data: s[24:2072]=data;raw[o:o+2352]=fix(s);ns+=1
    if 'null' in sys.argv:
        for n in ('SLPS_016.59','SPR1/CARD.BLK','SPR2/VS10.TIM','SENNA1.STR','SENNA2.STR'):
            l,z=d.files[n]
            for k in range(0,(z+2047)//2048,max(1,z//2048//200)):
                s=bytearray(raw[(l+k)*2352:(l+k+1)*2352])
                if s[18]&0x20: continue
                assert bytes(fix(bytearray(s)))==bytes(s),(n,k)
        print('무변경 왕복 같음');sys.exit()
    for f,i,t,a in gfx.all_(d):
        n=canvas.pack(a,t['bpp']);assert len(n)==t['w16']*2*t['img'].shape[0],(f,i,len(n));b=B.setdefault(f,bytearray(d.get(f)));b[t['pos']:t['pos']+len(n)]=n
    for f,b in B.items():
        l,z=d.files[f];assert len(b)==z;b=bytes(b)
        for k in range((z+2047)//2048):
            c=b[k*2048:k*2048+2048];o=(l+k)*2352+24;wsec(l+k,c+bytes(raw[o+len(c):o+2048]))
    for n in MV:
        l,z=d.files[n+'.STR'];new=open(f'work/mv/{n}_kr.str','rb').read();old=open(f'work/{n}.str','rb').read();assert raw[l*2352:l*2352+len(old)]==old and len(new)==len(old)
        for k in range(len(new)//2352):
            a=new[k*2352:k*2352+2352]
            if a!=old[k*2352:k*2352+2352]: wsec(l+k,a[24:2072])
    os.makedirs('build',exist_ok=True);open('build/kr.bin','wb').write(raw);print('바뀐 섹터',ns,'md5',hashlib.md5(raw).hexdigest())
