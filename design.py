import numpy as np,cv2,ctypes,sys
sys.path.insert(0,'/opt/pusula'); import sdf
from sdf import ss
from PIL import Image,ImageDraw,ImageFont
lib=ctypes.CDLL('/opt/pusula/ras.so')
def raster(px,W,H,z=None):
    px=np.ascontiguousarray(px.reshape(-1,6),np.float64); idb=np.full(W*H,-1,np.int32); bc=np.zeros((W*H,2),np.float32); zb=np.zeros(W*H,np.float32); P=lambda a:a.ctypes.data_as(ctypes.c_void_p)
    zz=np.ascontiguousarray(z,np.float64) if z is not None else None
    lib.ras(len(px),P(px),P(zz) if zz is not None else None,W,H,P(idb),P(bc),P(zb)); return idb,np.c_[bc,1-bc.sum(1)]
rng=np.random.default_rng(11)
def vol(n,s):
    from scipy.ndimage import gaussian_filter as g
    a=g(rng.normal(size=(n,)*3),s,mode='wrap'); return (a/a.std()).astype(np.float32)
V1,V2=vol(96,1.1),vol(96,2.4)
from scipy.ndimage import map_coordinates as mc
def tex(V,P,f): return mc(V,(P*f).T%96,order=1,mode='grid-wrap')
def lin(d,w,aa=.0007): return 1-ss(w/2-aa,w/2+aa,np.abs(d))      # band mask
def step(d,aa=.0007): return ss(-aa,aa,d)
def groove(d,w=.0013): return -np.exp(-(d/w)**2)+.45*np.exp(-((np.abs(d)-.004)/.003)**2)
def dash(d,s,off=.0055,per=.0055,w=.0013): return lin(np.abs(d)-off,w,.0004)*ss(.12,.22,np.abs((s/per)%1-.5)*-1+.42)
def textmask(txt,h=200,sp=26,font='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'):
    f=ImageFont.truetype(font,h); w=int(sum(f.getlength(c)+sp for c in txt))+40; im=Image.new('L',(w,int(h*1.1)),0);d=ImageDraw.Draw(im);x=20
    for c in txt: d.text((x,-h*.02),c,font=f,fill=255); x+=f.getlength(c)+sp
    a=np.array(im); ys=np.where(a.max(1)>0)[0]; return a[ys[0]:ys[-1]+1]
TXT=textmask('PUSULA')
def samp(img,u,v):  # u,v in 0..1 (v down), zero outside
    h,w=img.shape[:2]; n=len(u); m=-n%1024; f=lambda a,k:np.r_[a*k-.5,np.full(m,-9.)].astype(np.float32).reshape(-1,1024)
    r=cv2.remap(img,f(u,w),f(v,h),cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0); return r.reshape(n+m,-1)[:n] if img.ndim==3 else r.ravel()[:n]
def rose(x,y,R):  # compass emblem mask: ring + 8-point star, original
    r=np.hypot(x,y)/R; a=np.arctan2(x,y); 
    def pt(k,o,L,w): 
        b=(a-o+np.pi/k)%(2*np.pi/k)-np.pi/k; X=r*np.cos(b);Y=np.abs(r*np.sin(b)); return (Y<w*(1-X/L))&(X>=0)&(X<L)
    ring=np.abs(r-.80)<.055; star=pt(4,0,1.0,.17); dia=pt(4,np.pi/4,.60,.13); tick=pt(1,0,1.0,.17)
    return ring,star,dia,tick
