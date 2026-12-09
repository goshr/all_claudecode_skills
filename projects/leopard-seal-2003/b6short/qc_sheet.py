from cast import *
W,H=2000,900
surf=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(surf)
c.set_source_rgb(.96,.93,.87); c.paint()
for i,(k,e) in enumerate([('harrison','worried'),('nico','neutral'),('captain','smug'),('crew','sleepy'),('wife','scared')]):
    character(c, CAST[k], 200+i*400, 820, .78, view='front' if i%2==0 else 'three_quarter', expr=e)
helmet(c, 600, 820-150*.78-190*.78-92*.78, .78, 'three_quarter')
surf.write_to_png('qc/cast.png')
