import sys,glob,numpy as np; sys.path.insert(0,'/opt/pusula/ext/build')
from an import load; import trimesh
from lxml import etree
for f in sorted(glob.glob('rt/*.ydd.xml')):
    for lod,s,d,I in load(f):
        P,N,T=d['Position'],d['Normal'],d['Tangent']; W=d['BlendWeights']; U=d['TexCoord0']
        a,b,c=I.T; fn=np.cross(P[b]-P[a],P[c]-P[a]); u1,u2=U[b]-U[a],U[c]-U[a]; D=u1[:,0]*u2[:,1]-u2[:,0]*u1[:,1]; ok=abs(D)>1e-10
        dv=((P[c]-P[a])*u1[:,:1]-(P[b]-P[a])*u2[:,:1])[ok]/D[ok][:,None]; B=(np.cross(N,T[:,:3])*T[:,3:])[a][ok]
        print(' ',lod,len(P),len(I),'w sum',W.sum(1).min(),W.sum(1).max(),'bones',int(d['BlendIndices'].max()),'winding ok',round(float(((fn*N[a]).sum(1)>0).mean()),4),'B.dv<0',round(float(((B*dv).sum(1)<0).mean()),3),'uv',U.min().round(3),U.max().round(3),'finite',all(np.isfinite(v).all() for v in d.values()),P.min(0).round(3),P.max(0).round(3))
    r=etree.parse(f).getroot(); print('  tex',[(t.findtext('Name'),t.find('Width').get('value'),t.findtext('Format'),t.find('MipLevels').get('value')) for t in r.iter('Item') if t.find('Width') is not None],[ (i.get('name'),i.findtext('Name')) for i in r.iter('Item') if i.get('type')=='Texture'])
for f in sorted(glob.glob('rt/*.ytd.xml')):
    r=etree.parse(f).getroot(); print(f[-32:],[(t.findtext('Name'),t.find('Width').get('value'),t.findtext('Format'),t.find('MipLevels').get('value')) for t in r])
