"""Ayri poz testleri: her eklem tek basina, SAG ve SOL ayri. Cikti: PNG + metrik."""
import numpy as np,trimesh,json,os,subprocess
from scipy.spatial.transform import Rotation as Ro
import sys; sys.path.insert(0,'/opt/pusula')
def rot(c,r): M=np.eye(4);R=Ro.from_euler('xyz',r,degrees=True).as_matrix();c=np.array(c,float);M[:3,:3]=R;M[:3,3]=c-R@c;return M
SH,EL,WR,TH,KN=(.185,.042,.44),(.338,.062,.225),(.500,.046,-.010),(.095,0,-.10),(.147,.035,-.53)
MIR=lambda M:np.diag([-1,1,1,1])@M@np.diag([-1,1,1,1])
arm=lambda s:dict(up=[40,66,67] if s>0 else [69,95,96],fo=[41,65] if s>0 else [70,94],ha=[42] if s>0 else [71],cl=[39] if s>0 else [68])
def armpose(s,sh=(0,0,0),el=(0,0,0),wr=(0,0,0),cl=(0,0,0)):
    C=rot((.06,.05,.46),cl);S=C@rot(SH,sh);E=S@rot(EL,el);W=E@rot(WR,wr); f=(lambda M:M) if s>0 else MIR; a=arm(s)
    return {**{j:f(C) for j in a['cl']},**{j:f(S) for j in a['up']},**{j:f(E) for j in a['fo']},**{j:f(W) for j in a['ha']}}
def legpose(s,th=(0,0,0),kn=(0,0,0)):
    T=rot(TH,th);K=T@rot(KN,kn);f=(lambda M:M) if s>0 else MIR; up,lo=([2,26],[3,4,5,11]) if s>0 else ([14,27],[15,16,17,23])
    return {**{j:f(T) for j in up},**{j:f(K) for j in lo}}
def spine(r):
    out={};M=np.eye(4)
    for j,z in ((35,.04),(36,.12),(37,.22),(38,.32)): M=M@rot((0,.04,z),np.array(r)/4); out[j]=M
    for j in list(range(39,97)): out[j]=M
    return out
P={'01_kol_yana_kaldir':('jacket',lambda s:armpose(s,(0,-60,0),cl=(0,-14,0))),'02_kol_one_uzat':('jacket',lambda s:armpose(s,(70,0,0))),'03_kol_yukari':('jacket',lambda s:armpose(s,(0,-105,0),cl=(0,-24,0))),
   '04_dirsek_bukme_90':('jacket',lambda s:armpose(s,el=(90,0,0))),'05_bilek_bukme_45':('jacket',lambda s:armpose(s,wr=(0,45,0))),'06_kol_asagi':('jacket',lambda s:armpose(s,(0,32,0))),
   '07_kalca_one_60':('trousers',lambda s:legpose(s,(-60,0,0))),'08_diz_bukme_90':('trousers',lambda s:legpose(s,(0,0,0),(90,0,0))),'09_bacak_yana_30':('trousers',lambda s:legpose(s,(0,-30,0)))}
Q={'10_govde_donus_30':('jacket',spine((0,0,30))),'11_govde_egilme_35':('jacket',spine((35,0,0))),'12_govde_yana_20':('jacket',spine((0,20,0)))}
D={k:np.load(k+'_uvw.npz') for k in ('jacket','trousers')}
def skin(k,B):
    d=D[k];V=d['V'];H=np.c_[V,np.ones(len(V))];M=np.stack([B.get(j,np.eye(4)) for j in range(128)]);O=np.zeros_like(V)
    for i in range(4): O+=(d['W'][:,i:i+1]/255)*np.einsum('nij,nj->ni',M[d['J'][:,i]],H)[:,:3]
    return O
def metric(k,O):
    d=D[k];F=d['F'];a=trimesh.Trimesh(d['V'],F,process=False);b=trimesh.Trimesh(O,F,process=False); e=a.edges_unique;l0=np.linalg.norm(a.vertices[e[:,0]]-a.vertices[e[:,1]],axis=1);l1=np.linalg.norm(O[e[:,0]]-O[e[:,1]],axis=1);ok=l0>.003;r=(l1/np.maximum(l0,1e-9))[ok]
    return dict(vol=float(b.volume/a.volume),p99=float(np.percentile(r,99)),p01=float(np.percentile(r,1)),mx=float(r.max()),over2=float((r>2).mean()*100))
def aabb_sym(k,A,B): # SAG poz, SOL pozun aynasi mi? noktadan YUZEYE uzaklik, mm
    F=D[k]['F'];m=trimesh.Trimesh(A*[-1,1,1],F[:,::-1],process=False); q=B[np.random.default_rng(0).choice(len(B),1500,replace=False)]
    return float(np.percentile(trimesh.proximity.closest_point(m,q)[1],99)*1000)
if __name__=='__main__':
    R={};todo=[]
    for k in D: R['00_duz_'+k+'_ayna_mm']=aabb_sym(k,D[k]['V'],D[k]['V'])
    for n,(k,f) in P.items():
        o={}
        for s,t in ((1,'SOL'),(-1,'SAG')): o[t]=skin(k,f(s)); R[f'{n}_{t}']=metric(k,o[t]); todo.append((f'{n}_{t}',k,o[t],s))
        R[n+'_ayna_mm']=aabb_sym(k,o['SOL'],o['SAG'])
    for n,(k,B) in Q.items(): O=skin(k,B);R[n]=metric(k,O);todo.append((n,k,O,0))
    json.dump(R,open('T/metrik.json','w'),indent=1)
    for q,v in R.items(): print(q,v if isinstance(v,float) else {a:round(b,3) for a,b in v.items()})
    import rend,bpy
    for k in ('jacket','trousers'):
        S=rend.setup('a',(520,520) if k=='jacket' else (420,560),14,items=(k,)); me=bpy.data.objects[k].data
        for n,kk,O,s in todo:
            if kk!=k: continue
            me.vertices.foreach_set('co',O.astype(np.float32).ravel()); me.normals_split_custom_set_from_vertices(trimesh.Trimesh(O,D[k]['F'],process=False).vertex_normals.tolist()); me.update()
            c,sc=((0,0,.30),1.5) if k=='jacket' else ((0,-.05,-.42),1.35); fr=0 if n[:2] in('01','03','05','06','09','10','12') else (55*(s or 1))
            for v,az in (('a',fr),('b',fr+180)): rend.shot(S,f'T/{n}_{v}.png',az,6,c,sc)

    for s,t in ((1,'SOL'),(-1,'SAG')):   # ikisi birlikte: etek + bacak
        S=rend.setup('a',(520,520),14)
        for k in ('jacket','trousers'):
            O=skin(k,legpose(s,(-60,0,0)));me=bpy.data.objects[k].data;me.vertices.foreach_set('co',O.astype(np.float32).ravel());me.normals_split_custom_set_from_vertices(trimesh.Trimesh(O,D[k]['F'],process=False).vertex_normals.tolist());me.update()
        for v,az in (('a',50*s),('b',0)): rend.shot(S,f'T/13_takim_kalca_60_{t}_{v}.png',az,6,(0,0,-.08),.95)
