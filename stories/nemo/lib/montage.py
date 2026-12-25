import sys,glob,os
from PIL import Image
o=sys.argv[1];n=int(sys.argv[2]);fs=sorted(glob.glob(sys.argv[3]));im=[Image.open(f).convert('RGB') for f in fs]
w,h=im[0].size;r=(len(im)+n-1)//n;M=Image.new('RGB',(w*n,h*r))
for i,m in enumerate(im):M.paste(m,(i%n*w,i//n*h))
if len(sys.argv)>4:M=M.resize((int(M.width*float(sys.argv[4])),int(M.height*float(sys.argv[4]))))
M.save(o,quality=88)
for f in fs:
    if f.endswith('.ppm'):os.remove(f)
