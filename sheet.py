import numpy as np,cv2,cairocffi as C,json,trimesh,math,sys
sys.path.insert(0,'/opt/pusula'); import sdf,design as ds
Vw=np.load('views.npz'); st=json.load(open('stat.json')); PPM=2300; SC=8.   # 1:8
BG=(.055,.165,.330); LN=(.93,.97,1.); DM=(.62,.80,.98); AC=(1.,.62,.36)
F='Inter';FM='DejaVu Sans Mono'
def isurf(rgba): # premultiplied BGRA float in
    a=np.ascontiguousarray((np.clip(rgba,0,1)*255).astype(np.uint8)); h,w=a.shape[:2]; return C.ImageSurface(C.FORMAT_ARGB32,w,h,bytearray(a.tobytes()),w*4)
def lines(k):
    m,l,f=Vw[k]; base=np.array(BG)*1.0; t=m*(.10+.16*f); a=np.clip(l+t*(1-l),0,1); col=np.array(LN)[::-1]; return isurf(np.dstack([col*a[...,None],a]))
def photo(p,size=None):
    i=cv2.imread(p,-1).astype(np.float32)/255
    if i.shape[2]==3: i=np.dstack([i,np.ones(i.shape[:2],np.float32)])
    i[...,:3]*=i[...,3:]; 
    if size: i=cv2.resize(i,size,interpolation=cv2.INTER_AREA)
    return isurf(i)
