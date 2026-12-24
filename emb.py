import cv2,numpy as np,cairocffi as C
from scipy.ndimage import distance_transform_edt as edt
S=4.0  # work px per photo px
im=cv2.imread('/opt/pusula/girdi/portre.png')
poly=[(255,29),(225,33),(195,46),(172,66),(155,88),(143,108),(134,126),(118,126),(100,131),(91,142),(93,160),(100,178),(97,190),(94,215),(100,245),(108,270),(122,288),(145,297),(170,301),(176,318),(164,324),(150,331),(110,345),(70,361),(45,376),(33,398),(34,420),(60,434),(130,446),(250,452),(370,446),(440,434),(464,420),(462,396),(448,378),(425,362),(390,345),(350,327),(326,318),(334,298),(345,298),(372,296),(392,285),(405,262),(413,230),(412,200),(404,175),(398,155),(392,138),(384,124),(374,98),(362,80),(345,68),(325,50),(300,37),(280,31)]
PAD=26
im=cv2.copyMakeBorder(im,PAD,PAD,PAD,PAD,cv2.BORDER_REPLICATE)
H,W=[int(v*S) for v in im.shape[:2]]
big=cv2.resize(im,(W,H),interpolation=cv2.INTER_CUBIC)
mask=np.zeros((H,W),np.uint8); cv2.fillPoly(mask,[np.int32((np.array(poly)+PAD)*S)],255,cv2.LINE_AA)
mask=cv2.GaussianBlur(mask,(0,0),7); mask=((mask>127)*255).astype(np.uint8)
hole=np.zeros((H,W),np.uint8); cv2.fillPoly(hole,[np.int32((np.array([(373,132),(384,128),(393,150),(394,168),(378,166),(368,160),(369,145)])+PAD)*S)],255)
big=np.where(cv2.GaussianBlur(hole,(0,0),3)[...,None]>90,np.uint8([34,28,26]),big).astype(np.uint8)
sm=cv2.bilateralFilter(big,9,18,7)
# gentle contrast only, features stay where the photo has them

f=cv2.cvtColor(sm.astype(np.float32)/255,cv2.COLOR_BGR2LAB)
yy0,xx0=np.mgrid[0:H,0:W].astype(np.float32); fx=xx0/S-PAD; fy=yy0/S-PAD
sk=np.clip(1.25-np.maximum(((fx-252)/100)**2+((fy-235)/150)**2,0)*1.0,0,1); sk=np.maximum(sk,((abs(fx-245)<85)&(fy>300)&(fy<432)).astype(np.float32)); sk=cv2.GaussianBlur(sk,(0,0),12)*np.clip((f[...,0]-34)/16,0,1)
f[...,1]+=sk*np.clip(13-f[...,1],0,None)*.85; f[...,2]+=sk*np.clip(17-f[...,2],0,None)*.85   # even out the cold window light on skin
f[...,0]=np.where(f[...,0]>62,62+(f[...,0]-62)*.72,f[...,0])
sm=np.clip(cv2.cvtColor(f,cv2.COLOR_LAB2BGR)*255,0,255).astype(np.uint8)
lab=cv2.cvtColor(sm.astype(np.float32)/255,cv2.COLOR_BGR2LAB)
pts=lab[mask>0]; rng=np.random.default_rng(3); sub=pts[rng.choice(len(pts),60000)]
cv2.setRNGSeed(5); _,_,cen=cv2.kmeans(sub.astype(np.float32),30,None,(3,60,.1),3,cv2.KMEANS_PP_CENTERS)
cen[:,1:]*=1.10
idx=np.empty(lab.shape[:2],np.int32)
for y in range(0,H,64): idx[y:y+64]=((lab[y:y+64,:,None]-cen)**2).sum(-1).argmin(-1)
thread=cv2.cvtColor(cen[None].astype(np.float32),cv2.COLOR_LAB2RGB)[0].clip(0,1)
# direction field: along image structure, falling back to a gentle radial flow
g=cv2.GaussianBlur(cv2.cvtColor(sm,cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),3)
gx,gy=cv2.Sobel(g,5,1,0),cv2.Sobel(g,5,0,1)
J=[cv2.GaussianBlur(a,(0,0),13) for a in (gx*gx,gy*gy,gx*gy)]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); cx,cy=(255+PAD)*S,(225+PAD)*S
base=np.pi/2+ .55*np.sin((xx-cx)/W*3.0)*np.sign(1)+ .25*(yy-cy)/H
k=40.; c2=J[0]-J[1]; s2=2*J[2]           # doubled-angle form
th0=base; vx=-c2+k*np.cos(2*th0); vy=-s2+k*np.sin(2*th0); th=.5*np.arctan2(vy,vx)
detail=cv2.GaussianBlur(np.hypot(gx,gy),(0,0),5)
din=edt(mask)
surf=C.ImageSurface(C.FORMAT_RGB24,W,H);ct=C.Context(surf)
hs=C.ImageSurface(C.FORMAT_RGB24,W,H);ch=C.Context(hs)
for c in (ct,ch): c.set_line_cap(C.LINE_CAP_ROUND)
ct.set_source_rgb(.1,.1,.12);ct.paint();ch.set_source_rgb(0,0,0);ch.paint()
def stitch(x,y,a,l,w,col,h):
    dx,dy=np.cos(a)*l/2,np.sin(a)*l/2; nx,ny=-np.sin(a),np.cos(a)
    if ny>0: nx,ny=-nx,-ny
    j=rng.normal(0,.022); col=[min(1,max(0,v*(1+j)+j*.2)) for v in col]
    for ww,m,o in ((w*1.28,.50,0),(w*.86,1.0,0),(w*.30,None,w*.16)):
        cc=[v*m for v in col] if m else [v+(1-v)*.17+.02 for v in col]
        ct.set_source_rgb(*cc);ct.set_line_width(ww);ct.move_to(x-dx+nx*o,y-dy+ny*o);ct.line_to(x+dx+nx*o,y+dy+ny*o);ct.stroke()
    for ww,m in ((w*1.25,.45),(w*.8,.8),(w*.35,1)):
        ch.set_source_rgb(h*m,h*m,h*m);ch.set_line_width(ww);ch.move_to(x-dx,y-dy);ch.line_to(x+dx,y+dy);ch.stroke()
