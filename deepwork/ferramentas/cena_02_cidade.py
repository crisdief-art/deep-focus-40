import cv2,numpy as np,subprocess,sys
W,H,FPS,L=1920,1080,24,28; N=FPS*L; K=.9375; P2=2*np.pi
rng=np.random.default_rng(6); A=cv2.imread('base.jpg')
# quarta folha: devolve a coluna da janela que fica atras
P=np.array([(581,240),(554,258),(489,452),(506,520),(511,640),(509,760),(506,852),(546,864),(570,785),(582,700),(590,632),(604,575),(622,548),(608,430),(597,262)])/4+[1400,590]
m=np.zeros(A.shape[:2],np.uint8); cv2.fillPoly(m,[np.int32(np.round(P))],255); m=cv2.GaussianBlur(m,(0,0),.8).astype(np.float32)[...,None]/255
S=A.copy(); S[640:830]=A[636:646].mean(0).astype(np.uint8)[None]; A=(A*(1-m)+S*m).astype(np.uint8)
m=np.zeros(A.shape[:2],np.uint8)
for x,y,w,h in((184,925,32,9),(560,918,34,10),(922,921,34,10)): m[y:y+h,x:x+w]=255
A=cv2.inpaint(A,m,4,cv2.INPAINT_TELEA)
y0,y1,x0,x1=1006,1094,378,842; t=np.linspace(0,1,y1-y0)[:,None,None]; a=cv2.GaussianBlur(A[y0-6:y0],(0,0),6).mean(0)[None]; b=cv2.GaussianBlur(A[y1:y1+6],(0,0),6).mean(0)[None]
g=(a*(1-t)+b*t)[:,x0:x1]+rng.normal(0,1.6,(y1-y0,x1-x0,1)); mk=np.zeros((y1-y0,x1-x0),np.float32); mk[5:-5,8:-8]=1; mk=cv2.GaussianBlur(mk,(0,0),3)[...,None]; A[y0:y1,x0:x1]=np.clip(A[y0:y1,x0:x1]*(1-mk)+g*mk,0,255)
F8=cv2.resize(A,(W,H),interpolation=cv2.INTER_AREA); F=F8.astype(np.float32)
def pol(ps,b):
    a=np.zeros((H,W),np.uint8)
    for p in ps: cv2.fillPoly(a,[np.int32(np.array(p)*K)],255,cv2.LINE_AA)
    return cv2.GaussianBlur(a,(0,0),b).astype(np.float32)/255 if b else a.astype(np.float32)/255
