import sys,glob,re
from PIL import Image
d=sys.argv[1];fs=sorted(glob.glob(d+'/build/frames/s*.png'),key=lambda f:float(re.findall(r's(\d+(?:\.\d+)?)\.png',f)[0]))
for p in range(0,len(fs),8):
    sh=Image.new('RGB',(4*360,2*640))
    for i,f in enumerate(fs[p:p+8]):sh.paste(Image.open(f).resize((360,640)),((i%4)*360,(i//4)*640))
    sh.save(f'{d}/build/sheet{p//8}.png')
print(len(fs))
