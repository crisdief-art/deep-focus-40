import cv2,numpy as np,subprocess,sys
W,H,FPS,L=1920,1080,24,28; N=FPS*L; K=.9375; P2=2*np.pi
rng=np.random.default_rng(4); A=cv2.imread('base.jpg')
# retoques: alca esquerda da caneca e marca do monitor
xs=np.arange(A.shape[1]); src=np.where((xs>=655)&(xs<692),784+(xs-655)*12//37,xs)
S=np.roll(A[:,src],-15,0); m=np.zeros(A.shape[:2],np.uint8); cv2.fillPoly(m,[np.int32([(657,834),(684,829),(686,870),(690,905),(684,908),(657,890)])],255)
m=cv2.GaussianBlur(m,(0,0),1.3).astype(np.float32)[...,None]/255; A=(A*(1-m)+S*m).astype(np.uint8)
m=np.zeros(A.shape[:2],np.uint8); m[824:838,398:420]=255; A=cv2.inpaint(A,m,5,cv2.INPAINT_TELEA)
def gc(x,y,w,h):
    k=np.zeros(A.shape[:2],np.uint8); cv2.grabCut(A,k,(x,y,w,h),np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_RECT)
    r=((k==1)|(k==3)).astype(np.uint8)*255; return cv2.dilate(cv2.morphologyEx(r,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8)),np.ones((5,5),np.uint8))
obj=np.maximum(gc(1218,688,292,275),gc(1572,680,125,295))
ai=A.astype(int); eh=((ai[...,0]-ai[...,2])<22)|(ai.max(2)<42); hh=obj.copy(); hh[~eh]=0; hh=cv2.morphologyEx(hh,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); hh=cv2.morphologyEx(hh,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)); hh=cv2.dilate(hh,np.ones((5,5),np.uint8)); cv2.fillPoly(hh,[np.int32((np.array([(716,207),(765,212),(805,216),(824,223),(850,238),(860,150),(650,140),(692,196)])+[560,500])/K)],0)
obj[:,1200:1520]=hh[:,1200:1520]
F8=cv2.resize(A,(W,H),interpolation=cv2.INTER_AREA); cv2.imwrite('limpa.png',F8); F=F8.astype(np.float32)
sc=lambda a,b:cv2.GaussianBlur(cv2.resize(a,(W,H)),(0,0),b).astype(np.float32)/255
def pol(ps,b):
    a=np.zeros((H,W),np.uint8)
    for p in ps: cv2.fillPoly(a,[np.int32(np.array(p)*K)],255,cv2.LINE_AA)
    return cv2.GaussianBlur(a,(0,0),b).astype(np.float32)/255
O=sc(obj,1.2)
O=np.maximum(O,pol([[(185,620),(655,620),(655,858),(185,835)],[(682,822),(784,822),(784,930),(682,930)],[(794,836),(872,836),(872,930),(794,930)]],1.5))
mull=pol([[(494,40),(520,40),(520,870),(494,870)],[(1816,0),(1848,0),(1848,960),(1816,960)]],1)
jan=pol([[(303,95),(496,62),(496,846),(303,836)],[(518,58),(850,0),(1818,0),(1818,915),(518,848)],[(1846,0),(2048,0),(2048,938),(1846,924)]],1)*(1-O)*(1-mull)
agua=jan*pol([[(303,572),(900,572),(1290,578),(1630,594),(1700,618),(1820,652),(1935,680),(2048,738),(2048,780),(1960,850),(1880,905),(1880,935),(303,935)]],2)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); pers=np.clip((yy-536)/(330),0,1)
def tile(h,w,cs):
    t=np.zeros((h,w),np.float32);a=1.
    for cy,cx in cs:
        g=np.pad(rng.random((cy,cx)).astype(np.float32),3,mode='wrap'); y,x=np.mgrid[0:h,0:w].astype(np.float32)
        t+=a*cv2.remap(g,x*cx/w+3,y*cy/h+3,cv2.INTER_CUBIC);a*=.55
    return (t-t.min())/(t.max()-t.min())
