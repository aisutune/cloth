"""Koltuk alti ve kasik cevresinde agirlik gecisini yumusatir (tek basina calisir, UV/doku degismez)."""
import numpy as np,trimesh,scipy.sparse as sp
def relax(kind,centers,rad,it):
    d=dict(np.load(kind+'_uvw_v1.npz'));V,F=d['V'],d['F'];n=len(V); m=trimesh.Trimesh(V,F,process=False);e=m.edges_unique
    L=np.linalg.norm(V[e[:,0]]-V[e[:,1]],axis=1);w=1/np.maximum(L,.004)
    A=sp.coo_matrix((np.r_[w,w],(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr();A=sp.diags(1/np.asarray(A.sum(1)).ravel())@A
    W=np.zeros((n,128)); 
    for i in range(4): np.add.at(W,(np.arange(n),d['J'][:,i]),d['W'][:,i]/255)
    k=np.zeros(n)
    for c in centers:
        for s in (1,-1): k=np.maximum(k,np.exp(-(((V-np.array(c)*[s,1,1])/np.array(rad))**2).sum(1)*1.2))
    k=np.clip(k*1.4,0,1)[:,None]
    for _ in range(it): W=W*(1-k)+k*(A@W)
    j=np.argsort(-W,1)[:,:4];q=np.take_along_axis(W,j,1);q/=q.sum(1)[:,None];b=np.floor(q*255).astype(int);b[:,0]+=255-b.sum(1);d['W'],d['J']=b,j;return d
LEG=[2,3,4,5,11,14,15,16,17,23,26,27,29,30,32,33]
def fade_legs(d,z0,z1,floor=0.):
    """z0 altinda bacak agirligi aynen kalir, z1 ustunde floor oranina iner; kalan pelvis'e (1) gider."""
    V=d['V'];n=len(V);W=np.zeros((n,128))
    for i in range(4): np.add.at(W,(np.arange(n),d['J'][:,i]),d['W'][:,i]/255)
    t=np.clip((V[:,2]-z0)/(z1-z0),0,1);t=t*t*(3-2*t);f=1-(1-floor)*t; w=W[:,LEG].sum(1);W[:,LEG]*=f[:,None];W[:,1]+=w*(1-f)
    j=np.argsort(-W,1)[:,:4];q=np.take_along_axis(W,j,1);q/=q.sum(1)[:,None];b=np.floor(q*255).astype(int);b[:,0]+=255-b.sum(1);d['W'],d['J']=b,j;return d
if __name__=='__main__':
    np.savez('jacket_uvw.npz',**relax('jacket',[(.215,.03,.24)],(.08,.16,.13),300))
    np.savez('trousers_uvw.npz',**fade_legs(relax('trousers',[(.0,.02,-.31),(.10,.12,-.27)],(.07,.12,.08),120),-.14,.00))
