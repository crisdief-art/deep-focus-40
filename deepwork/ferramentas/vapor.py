"""Fumaca de cafe por simulacao de fluido (laco de 28 s sem emenda). Uso: python vapor.py vapor.npy semente. Saida: quadros x ALT x LAR, 0 a 255; a boca da xicara fica em (LAR/2, ALT-20)."""
import numpy as np,cv2,sys
ALT,LAR,N,X,AQ=400,240,672,120,260
rng=np.random.default_rng(int(sys.argv[2])); H,W=ALT+80,LAR+80
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); ky=np.fft.fftfreq(H)[:,None]*2*np.pi; kx=np.fft.rfftfreq(W)[None]*2*np.pi; k2=kx**2+ky**2; k2[0,0]=1
u=np.zeros((H,W),np.float32); v=u.copy(); d=u.copy(); cx,cy=W/2,H-60
f=[(rng.uniform(.05,.35),rng.uniform(0,6.3)) for _ in range(12)]; S=[]; MO=[(rng.uniform(.5,1)*A,6.28/rng.uniform(l,1.5*l),6.28/rng.uniform(l*1.2,2*l),rng.uniform(0,6.3),rng.uniform(0,6.3),rng.uniform(-.5,.5),rng.uniform(.6,1)) for l,A in ((170,330),(120,230),(80,110),(55,60),(38,26))]; AL=np.clip((cy-yy)/260,.02,.5)
adv=lambda a,dt,o: cv2.remap(a,xx-(u+bu)*dt,yy-(v+bv)*dt,o,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
borda=np.clip(np.minimum(np.minimum(xx,W-1-xx)/30,np.minimum(yy,H-1-yy)/30),0,1)
for i in range(N+X+AQ):
    t=i/24
    # corrente de ar da sala: sobe devagar e ondula, sem formar cogumelo
    ps=sum(a*np.sin(qx*xx+p1+s1*t)*np.sin(qy*(yy+62*t*r)+p2) for a,qx,qy,p1,p2,s1,r in MO); bu=np.gradient(ps,axis=0).astype(np.float32); bv=(-np.gradient(ps,axis=1)-58-14*np.clip((cy-yy)/200,0,1)).astype(np.float32)
    for _ in range(2):
        dt=1/48; w=np.zeros((H,W),np.float32)
        for j in range(3):
            o=(j-1)*17+9*np.sin(6.28*f[j][0]*t+f[j][1]); a=.55+.45*np.sin(6.28*f[j+3][0]*t+f[j+3][1]); w+=a*np.exp(-((xx-cx-o)**2/(2*6.5**2)+(yy-cy)**2/(2*4**2)))
        d+=w*dt*3.4; v-=d*dt*20+w*dt*10
        u+=dt*d*26*np.sin(yy/47+f[7][1]+1.1*np.sin(6.28*f[8][0]*t))*np.cos(6.28*f[9][0]*t+yy/90)
        # redemoinhos pequenos
        g=np.gradient(v,axis=1)-np.gradient(u,axis=0); ab=np.abs(g); gy,gx=np.gradient(cv2.GaussianBlur(ab,(0,0),1.5)); m=np.hypot(gx,gy)+1e-3; u+=dt*.8*gy/m*g; v-=dt*.8*gx/m*g
        u,v=adv(u,dt,cv2.INTER_LINEAR),adv(v,dt,cv2.INTER_LINEAR); u=cv2.GaussianBlur(u,(0,0),.9)*.993*borda; v=cv2.GaussianBlur(v,(0,0),.9)*.993*borda
        U,V=np.fft.rfft2(u),np.fft.rfft2(v); D=(kx*U+ky*V)/k2; u=np.fft.irfft2(U-kx*D,(H,W)).astype(np.float32); v=np.fft.irfft2(V-ky*D,(H,W)).astype(np.float32)
        d=np.clip(adv(d,dt,cv2.INTER_CUBIC),0,3)*.9965; d=d*(1-AL)+cv2.GaussianBlur(d,(0,0),1.2)*AL
    if i>=AQ: S.append(d[40:40+ALT,40:40+LAR].copy())
S=np.array(S); w=np.linspace(0,1,X)[:,None,None]; S[:X]=S[:X]*w+S[N:N+X]*(1-w); S=S[:N]
S*=np.clip(np.arange(ALT)/130,0,1)[None,:,None]**1.3; m=np.percentile(S[:,-120:-30],99.7); print('pico',m,'velocidade',-v.min())
np.save(sys.argv[1],(np.clip(S/m,0,1)*255).astype(np.uint8))
