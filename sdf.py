import numpy as np
f32=np.float32
def interp(z,tab,c):
    t=np.array(tab); from scipy.interpolate import PchipInterpolator as P
    return P(t[:,0],t[:,c],extrapolate=False)(np.clip(z,t[0,0],t[-1,0]))
def smin(a,b,k):
    h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def chain(P,pts,rad):
    """round-cone chain; returns dist, arclength param, closest axis pt"""
    best=None; L=0
    for i in range(len(pts)-1):
        a=np.array(pts[i]);b=np.array(pts[i+1]);d=b-a;l=np.linalg.norm(d)
        t=np.clip(((P-a)@d)/l**2,0,1); q=a+t[:,None]*d
        dd=np.linalg.norm(P-q,axis=1)-(rad[i]+(rad[i+1]-rad[i])*t); s=L+t*l
        if best is None: best=[dd,s,q]
        else:
            m=dd<best[0]; best=[smin(best[0],dd,.012),np.where(m,s,best[1]),np.where(m[:,None],q,best[2])]
        L+=l
    return best
rng=np.random.default_rng(7)
_d=rng.normal(size=(24,3));_d/=np.linalg.norm(_d,axis=1)[:,None];_ph=rng.uniform(0,6.28,24)
def noise(P,f,o=0,n=6):
    s=0
    for i in range(n): s=s+np.sin((P@_d[(i+o)%24])*f*(1+.23*i)+_ph[(i+o)%24])
    return s/n
def ridge(x,p=2.2): return (.5+.5*np.sin(x))**p
# ---------------- JACKET
#  z, halfwidth, yfront, yback
TJ=[(-.20,.206,-.170,.182),(-.125,.206,-.170,.182),(-.085,.210,-.175,.186),(-.04,.222,-.186,.196),(.03,.222,-.188,.194),(.12,.218,-.184,.190),(.21,.214,-.178,.188),(.30,.212,-.168,.190),(.38,.206,-.154,.188),(.44,.196,-.138,.178),(.49,.176,-.118,.166),(.535,.138,-.096,.152),(.57,.105,-.074,.138),(.60,.098,-.060,.134),(.64,.096,-.052,.140),(.70,.098,-.050,.146)]
ARM=[(.150,.040,.452),(.250,.053,.342),(.338,.063,.225),(.420,.057,.106),(.500,.046,-.010),(.545,.041,-.075)]
AR=[.092,.084,.076,.0705,.062,.056]
S_EL=np.linalg.norm(np.subtract(ARM[1],ARM[0]))+np.linalg.norm(np.subtract(ARM[2],ARM[1]))
S_W=S_EL+np.linalg.norm(np.subtract(ARM[3],ARM[2]))+np.linalg.norm(np.subtract(ARM[4],ARM[3]))
def torso(P,T,n=2.5):
    a=interp(P[:,2],T,1);f=interp(P[:,2],T,2);b=interp(P[:,2],T,3)
    c=(f+b)/2;h=(b-f)/2
    r=(np.abs(P[:,0]/a)**n+np.abs((P[:,1]-c)/h)**n)**(1/n)
    return (r-1)*np.minimum(a,h)*.95
def armphi(P,q):
    d=P-q; ax=np.array([.62,.02,-.78]);ax/=np.linalg.norm(ax)
    o=np.array([.78,0,.62]);o/=np.linalg.norm(o); y=np.array([0,1.,0])
    return np.arctan2(d@y,d@o)   # 0 = outer side, +pi/2 back, -pi/2 front, pi = under
def ell(P,c,r):
    q=(P-np.array(c))/np.array(r); k=np.linalg.norm(q,axis=1); return (k-1)*min(r)
