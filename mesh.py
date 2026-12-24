
import sys,numpy as np,time,trimesh,pymeshlab as ml
sys.path.insert(0,'/opt/pusula'); import sdf
from skimage.measure import marching_cubes
from concurrent.futures import ProcessPoolExecutor
def slab(a):
    fn,x,Y,Z=a; return getattr(sdf,fn)(np.c_[np.full(Y.size,x),Y.ravel(),Z.ravel()]).reshape(Y.shape).astype(np.float32)
def make(fn,lo,hi,target,h):
    ax=[np.arange(l,u,h) for l,u in zip(lo,hi)]; Y,Z=np.meshgrid(ax[1],ax[2],indexing='ij')
    with ProcessPoolExecutor(2) as ex: V=np.stack(list(ex.map(slab,[(fn,x,Y,Z) for x in ax[0]],chunksize=16)))
    v,f,_,_=marching_cubes(V,0,spacing=(h,)*3); v=v+np.array(lo)
    m=trimesh.Trimesh(v,f[:,::-1]); 
    if m.volume<0: m.invert()
    m=max(m.split(only_watertight=False),key=lambda x:len(x.faces)); print(fn,len(m.faces),m.is_watertight,m.bounds.round(3).tolist())
    F0=getattr(sdf,fn); v=sdf.project(F0,np.array(m.vertices),2)
    s=ml.MeshSet(); s.add_mesh(ml.Mesh(v,m.faces))
    s.meshing_decimation_quadric_edge_collapse(targetfacenum=target,qualitythr=.35,preservenormal=True,preservetopology=True,optimalplacement=True)
    a=s.current_mesh(); V=a.vertex_matrix();F=a.face_matrix(); V=V*.0+sdf.project(F0,V,2)
    np.savez(fn+'_raw.npz',V=V,F=F); print(' ->',len(V),len(F),trimesh.Trimesh(V,F).is_watertight)
if __name__=='__main__':
    t=time.time()
    make('jacket',(-.62,-.24,-.18),(.62,.28,.74),12500,.004)
    make('trousers',(-.29,-.19,-1.08),(.29,.22,.16),8200,.004); print(time.time()-t)
