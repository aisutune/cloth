import numpy as np,cv2,sys,time,trimesh
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0,'/opt/pusula'); import sdf,design as ds
from scipy.ndimage import distance_transform_edt as edt
R=2048
def work(a):
    kind,P,N,sc=a; fn=getattr(sdf,kind); D=getattr(ds,kind)(P,sc)
    G=sdf.grad(fn,P,.0009); G/=np.maximum(np.linalg.norm(G,axis=1),1e-6)[:,None]
    ao=np.zeros(len(P))
    for d,w in ((.006,.5),(.014,.3),(.03,.2)): ao+=w*np.clip(fn(P+N*d)/d,0,1)
    return D,G,ao
def main(kind):
    t0=time.time(); d=np.load(kind+'_uvw.npz');V,F,uv,L=d['V'],d['F'],d['uv'],d['L']; m=trimesh.Trimesh(V,F,process=False)
    fnm=m.face_normals; vn=m.vertex_normals
    px=uv.copy();px[...,1]=1-px[...,1];px*=R; idb,b=ds.raster(px,R,R); ok=idb>=0; f=idb[ok];b=b[ok]
    P=np.einsum('ij,ijk->ik',b,V[F[f]]);N=np.einsum('ij,ijk->ik',b,vn[F[f]]);N/=np.linalg.norm(N,axis=1)[:,None]
    sc=2700.; n=len(P); ch=np.array_split(np.arange(n),24)
    with ProcessPoolExecutor(2) as ex: rs=list(ex.map(work,[(kind,P[c],N[c],sc) for c in ch]))
    D={k:np.concatenate([r[0][k] for r in rs]) for k in rs[0][0]};G=np.concatenate([r[1] for r in rs]);ao=np.concatenate([r[2] for r in rs]); D['lining']=D['lining'].astype(bool)
    print(kind,n,'texel',round(time.time()-t0,1),'s')
    i1=edt(~ok.reshape(R,R),return_distances=False,return_indices=True); near=(i1[0]*R+i1[1]).ravel(); inv=np.full(R*R,0);inv[np.where(ok)[0]]=np.arange(n); take=inv[near]
    img=lambda a:a[take].reshape((R,R)+a.shape[1:])
    # tangent frame per face from uv (u right, v up)
    e1=V[F[:,1]]-V[F[:,0]];e2=V[F[:,2]]-V[F[:,0]];u1=uv[:,1]-uv[:,0];u2=uv[:,2]-uv[:,0];det=u1[:,0]*u2[:,1]-u2[:,0]*u1[:,1]; det=np.where(abs(det)<1e-12,1e-12,det)
    T=(e1*u2[:,1:]-e2*u1[:,1:])/det[:,None]; B=(e2*u1[:,:1]-e1*u2[:,:1])/det[:,None]; mpp=np.sqrt((np.linalg.norm(T,axis=1)*np.linalg.norm(B,axis=1)))/R
    ti=F.shape[0]; tv=np.zeros_like(V); 
    # vertex tangents per (vertex,chart)
    key=(F*16+L[:,None]).ravel(); uq,ki=np.unique(key,return_inverse=True); vt=np.zeros((len(uq),3)); np.add.at(vt,ki,np.repeat(T/np.linalg.norm(T,axis=1)[:,None]*m.area_faces[:,None],3,0)); vt=vt[ki].reshape(-1,3,3)
    Nc=vn[F]; vt-=Nc*(vt*Nc).sum(-1,keepdims=True); vt/=np.maximum(np.linalg.norm(vt,axis=-1),1e-9)[...,None]
    sg=np.sign((np.cross(fnm,T)*B).sum(1)); 
    Tp=np.einsum('ij,ijk->ik',b,vt[f]);Tp-=N*(Tp*N).sum(1)[:,None];Tp/=np.maximum(np.linalg.norm(Tp,axis=1),1e-9)[:,None];Bp=np.cross(N,Tp)*sg[f][:,None]
    flip=(G*N).sum(1)<.25; G[flip]=N[flip]
    nt=np.c_[(G*Tp).sum(1),(G*Bp).sum(1),np.maximum((G*N).sum(1),.2)]; nt/=nt[:,2:]; nt=np.clip(nt,-1.2,1.2)
    Hi=img(D['H']).astype(np.float32); mp=img(mpp[f]).astype(np.float32); hu=cv2.Sobel(Hi,5,1,0,ksize=3)/8/mp; hv=-cv2.Sobel(Hi,5,0,1,ksize=3)/8/mp
    hu,hv=hu.ravel()[ok],hv.ravel()[ok]; k=1.0; hu,hv=[np.clip(a*k,-1.5,1.5) for a in (hu,hv)]
    nn=np.c_[nt[:,0]-hu,nt[:,1]-hv,np.ones(n)]; nn/=np.linalg.norm(nn,axis=1)[:,None]
    nm=img((nn*.5+.5).astype(np.float32)); cv2.imwrite(kind+'_n.png',(nm[...,::-1]*255).round().astype(np.uint8))
    cav=np.clip(1+ (Hi-cv2.GaussianBlur(Hi,(0,0),3)).ravel()[ok]*260,.72,1.18); AO0=(.50+.50*np.clip(ao,0,1)**.8); AO=AO0*cav
    for v in 'abcd':
        C=ds.colour(kind,D,v,AO0*(1+(cav-1)*(.45 if v in 'bd' and kind=='jacket' else 1)),P); cv2.imwrite(f'{kind}_{v}.png',(img(C.astype(np.float32))[...,::-1]*255).round().astype(np.uint8))
    zi=np.zeros(n); g=lambda k:D.get(k,zi)
    met=np.clip(g('teeth')+g('pull')+g('pteeth')+g('ppull'),0,1); sat=np.clip(g('satin')+g('pa')*.8+g('pipe')*.6,0,1)
    r=.16+.22*g('nyl')+.45*met+.20*sat+(.12 if kind=='trousers' else 0); gg=.12+.10*g('nyl')+.30*met+.10*sat; bb=np.full(n,.28)
    cv2.imwrite(kind+'_s.png',(img(np.c_[bb,gg,r*AO].astype(np.float32))*255).round().astype(np.uint8))
    np.savez(kind+'_vt.npz',T=vt,S=np.repeat(sg[:,None],3,1),N=vn); print(time.time()-t0,'sign',np.unique(sg,return_counts=True))
if __name__=='__main__':
    for k in (sys.argv[1:] or ['jacket','trousers']): main(k)
