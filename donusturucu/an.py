import sys,glob,numpy as np
from lxml import etree
def load(f):
    r=etree.parse(f).getroot(); out=[]
    for it in r.findall('Item'):
        for lod in ('High','Medium','Low','VeryLow'):
            for m in it.findall(f'DrawableModels{lod}/Item'):
                for g in m.findall('Geometries/Item'):
                    lay=[c.tag for c in g.find('VertexBuffer/Layout')]
                    n=dict(Position=3,BlendWeights=4,BlendIndices=4,Normal=3,Colour0=4,Colour1=4,Tangent=4)
                    A=np.array([[float(x) for x in l.split()] for l in (g.find('VertexBuffer/Data') if g.find('VertexBuffer/Data') is not None else g.find('VertexBuffer/Data2')).text.strip().split('\n')])
                    d={};k=0
                    for c in lay:
                        w=n.get(c,2); d[c]=A[:,k:k+w];k+=w
                    I=np.array(g.find('IndexBuffer/Data').text.split(),int).reshape(-1,3)
                    out.append((lod,int(g.find('ShaderIndex').get('value')),d,I))
        print(f.split('/')[-1],it.findtext('Name'),[(s.findtext('Name'),s.findtext('FileName'),s.find('RenderBucket').get('value')) for s in it.findall('ShaderGroup/Shaders/Item')], 'skel',it.find('Skeleton') is not None)
    return out
if __name__=='__main__':
    B={}
    for f in sorted(glob.glob('xml/*.ydd.xml')):
        for lod,s,d,I in load(f):
            P=d['Position']; print(' ',lod,s,list(d),len(P),'v',len(I),'t',P.min(0),P.max(0),'c0',np.unique(d['Colour0'],axis=0)[:6].tolist(),'c1',np.unique(d.get('Colour1',np.zeros((1,4))),axis=0)[:4].tolist())
            W=d['BlendWeights']/255; J=d['BlendIndices'].astype(int)
            for j in np.unique(J[W>0]):
                w=(W*(J==j)).sum(1); m=w>.6
                B.setdefault(j,[]).append((w[:,None]*P).sum(0).tolist()+[w.sum()])
    for j in sorted(B):
        a=np.array(B[j]); print(j,(a[:,:3].sum(0)/a[:,3].sum()).round(3),a[:,3].sum().round(1))
