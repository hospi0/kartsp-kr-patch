# 모든 TIM 을 모아 보기: sheet.py 꺼낼접두어… → work/sh_N.png (중복 제거). 이름표 = 파일#번호
import sys,numpy as np;sys.path.insert(0,'tools');import psx,tim,hashlib
from PIL import Image,ImageDraw
d=psx.Disc();seen=set();L=[]
sys.argv=[a.replace('+','') for a in sys.argv]
for f in d.files:
    if not any(f.startswith(p) for p in sys.argv[2:]) or f.endswith('.STR') or f.endswith('.DA'): continue
    for i,t in enumerate(tim.scan(d.get(f))):
        h=hashlib.md5(t['img'].tobytes()).digest()
        if h in seen: continue
        seen.add(h);k=0
        try: L.append((f.replace('TIM/','')+f'#{i}',tim.rgb(t,k).astype('u1')))
        except Exception as e: print(f,i,e)
S=int(sys.argv[1]);W=1900;x=y=h=0;pg=0;im=Image.new('RGB',(W,1900),(90,0,90));D=ImageDraw.Draw(im)
L.sort(key=lambda t:t[1].shape[0])
def out():
    global im,D,pg
    im.save(f'work/sh_{pg}.png');pg+=1;im=Image.new('RGB',(W,1900),(90,0,90));D=ImageDraw.Draw(im)
for n,a in L:
    q=Image.fromarray(a);q=q.resize((q.width*S,q.height*S),0);w=max(q.width,D.textlength(n))+4
    if x+w>W: x=0;y+=h+3;h=0
    if y+q.height+10>1900: out();x=y=h=0
    im.paste(q,(int(x),y+10));D.text((x,y-1),n,fill=(255,255,0));x+=w;h=max(h,q.height+10)
out();print(len(L),pg)