EM=cv2.imread('/opt/pusula/emb_rgba.png',-1); EH=cv2.imread('/opt/pusula/emb_h.png',0)
def premip(img,s): return cv2.resize(img,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
EMW=.335; EMH=EMW*EM.shape[0]/EM.shape[1]; EMC=(0,.236)   # metres on the back
PAL=dict(a=('Gece',(43,53,66),(21,25,31),(216,68,47),(236,226,205),(27,31,38)),
         b=('Kum',(188,164,128),(70,55,43),(31,111,107),(240,232,214),(92,74,58)),
         c=('Çam',(58,82,67),(27,37,32),(224,166,58),(232,228,208),(42,53,46)),
         d=('Kül',(160,165,169),(43,48,55),(54,98,196),(240,240,238),(58,64,72)))
def fleece(P): 
    n=.55*tex(V1,P,900)+.65*tex(V2,P,620); return n
def cloth(P,q,t): # fine diagonal weave
    return np.sin((q+t)*2*np.pi/.0024)*.5+np.sin((q-t)*2*np.pi/.0024)*.35
def jacket(P,scale):
    """returns dict of layer masks (palette-independent) + height(m)"""
    x,y,z=P.T; _,p=sdf.jacket(P,False,True); t,s,h,al,ph=p['t'],p['s'],p['h'],p['al'],p['ph']; ax=np.abs(x)
    c=(sdf.interp(z,sdf.TJ,2)+sdf.interp(z,sdf.TJ,3))/2; front=y<c
    body=np.minimum(np.minimum(t,s),h); lining=body<-.0035
    hd=(h<np.minimum(t,s)); arm=(~hd)&(s<t)&(ax>.12); tor=(~hd)&(~arm)
    H=np.zeros(len(P)); K={}
    zf=np.where(front,.372+.10*ax,.392); dy=np.where(tor,z-zf,np.where(arm,(.118-al),1)); yoke=np.where(tor|arm,step(dy),0)
    ribj=np.where(tor,step(-.058-z),0); ribc=np.where(arm,step(al-(sdf.S_W-.027)),0); rib=np.maximum(ribj,ribc)
    # zip
    xz=.026+.05*z; dz=(x-xz); zz=(tor&front&(z<.63))|((h<np.minimum(t,s))&(y<-.03)&False)
    tape=np.where(zz,lin(dz,.017),0); teeth=np.where(zz,lin(dz,.0055),0)*(.55+.45*np.sign(np.sin(z*2*np.pi/.0052)+.1)); pull=np.where(zz,lin(dz,.0085)*lin(z-.47,.024),0)
    flap=np.where(zz,step(dz-.0085)*step(.034-dz),0)
    # hand pockets, slanted zips
    a=np.array([.172,.005]);b=np.array([.118,.165]); d=b-a;l=np.hypot(*d);d/=l; u=(ax-a[0])*d[0]+(z-a[1])*d[1]; w=(ax-a[0])*d[1]-(z-a[1])*d[0]
    pin=ss(-.004,-.002,u)*ss(-.004,-.002,l-u); fr=np.where(tor&front,1,0)
    ptape=fr*pin*lin(w,.017); pteeth=fr*pin*lin(w,.005)*(.55+.45*np.sign(np.sin(u*2*np.pi/.0052)+.1)); ppull=fr*lin(w,.008)*lin(u-l+.012,.018)
    dpock=np.maximum(np.abs(w)-.0085,np.maximum(-u-.003,u-l-.003))
    # chest pocket on the wearer's right (x<0)
    cx,cz,hw,hh=-.092,.292,.045,.048; q=np.maximum(np.abs(x-cx)-hw,np.abs(z-cz)-hh); chest=fr*step(-q); dfl=z-(cz+hh-.030-.010*np.cos((x-cx)/hw*np.pi*.5)); cflap=chest*step(dfl)
    # elbow patch
    ep=((al-sdf.S_EL)/.075)**2+((np.angle(np.exp(1j*(ph-1.05))))/.72)**2; dep=(np.sqrt(ep)-1)*.055; elb=np.where(arm,step(-dep),0)
    quilt=elb*groove(((al*1.0+ph*.068)/.017%1-.5)*.017,.0015)
    pipe=np.where(arm,lin((np.angle(np.exp(1j*(ph+.10))))*.068,.006)*step(al-.122)*step(sdf.S_W-.030-al),0)
    # seams
    seams=[]
    def add(cond,d,s_,top=True): 
        nonlocal H; H=H+np.where(cond,groove(d)*.0010,0); seams.append(np.where(cond,dash(d,s_),0) if top else 0*d)
    notz=(tape<.5)&(ptape<.5)
    add((tor|arm)&notz,dy,np.where(arm,ph*.09,x+0*z))
    dah=(t-s)*.75; add((tor|arm)&(ax>.12)&(z>.22),dah,np.arctan2(z-.40,y-.04)*.095)
    add(tor&(z<.36)&(z>-.056),(y-c)*1.0,z,False)
    add(tor,z+.058,x*1.0,True); add(arm,al-(sdf.S_W-.027),ph*.06)
    dhj=(h-np.minimum(t,s))*.8; add((np.abs(dhj)<.02)&(z>.36)&((y>.02)|(ax>.05)),dhj,ax+z,False)
    add(hd&(y>.10),x,z+y); add((chest>.01)|(fr*(q<.012)>0),q,np.where(np.abs(x-cx)-hw>np.abs(z-cz)-hh,z,x)); add(chest>.5,dfl,x)
    add(arm&(np.abs(dep)<.02),dep,ph*.075+al); add((fr>0)&(np.abs(dpock)<.012),dpock,u); add(zz&(dz>0)&(dz<.05),dz-.034,z)
    top=np.clip(sum(seams),0,1)
    # embroidery: wordmark on chest flap/back, emblem on sleeve
    emw=np.zeros(len(P)); 
    if 1:
        W=.108;Hh=W*TXT.shape[0]/TXT.shape[1]; T=samp(premip(TXT,.35),x*-1/-W*1+.5 if False else (.5-x/W),(.074-z)/Hh+.5)/255.; T=np.where(tor&~front,T,0)
        W2=.058;H2=W2*TXT.shape[0]/TXT.shape[1]; T2=samp(premip(TXT,.2),(x-cx)/W2+.5,(cz-.016-z)/H2+.5)/255.; emw=np.maximum(T,np.where(chest>.5,T2,0))
    # emblem on the wearer's left upper arm (x>0)
    ex=-(np.angle(np.exp(1j*(ph+.0))))*.082; ey=-(al-.185); sel=arm&(x>0)&(np.hypot(ex,ey)<.040); ring,star,dia,tick=rose(ex,ey,.030); badge=np.where(sel,step(.0355-np.hypot(ex,ey)),0); edge=np.where(sel,lin(np.hypot(ex,ey)-.0340,.0034),0)
    pipe=pipe*(1-badge)
    satin=np.maximum(emw,np.where(sel,(ring|star|dia).astype(float),0))
    # portrait
    u=(EMC[0]-x)/EMW+.5; v=(EMC[1]-z)/EMH+.5; ok=tor&(~front)&(u>0)&(u<1)&(v>0)&(v<1); k=min(1,scale*EMW/EM.shape[1]*1.15); I=premip(EM,k).astype(np.float32); hI=premip(EH,k).astype(np.float32)
    U,Vv=np.where(ok,u,-1),np.where(ok,v,-1); r=samp(I,U,Vv); pa=r[:,3]/255; prgb=r[:,2::-1]/255; ph_=samp(hI,U,Vv)/255
    blur=cv2.GaussianBlur(I[...,3],(0,0),I.shape[1]*.011); halo=samp(blur,U,Vv)/255
    fl=fleece(P); wv=cloth(P,np.where(arm,ph*.075,x+y*.6),np.where(arm,al,z))
    nyl=np.maximum.reduce([yoke*(1-rib),chest,elb,flap]); 
    ribs=np.where(tor,np.sin(np.arctan2(y-.01,x*.9)*.2*2*np.pi/.0062),np.sin(ph*.058*2*np.pi/.0056))
    ff=(1-nyl)*(1-rib)*(1-tape)*(1-ptape)*(1-pa)*(1-badge)*(1-satin)
    H=H*(1-pa)+ff*fl*.00034+nyl*wv*.00005+rib*ribs*.00065+ (tape*.0004+teeth*.0010+pull*.0016)+(ptape*.0004+pteeth*.0010+ppull*.0016)+chest*.0010+cflap*.0008+elb*.0006+quilt*.0007+flap*.0007+top*.0004+pipe*.0008+badge*.0006+satin*(.0008+.00022*np.sin((x+z*.3 if True else 0)*2*np.pi/.0013))
    H=H+pa*.0009+pa*ph_*.0013-(1-pa)*halo*.0006
    return dict(H=H,lining=lining,hd=hd,arm=arm,nyl=nyl,rib=rib,ribs=ribs,tape=tape,teeth=teeth,pull=pull,ptape=ptape,pteeth=pteeth,ppull=ppull,top=top,pipe=pipe,badge=badge,edge=edge,satin=satin,tick=np.where(sel,tick,False),pa=pa,prgb=prgb,halo=halo,fl=fl,wv=wv,chest=chest,rim=np.where(hd,ss(.55,.60,z),0))
def trousers(P,scale):
    x,y,z=P.T; _,p=sdf.trousers(P,False,True); t,s,h,al,ph=p['t'],p['s'],p['h'],p['al'],p['ph']; ax=np.abs(x)
    body=np.minimum(np.minimum(t,s),h); lining=body<-.0035; cy=np.interp(-z,[.25,.36,.56,.74,.905],[.012,.012,.030,.042,.030]); front=y<cy
    pk=(h<s-.001)&(h<t); H=np.zeros(len(P)); outer=(~pk)
    rib=step(-.913-z); wb=step(z-.035)
    legc=np.interp(-z,[.2,.36,.56,.74,.905],[.098,.116,.146,.155,.157])
    side=(~pk)&(ax>legc)&(z<.03); dside=(y-cy)
    inn=(~pk)&(ax<legc)&(z<-.26)
    # knee panel
    kn=((z+.575)/.105)**4+((ax-.140)/.062)**4; dk=(kn**.25-1)*.075; knee=np.where(front&~pk,step(-dk),0); quilt=knee*groove((((z+.10*np.abs(ax-.14)*4)/.021)%1-.5)*.021,.0016)
    # slash pocket
    a=np.array([.185,-.175]);b=np.array([.120,.010]); d=b-a;l=np.hypot(*d);d/=l; u=(ax-a[0])*d[0]+(z-a[1])*d[1]; w=(ax-a[0])*d[1]-(z-a[1])*d[0]; slash=np.where(front&~pk&(u>0)&(u<l+.03),1,0)
    # back pockets
    q=np.maximum(np.abs(ax-.095)-.050,np.abs(z+.115)-.055); bp=np.where((~front)&~pk,step(-q),0)
    # cargo flap
    dcf=z-(-.420-.010*np.cos((y-.028)/.068*np.pi/2)); cf=np.where(pk,step(dcf),0); tab=np.where(pk,lin(y-.028,.016)*step(z+.452)*step(-.400-z),0)
    piping=np.where(side,lin(dside,.006)*step(-.05-z)*step(z+.905),0)
    seams=[]
    def add(cond,d,s_,top=True):
        nonlocal H; H=H+np.where(cond,groove(d)*.0010,0); seams.append(np.where(cond,dash(d,s_),0) if top else 0*d)
    add(side,dside,z); add(inn,dside,z,False); add((~pk)&(ax<.03)&(z>-.33),x,z+y)
    add(front&~pk&(np.abs(dk)<.02),dk,ax+z); add(slash>0,w,u); add((~front)&(~pk)&(np.abs(q)<.02),q,np.where(np.abs(ax-.095)-.05>np.abs(z+.115)-.055,z,x)); add(bp>.5,z+.085,x)
    add(pk,dcf,y); pe=np.maximum(np.abs(y-.028)-.055,np.abs(z+.455)-.069); add(pk,pe,y+z); add(~pk,z+.913,ph*.06); add(~pk,z-.035,x)
    top=np.clip(sum(seams),0,1)*(1-tab)
    ex=(y-.028);ey=(z+.492); sel=pk&(x>0)&(np.hypot(ex,ey)<.03); ring,star,dia,tick=rose(-ex,ey,.022); satin=np.where(sel,(ring|star|dia).astype(float),0)
    W=.075;Hh=W*TXT.shape[0]/TXT.shape[1]; T=samp(premip(TXT,.25),np.where(pk&(x<0),(.028-y)/W*-1*-1+.5,-1),(-.490-z)/Hh+.5)/255.; satin=np.maximum(satin,T)
    wv=cloth(P,np.where(ax>0,ph*.08,0),z); fl=fleece(P)
    nyl=np.maximum.reduce([knee,cf,bp*0,np.where(slash>0,step(w)*0,0)]); ribs=np.sin(ph*.058*2*np.pi/.0056)
    H=H+(1-rib)*(wv*.00007+tex(V2,P,500)*.00006)+rib*ribs*.00065+knee*.0006+quilt*.0007+cf*.0009+tab*.0009+bp*.0007+piping*.0008+top*.0004+satin*(.0008+.00022*np.sin((y+z*.3)*2*np.pi/.0013))
    Z=np.zeros(len(P)); return dict(H=H,lining=lining,nyl=nyl,rib=rib,ribs=ribs,top=top,pipe=piping,satin=satin,tick=np.where(sel,tick,False),tab=tab,fl=fl,wv=wv)
def mix(a,b,m): return a*(1-m[:,None])+np.asarray(b)*m[:,None]
def colour(kind,D,v,ao,P):
    _,fle,nyl,acc,thr,pant=[np.array(c)/255. if i else c for i,c in enumerate(PAL[v])]; n=len(P)
    if kind=='jacket':
        big=tex(V2,P,60)*.018; C=np.tile(fle,(n,1))*(1+(.030 if v in 'bd' else .075)*D['fl']+big)[:,None]; C=mix(C,fle*.86*(1+.05*D['fl'])[:,None],D['rim']*.0)
        C=C*(1-D['nyl'][:,None])+(nyl*(1+.05*D['wv']+big)[:,None])*D['nyl'][:,None]
        C=mix(C,nyl*1.0,D['rib'])*(1+.14*D['ribs']*D['rib'])[:,None]
        C=C*(1-.35*D['halo']*(1-D['pa']))[:,None]
        C=mix(C,nyl*.7,D['tape']);C=mix(C,acc*.95,D['ptape']);  met=np.array([.60,.61,.63]); C=mix(C,met,D['teeth']);C=mix(C,nyl*.6,D['pteeth']*.8);C=mix(C,met*1.15,D['pull']);C=mix(C,met*1.15,D['ppull'])
        C=mix(C,acc,D['pipe']); C=mix(C,thr*.92 if v!='x' else thr,D['top']*.85); C=mix(C,nyl*.8,D['badge']);C=mix(C,acc,D['edge'])
    else:
        big=tex(V2,P,55)*.03; C=np.tile(pant,(n,1))*(1+.05*D['wv']+big)[:,None]; C=C*(1-D['nyl'][:,None])+nyl*(1+.05*D['wv']+big)[:,None]*D['nyl'][:,None]
        C=mix(C,nyl,D['rib'])*(1+.14*D['ribs']*D['rib'])[:,None]; C=mix(C,acc,D['pipe']);C=mix(C,thr*.92,D['top']*.75);C=mix(C,acc,D['tab'])
    C=mix(C,thr,D['satin']);C=mix(C,acc,np.where(D['tick'],1.,0.)*D['satin'])
    if kind=='jacket': C=C*(1-D['pa'][:,None])+np.clip(D['prgb']*1.10+.015,0,1)*D['pa'][:,None]
    C[D['lining']]=(nyl*.75); return np.clip(C*ao[:,None],0,1)
