"""Episodio 03: temporal na cidade, noite azul. Uso: python cena_03_temporal.py t (quadros de teste) | r (laco.mp4, 2 processos). Precisa de base2.png (retoque), vapor.npy e codigo.txt."""
import cv2,numpy as np,subprocess,sys,re
cv2.setNumThreads(1)
W,H,FPS,L=1920,1080,24,28; N=FPS*L; K=.96; P2=2*np.pi   # K: poligonos medidos na imagem de 2000 px
rng=np.random.default_rng(11); F=cv2.resize(cv2.imread('base2.png'),(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)
lu=F@np.array([.11,.59,.30],np.float32); F=F*.67+.33*lu[...,None]*np.array([1.75,1.05,.55],np.float32); F=255*(np.clip(F,0,255)/255)**.9
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def pol(ps,b):
    a=np.zeros((H,W),np.uint8)
    for p in ps: cv2.fillPoly(a,[np.int32(np.array(p)*K)],255,cv2.LINE_AA)
    return cv2.GaussianBlur(a,(0,0),b).astype(np.float32)/255 if b else a.astype(np.float32)/255
gato=[(540,716),(560,690),(585,660),(620,636),(680,628),(738,636),(752,612),(746,572),(766,586),(798,584),(817,570),(820,612),(818,650),(822,688),(858,696),(860,716)]
cavalo=[(1512,695),(1530,645),(1540,625),(1560,632),(1600,660),(1640,700),(1645,716),(1515,716)]
folha=[(1776,578),(1800,610),(1830,690),(1845,670),(1859,618),(1872,660),(1882,690),(1896,620),(1914,560),(1917,625),(1900,716),(1800,716),(1780,650)]
JAN=[[(26,0),(429,0),(429,840),(26,840)],[(466,0),(866,0),(866,712),(497,712),(480,800),(466,840)],[(893,0),(1384,0),(1384,706),(893,706)],[(1409,0),(1762,0),(1762,708),(1409,706)],[(1795,0),(2000,0),(2000,710),(1795,708)]]
jan=pol(JAN,1)*(1-pol([gato,cavalo,folha],1.2)); J3=jan[...,None]
# ceu: so a parte borrada anda; as gotas do vidro ficam paradas
SY=420; ceu=(jan*pol([[(26,-60),(1680,-60),(1680,360),(1600,330),(1590,270),(1500,270),(1490,350),(1400,380),(1180,370),(1100,370),(1000,340),(985,300),(960,262),(930,300),(900,390),(730,370),(600,330),(560,380),(470,320),(440,200),(300,45),(60,45),(26,60)]],14))[:SY]
bur=cv2.dilate((jan[:SY]<.97).astype(np.uint8),np.ones((9,9),np.uint8)); bur[:, :int(470*K)]=1; bur[:,int(1675*K):]=1
for p in ([(925,255),(990,255),(990,440),(925,440)],[(1492,262),(1600,262),(1600,440),(1492,440)],[(600,335),(728,335),(728,440),(600,440)]): cv2.fillPoly(bur,[np.int32(np.array(p)*K)],1)
q=cv2.resize(F[:SY],(W//4,SY//4),interpolation=cv2.INTER_AREA).clip(0,255).astype(np.uint8); rb=np.zeros_like(q[...,0]); cv2.polylines(rb,[np.int32(np.array([(1112,232),(1132,262),(1150,296),(1172,326)])*K/4)],False,255,6); rb|=(cv2.resize(bur,(W//4,SY//4),interpolation=cv2.INTER_NEAREST)*255)
lim=cv2.inpaint(q,rb,5,cv2.INPAINT_TELEA); BX=cv2.resize(cv2.GaussianBlur(lim,(0,0),2).astype(np.float32),(W,SY),interpolation=cv2.INTER_CUBIC)
fb=cv2.GaussianBlur(F[:SY],(0,0),5); RES=np.clip(F[:SY]-fb,-14,14)   # gotas e chuva do vidro, sem o raio
_m=np.zeros((SY,W),np.float32); cv2.polylines(_m,[np.int32(np.array([(1095,225),(1120,245),(1136,268),(1152,298),(1176,332)])*K)],False,1.,44); _m=cv2.GaussianBlur(_m,(0,0),7)[...,None]; RES=RES*(1-_m)+np.roll(RES,-110,1)*_m
# clarao dentro das nuvens: a base fica mais escura e o relampago devolve a luz
def foco(x,y,sx,sy): return np.exp(-(((xx[:SY]-x*K)/sx)**2+((yy[:SY]-y*K)/sy)**2)/2)
tx=cv2.GaussianBlur(BX.mean(2),(0,0),9); tx=(tx/cv2.GaussianBlur(tx,(0,0),70)).clip(.6,1.5)**1.6
G0=foco(1120,250,210,120); 
Y=BX@np.array([.11,.59,.30],np.float32); ref=BX[40:300,470:800].reshape(-1,3).mean(0); ref=ref/(ref@np.array([.11,.59,.30])); Y2=np.where(Y>62,62+(Y-62)*.22,Y); pz=np.clip(G0*1.6,0,1)[...,None]; BX=BX*(1-pz)+(Y2[...,None]*ref)*pz; BX=BX.astype(np.float32)
G1=(foco(1130,235,270,120)*tx)[...,None]; G2=(foco(700,185,190,95)*tx)[...,None]
def pulso(t,c,d): s=((t-c+.5)%1-.5)*L; return np.exp(-(s/d)**2)+.45*np.exp(-((s-1.5)/(d*.8))**2) if abs(s)<9 else 0.
def drift(a,t):
    s=0
    for d in(0,.5): p=(t+d)%1; s=s+cv2.warpAffine(a,np.float32([[1,0,(p-.5)*70],[0,1,0]]),(W,SY),borderMode=cv2.BORDER_REPLICATE)*(1-abs(2*p-1))
    return s
# luzes da cidade: cada janela varia devagar
cid=jan*pol([[(26,60),(430,60),(600,340),(900,390),(1400,380),(1500,270),(1680,0),(2000,0),(2000,840),(26,840)]],6)
br=np.clip((F.max(2)-cv2.GaussianBlur(F.max(2),(0,0),9)-14)/50,0,1)*cid
fa=[cv2.resize(rng.random((270,480)).astype(np.float32),(W,H),interpolation=cv2.INTER_NEAREST)*float(P2) for _ in(0,1)]
# avenida
bra=np.array([(1061,660),(1088,630),(1115,603),(1142,576),(1169,549),(1202,517)],float); ver=np.array([(1080,672),(1103,645),(1128,618),(1150,590),(1167,566),(1200,523)],float)
def prm(e): s=np.r_[0,np.cumsum(np.hypot(*np.diff(e,axis=0).T))]; return s/s[-1]
sb,sv=prm(bra),prm(ver); av=jan*pol([[(1085,712),(1150,712),(1262,540),(1246,532),(1160,620)]],3); base=F*(1-.34*(av*np.clip((F.max(2)-55)/80,0,1))[...,None])
cars=[(rng.random(),int(rng.integers(1,3)),i%2,rng.uniform(-1,1)) for i in range(74)]
def blob(q,x,y,s,c,a):
    r=int(s*4)+2; x0,x1,y0,y1=max(0,int(x)-r),min(W,int(x)+r+1),max(0,int(y)-r),min(H,int(y)+r+1)
    if x0>=x1 or y0>=y1: return
    g=(np.exp(-((xx[y0:y1,x0:x1]-x)**2+(yy[y0:y1,x0:x1]-y)**2)/(2*s*s))*a*jan[y0:y1,x0:x1])[...,None]; q[y0:y1,x0:x1]=255-(255-np.clip(q[y0:y1,x0:x1],0,255))*(1-g*np.array(c,np.float32)/255)
def carros(q,t):
    for p0,v,d,o in cars:
        p=(p0+v*t)%1; s=(p if d else 1-p)**1.4; a=min(1,p*10,(1-p)*10)*.8; e,sg=(bra,sb) if d else (ver,sv); k=1-s   # s=0 ao longe
        x=np.interp(1-s,sg,e[:,0])+o*(1+4*s); y=np.interp(1-s,sg,e[:,1]); z=.6+.75*s; c=(225,205,180) if d else (85,55,190)
        blob(q,x,y,z,c,a); blob(q,x,y,z*3,c,a*.22)
# chuva forte fora
def chuva(n,comp,bri):
    t=np.zeros((H,W),np.float32)
    for _ in range(n):
        x,y=rng.uniform(0,W+40),rng.uniform(0,H);c=comp*rng.uniform(.7,1.3);b=bri*rng.uniform(.4,1)
        for d in(-H,0,H): cv2.line(t,(int(x*8),int((y+d)*8)),(int((x-c*.07)*8),int((y+d+c)*8)),b,1,cv2.LINE_AA,3)
    return cv2.GaussianBlur(t,(0,0),.7)
R=[(chuva(2600,26,15),27),(chuva(1100,52,19),39),(chuva(230,100,17),55)]
# agua que escorre no vidro: um relevo que entorta a vista atras, como lente
AL=rng.normal(0,1,(H//6,W//6)).astype(np.float32); AL=cv2.resize(cv2.GaussianBlur(AL,(0,0),1),(W,H),interpolation=cv2.INTER_CUBIC)
got=[(rng.uniform(30,W-10),rng.random(),rng.uniform(.25,.7),rng.uniform(1.6,3.1),rng.uniform(0,6),int(rng.integers(1,4))) for _ in range(85)]
jlen=cv2.GaussianBlur(cv2.erode(jan,np.ones((21,21))),(0,0),3)
def relevo(t):
    h=np.zeros((H,W),np.float32)
    for x,p0,du,r,f,vz in got:
        p=((t*vz+p0)%1)/du
        if p>=1: continue
        yb=-10+(H*.84)*(p+.045*np.sin(p*24+f)*min(1,p*8)*min(1,(1-p)*8)); cam=lambda y: x+4*np.sin(y/62+f)+2*np.sin(y/23+2*f)
        ys=np.arange(max(-20,yb-170*min(1,p*6)),yb,6); pt=np.array([(cam(y),y) for y in ys]+[(cam(yb),yb)])
        for a,b,k in zip(pt[:-1],pt[1:],np.linspace(.08,.5,len(pt)-1)): cv2.line(h,tuple(np.int32(a*8)),tuple(np.int32(b*8)),float(k),max(1,int(r*.9)),cv2.LINE_AA,3)
        cv2.ellipse(h,(int(pt[-1][0]*8),int(yb*8)),(int(r*8),int(r*1.5*8)),0,0,360,1.,-1,cv2.LINE_AA,3)
    return cv2.GaussianBlur(h,(0,0),1.1)*jlen
# notebook
MW,MH=470,286; Q=np.float32([(1010,694),(1291,694),(1292,866),(1006,866)]); MT=cv2.getPerspectiveTransform(np.float32([(0,0),(MW,0),(MW,MH),(0,MH)]),Q); mt=np.zeros((H,W),np.uint8); cv2.fillPoly(mt,[np.int32(Q+[(1,1),(-1,1),(-1,-1),(1,-1)])],255,cv2.LINE_AA); mt=(cv2.GaussianBlur(mt,(0,0),.6).astype(np.float32)/255)[...,None]
from PIL import Image,ImageDraw,ImageFont
lin=[l for l in open('codigo.txt').read().split('\n') if l.strip()]; LH=20; im=Image.new('RGB',(MW,LH*len(lin)),(26,16,9)); dr=ImageDraw.Draw(im); ft=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',14); cw=ft.getlength('a')
for i,l in enumerate(lin):
    dr.text((10,i*LH+2),f'{i+11:>3}',font=ft,fill=(105,80,60)); x=46
    for tk in re.findall(r'\s+|\w+|[^\w\s]',l):
        c=(240,170,95) if tk in('def','for','in','if','return','import','else','while','from','as','not','and','or','async','await','class') else (170,215,120) if tk.isdigit() else (228,205,175) if tk[0].isalpha() else (205,150,130)
        dr.text((x,i*LH+2),tk,font=ft,fill=c); x+=cw*len(tk)
cod=np.vstack([np.array(im)]*3)
def tela(t):
    o=LH*len(lin)*t; z=cv2.warpAffine(cod,np.float32([[1,0,0],[0,1,-o]]),(MW,MH),flags=cv2.INTER_LINEAR).astype(np.float32); y=int(MH*.45); z[y:y+LH]+=np.array([26,17,11]); return z
LZ=(np.exp(-(((xx-1150)/170)**2+((yy-905)/38)**2)/2)*(yy>868)*.075)[...,None]*np.array([255,170,95],np.float32)
# fumaca: nasce dentro da xicara, atras da borda da frente
VP=np.load('vapor.npy',mmap_mode='r'); VH,VW=VP.shape[1:]; VX,VY=int(1404-VW/2),816-(VH-20); vr=(np.clip((VH-8-np.arange(VH))/26,0,1)**1.5)[:,None].astype(np.float32); cxx=xx[VY:VY+VH,VX:VX+VW]; cyy=yy[VY:VY+VH,VX:VX+VW]; vr=vr*np.where(cyy>812,np.clip(1-(np.abs(cxx-1403)-30)/5,0,1),1)
# gato respira
cm=cv2.GaussianBlur(pol([[(530,716),(560,680),(600,625),(740,615),(800,690),(810,716)]],0),(0,0),9)*np.clip((716*K-yy)/70,0,1)
def quadro(i):
    t=i/N; f1,f2=float(pulso(t,.22,.62)),float(pulso(t,.70,.75))*.7; q=base.copy()
    c=ceu[...,None]; s=drift(BX,t); s=s*(1+.62*f1*G1+.60*f2*G2)+np.array([46,34,22],np.float32)*(f1*G1+f2*G2); mx=s.max(2,keepdims=True); s=s*np.where(mx>185,(185+(mx-185)*.4)/np.maximum(mx,1),1); q[:SY]=q[:SY]*(1-c)+(s+RES)*c
    q*=1+(br*(.20*np.sin(np.float32(P2*3*t)+fa[0])+.16*np.sin(np.float32(P2*7*t)+fa[1])))[...,None]
    q*=1+(.16*f1+.08*f2)*J3*np.array([1.1,1,.85],np.float32)+(1-J3)*(.20*f1+.09*f2); carros(q,t)
    q+=(sum(np.roll(c,int(round(H*v*t))%H,0) for c,v in R)*jan)[...,None]*np.array([1.,.86,.74],np.float32)*(.95+.5*f1+.3*f2)
    h=relevo(t); gx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3); gy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)
    br_=float(1.1*np.sin(P2*7*t))*cm; q=cv2.remap(q,xx-gx*5,(yy-gy*6+br_).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); q+=(np.clip(-gy*.9-gx*.35,-.35,1)*26*jan)[...,None]*np.array([1.,.85,.7],np.float32)
    z=cv2.warpPerspective(np.clip(tela(t),0,255),MT,(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE); q=q*(1-mt)+z*.78*mt; q+=LZ
    v=(VP[i].astype(np.float32)/255*vr)[...,None]*.66; a=q[VY:VY+VH,VX:VX+VW]; q[VY:VY+VH,VX:VX+VW]=a+(np.array([235,200,168],np.float32)*(1+.15*f1)-a)*v*(1-np.clip(a/255,0,1)*.3)
    g=np.random.default_rng(i).normal(0,1.5,(H//2,W//2)).astype(np.float32); q+=cv2.resize(g,(W,H))[...,None]
    return np.clip(q,0,255).astype(np.uint8)
def parte(j):
    a,b=N*j//2,N*(j+1)//2; p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','24','-i','-','-c:v','ffv1','-threads','1',f'p{j}.mkv'],stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(quadro(i).tobytes())
    p.stdin.close(); return p.wait()
if __name__=='__main__':
    if sys.argv[1]=='t':
        for i in map(int,sys.argv[2:]): cv2.imwrite(f'q{i}.png',quadro(i))
    else:
        from multiprocessing import Pool
        with Pool(2) as P: print(P.map(parte,(0,1)))
        open('l.txt','w').write("file 'p0.mkv'\nfile 'p1.mkv'\n"); sys.exit(subprocess.call(['ffmpeg','-y','-v','error','-f','concat','-i','l.txt','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709','-c:v','libx264','-crf','17','-preset','medium','-bf','0','-g','24','laco.mp4']))