def jacket(P,folds=True,parts=False):
    M=P.copy(); M[:,0]=np.abs(P[:,0])
    t=torso(P,TJ); t=np.maximum(np.maximum(t,P[:,2]-.72),-.165-P[:,2])
    tt=t; s,al,q=chain(M,ARM,AR)
    ph=armphi(M,q)
    if folds:
        w=noise(P,14,3)
        # gathers above hem band
        g=ss(-.075,-.05,P[:,2])*(1-ss(-.02,.10,P[:,2]))
        t=t-.0045*g*ridge(np.arctan2(P[:,1],P[:,0]*.9)*17+w*3)
        # drag lines from the armpit towards the zip
        u=(M[:,0]*.75+P[:,2]*.95); g=np.exp(-((P[:,2]-.27)/.12)**2)*ss(.05,.15,M[:,0])
        t=t-.0055*g*ridge(u*62+w*2.4)
        g=np.exp(-((P[:,2]-.12)/.07)**2)*ss(.08,.17,M[:,0]); t=t-.004*g*ridge(P[:,2]*85-M[:,0]*30+w*2.2)
        # elbow and cuff stack
        inner=.35+.65*(.5-.5*np.cos(ph-.2))
        g=np.exp(-((al-S_EL)/.06)**2); s=s-.0068*g*inner*ridge(al*105+1.6*np.cos(ph)+w*1.6)
        g=ss(S_W-.115,S_W-.06,al)*(1-ss(S_W-.034,S_W-.022,al)); s=s-.0062*g*ridge(al*165+.9*np.sin(ph*2)+w*1.8)
        g=np.exp(-((al-.10)/.05)**2); s=s-.0045*g*ridge(ph*4+al*50+w*2)
        # cuff band is tighter than the sleeve
    s=s+.007*ss(S_W-.032,S_W-.024,al)
    ss0=s; b=smin(t,s,.035)
    # hood lying on the back
    rim=[(.0,-.108,.520),(.058,-.092,.538),(.106,-.040,.566),(.124,.040,.592),(.104,.125,.606),(.055,.172,.606),(0,.186,.604)]
    r,rl,_=chain(M,rim,[.010,.014,.020,.026,.030,.031,.031])
    pouch=ell(P,(0,.162,.505),(.140,.066,.118))
    if folds: pouch=pouch-.005*ridge(P[:,2]*75+M[:,0]*M[:,0]*300+noise(P,12,9)*1.6)*ss(.0,.06,.62-P[:,2])
    h=smin(r,pouch,.03)
    cav=ell(P,(0,.128,.625),(.092,.052,.080)); h=smax(h,-cav,.012)
    F=smin(b,h,.012); 
    z=P[:,2]
    # collar: slanted top edge + hollow for the neck
    top=(z-.622-.20*(P[:,1]-.045)-.5*np.maximum(-P[:,1]-.02,0)*0)
    F=np.where(np.hypot(P[:,0],P[:,1]-.045)<.112,smax(b,top,.006),b); F=smin(F,h,.010)
    neck=np.maximum(torso(P,TJ)+.010,.545+.10*(P[:,1])-z); F=smax(F,-neck,.005)
    # hem
    hem=(-.112-z)+.10*P[:,1]; F=smax(F,hem,.004)
    F=smax(F,-np.maximum(tt+.012,z+.055),.004)
    # cuffs
    w=np.array(ARM[4]);d=np.array(ARM[5])-w;d/=np.linalg.norm(d); k=(M-w)@d
    near=M[:,0]>.40
    F=np.where(near,smax(F,k-.012,.004),F); F=np.where(near,smax(F,-np.maximum(ss0+.010,-.030-k),.004),F)
    if parts: return F,dict(t=t,s=s,h=h,al=al,ph=ph,M=M)
    return F
# ---------------- TROUSERS
TP=[(-.33,.196,-.118,.150),(-.20,.200,-.124,.157),(-.12,.196,-.128,.158),(-.05,.188,-.128,.150),(.02,.178,-.128,.138),(.06,.174,-.128,.134),(.12,.174,-.128,.134)]
LEG=[(.098,.018,-.20),(.116,.010,-.36),(.146,.030,-.56),(.155,.042,-.74),(.157,.030,-.905),(.157,.026,-1.0)]
LR=[.104,.098,.083,.077,.063,.058]
def trousers(P,folds=True,parts=False):
    M=P.copy(); M[:,0]=np.abs(P[:,0])
    p=torso(P,TP,2.3); p=smax(p,-(P[:,2]+.27),.05); p=np.maximum(p,P[:,2]-.12)
    s,al,q=chain(M,LEG,LR); d=M-q; ph=np.arctan2(d[:,1],d[:,0]) # 0 outer, -pi/2 front
    z=P[:,2]
    if folds:
        w=noise(P,13,5)
        g=np.exp(-((z+.60)/.06)**2)*(.4+.6*ss(-.3,.9,np.sin(ph))); s=s-.0068*g*ridge(z*105+np.cos(ph)*1.5+w*1.8)
        g=ss(-.905,-.88,z)*(1-ss(-.80,-.73,z)); s=s-.0078*g*ridge(z*118+1.1*np.sin(ph)+w*2.2)
        g=np.exp(-((z+.27)/.06)**2)*ss(.02,.07,M[:,0]); s=s-.005*g*ridge((z+.8*M[:,0])*75+w*2); 
        g=np.exp(-((z+.40)/.05)**2)*ss(.2,.9,-np.cos(ph)); s=s-.004*g*ridge(z*90+w*2)
    s=s+.007*(1-ss(-.918,-.908,z))
    F=smin(p,s,.03)
    # cargo pocket: puffed box on the outer thigh
    c=np.array([.215,.028,-.455]); e=np.array([.030,.068,.082]); r=.016
    Q=M-c; Q[:,0]+= (z+.455)*(-.10); k=np.abs(Q)-e+r
    box=np.linalg.norm(np.maximum(k,0),axis=1)+np.minimum(k.max(1),0)-r
    if folds: box=box-.0035*ridge(P[:,1]*70+w*2)*ss(-.50,-.47,-z-.0)*0-.003*ridge(z*60+w*3)
    box=smax(box,s-.022,.008)
    F=smin(F,box,.008)
    F=smax(F,z-.075,.004); F=smax(F,-np.maximum(torso(P,TP,2.3)+.010,.02-z),.004)
    F=smax(F,-.94-z,.004); F=smax(F,-np.maximum(s+.010,z+.905),.004)
    if parts: return F,dict(t=p,s=s,h=box,al=al,ph=ph,M=M)
    return F
def grad(fn,P,e=.0008):
    G=np.zeros_like(P)
    for i in range(3):
        a=P.copy();a[:,i]+=e;b=P.copy();b[:,i]-=e;G[:,i]=(fn(a)-fn(b))/(2*e)
    return G
def project(fn,P,it=6):
    P=P.copy()
    for _ in range(it):
        v=fn(P);G=grad(fn,P);P-=(v/np.maximum((G**2).sum(1),.2))[:,None]*G*.9
    return P
