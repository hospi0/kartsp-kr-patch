# 바뀐 섹터가 의도한 파일뿐인지·EDC·동영상 자료 일치·글자 그림 되읽기
import sys,numpy as np;sys.path.insert(0,'tools');import psx,tim;from form1 import fix
a=np.memmap(psx.P,'u1','r').reshape(-1,2352);b=np.memmap('build/kr.bin','u1','r').reshape(-1,2352);assert a.shape==b.shape;ch=np.flatnonzero((a!=b).any(1));d=psx.Disc();k=psx.Disc('build/kr.bin');own={};fs={}
for f,(l,z) in d.files.items():
    n=len(np.fromfile(f'work/{f[:-4]}.str','u1'))//2352 if f in('SENNA1.STR','SENNA2.STR') else (z+2047)//2048
    for s in range(l,l+n): own.setdefault(s,f)
for s in ch: f=own.get(int(s),f'목차{s}');fs[f]=fs.get(f,0)+1
print(len(fs),fs,'EDC 오류',sum(bytes(fix(bytearray(b[s].tobytes())))!=b[s].tobytes() for s in ch))
for n in ('SENNA1','SENNA2'):
    l=d.files[n+'.STR'][0];q=np.fromfile(f'work/mv/{n}_kr.str','u1').reshape(-1,2352);x=b[l:l+len(q)];v=(q[:,18]&0x20)==0;print(n,'영상 자료 같음',np.array_equal(x[v,:2072],q[v,:2072]),'소리 같음',np.array_equal(x[~v],q[~v]))
import gfx
print('그림 되읽기 같음',all(np.array_equal(tim.scan(k.get(f))[i]['img'],n) for f,i,t,n in gfx.all_(d)))