folhas=[[(1428,632),(1450,680),(1480,740),(1487,800),(1498,650),(1501,600),(1523,700),(1527,790),(1548,740),(1594,625),(1590,740),(1560,820),(1550,880),(1575,880),(1575,935),(1450,935),(1450,880),(1475,880),(1440,770)]]
hera=[[(168,150),(215,240),(222,440),(200,490),(168,480)]]
jan=pol([[(172,0),(473,0),(473,725),(172,725)],[(510,0),(1517,0),(1517,932),(1110,932),(1110,728),(510,728)],[(1553,0),(1766,0),(1766,932),(1553,932)]],1)*(1-pol(folhas,1.5))*(1-pol(hera,2))
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
# ceu
SY=440; ceu=jan*pol([[(172,-60),(1768,-60),(1768,415),(1560,415),(1200,400),(1080,330),(1000,285),(860,262),(700,262),(560,330),(430,330),(280,330),(172,380)]],20)
_n=cv2.dilate((jan[:SY]<.97).astype(np.uint8),np.ones((9,9),np.uint8)); _q=cv2.resize(F8[:SY],(W//2,SY//2),interpolation=cv2.INTER_AREA); _q=cv2.inpaint(_q,cv2.resize(_n,(W//2,SY//2),interpolation=cv2.INTER_NEAREST),6,cv2.INPAINT_TELEA); _q=cv2.resize(_q,(W,SY)); _w=cv2.GaussianBlur(_n.astype(np.float32),(0,0),2)[...,None]; Fs=F[:SY]*(1-_w)+_q*_w; Fs[_n>0]=_q[_n>0]
def ceuq(t):
    s=0
    for d in(0,.5):
        p=(t+d)%1; s=s+cv2.warpAffine(Fs,np.float32([[1,0,(p-.5)*54],[0,1,0]]),(W,SY),borderMode=cv2.BORDER_REPLICATE)*(1-abs(2*p-1))
    return s
# rio
rio=jan*pol([[(1300,535),(1420,545),(1768,606),(1768,690),(1600,650),(1430,585)]],4)
# avenida
bra=np.array([(1131,543),(1143,575),(1157,610),(1187,683),(1207,727),(1230,787),(1252,850),(1282,935)],float)*K; ver=np.array([(1137,546),(1152,575),(1170,607),(1200,667),(1233,727),(1267,793),(1303,873),(1334,935)],float)*K
def prm(e): s=np.r_[0,np.cumsum(np.hypot(*np.diff(e,axis=0).T))]; return s/s[-1]
sb,sv=prm(bra),prm(ver); lum=F.max(2)
av=jan*pol([[(1126,538),(1140,538),(1200,630),(1290,790),(1362,935),(1255,935),(1200,760),(1150,620)]],4); base=F*(1-.50*(av*np.clip((lum-60)/90,0,1))[...,None])
cars=[(rng.random(),int(rng.integers(2,4)),i%2,rng.uniform(-1,1)) for i in range(64)]
def blob(q,x,y,s,c,a):
    r=int(s*4)+2; x0,x1,y0,y1=max(0,int(x)-r),min(W,int(x)+r+1),max(0,int(y)-r),min(H,int(y)+r+1)
    if x0>=x1 or y0>=y1: return
    g=(np.exp(-((xx[y0:y1,x0:x1]-x)**2+(yy[y0:y1,x0:x1]-y)**2)/(2*s*s))*a*jan[y0:y1,x0:x1])[...,None]
    q[y0:y1,x0:x1]=255-(255-np.clip(q[y0:y1,x0:x1],0,255))*(1-g*np.array(c,np.float32)/255)
def carros(q,t):
    for p0,v,d,o in cars:
        p=(p0+v*t)%1; s=(p if d else 1-p)**1.7; a=min(1,p*10,(1-p)*10); e,sg=(bra,sb) if d else (ver,sv)
        x=np.interp(s,sg,e[:,0])+o*(1+9*s); y=np.interp(s,sg,e[:,1]); z=.7+1.5*s; c=(205,235,255) if d else (45,45,255)
        for k in(-1,1): blob(q,x+k*z*1.4,y,z*.8,c,a)
        blob(q,x,y,z*3.2,c,a*.28)
# chuva fora e gotas no vidro
def chuva(n,comp,br):
    t=np.zeros((H,W),np.float32)
    for _ in range(n):
        x,y=rng.uniform(150,1670),rng.uniform(0,H);c=comp*rng.uniform(.7,1.3);b=br*rng.uniform(.4,1)
        for d in(-H,0,H): cv2.line(t,(int(x*8),int((y+d)*8)),(int((x-c*.05)*8),int((y+d+c)*8)),b,1,cv2.LINE_AA,3)
    return cv2.GaussianBlur(t,(0,0),.7)
R=[(chuva(620,20,13),25),(chuva(300,40,17),36),(chuva(70,76,16),50)]
got=[(rng.uniform(170,1650),rng.random(),rng.uniform(.35,.8),rng.uniform(1.5,2.6),rng.uniform(0,6)) for _ in range(14)]
def gotas(q,t):
    for x,p0,du,r,f in got:
        p=((t*2+p0)%1)/du
        if p>=1: continue
        yb=-10+(H*.86+20)*(p+.05*np.sin(p*21+f)*min(1,p*8)*min(1,(1-p)*8)); X=x+3*np.sin(yb/70+f)
        for j in range(1,13): blob(q,x+3*np.sin((yb-j*7)/70+f),yb-j*7,r*.55,(150,140,135),.05*(1-j/13))
        blob(q,X,yb,r,(170,155,150),.15)
# luzes de torre
tor=[(785,318,(70,60,255),4),(1030,379,(70,60,255),3),(551,432,(255,120,180),4)]
# telas
MW,MH=720,370
def quads(q): return cv2.getPerspectiveTransform(np.float32([(0,0),(MW,0),(MW,MH),(0,MH)]),np.float32(q)*K)
Q=[[(11,734),(383,732),(380,920),(11,934)],[(392,732),(750,732),(749,919),(391,921)],[(757,735),(1106,737),(1105,927),(757,918)]]
MT=[quads(q) for q in Q]; MM=[pol([[(q[0][0]+1,q[0][1]+1),(q[1][0]-1,q[1][1]+1),(q[2][0]-1,q[2][1]-1),(q[3][0]+1,q[3][1]-1)]],.6)[...,None] for q in Q]
lin=[l for l in open('codigo.txt').read().split('\n') if l.strip()]; LH=17; cod=np.full((LH*len(lin),MW,3),(30,18,14),np.uint8)
from PIL import Image,ImageDraw,ImageFont
import re
im=Image.fromarray(cod);dr=ImageDraw.Draw(im); ft=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',12); cw=ft.getlength('a')
for i,l in enumerate(lin):
    dr.text((14,i*LH+2),f'{i+11:>3}',font=ft,fill=(110,80,70)); x=52
    for tk in re.findall(r'\s+|\w+|[^\w\s]',l):
        c=(235,150,110) if tk in('def','for','in','if','return','import','else','while','from','as','yield','with','not','and','or') else (140,215,190) if tk.isdigit() else (225,205,190) if tk[0].isalpha() else (190,140,215)
        dr.text((x,i*LH+2),tk,font=ft,fill=c); x+=cw*len(tk)
cod=np.array(im); cod=np.vstack([cod,cod,cod])
gy,gx=np.mgrid[0:MH,0:MW].astype(np.float32)
def tela_a(t):
    o=int(round(LH*len(lin)*t*2))%(LH*len(lin)); z=cod[o:o+MH].astype(np.float32).copy(); y=int(MH*.45); z[y:y+LH]+=np.array([26,17,13]); return z
def tela_b(t):
    z=np.zeros((MH,MW,3),np.float32)+np.array([34,14,12],np.float32)
    for j,(am,f,v,c) in enumerate(((58,1.1,2,(255,120,60)),(46,1.7,-3,(255,70,150)),(34,2.6,4,(230,190,70)),(22,3.9,-5,(200,90,220)))):
        e=np.sin(np.pi*gx/MW)**1.3; y=MH/2+am*e*np.sin(P2*(f*gx/MW-v*t)+j)*(1+.35*np.sin(P2*(3*t+gx/MW*2)+j)); d=abs(gy-y); z+=(np.exp(-(d/1.6)**2)*.95+np.exp(-(d/16)**2)*.22)[...,None]*np.array(c,np.float32)
    return z
_h=np.cumsum(rng.normal(0,1,240)); _h=_h-np.linspace(0,_h[-1],240); _h=cv2.GaussianBlur(np.tile(_h,3)[None].astype(np.float32),(0,0),2.2)[0][240:480]; _h=(_h-_h.min())/(np.ptp(_h))
def tela_c(t):
    z=np.zeros((MH,MW,3),np.uint8)+np.array([32,20,14],np.uint8)
    for i in range(1,6): cv2.line(z,(24,30+i*32),(450,30+i*32),(58,40,32),1)
    ys=np.interp((np.arange(107)*1.1+240*t)%240,np.arange(241),np.r_[_h,_h[0]]); pt=np.int32(np.stack([24+np.arange(107)*4,205-ys*165],1)*8); ar=z.copy(); cv2.fillPoly(ar,[np.vstack([pt,[[448*8,215*8],[24*8,215*8]]])],(150,95,35),cv2.LINE_AA,3); z=cv2.addWeighted(ar,.45,z,.55,0); cv2.polylines(z,[pt],False,(245,190,90),2,cv2.LINE_AA,3)
    for i in range(14):
        h=int(38+34*np.sin(P2*(2*t)+i*.7)+22*np.sin(P2*3*t+i*1.9)); x=26+i*31; cv2.rectangle(z,(x,345-max(8,h)),(x+19,345),(210,110,150) if i%4 else (120,200,245),-1)
    for j,(cx,cy) in enumerate(((560,95),(560,265))):
        v=.62+.16*np.sin(P2*(1+j)*t+j*2); cv2.circle(z,(cx,cy),58,(62,44,36),10,cv2.LINE_AA); cv2.ellipse(z,(cx,cy),(58,58),-90,0,360*v,((235,170,80),(170,110,235))[j],10,cv2.LINE_AA)
    for i in range(7): w=int(40+26*np.sin(P2*(i%3+1)*t+i)); cv2.rectangle(z,(648,50+i*42),(648+max(8,w),58+i*42),(150,120,90),-1)
    return z.astype(np.float32)
def quadro(i):
    t=i/N; q=base.copy(); c=ceu[:SY,:,None]; q[:SY]=q[:SY]*(1-c)+ceuq(t)*c
    a0,a1,b0,b1=495,655,1210,1660; X=(xx+1.3*np.sin(P2*(yy/8+11*t)+xx*.09+2*np.sin(xx*.04)))[a0:a1,b0:b1]; Y=(yy+.8*np.sin(P2*(xx/60+7*t)))[a0:a1,b0:b1]; w=cv2.remap(base,X,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)*(1+.07*np.sin(P2*(yy/7+11*t)+xx*.16+3*np.sin(xx*.05+yy*.11+P2*3*t)))[a0:a1,b0:b1,None]; k=rio[a0:a1,b0:b1,None]; q[a0:a1,b0:b1]=q[a0:a1,b0:b1]*(1-k)+w*k
    carros(q,t)
    for x,y,c,v in tor: blob(q,x*K,y*K,3.2,c,max(0,np.sin(P2*v*4*t))**2*.9); blob(q,x*K,y*K,11,c,max(0,np.sin(P2*v*4*t))**2*.25)
    q+=(sum(np.roll(c,int(round(H*v*t))%H,0) for c,v in R)*jan)[...,None]*np.array([1.,.93,.88],np.float32)*.85
    gotas(q,t)
    for f,M,mm in zip((tela_a,tela_b,tela_c),MT,MM): z=cv2.warpPerspective(np.clip(f(t),0,255),M,(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE); q=q*(1-mm)+z*.80*mm
    return np.clip(q,0,255).astype(np.uint8)
if __name__=='__main__':
    if sys.argv[1]=='t':
        for j,i in enumerate((0,300)): cv2.imwrite(f'q{j}.png',quadro(i))
    else:
        p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x1080','-r','24','-i','-','-vf','format=yuv420p','-c:v','libx264','-crf','17','-preset','veryfast','-bf','0','-g','24','limpo.mp4'],stdin=subprocess.PIPE)
        for i in range(N): p.stdin.write(quadro(i).tobytes())
        p.stdin.close(); sys.exit(p.wait())
