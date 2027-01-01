"""Ambiente de 3 min que fica bem baixo sob a musica. Uso: python ambiente.py chuva|lareira|vento|calmo saida.wav semente"""
import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import numpy as np, sons, wave
from scipy.signal import butter,sosfilt,fftconvolve
SR=sons.SR; T=182; n=SR*T; rng=np.random.default_rng(int(sys.argv[3]))
c=sons.chuva(rng); print(SR,c.shape,np.sqrt((c**2).mean()))
F=SR*2; 
def lon(c):
    o=np.zeros((n,2));p=0
    while p<n:
        b=c.copy(); k=np.linspace(0,np.pi/2,F)[:,None]
        if p: b[:F]*=np.sin(k)
        b[-F:]*=np.cos(k); e=min(n,p+len(b)); o[p:e]+=b[:e-p]; p+=len(b)-F
    return o
c=lon(c); c/=np.sqrt((c**2).mean())
c=sosfilt(butter(2,5200,'low',fs=SR,output='sos'),c,axis=0)
# lareira: sopro grave e estalos de madeira
w=rng.standard_normal((n,2)); r=sosfilt(butter(2,[45,320],'band',fs=SR,output='sos'),w,axis=0); r/=r.std()
env=np.interp(np.arange(n)/SR,np.arange(T*2+1)/2,.75+.5*rng.random(T*2+1)); r*=env[:,None]
e=np.zeros((n,2)); t=0
while t<T-1:
    t+=rng.exponential(.42); m=rng.integers(1,5) if rng.random()<.3 else 1; q=t
    for _ in range(m):
        i=int(q*SR); d=rng.uniform(.004,.022); L=int(d*6*SR)
        if i+L>=n: break
        x=rng.standard_normal(L)*np.exp(-np.arange(L)/SR/d); f=rng.uniform(500,1900); x=sosfilt(butter(1,[f*.6,f*1.7],'band',fs=SR,output='sos'),x); x/=abs(x).max()
        a=np.clip(rng.lognormal(-1.75,.6),0,.6); pan=.62+rng.uniform(-.08,.08); e[i:i+L,0]+=x*a*pan*1.3; e[i:i+L,1]+=x*a*(1-pan)*1.3; q+=rng.uniform(.02,.12)
ir=np.exp(-np.arange(int(.18*SR))/SR/.05)*rng.standard_normal(int(.18*SR)); ir/=np.sqrt((ir**2).sum())
e=e*.8+.22*np.stack([fftconvolve(e[:,j],ir)[:n] for j in(0,1)],1)
o=c*.0125+r*.0065+e*.07 if sys.argv[1]=='lareira' else c*.0155+r*.0035
# vento (nevasca, neve): rajadas lentas, sem nenhum som de agua; calmo (nublado, neblina): so o sopro grave da sala
if sys.argv[1] in ('vento','calmo'):
    g=np.interp(np.arange(n)/SR,np.arange(0,T+4,4),.45+.75*rng.random(len(np.arange(0,T+4,4))))[:,None]
    v=sosfilt(butter(2,[110,620],'band',fs=SR,output='sos'),rng.standard_normal((n,2)),axis=0); v/=v.std()
    o=v*g*.013+r*.005 if sys.argv[1]=='vento' else r*.005
print('pico',abs(o).max())
with wave.open(sys.argv[2],'wb') as g: g.setnchannels(2);g.setsampwidth(2);g.setframerate(SR);g.writeframes((np.clip(o,-1,1)*32767).astype('<i2').tobytes())
