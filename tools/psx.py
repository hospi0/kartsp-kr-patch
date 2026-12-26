# PS1 디스크(MODE2/2352) 읽기 전용
import struct,sys
P='D:/hospi/My Documents/한글패치/PS1/ps/Ayrton Senna Kart Duel Special (Japan)/Ayrton Senna Kart Duel Special (Japan) (Track 1).bin'
class Disc:
    def __init__(s,p=P):
        s.f=open(p,'rb');s.files={};r=s.sec(16)[156:190];s.walk(struct.unpack('<I',r[2:6])[0],struct.unpack('<I',r[10:14])[0],'')
    def raw(s,l): s.f.seek(l*2352);return s.f.read(2352)
    def sec(s,l): return s.raw(l)[24:2072]
    def rd(s,l,n):
        c=(n+2047)//2048;s.f.seek(l*2352);b=s.f.read(c*2352);return b''.join(b[i*2352+24:i*2352+2072] for i in range(c))[:n]
    def walk(s,l,n,p):
        d=s.rd(l,n)
        for o in range(0,n,2048):
            while o<n and d[o]:
                e=d[o:o+d[o]];L,=struct.unpack('<I',e[2:6]);z,=struct.unpack('<I',e[10:14]);nm=e[33:33+e[32]]
                if nm not in(b'\0',b'\1'):
                    nm=p+nm.decode('latin1').split(';')[0]
                    if e[25]&2: s.walk(L,z,nm+'/')
                    else: s.files[nm]=(L,z)
                o+=d[o]
    def get(s,n): return s.rd(*s.files[n])
if __name__=='__main__':
    d=Disc(*sys.argv[1:])
    for k,v in d.files.items(): print(k,*v,d.get(k)[:16].hex() if v[1]<1<<26 else '')
