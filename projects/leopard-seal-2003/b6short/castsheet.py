from scene import *
W,H=2400,1500
surf=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,H); c=cairo.Context(surf)
c.set_source_rgb(.96,.93,.87); c.paint()
names=['you','kirsty','partner','orde','wild','wood','boat1','boat2']
for i,k in enumerate(names):
    character(c, CAST[k], 150+i*300, 700, .62, view='front' if i%2==0 else 'three_quarter', expr=['neutral','neutral','worried','scared','neutral','scared','neutral','worried'][i])
    text(c,k,150+i*300,760,34,fill=INK)
leopard_seal(c, 500, 1050, 1.0, jaw=0, phase=.5)
leopard_seal(c, 1400, 1050, 1.0, jaw=1, phase=1.5)
leopard_seal(c, 2050, 1300, .6, sil=(.05,.08,.12,1), phase=2)
rib(c, 600, 1420, .7); 
surf.write_to_png('qc/cast.png')
