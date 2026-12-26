import sys,struct,subprocess,numpy as np;sys.path.insert(0,'tools');import psx
from PIL import Image,ImageDraw
d=psx.Disc();n=sys.argv[1];l,z=d.files[n+'.STR'];z=(z+2047)//2048;d.f.seek(l*2352);b=d.f.read(z*2352);open(f'work/{n}.str','wb').write(b)
FF='C:/claude/utils/ps1/ffmpeg.exe';p=subprocess.run([FF,'-hide_banner','-f','psxstr','-i',f'work/{n}.str'],capture_output=True,text=True);print([x.strip() for x in p.stderr.split('\n') if 'Stream' in x or 'Dur' in x])
w,h=struct.unpack_from('<HH',b[[i for i in range(z) if struct.unpack_from('<I',b,i*2352+24)[0]==0x80010160][0]*2352+24:],16);print(w,h,z)
r=subprocess.run([FF,'-v','error','-f','psxstr','-i',f'work/{n}.str','-map','0:v','-fps_mode','passthrough','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE).stdout
a=np.frombuffer(r,'u1').reshape(-1,h,w,3);print(a.shape);np.save(f'work/{n}.npy',a)
subprocess.run([FF,'-v','error','-y','-f','psxstr','-i',f'work/{n}.str','-map','0:a','-ac','1','-ar','16000','-f','f32le',f'work/{n}.f32'])
st=max(1,len(a)//132);S=Image.new('RGB',(1920,1450));D=ImageDraw.Draw(S)
for k in range(132):
    f=k*st+st//2
    if f<len(a): S.paste(Image.fromarray(a[f]).resize((160,120)),(k%12*160,k//12*131+11));D.text((k%12*160,k//12*131-1),str(f))
S.save(f'work/mv_{n}.png')
