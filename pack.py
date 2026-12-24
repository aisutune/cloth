import numpy as np,subprocess,os,shutil,sys,trimesh
from scipy.spatial import cKDTree
sys.path[:0]=['/opt/pusula','/opt/pusula/ext/build']; import pymeshlab as ml
T='/opt/pusula/ext/build/tool/bin/Release/net8.0/tool.dll'
X='/opt/pusula/xml'; shutil.rmtree(X,ignore_errors=True); os.makedirs(X)
OUT='/opt/pusula/pkg/pusula_kiyafet'; shutil.rmtree(OUT,ignore_errors=True); os.makedirs(OUT+'/stream')
PRE='mp_m_freemode_01_pusula'
for _f in ('fxmanifest.lua','client.lua','mp_m_freemode_01_pusula.meta'): shutil.copy('/opt/pusula/sablon/'+_f,OUT)
def dds(src,dst,size,mips,strength=None):
    subprocess.run(['convert',src,'-filter','Lanczos','-resize',f'{size}x{size}','-define','dds:compression=dxt1','-define',f'dds:mipmaps={mips-1}','-define','dds:cluster-fit=true',dst],check=True)
def texitem(n,size,mips,usage,flags):
    return f'<Item><Name>{n}</Name><Unk32 value="128"/><Usage>{usage}</Usage><UsageFlags>{flags}</UsageFlags><ExtraFlags value="0"/><Width value="{size}"/><Height value="{size}"/><MipLevels value="{mips}"/><Format>D3DFMT_DXT1</Format><FileName>{n}.dds</FileName></Item>'
fmt=lambda a,p=6:' '.join(f'{v:.{p}g}' for v in a)
def geom(P,W,J,N,UV,Tn,I):
    order=np.argsort(-W,1); L=[]
    for i in range(len(P)): L.append(f'{fmt(P[i])}   {" ".join(map(str,W[i]))}   {" ".join(map(str,J[i]))}   {fmt(N[i])}   255 128 0 255   0 0 0 0   {fmt(UV[i])}   {fmt(UV[i])}   {fmt(Tn[i])}')
    lay=''.join(f'<{k} />' for k in ('Position','BlendWeights','BlendIndices','Normal','Colour0','Colour1','TexCoord0','TexCoord1','Tangent'))
    lo,hi=P.min(0),P.max(0); bb=lambda t,v:f'<{t} x="{v[0]:.6g}" y="{v[1]:.6g}" z="{v[2]:.6g}" w="{v[0]:.6g}"/>'
    return f'''<Item><RenderMask value="255"/><Flags value="1"/><HasSkin value="1"/><BoneIndex value="0"/><Unknown1 value="128"/><Geometries><Item><ShaderIndex value="0"/>{bb('BoundingBoxMin',lo)}{bb('BoundingBoxMax',hi)}
<BoneIDs>{', '.join(map(str,range(128)))}</BoneIDs><VertexBuffer><Flags value="0"/><Layout type="GTAV1">{lay}</Layout><Data>
{chr(10).join(L)}
</Data></VertexBuffer><IndexBuffer><Data>{' '.join(map(str,I.ravel()))}</Data></IndexBuffer></Item></Geometries></Item>'''
def tang(V,F,uv,N):
    e1=V[F[:,1]]-V[F[:,0]];e2=V[F[:,2]]-V[F[:,0]];u1=uv[:,1]-uv[:,0];u2=uv[:,2]-uv[:,0];det=u1[:,0]*u2[:,1]-u2[:,0]*u1[:,1]; sg=np.where(det==0,1,np.sign(det)); T=(e1*u2[:,1:]-e2*u1[:,1:])*sg[:,None]
    q=np.round(np.c_[V[F].reshape(-1,3),uv.reshape(-1,2)],6); _,k=np.unique(q,axis=0,return_inverse=True); k=k.ravel(); A=np.zeros((k.max()+1,3)); np.add.at(A,k,np.repeat(T,3,0)); t=A[k].reshape(-1,3,3); Nc=N[F]; t-=Nc*(t*Nc).sum(-1,keepdims=True); l=np.linalg.norm(t,axis=-1,keepdims=True); t=np.where(l>1e-12,t/np.maximum(l,1e-12),[1,0,0]); return t,sg
def lod(d,target):
    if target is None: return d['V'],d['F'],d['uv']
    uv=d['uv'].reshape(-1,2); open('/tmp/l.mtl','w').write('newmtl a\nmap_Kd l.png\n'); subprocess.run(['convert','-size','16x16','xc:gray','/tmp/l.png'])
    with open('/tmp/l.obj','w') as o:
        o.write('mtllib l.mtl\n'+''.join(f'v {v[0]:.7f} {v[1]:.7f} {v[2]:.7f}\n' for v in d['V'])+''.join(f'vt {u[0]:.7f} {u[1]:.7f}\n' for u in uv)+'usemtl a\n'+''.join(f'f {f[0]+1}/{3*i+1} {f[1]+1}/{3*i+2} {f[2]+1}/{3*i+3}\n' for i,f in enumerate(d['F'])))
    s=ml.MeshSet(); s.load_new_mesh('/tmp/l.obj')
    s.meshing_decimation_quadric_edge_collapse_with_texture(targetfacenum=target,qualitythr=.3,extratcoordw=2.,preservenormal=True,preserveboundary=True)
    m=s.current_mesh(); return m.vertex_matrix(),m.face_matrix(),m.wedge_tex_coord_matrix().reshape(-1,3,2)
