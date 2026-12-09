import sys, time
from engine import cached_world
from zprops import WORLDS
for n in (sys.argv[1:] or WORLDS):
    t=time.time(); img,res=cached_world(n, WORLDS[n]); print(n, img.size, f'{time.time()-t:.1f}s', flush=True)