nw=None
# nevoa
n1=tile(700,W,[(5,4),(10,9),(22,20)]); n2=tile(700,W,[(4,3),(9,7),(18,15)])
nw=np.resize(n1,(700,W)); nw=np.vstack([nw,nw])[:H]; nz=cv2.resize(nw,None,fx=1,fy=.5); nz=np.vstack([nz,nz[::-1]])[:H]; mev=jan*pol([[(303,240),(560,250),(800,330),(1010,420),(1240,480),(1000,520),(700,500),(303,480)]],38); mev[560:]=0
mev2=jan*pol([[(1050,430),(1300,400),(1500,400),(1250,480),(1000,500)]],26)*.7; mev=np.maximum(mev,mev2)
# ceu
ceu=jan*pol([[(303,60),(2048,0),(2048,50),(1830,150),(1640,215),(1450,290),(1250,335),(1100,350),(850,280),(560,215),(303,170)]],22)
_n=cv2.dilate((jan[:420]<.97).astype(np.uint8),np.ones((9,9),np.uint8)); _q=cv2.resize(F8[:420],(W//2,210),interpolation=cv2.INTER_AREA); _q=cv2.inpaint(_q,cv2.resize(_n,(W//2,210),interpolation=cv2.INTER_NEAREST),6,cv2.INPAINT_TELEA); _q=cv2.resize(_q,(W,420)); _w=cv2.GaussianBlur(_n.astype(np.float32),(0,0),2)[...,None]; Fs=F[:420]*(1-_w)+_q*_w; Fs[_n>0]=_q[_n>0]
def ceuq(t):
    s=0
    for d in(0,.5):
        p=(t+d)%1; w=1-abs(2*p-1); M=np.float32([[1,0,(p-.5)*46],[0,1,0]]); s=s+cv2.warpAffine(Fs,M,(W,420),borderMode=cv2.BORDER_REPLICATE)*w
    return s
# luzes da vila
lum=F.max(2); vila=np.clip((lum-150)/70,0,1)*jan*pol([[(303,490),(1000,470),(1400,400),(1820,390),(2048,380),(2048,600),(1640,575),(303,575)]],4); cel=rng.random((H//9+1,W//9+1)).astype(np.float32); cel=cv2.resize(cel,(W,H),interpolation=cv2.INTER_NEAREST); cel2=np.floor(cel*97)%5+3
# estrada e carros
est=np.array([(1630,584),(1660,590),(1703,601),(1758,614),(1818,626),(1883,637),(1933,648),(1988,663),(2060,686)],float)*K
seg=np.r_[0,np.cumsum(np.hypot(*np.diff(est,axis=0).T))]; seg/=seg[-1]
road=jan*pol([[(1625,578),(1700,590),(1818,612),(1933,630),(2048,658),(2048,712),(1933,668),(1818,642),(1700,612),(1625,594)]],3); Fr=F*(1-.42*(road*np.clip((lum-70)/90,0,1))[...,None])
base=Fr
cars=[(rng.random(),int(rng.integers(3,5)),i%2,rng.uniform(-1,1)) for i in range(11)]
def blob(q,x,y,s,c,a):
    r=int(s*4)+2; x0,x1,y0,y1=max(0,int(x)-r),min(W,int(x)+r+1),max(0,int(y)-r),min(H,int(y)+r+1)
    if x0>=x1: return
    g=np.exp(-((xx[y0:y1,x0:x1]-x)**2+(yy[y0:y1,x0:x1]-y)**2)/(2*s*s))*a*(jan[y0:y1,x0:x1]); g=g[...,None]
    q[y0:y1,x0:x1]=255-(255-np.clip(q[y0:y1,x0:x1],0,255))*(1-g*np.array(c,np.float32)/255)
def carros(q,t):
    for p0,v,d,o in cars:
        p=(p0+v*t)%1; s=(p if d else 1-p)**1.5; a=min(1,p*9,(1-p)*9); x=np.interp(s,seg,est[:,0]); y=np.interp(s,seg,est[:,1])+(5.5 if d else -2.5)*(.35+s); z=.8+1.9*s; c=(215,240,255) if d else (40,40,255)
        for e in(-1,1): blob(q,x+e*z*1.5,y,z*.85,c,a)
        blob(q,x,y+z,z*3.4,c,a*.32)
        blob(q,x-6*s,y+26*s+8,z*3,c,a*.10)
# videos: tela e lareira
def le(f,vf,w,h): 
    r=subprocess.run(['ffmpeg','-v','error','-i',f,'-vf',vf+f',scale={w}:{h}','-f','rawvideo','-pix_fmt','bgr24','-'],capture_output=True).stdout; return np.frombuffer(r,np.uint8).reshape(-1,h,w,3)
def laco(V,n,X,i):
    v=V[i+X].astype(np.float32)
    if i>=n-X: w=(i-(n-X)+1)/(X+1); v=v*(1-w)+V[i-(n-X)].astype(np.float32)*w
    return v
T=le('../clipes/13830638.mp4','setpts=PTS/1.65,fps=24,crop=1920:880:0:90',640,294); Lr=le('../clipes/13270910.mp4','fps=24,crop=640:900:760:180',256,360); NL=N//2; XL=min(24,len(Lr)-NL)
def warp(w,h,q): return cv2.getPerspectiveTransform(np.float32([(0,0),(w,0),(w,h),(0,h)]),np.float32(q)*K)
qt=[(195,630),(641,630),(638,845),(190,820)]; Mt=warp(640,294,qt); mt=pol([[(196,631),(640,631),(637,843),(191,819)]],.7)[...,None]
ql=[(-4,518),(166,522),(164,753),(-4,774)]; Ml=warp(256,360,ql); ml=pol([[(-9,521),(163,525),(161,750),(-9,770)]],1.4); bl=cv2.GaussianBlur(pol([[(-60,532),(156,536),(156,752),(-60,772)]],1),(0,0),9); ml=ml[...,None]
br=np.array([laco(Lr,NL,XL,i)[...,1].mean() for i in range(NL)]); r_=np.arange(-12,13); kk=np.exp(-(r_/2.2)**2); kk/=kk.sum(); br=sum(np.roll(br,int(-d))*w for d,w in zip(r_,kk)); FL=np.clip((br/br.mean()-1)*1.5,-.2,.2)
def gg(cx,cy,sx,sy): return np.exp(-((xx-cx*K)/(sx*K))**2-((yy-cy*K)/(sy*K))**2)
qu=np.clip((F[...,2]-F[...,0])/80,0,1)*(1-jan)
clar=(np.clip(gg(100,640,260,330)+.8*gg(130,900,260,130),0,1)*qu)[...,None]*(1-mt)
vela=(np.clip(gg(833,880,75,75)+.8*gg(833,975,50,75),0,1)*np.clip(F[...,2]/160,0,1))[...,None]
def fv(t): return .10*np.sin(P2*19*t)+.07*np.sin(P2*43*t+1)+.05*np.sin(P2*71*t+2)
vx0,vy0,vw,vh=616,560,140,215; v1=tile(512,vw,[(8,3),(16,7)]);v2=tile(512,vw,[(6,3),(14,6)]); vy,vx=np.mgrid[0:vh,0:vw].astype(np.float32); va=1-vy/vh
s2=lambda n,x,y: cv2.remap(n,x%vw,y%512,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def quadro(i):
    t=i/N; q=base.copy()
    c=ceu[:420,:,None]; q[:420]=q[:420]*(1-c)+ceuq(t)*c
    q*=(1+vila*(.30*np.sin(P2*(cel2*4*t+cel*7))))[...,None]
    a0,a1,b0,b1=530,885,280,W
    X=(xx+pers*(1.0+2.4*pers)*np.sin(P2*(yy/(5+10*pers)+13*t)+xx*.006+nz*16)+pers*1.5*np.sin(P2*(yy/19-9*t)+xx*.02))[a0:a1,b0:b1]; Y=(yy+pers*1.7*np.sin(P2*(xx/140+6*t)+yy*.12))[a0:a1,b0:b1]
    w=cv2.remap(base,X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)*(1+.12*(pers*np.sin(P2*(yy/(5+11*pers)+13*t)+xx*.03+nz*30+2*np.sin(xx*.02+P2*3*t)))[a0:a1,b0:b1,None]); mm=agua[a0:a1,b0:b1,None]; q[a0:a1,b0:b1]=q[a0:a1,b0:b1]*(1-mm)+w*mm
    f=np.roll(n1,int(W*t),1)*.6+np.roll(n2,int(2*W*t),1)*.4; f=(np.clip(f-.40,0,1)*2.0)[:H-380][:560]*mev[:560]*.34; q[:560]+=(np.array([150,120,105],np.float32)-q[:560])*f[...,None]
    carros(q,t)
    q*=1+clar*FL[i%NL]; q*=1+vela*fv(t)
    z=cv2.warpPerspective(laco(T,N,36,i),Mt,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); q=q*(1-mt)+np.clip((z-z.mean(2,keepdims=True))*1.35+z.mean(2,keepdims=True),0,255)*np.array([.98,.78,.74],np.float32)*mt
    l=cv2.warpPerspective(laco(Lr,NL,XL,i%NL),Ml,(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)*(.35+.65*bl[...,None])*np.array([.86,.95,1.02],np.float32); q=q*(1-ml)+l*ml
    cx=vw/2+12*va*np.sin(P2*6*t+va*3); st=np.clip(s2(v1,vx+10*np.sin(P2*4*t+vy/40),vy+512*6*t)*s2(v2,vx,vy*.8+512*7*t)*3-.45,0,1)*np.exp(-((vx-cx)/(17+22*va))**2)*np.clip(va*8,0,1)*np.clip(1-va,0,1)**1.2*.22
    r=q[vy0:vy0+vh,vx0:vx0+vw]; r+=(np.array([200,195,205],np.float32)-r)*st[...,None]
    return np.clip(q,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='t':
        for j,i in enumerate((0,300)): cv2.imwrite(f'q{j}.png',quadro(i))
        cv2.imwrite('masc.jpg',cv2.resize((np.dstack([agua,mev,O])*255).astype(np.uint8),(960,540)))
    else:
        p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','24','-i','-','-i','painel.png','-filter_complex','overlay=0:790,format=yuv420p','-c:v','libx264','-crf','23','-preset','fast','-g','336','laco.mp4'],stdin=subprocess.PIPE)
        for i in range(N): p.stdin.write(quadro(i).tobytes())
        p.stdin.close(); sys.exit(p.wait())