def layer(step,l,w,h,cond):
    ys,xs=np.mgrid[0:H:step,0:W:step]; p=np.c_[xs.ravel(),ys.ravel()].astype(float)+rng.uniform(-step*.5,step*.5,(xs.size,2)); rng.shuffle(p)
    n=0
    for x,y in p:
        X,Y=int(x),int(y)
        if not(0<=X<W and 0<=Y<H) or din[Y,X]<6 or not cond(X,Y): continue
        stitch(x,y,th[Y,X]+rng.normal(0,.05),l*rng.uniform(.8,1.15),w,thread[idx[Y,X]],h);n+=1
    print('stitches',n)
layer(11,46,9.6,.70,lambda X,Y:True)
layer(8.2,30,8.0,.80,lambda X,Y:True)
layer(5.6,16,6.2,.88,lambda X,Y:detail[Y,X]>17)
layer(3.6,9,4.6,.94,lambda X,Y:detail[Y,X]>38)
# satin outline
cs,_=cv2.findContours(mask,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); c=max(cs,key=len)[:,0].astype(float)
f=np.exp(-np.linspace(-3,3,61)**2/2);f/=f.sum(); cc=np.c_[[np.convolve(np.r_[c[-30:,i],c[:,i],c[:30,i]],f,'valid') for i in (0,1)]].T
t=np.gradient(cc,axis=0);t/=np.linalg.norm(t,axis=1)[:,None]; L=np.cumsum(np.linalg.norm(np.diff(cc,axis=0,prepend=cc[-1:]),axis=1))
SAT=(.93,.89,.80)
for s in np.arange(0,L[-1],7.0):
    i=min(np.searchsorted(L,s),len(cc)-1); a=np.arctan2(t[i,1],t[i,0])+np.pi/2-.30
    stitch(cc[i,0],cc[i,1],a,40,8.4,SAT,1.0)
A=np.frombuffer(surf.get_data(),np.uint8).reshape(H,-1,4)[:,:W,:3].copy(); Hh=np.frombuffer(hs.get_data(),np.uint8).reshape(H,-1,4)[:,:W,0].copy()
al=(Hh>40).astype(np.uint8)*255; al=cv2.morphologyEx(al,cv2.MORPH_CLOSE,np.ones((9,9)));al=cv2.GaussianBlur(al,(0,0),1.2)
cv2.imwrite('emb_rgba.png',np.dstack([A,al])); cv2.imwrite('emb_h.png',Hh)
bg=np.full_like(A,(52,46,40)); p=(A*(al[...,None]/255.)+bg*(1-al[...,None]/255.)).astype(np.uint8)
cv2.imwrite('emb_prev.png',cv2.resize(p,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)); print(W,H,L[-1]/4.2)