stat={}
def build(kind,slot,shader_vals):
    d=np.load(kind+'_uvw.npz'); vn0=np.load(kind+'_vt.npz')['N']; tr=cKDTree(d['V'])
    for n,s,m,f in ((f'{slot}_normal_000',1024 if kind=='trousers' else 2048,9 if kind=='trousers' else 10,kind+'_n.png'),(f'{slot}_spec_000',512,8,kind+'_s.png')): dds(f,f'{X}/{n}.dds',s,m)
    ns=1024 if kind=='trousers' else 2048; nm=9 if kind=='trousers' else 10; models=[]
    for tag,tg in (('High',None),('Medium',3600),('Low',1100)):
        V,F,uv=lod(d,tg); 
        if tg is None: N=vn0;W,J=d['W'],d['J']
        else: _,i=tr.query(V);N=vn0[i];W,J=d['W'][i],d['J'][i]
        t,sg=tang(V,F,uv,N); c=np.arange(len(F)*3).reshape(-1,3); vi=F.ravel(); U=uv.reshape(-1,2); Tn=np.c_[t.reshape(-1,3),np.repeat(sg,3)]
        key=np.c_[vi,np.round(U,6),np.round(Tn,3)]; _,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True); vi=vi[first]; UV=U[first].copy(); UV[:,1]=1-UV[:,1]
        models.append(f'<DrawableModels{tag}>'+geom(V[vi],W[vi],np.where(W[vi]>0,J[vi],0),N[vi],UV,Tn[first],inv.reshape(-1,3))+f'</DrawableModels{tag}>'); stat[f'{slot} {tag}']=(len(first),len(F)); assert len(first)<65535
    V=d['V'];lo,hi=V.min(0),V.max(0);c=(lo+hi)/2;R=np.linalg.norm(V-c,axis=1).max(); v3=lambda t,v:f'<{t} x="{v[0]:.6g}" y="{v[1]:.6g}" z="{v[2]:.6g}"/>'
    par=''.join(f'<Item name="{k}" type="Texture">'+(f'<Name>{v}</Name>' if v else '')+'</Item>' for k,v in (('DiffuseSampler',f'{slot}_diff_000_a_uni'),('TextureSamplerDiffPal',''),('VolumeSampler','givemechecker'),('BumpSampler',f'{slot}_normal_000'),('SpecSampler',f'{slot}_spec_000')))
    par+=''.join(f'<Item name="{k}" type="Vector" x="{v[0]}" y="{v[1]}" z="{v[2]}" w="{v[3]}"/>' for k,v in shader_vals)
    xml=f'''<?xml version="1.0" encoding="UTF-8"?>
<DrawableDictionary><Item><Name>{slot}_000_u</Name>{v3('BoundingSphereCenter',c)}<BoundingSphereRadius value="{R:.6g}"/>{v3('BoundingBoxMin',lo)}{v3('BoundingBoxMax',hi)}
<LodDistHigh value="9998"/><LodDistMed value="9998"/><LodDistLow value="9998"/><LodDistVlow value="9998"/><FlagsHigh value="1"/><FlagsMed value="1"/><FlagsLow value="1"/><FlagsVlow value="0"/>
<ShaderGroup><TextureDictionary>{texitem(f'{slot}_spec_000',512,8,'SPECULAR','X32, X64, X128, UNK24')}{texitem(f'{slot}_normal_000',ns,nm,'NORMAL','X32, X64, X128, X512, UNK24')}</TextureDictionary>
<Shaders><Item><Name>ped</Name><FileName>hash_203B2307</FileName><RenderBucket value="0"/><Parameters>{par}</Parameters></Item></Shaders></ShaderGroup>{''.join(models)}</Item></DrawableDictionary>'''
    open(f'{X}/{slot}.ydd.xml','w').write(xml); subprocess.run(['dotnet',T,'ydd',f'{X}/{slot}.ydd.xml',f'{OUT}/stream/{PRE}^{slot}_000_u.ydd',X],check=True)
    for v in 'abcd':
        n=f'{slot}_diff_000_{v}_uni'; dds(f'{kind}_{v}.png',f'{X}/{n}.dds',2048,10)
        open(f'{X}/{n}.ytd.xml','w').write(f'<?xml version="1.0" encoding="UTF-8"?>\n<TextureDictionary>{texitem(n,2048,10,"DIFFUSE","X32, X64, X128, X512, UNK24")}</TextureDictionary>'); subprocess.run(['dotnet',T,'ytd',f'{X}/{n}.ytd.xml',f'{OUT}/stream/{PRE}^{n}.ytd',X],check=True)
SV=[('umGlobalParams',(.0025,.0025,7,7)),('envEffFatThickness',(25,25,0,0)),('specularIntensityMult',(.125,0,0,0)),('specularFalloffMult',(100,0,0,0)),('specularFresnel',(.97,0,0,0)),('bumpiness',(1,0,0,0)),('detailSettings',(0,0,24,0)),('StubbleControl',(2,.6,0,0))]
build('jacket','jbib',SV); build('trousers','lowr',SV)
subprocess.run(['dotnet',T,'ymt','pusula',f'{OUT}/stream/{PRE}.ymt'],check=True)
print(stat); import json; json.dump(stat,open('stat.json','w'))
