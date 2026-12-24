import bpy,bmesh,numpy as np,sys,trimesh
sys.path[:0]=['/opt/pusula','/opt/pusula/ext/build']; import sdf
from scipy.spatial import cKDTree
import scipy.sparse as sp
BX=(-.152,.152,.050,.384)
def smooth_labels(lab,adj,it=6):
    n=len(lab);K=lab.max()+1
    A=sp.coo_matrix((np.ones(len(adj)*2),(np.r_[adj[:,0],adj[:,1]],np.r_[adj[:,1],adj[:,0]])),(n,n)).tocsr()
    for _ in range(it):
        O=np.eye(K)[lab]; lab=(A@O+O*1.1).argmax(1)
    # absorb small islands
    for _ in range(4):
        m=lab[adj[:,0]]==lab[adj[:,1]]; nc,c=sp.csgraph.connected_components(sp.coo_matrix((np.ones(m.sum()),(adj[m,0],adj[m,1])),(n,n)),directed=False)
        sz=np.bincount(c); 
        for k in np.where(sz<40)[0]:
            f=np.where(c==k)[0]; nb=A[f].indices; nb=nb[c[nb]!=k]
            if len(nb): lab[f]=np.bincount(lab[nb]).argmax()
    return lab
def charts(name,V,F):
    m=trimesh.Trimesh(V,F,process=False); C=m.triangles_center; N=m.face_normals; adj=m.face_adjacency
    x,y,z=C.T
    if name=='jacket':
        _,p=sdf.jacket(C,True,True); t,s,h=p['t'],p['s'],p['h']; body=np.minimum(np.minimum(t,s),h); lin=body<-.005
        c=(sdf.interp(z,sdf.TJ,2)+sdf.interp(z,sdf.TJ,3))/2
        L=np.where(y<c,0,1); arm=(s<t+.004)&(abs(x)>.13); L[arm]=np.where(x[arm]>0,2,3)
        hd=(h<np.minimum(t,s)); inner=((N[:,0]*x+N[:,1]*(y-.045))<0)|(N[:,2]>.75); L[hd]=np.where(inner[hd],5,4)
        L[lin]=np.where(z[lin]>.45,6,np.where(abs(x[lin])>.35,np.where(x[lin]>0,7,8),9))
        win=(L==1)&(x>BX[0])&(x<BX[1])&(z>BX[2])&(z<BX[3])
        L=smooth_labels(L,adj); L[win&(L==1)]=10
        ph=np.arctan2(1,1)*0+p['ph']; al=p['al']
        cut=lambda a,b:((L[a]>=2)&(L[a]<=3)&(abs(ph[a]-ph[b])>np.pi))|((L[a]==4)&(x[a]*x[b]<0)&(y[a]<.05))|((L[a]==5)&(x[a]*x[b]<0)&(y[a]<.05))|((L[a]==6)&(x[a]*x[b]<0)&(y[a]<.045))|(((L[a]==7)|(L[a]==8))&(abs(ph[a]-ph[b])>np.pi))|((L[a]==9)&(x[a]*x[b]<0)&(y[a]>0))
    else:
        _,p=sdf.trousers(C,True,True); t,s,h=p['t'],p['s'],p['h']; body=np.minimum(np.minimum(t,s),h); lin=body<-.005; ph=p['ph']
        cy=np.where(z>-.25,.012,C[:,1]*0+np.interp(-z,[.25,.36,.56,.74,.905],[.012,.012,.030,.042,.030]))
        L=np.where(y<cy,0,2)+(x>0); pk=(h<s-.002)&(h<t); L[pk]=np.where(x[pk]>0,4,5)
        L[lin]=np.where(z[lin]>-.3,6,np.where(x[lin]>0,7,8)); L=smooth_labels(L,adj)
        cut=lambda a,b:((L[a]>=7)&(abs(ph[a]-ph[b])>np.pi))|((L[a]==6)&(x[a]*x[b]<0)&(y[a]>0))
    a,b=adj.T; seam=(L[a]!=L[b])|cut(a,b); return L,m.face_adjacency_edges[seam],p
