import sys, glob, re
from PIL import Image
out=sys.argv[1]; fs=[]
for a in sys.argv[2:]:
    n,fr=a.split(':'); fs+= [f'build/prev/s{n}_{int(x):04d}.jpg' for x in fr.split(',')]
im=[Image.open(f) for f in fs]; h=max(i.height for i in im)
im=[i if i.height==h else i.resize((i.width*h//i.height,h)) for i in im]
s=Image.new('RGB',(sum(i.width for i in im),h)); x=0
for i in im: s.paste(i,(x,0)); x+=i.width
s.save(f'build/prev/{out}.jpg',quality=88); print(s.size)
