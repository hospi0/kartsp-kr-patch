# 실행 파일에서 lui+addiu/load/store·gp 상대·데이터 포인터로 만들어지는 주소 모두 → {주소:[코드 위치]}
import struct,sys
def xref(b,lo,gp):
    R={};N=(len(b)-0x800)//4;W=struct.unpack('<%dI'%N,b[0x800:0x800+N*4])
    def add(a,p): R.setdefault(a&0xffffffff,[]).append(p)
    hi={}
    for i,w in enumerate(W):
        p=lo+i*4;op=w>>26;rs=w>>21&31;rt=w>>16&31;im=w&0xffff;s=im-0x10000 if im&0x8000 else im
        if 0x80010000<=w<0x80200000: add(w,('d',p))
        if op==0xf: hi[rt]=(im<<16,i);continue
        if op in(9,8,0xd) or 0x20<=op<=0x2e:
            if rs==28: add(gp+s,('g',p))
            elif rs in hi and i-hi[rs][1]<40:
                v=(hi[rs][0]|im) if op==0xd else hi[rs][0]+s
                if 0x80000000<=(v&0xffffffff)<0x80200000: add(v,('c',p))
        if op in(8,9,0xa,0xb,0xc,0xd,0xe) or 0x20<=op<=0x26:
            if rt in hi and rt!=rs: hi.pop(rt)
        if op==0 and (w>>11&31) in hi and (w&0x3f)!=0x21: hi.pop(w>>11&31)
    return R
