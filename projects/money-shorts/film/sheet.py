from chars import *
from PIL import Image
import sys
names = list(C)
exprs = ['smile','smug','shock','sad','grin','doubt','talk','neutral','smile','shock','happy','smile']
cols=6; cell=(320,560)
sheet=Image.new('RGB',(cols*cell[0],((len(names)+cols-1)//cols)*cell[1]),(222,208,184))
for i,n in enumerate(names):
    a=Actor(C[n])
    pose={'expr':exprs[i%len(exprs)],'look':(0,0),'arms':{'l':(-60,120),'r':(70,-60)} if i%2 else {}}
    im,foot,_=a.render(pose,0.55)
    x=(i%cols)*cell[0]+cell[0]//2-int(foot[0]); y=(i//cols)*cell[1]+cell[1]-30-int(foot[1])
    sheet.paste(im,(x,y),im)
sheet.save('/tmp/claude-0/s/027863674611/scratchpad/sheet.png')
