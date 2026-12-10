import sys, time
from multiprocessing import Pool
from props import WORLDS
from engine import cached_world
def b(n):
    t=time.time(); im,res=cached_world(n, WORLDS[n]); return n, im.size, round(time.time()-t,1)
if __name__=='__main__':
    names=sys.argv[1:] or list(WORLDS)
    with Pool(4) as p:
        for r in p.imap_unordered(b,names): print(*r, flush=True)
