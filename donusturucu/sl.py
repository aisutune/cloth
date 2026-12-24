import sys;sys.path.insert(0,'/opt/pusula/ext/build')
import numpy as np, trimesh
from an import load
def mesh(f,lod='High'):
    r=[x for x in load(f) if x[0]==lod]; V=np.vstack([x[2]['Position'] for x in r]);o=0;F=[]
    for x in r: F.append(x[3]+o);o+=len(x[2]['Position'])
    return trimesh.Trimesh(V,np.vstack(F),process=False)
D='/opt/pusula/ext/refs/pack/xml/'
if __name__=='__main__':
    for n,zs,xm in [('mp_m_freemode_01^jbib_000_u',np.arange(-.05,.58,.06),.19),('mp_m_freemode_01^jbib_007_u',np.arange(-.05,.65,.06),.2),('mp_m_freemode_01_mp_m_battle^jbib_014_u',np.arange(-.15,.68,.06),.2),('mp_m_freemode_01^lowr_001_r',np.arange(-.95,.09,.08),9)]:
        m=mesh(D+n+'.ydd.xml')
        for z in zs:
            s=m.section([0,0,1],[0,0,z])
            if s is None: continue
            v=s.vertices; v=v[(abs(v[:,0])<xm)]
            if not len(v): continue
            if 'lowr' in n: v=v[v[:,0]>-.02]
            c=v[abs(v[:,0])<.04]
            print(f"{z:.2f} x[{v[:,0].min():.3f},{v[:,0].max():.3f}] y[{v[:,1].min():.3f},{v[:,1].max():.3f}] mid", (c[:,1].min().round(3),c[:,1].max().round(3)) if len(c) else '')
        if 'jbib' in n:
            S=np.array([.185,.042,.44]);E=np.array([.335,.062,.225]);H=np.array([.505,.043,-.02])
            for a,b in((S,E),(E,H)):
                d=(b-a)/np.linalg.norm(b-a)
                for t in np.linspace(.1,1,6):
                    p=a+(b-a)*t; s=m.section(d,p)
                    if s is None: continue
                    v=s.vertices; v=v[np.linalg.norm(v-p,axis=1)<.12]
                    if len(v): print('  arm',p.round(3),'c',((v.min(0)+v.max(0))/2).round(3),'r',np.linalg.norm(v-(v.min(0)+v.max(0))/2,axis=1).min().round(3),np.linalg.norm(v-(v.min(0)+v.max(0))/2,axis=1).max().round(3))