def unwrap(name,V,F,L,E,boost):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],F.tolist()); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active=o;o.select_set(True)
    ek={tuple(sorted(e)) for e in E.tolist()}
    for e in me.edges: e.use_seam=tuple(sorted(e.vertices)) in ek
    me.uv_layers.new(name='UV0'); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.unwrap(method='MINIMUM_STRETCH',margin=.002,iterations=40) if 1 else 0
    bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    uv=np.empty(len(me.loops)*2,np.float32); me.uv_layers[0].data.foreach_get('uv',uv); uv=uv.reshape(-1,2); k=np.ones(len(F))
    for l,f in boost.items(): k[L==l]=f
    me.uv_layers[0].data.foreach_set('uv',(uv*np.repeat(k,3)[:,None]).ravel())
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
    print(bpy.ops.uv.pack_islands(rotate=True,rotate_method='AXIS_ALIGNED',scale=True,margin_method='FRACTION',margin=.0045,shape_method='CONCAVE')); bpy.ops.object.mode_set(mode='OBJECT')
    me.uv_layers[0].data.foreach_get('uv',(q:=np.empty(len(me.loops)*2,np.float32))); return q.reshape(-1,3,2)
def refw(files):
    from an import load
    Ps,Ns,Ws=[],[],[]
    for f in files:
        for lod,s,d,I in load('/opt/pusula/ext/refs/pack/xml/'+f):
            if lod!='High': continue
            W=np.zeros((len(d['Position']),128)); w=d['BlendWeights']/255; j=d['BlendIndices'].astype(int)
            for i in range(4): np.add.at(W,(np.arange(len(W)),j[:,i]),w[:,i])
            Ps.append(d['Position']);Ns.append(d['Normal']);Ws.append(W)
    P,N,W=map(np.vstack,(Ps,Ns,Ws)); mp=np.arange(128)
    for a in range(39,68): mp[a]=a+29;mp[a+29]=a
    for a in range(2,13): mp[a]=a+12;mp[a+12]=a
    for a,b in ((26,27),(29,30),(32,33)): mp[a]=b;mp[b]=a
    M=np.array([-1,1,1]); return np.r_[P,P*M],np.r_[N,N*M],np.r_[W,W[:,mp]]
def weights(V,F,files,arms):
    P,N,W=refw(files); m=trimesh.Trimesh(V,F,process=False); n=m.vertex_normals.copy(); k=.035
    d,i=cKDTree(np.c_[P,N*k]).query(np.c_[V,n*k],k=10); w=1/(d+.004)**2; w/=w.sum(1)[:,None]
    O=np.einsum('ij,ijk->ik',w,W[i]); e=m.edges_unique; A=sp.coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(len(V),)*2).tocsr(); A=sp.diags(1/np.asarray(A.sum(1)).ravel())@A
    for _ in range(5): O=.5*O+.5*(A@O)
    j=np.argsort(-O,1)[:,:4]; q=np.take_along_axis(O,j,1); q/=q.sum(1)[:,None]; b=np.floor(q*255).astype(int); b[:,0]+=255-b.sum(1); return b,j
if __name__=='__main__':
    for name,files,boost in (('jacket',['mp_m_freemode_01_mp_m_battle^jbib_014_u.ydd.xml','mp_m_freemode_01^jbib_007_u.ydd.xml'],{10:2.6,6:.55,7:.5,8:.5,9:.4,5:.8}),('trousers',['mp_m_freemode_01^lowr_001_r.ydd.xml'],{6:.3,7:.4,8:.4})):
        d=np.load(name+'_raw.npz');V,F=d['V'],d['F']; L,E,p=charts(name,V,F); print(name,np.bincount(L),'seams',len(E))
        uv=unwrap(name,V,F,L,E,boost); W,J=weights(V,F,files,0)
        ar=trimesh.Trimesh(V,F,process=False).area_faces; a=uv[:,1]-uv[:,0];b=uv[:,2]-uv[:,0]; ua=.5*(a[:,0]*b[:,1]-a[:,1]*b[:,0]); print('uv area',abs(ua).sum(),'flipped',(ua<0).mean(),'px/m@2048',[(l,round(float(2048*np.sqrt(abs(ua[L==l]).sum()/ar[L==l].sum())))) for l in np.unique(L)], uv.min(),uv.max())
        print('bones',np.unique(J[W>0])); np.savez(name+'_uvw.npz',V=V,F=F,L=L,uv=uv,W=W,J=J,seams=E)
