import numpy as np,cv2,sys; sys.path.insert(0,'/opt/pusula'); import design as ds,trimesh
PPM=2300
def view(kind,az,lo,hi):
    d=np.load(kind+'_uvw.npz');V,F=d['V'],d['F'];vn=np.load(kind+'_vt.npz')['N']; a=np.radians(az); r=np.array([np.cos(a),np.sin(a),0]); f=np.array([np.sin(a),-np.cos(a),0])  # right, toward camera
    X=V@r;Y=V[:,2];Z=V@f; W=int((hi[0]-lo[0])*PPM);H=int((hi[1]-lo[1])*PPM); px=np.stack([(X-lo[0])*PPM,(hi[1]-Y)*PPM],-1)[F]; idb,b=ds.raster(px,W,H,-Z[F]); ok=idb>=0;t=idb[ok];b=b[ok]
    P=np.einsum('ij,ijk->ik',b,V[F[t]]);N=np.einsum('ij,ijk->ik',b,vn[F[t]]);N/=np.linalg.norm(N,axis=1)[:,None]
    D={}; 
    for c in np.array_split(np.arange(len(P)),12):
        q=getattr(ds,kind)(P[c],PPM)
        for k,v in q.items(): D.setdefault(k,[]).append(v)
    D={k:np.concatenate(v).astype(np.float32) for k,v in D.items()}
    def im(a,bg=0): o=np.full((H,W)+a.shape[1:],bg,np.float32);o.reshape((W*H,)+a.shape[1:])[ok]=a;return o
    m=ok.reshape(H,W).astype(np.float32); z=im((P@f).astype(np.float32),-9); edge=np.zeros((H,W),np.float32)
    for dx,dy in ((1,0),(0,1)):
        q=np.abs(z-np.roll(z,(dy,dx),(0,1)))>.010; edge=np.maximum(edge,q)
    sil=cv2.dilate(edge,np.ones((4,4)));sil=cv2.GaussianBlur(sil,(0,0),1)
    # region outlines
    L=np.zeros((H,W),np.float32)
    for k in ('nyl','rib','tape','ptape','pipe','badge','satin','tab','hd','arm','pull','ppull'):
        if k in D: g=im(D[k]>.5); L=np.maximum(L,cv2.morphologyEx(g,cv2.MORPH_GRADIENT,np.ones((3,3))))
    L=np.maximum(L,im(D['top'])*.9)
    for k in ('teeth','pteeth'):
        if k in D: L=np.maximum(L,im(D[k])*.8)
    L=np.maximum(L,im(D['rib']*np.clip(D['ribs'],0,1))*.30)
    fold=cv2.GaussianBlur(im((N*(f*.75+r*-.35+np.array([0,0,.55]))).sum(1).astype(np.float32)),(0,0),2)
    if 'pa' in D:
        lum=D['prgb']@np.array([.3,.59,.11],np.float32); L=np.maximum(L*(1-im(D['pa'])),im(D['pa']*np.clip(lum*1.15,0,1)))
    return m,np.clip(np.maximum(L*.92,sil),0,1),np.clip(fold,0,1)*m
if __name__=='__main__':
    J=((-.60,-.15),(.60,.67)); Q=((-.29,-.97),(.29,.11)); out={}
    for n,a in (('front',0),('back',180)): out['j'+n]=view('jacket',a,*J); out['t'+n]=view('trousers',a,*Q)
    out['jside']=view('jacket',90,(-.24,-.15),(.30,.67)); out['tside']=view('trousers',90,(-.17,-.97),(.21,.11))
    np.savez_compressed('views.npz',**{k:np.stack(v) for k,v in out.items()}); print({k:v[0].shape for k,v in out.items()})