def draw(c):
    def rgb(q,a=1): c.set_source_rgba(*q,a)
    def text(x,y,s,h=2.6,col=LN,al='l',font=F,b=False,rot=0,a=1):
        c.save(); c.select_font_face(font,C.FONT_SLANT_NORMAL,C.FONT_WEIGHT_BOLD if b else C.FONT_WEIGHT_NORMAL); c.set_font_size(h/.72); e=c.text_extents(s); c.translate(x,y); c.rotate(rot); rgb(col,a); c.move_to({'l':0,'c':-e[4]/2,'r':-e[4]}[al],0); c.show_text(s); c.restore(); return e[4]
    def line(x0,y0,x1,y1,w=.18,col=LN,a=1,dash=None): c.save(); rgb(col,a); c.set_line_width(w); c.set_dash(dash or []); c.move_to(x0,y0);c.line_to(x1,y1);c.stroke(); c.restore()
    def rect(x,y,w,h,lw=.25,col=LN,a=1,fill=None):
        c.rectangle(x,y,w,h)
        if fill: rgb(*fill); c.fill_preserve()
        rgb(col,a);c.set_line_width(lw);c.stroke()
    def img(s,x,y,w):
        c.save(); c.translate(x,y); k=w/s.get_width(); c.scale(k,k); c.set_source_surface(s,0,0); c.get_source().set_filter(C.FILTER_BEST); c.paint(); c.restore(); return k*s.get_height()
    def arrow(x,y,a): c.save();c.translate(x,y);c.rotate(a);rgb(DM);c.move_to(0,0);c.line_to(-2.0,.55);c.line_to(-2.0,-.55);c.close_path();c.fill();c.restore()
    def dimh(x0,x1,y,s,ext0,ext1):
        for x,e in ((x0,ext0),(x1,ext1)): line(x,e,x,y+(1.5 if y>e else -1.5),.12,DM)
        line(x0,y,x1,y,.16,DM);arrow(x0,y,math.pi);arrow(x1,y,0); text((x0+x1)/2,y-1.1,s,2.3,DM,'c')
    def dimv(y0,y1,x,s,ext0,ext1):
        for y,e in ((y0,ext0),(y1,ext1)): line(e,y,x+(1.5 if x>e else -1.5),y,.12,DM)
        line(x,y0,x,y1,.16,DM);arrow(x,y0,-math.pi/2);arrow(x,y1,math.pi/2); text(x-1.1,(y0+y1)/2,s,2.3,DM,'c',rot=-math.pi/2)
    def call(n,x,y,tx,ty):
        line(x,y,tx,ty,.16,AC); c.arc(x,y,.55,0,7);rgb(AC);c.fill(); c.arc(tx,ty,2.7,0,7);rgb(BG);c.fill_preserve();rgb(AC);c.set_line_width(.25);c.stroke(); text(tx,ty+1.05,str(n),2.3,AC,'c',b=True)
    rgb(BG);c.paint()
    for i in range(0,595,5): line(i,0,i,420,.06 if i%25 else .12,LN,.10)
    for i in range(0,421,5): line(0,i,594,i,.06 if i%25 else .12,LN,.10)
    rect(8,8,578,404,.7)
    # heads
    def head(x,y,s,w,sub=''):
        text(x,y,s,3.0,LN,b=True); line(x,y+1.8,x+w,y+1.8,.3)
        if sub: text(x+w,y,sub,2.2,DM,'r')
    k=1000/SC
    class V:  # view placement
        def __init__(s,key,x,y,lo,hi): s.x,s.y,s.lo,s.hi=x,y,lo,hi; s.w=(hi[0]-lo[0])*k; img(lines(key),x,y,s.w)
        def p(s,X,Z): return s.x+(X-s.lo[0])*k, s.y+(s.hi[1]-Z)*k
    J=((-.60,-.15),(.60,.67));Q=((-.29,-.97),(.29,.11))
    head(16,19,'CEKET  ·  jbib_000_u',392,'Ölçek 1:8  ·  ölçüler cm')
    jf=V('jfront',22,30,*J);jb=V('jback',184,30,*J);js=V('jside',342,30,(-.24,-.15),(.30,.67))
    for v,s in ((jf,'ÖN'),(jb,'ARKA'),(js,'YAN (sol)')): text(v.x+v.w/2,147.5,s,2.6,LN,'c',b=True)
    a=jf.p(-.552,-.02);b=jf.p(.552,-.02); dimh(a[0],b[0],141,'110,4',a[1],b[1])
    a=jf.p(-.214,.02);b=jf.p(.214,.02); dimh(a[0],b[0],134.5,'42,8',jf.p(0,-.12)[1],jf.p(0,-.12)[1])
    a=js.p(.19,.641);b=js.p(.15,-.128); dimv(a[1],b[1],js.x+js.w+2,'76,9',a[0],b[0])
    # sleeve length along the arm
    A0=np.array(sdf.ARM[0]);A1=np.array(sdf.ARM[4]); L=sdf.S_W+.012; p0=jb.p(-(.150+.075),.452+.085);p1=jb.p(-(.507+.075),-.02+.058)
    p0=jf.p(.255,.475);p1=jf.p(.585,.035)
    line(*p0,*p1,.16,DM);an=math.atan2(p1[1]-p0[1],p1[0]-p0[0]);arrow(*p0,an+math.pi);arrow(*p1,an);text((p0[0]+p1[0])/2+1.0,(p0[1]+p1[1])/2-1.2,f'{L*100:.1f}'.replace('.',','),2.3,DM,'c',rot=an)
    w=.267;h=.263;zc=.236-.302*(((106+966)/2/990)-.5); a=jb.p(-w/2,zc-h/2);b=jb.p(w/2,zc-h/2)
    call(1,*jf.p(-.06,.13),jf.x+31,jf.y+103);call(2,*jf.p(-.10,.45),jf.x+38,jf.y+6);call(3,*jf.p(.046,.38),jf.x+91,jf.y+2);call(4,*jf.p(.145,.09),jf.x+121,jf.y+103);call(5,*jf.p(-.092,.29),jf.x+24,jf.y+28)
    call(6,*jb.p(.09,.24),jb.x+121,jb.y+20);call(7,*jb.p(.0,.52),jb.x+75,jb.y-3);call(8,*jb.p(-.33,.24),jb.x+22,jb.y+30);call(9,*jb.p(.12,-.09),jb.x+110,jb.y+103);call(10,*js.p(.045,.34),js.x+58,js.y+22)
    head(16,158,'PANTOLON  ·  lowr_000_u',218,'Ölçek 1:8  ·  ölçüler cm')
    tf=V('tfront',24,166,*Q);tb=V('tback',103,166,*Q);tsd=V('tside',182,166,(-.17,-.97),(.21,.11))
    for v,s in ((tf,'ÖN'),(tb,'ARKA'),(tsd,'YAN (sol)')): text(v.x+v.w/2,307,s,2.6,LN,'c',b=True)
    a=tf.p(-.17,.075);b=tf.p(-.2,-.94);dimv(a[1],b[1],tf.x-1,'101,5',a[0],b[0]); a=tf.p(-.174,.075);b=tf.p(.174,.075);dimh(a[0],b[0],a[1]-3,'34,8',a[1],b[1])
    a=tsd.p(-.040,-.45);b=tsd.p(.096,-.45);dimh(a[0],b[0],tsd.p(0,-.60)[1],'13,6',tsd.p(0,-.53)[1],tsd.p(0,-.53)[1])
    call(11,*tf.p(.14,-.58),tf.x+72,tf.y+101);call(12,*tsd.p(.028,-.44),tsd.x+43,tsd.y+58);call(13,*tsd.p(.031,-.75),tsd.x+44,tsd.y+104);call(14,*tb.p(.095,-.12),tb.x+72,tb.y+18);call(15,*tb.p(-.157,-.925),tb.x+2,tb.y+124)
    # UV plans
    head(248,158,'UV KALIP PLANI',160,'2048 × 2048')
    nm={'jacket':{0:'Ön',1:'Sırt',2:'Kol L',3:'Kol R',4:'Kapüşon dış',5:'Kapüşon iç',6:'Yaka içi',9:'Etek içi',10:'Nakış alanı'},'trousers':{0:'Ön R',1:'Ön L',2:'Arka R',3:'Arka L',4:'Kargo L',5:'Kargo R',6:'Bel içi'}}
    for x0,kd,lab in ((248,'jacket','jbib_diff_000_[a–d]_uni'),(330,'trousers','lowr_diff_000_[a–d]_uni')):
        d=np.load(kd+'_uvw.npz');uv=d['uv'];Lb=d['L'];S=78;y0=166; rect(x0,y0,S,S,.25,LN,.8,((0,.07,.18),.35)); T=lambda u:(x0+u[0]*S,y0+(1-u[1])*S)
        q=np.round(uv,5); ed={}
        for f,t in enumerate(q):
            for i in range(3):
                e=(tuple(t[i]),tuple(t[(i+1)%3])); ed.setdefault(tuple(sorted(e)),[]).append(f)
        c.set_line_width(.03);rgb(LN,.28)
        for e,fs in ed.items():
            if len(fs)==2: c.move_to(*T(e[0]));c.line_to(*T(e[1]))
        c.stroke(); c.set_line_width(.22);rgb(LN)
        for e,fs in ed.items():
            if len(fs)==1: c.move_to(*T(e[0]));c.line_to(*T(e[1]))
        c.stroke()
        for l,s in nm[kd].items():
            tri=uv[Lb==l]; ce=tri.mean(1); e1=tri[:,1]-tri[:,0];e2=tri[:,2]-tri[:,0]; ar=abs(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0]); m=(ce*ar[:,None]).sum(0)/ar.sum(); near=(ar*np.exp(-((ce[:,None]-ce[None])**2).sum(-1)/.0025)).sum(1); m=m if near[((ce-m)**2).sum(1).argmin()]>.5*near.max() and ((ce-m)**2).sum(1).min()<.0004 else ce[near.argmax()]; X,Y=T(m); wd=len(s)*1.35+2; X=max(X,x0+wd/2+.5); c.rectangle(X-wd/2,Y-2.0,wd,3.4);rgb(BG,.85);c.fill(); text(X,Y+.6,s,1.7,AC if l==10 else LN,'c',b=True)
        text(x0,y0+S+4,lab,2.0,DM,font=FM)
    # parts
    head(248,258,'PARÇA LİSTESİ',160)
    parts=['Gövde: polar kumaş, tüylü yüzey','Roba ve omuz: mat naylon','Asimetrik ana fermuar + rüzgâr pati','Eğimli fermuarlı el cepleri','Göğüs cebi, nakış yazı','Sırt nakışı: portre, 26,7 × 26,3','Kapüşon, orta dikişli','Dirsek yaması, kapitone','Ribana etek ve manşet','Kol arması: pusula nakışı','Diz paneli, kapitone','Kargo cep, kapaklı','Yan biye, vurgu rengi','Arka yama cepler','Ribana paça']
    for i,s in enumerate(parts):
        x=248+(i//8)*82;y=266+(i%8)*5.6; text(x+3,y,str(i+1),2.1,AC,'c',b=True); text(x+8,y,s,2.15)
    # embroidery panel
    head(422,19,'NAKIŞ DETAYI  ·  SIRT',156,'26,7 × 26,3 cm')
    rect(422,25,104,94,.25,LN,.8,((.13,.17,.21),1)); c.save();c.rectangle(422,25,104,94);c.clip(); img(EMB,421.5,25,105); c.restore()
    zs=[('Zemin dolgu','yönlü uzun dikiş'),('Ara ton','orta dikiş'),('Göz, kaş, ağız','kısa dikiş'),('Kontur','saten dikiş, krem'),('Kabartma','normal harita ~2 mm')]
    for i,(p,q) in enumerate(zs): text(531,31+i*9.5,p,2.2,LN,b=True);text(531,34.8+i*9.5,q,1.95,DM)
    text(531,81,'İplik paleti',2.2,LN,b=True)
    for i,q in enumerate(THR): rect(531+(i%6)*7.8,84+(i//6)*7.0,6.4,5.6,.12,LN,.6,(tuple(q),1)); 
    text(531,117,'Dikiş ≈ 51.000',2.0,DM)
    # variants
    head(422,130,'RENK SEÇENEKLERİ',156,'texture 0–3')
    for i,v in enumerate('abcd'):
        n,fl,ny,ac,_,pt=ds.PAL[v]; x=422+(i%2)*79;y=135+(i//2)*88; rect(x,y,77,85,.2,LN,.6,((.50,.56,.63),1)); 
        c.save();c.rectangle(x,y,77,78.6);c.clip();[img(VAR[v+t],x+(-6 if j==0 else 32),y+5,50.5) for j,t in enumerate('fb')];c.restore()
        c.rectangle(x,y+78.6,77,6.4);rgb(BG);c.fill(); text(x+2,y+83,f'{i} · {v.upper()}  {n}',2.4,LN,b=True)
        for j,q in enumerate((fl,ny,ac,pt)): rect(x+50+j*6.4,y+79.9,5.2,3.8,.12,LN,.7,(tuple(z/255 for z in q),1))
    # specs
    head(16,322,'TEKNİK VERİ',216)
    rows=[('','Ceket','Pantolon'),('Bileşen','11 · jbib','4 · lowr'),('LOD High',*[f'{st[s+" High"][1]:,} üçgen'.replace(',','.') for s in ('jbib','lowr')]),('LOD Medium',*[f'{st[s+" Medium"][1]:,} üçgen'.replace(',','.') for s in ('jbib','lowr')]),('LOD Low',*[f'{st[s+" Low"][1]:,} üçgen'.replace(',','.') for s in ('jbib','lowr')]),('Diffuse','2048 DXT1 × 4','2048 DXT1 × 4'),('Normal / Specular','2048 / 512','1024 / 512'),('Shader','ped','ped'),('İskelet','mp_m_freemode_01','mp_m_freemode_01'),('Ağırlık','4 kemik / köşe','4 kemik / köşe')]
    for i,r in enumerate(rows):
        y=331+i*7.4
        for j,s in enumerate(r): text(16+[0,52,136][j],y,s,2.3,LN if j else DM,b=(i==0),font=FM if 'freemode' in s else F)
        line(16,y+2.4,232,y+2.4,.08,LN,.45)
    head(248,322,'KURULUM ÖZETİ',160)
    for i,s in enumerate(['1.  pusula_kiyafet klasörünü resources içine koy.','2.  server.cfg:  ensure pusula_kiyafet','3.  Karakter mp_m_freemode_01 olmalı.','4.  Oyunda  /pusula 0–3  yaz.','','Dosya öneki:  mp_m_freemode_01_pusula^','jbib_000_u.ydd  ·  lowr_000_u.ydd','jbib/lowr_diff_000_[a–d]_uni.ytd','mp_m_freemode_01_pusula.ymt']): text(248,331+i*7.4,s,2.3,font=FM if i>4 else F)
    # title block
    x,y=422,322; rect(x,y,156,82,.5); line(x,y+34,x+156,y+34,.3)
    text(x+6,y+17,'PUSULA',11,LN,b=True); text(x+6,y+27,'Polar ceket + kargo pantolon takımı',3.2,DM)
    inf=[('Oyun','GTA V / FiveM'),('Ped','mp_m_freemode_01'),('Koleksiyon','pusula'),('Pafta','1 / 1  ·  A2'),('Ölçek','1:8'),('Tarih','24.12.2026')]
    for i,(p,q) in enumerate(inf): X=x+(i%2)*78;Y=y+34+(i//2)*16; text(X+6,Y+5.6,p,1.9,DM);text(X+6,Y+11.6,q,2.7,LN,b=True); line(X,Y+16,X+78,Y+16,.15)
    line(x+78,y+34,x+78,y+82,.15)
    # compass mark
    c.save();c.translate(x+134,y+17);rgb(LN);c.set_line_width(.7);c.arc(0,0,9.5,0,7);c.stroke()
    for j in range(8):
        R=12 if j%2==0 else 7; c.save();c.rotate(j*math.pi/4);rgb(AC if j==0 else LN);c.move_to(0,-R);c.line_to(1.8,-1.8);c.line_to(-1.8,-1.8);c.close_path();c.fill();c.restore()
    c.restore()
EMB=photo('emb_rgba.png',(1318,1188)); VAR={v+t:photo(f'var_{v}_{t}.png') for v in 'abcd' for t in 'fb'}
E=cv2.imread('emb_rgba.png',-1); q=E[E[...,3]>250][:,2::-1].astype(np.float32); rr=np.random.default_rng(1); q=cv2.bilateralFilter(cv2.GaussianBlur(E[...,:3],(0,0),9),9,20,9)[E[...,3]>250][:,::-1].astype(np.float32); cv2.setRNGSeed(2)
_,_,ce=cv2.kmeans(q[rr.choice(len(q),30000)],24,None,(3,40,.5),3,cv2.KMEANS_PP_CENTERS); THR=ce[np.argsort(ce.sum(1))]/255
s=C.PDFSurface('out/PUSULA_blueprint.pdf',594*72/25.4,420*72/25.4);c=C.Context(s);c.scale(72/25.4,72/25.4);draw(c);c.show_page();s.finish()
P=9; s=C.ImageSurface(C.FORMAT_RGB24,594*P,420*P);c=C.Context(s);c.scale(P,P);draw(c); a=np.frombuffer(s.get_data(),np.uint8).reshape(420*P,-1,4)[:,:,:3]; cv2.imwrite('out/PUSULA_blueprint.png',a); cv2.imwrite('/tmp/bp.png',cv2.resize(a,(2376,1680),interpolation=cv2.INTER_AREA))
