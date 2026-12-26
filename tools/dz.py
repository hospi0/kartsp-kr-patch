# MIPS 역어셈블: dz.py 파일 시작 끝(16진 RAM) / 호출자 찾기: dz.py 파일 x 주소
import sys,struct
from capstone import *
B=open(sys.argv[1],'rb').read();LO=struct.unpack('<I',B[0x18:0x1c])[0]-0x800
md=Cs(CS_ARCH_MIPS,CS_MODE_MIPS32|CS_MODE_LITTLE_ENDIAN);md.skipdata=True
if sys.argv[2]=='x':
    t=int(sys.argv[3],16);w=0x0c000000|(t>>2&0x3ffffff);j=0x08000000|(t>>2&0x3ffffff)
    print([hex(i+LO) for i in range(0x800,len(B),4) if struct.unpack('<I',B[i:i+4])[0] in(w,j)],'포인터',[hex(i+LO) for i in range(0x800,len(B),4) if struct.unpack('<I',B[i:i+4])[0]==t])
else:
    a,b=int(sys.argv[2],16),int(sys.argv[3],16)
    for i in md.disasm(B[a-LO:b-LO],a): print(f'{i.address:x} {i.mnemonic} {i.op_str}')
