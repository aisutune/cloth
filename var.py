from rend import *
for v in 'abcd':
    S=setup(v,(620,900),40)
    for n,a in (('f',12),('b',180)): shot(S,f'/opt/pusula/var_{v}_{n}.png',a,6,(0,0,-.15),1.78)
