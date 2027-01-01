import subprocess,numpy as np,sys,json
from scipy.ndimage import gaussian_filter1d as g
from scipy.signal import butter,sosfilt
S=48000; C=json.load(open('ep.json')); N=['']+C['nomes']; O=C['ordem']
def le(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-f','f32le','-ar','48000','-ac','2','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,2)
T={}; KW=np.array([[1.53512485958697,-2.69169618940638,1.19839281085285,1,-1.69065929318241,.73248077421585],[1,-2,1,1,-1.99004745483398,.99007225036621]])
for i in range(1,14):
    x=le(f'{i:02d}.wav').astype(np.float64); n=len(x); k=n//S
    f=abs(np.fft.rfft(x[40*S:70*S].mean(1)))**2; q=np.fft.rfftfreq(30*S,1/S); lo=f[q<150].sum()/f.sum()*100
    x=sosfilt(butter(2,28,'high',fs=S,output='sos'),x,axis=0)
    if lo>70: c=.36 if lo>82 else .22; x=x-c*sosfilt(butter(1,140,'low',fs=S,output='sos'),x,axis=0)
    r=np.array([np.sqrt((x[j*S:(j+1)*S]**2).mean())+1e-5 for j in range(k)]); d=20*np.log10(r); w=np.where(d>-38)[0]; e=int(w[-1])+1; ini=int(w[0]); bruto=[round(float(20*np.log10(np.sqrt((r[a:a+30]**2).mean())))) for a in range(0,k-1,30)]
    G=np.clip(-19.5-g(d,3.5,mode='nearest'),-8,9.5)*.88; G[max(0,e-7):]=G[max(0,e-8)]
    T[i]=(x*10**(np.interp(np.arange(n)/S,np.arange(k)+.5,G)/20)[:,None])[ini*S:e*S].astype(np.float32)
    # segundo passe: volume percebido (peso K, como no LUFS) igual em todas as faixas e sem subida dentro delas
    z=sosfilt(KW,T[i].astype(np.float64),axis=0); k2=len(z)//S; lk=np.array([10*np.log10((z[j*S:(j+1)*S]**2).mean()*2+1e-9)-.691 for j in range(k2)]); med=10*np.log10(np.mean(10**(lk/10)))
    g2=np.clip(-19-med,-7,7)+np.clip(med-g(lk,8,mode='nearest'),-3,3)*.75; T[i]=(T[i]*10**(np.interp(np.arange(len(T[i]))/S,np.arange(k2)+.5,g2)/20)[:,None]).astype(np.float32)
    Q=sosfilt(KW,T[i],axis=0); B=[10*np.log10((Q[a:a+30*S]**2).mean()*2)-.691 for a in range(0,len(T[i])-20*S,30*S)]
    if 'v' in sys.argv: print(i,N[i],'dur',e-ini,'grave %.0f'%lo,'bruto',bruto,'LUFS %.1f a %.1f'%(min(B),max(B)),flush=True)
F=3*S; w=np.sin(np.linspace(0,np.pi/2,F))[:,None].astype(np.float32); h=lambda s:f'{s//3600}:{s//60%60:02d}:{s%60:02d}'
def junta(ordem,seg):
    tot=seg*S; out=np.zeros((tot,2),np.float32); p=0; L=[]
    for i in ordem:
        if p>=tot-20*S: break
        y=T[i].copy(); y[:F]*=w; y[-F:]*=w[::-1]; m=min(len(y),tot-p); out[p:p+m]+=y[:m]; L.append((p//S,N[i])); p+=len(y)-F
    print('musica ate',(p+F)/S,'de',seg); return out,L
def sai(out,f,extra,ac):
    Z=12*S; out[:int(1.5*S)]*=np.linspace(0,1,int(1.5*S))[:,None]; out[-Z:]*=np.cos(np.linspace(0,np.pi/2,Z))[:,None]
    ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','f32le','-ar','48000','-ac','2','-i','-','-af',extra,'-ac',str(ac),'-c:a','aac','-b:a','192k',f],stdin=subprocess.PIPE)
    for z in range(0,len(out),S*60): ff.stdin.write(out[z:z+S*60].tobytes())
    ff.stdin.close(); assert ff.wait()==0
if 'y' in sys.argv:
    out,L=junta(O,7200); a=le(C['ambiente'])[:180*S]*10**(C['amb_db']/20); K=2*S; k=np.linspace(0,np.pi/2,K)[:,None]; q=0
    while q<len(out):
        b=a.copy()
        if q: b[:K]*=np.sin(k)
        b[-K:]*=np.cos(k); m=min(len(b),len(out)-q); out[q:q+m]+=b[:m]; q+=len(b)-K
    sai(out,'audio.m4a','volume=1dB,alimiter=limit=0.68:level=false',2); open('faixas.txt','w').write('\n'.join(f'{h(s)} {n}' for s,n in L)); del out
out,L=junta(O,59*60); print(L[-2:]); sai(out,'tiktok.m4a','pan=stereo|c0=.5*c0+.5*c1|c1=.5*c0+.5*c1,volume=1dB,alimiter=limit=0.7:level=false',2)
