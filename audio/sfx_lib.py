# Every sound in the game that is not music. Synthesised from nothing, except where noted.
import numpy as np, soundfile as sf, os
from synth import *
from scipy.signal import sosfilt, butter, lfilter, resample
W='/tmp/claude-0/s/867301911034/scratchpad/sfx/'; os.makedirs(W,exist_ok=True); R=np.random.RandomState(11)
T_=lambda d:np.arange(int(d*SR))/SR
def nz(d,lo=None,hi=None,o=2,r=R):
    x=r.randn(int(d*SR)); 
    if lo and hi: return sosfilt(butter(o,[lo,hi],'bp',fs=SR,output='sos'),x)
    if lo: return sosfilt(butter(o,lo,'hp',fs=SR,output='sos'),x)
    if hi: return sosfilt(butter(o,hi,'lp',fs=SR,output='sos'),x)
    return x
def lp(x,f,o=2): return sosfilt(butter(o,f,'lp',fs=SR,output='sos'),x,axis=0)
def hp(x,f,o=2): return sosfilt(butter(o,f,'hp',fs=SR,output='sos'),x,axis=0)
def res(x,f,q): w=2*np.pi*f/SR; r=np.exp(-np.pi*f/q/SR); return lfilter([(1-r)],[1,-2*r*np.cos(w),r*r],x)
def env(t,a,d): return np.minimum(1,t/a)*np.exp(-np.maximum(0,t-a)/d)
def mixd(d,ev): 
    y=np.zeros(int(d*SR)); 
    for t,x in ev: i=int(t*SR); m=min(len(x),len(y)-i); y[i:i+m]+=x[:max(0,m)]
    return y
def verb(x,wet=.5,hall=.8,tail=2.): 
    x=np.concatenate([x if x.ndim==2 else np.stack([x,x],1),np.zeros((int(tail*SR),2))]); return x*(1-wet*.4)+reverb(x.astype(np.float32),hall)*wet
def norm(x,p=.7): return x/(np.abs(x).max()+1e-9)*p
def creak(d,f0,f1,q=18,seed=1,rough=.5,fr=(310,690,1240,2100)):
    r=np.random.RandomState(seed); t=T_(d); f=np.interp(t,[0,d*.4,d],[f0,(f0+f1)*.6,f1])*(1+.25*np.interp(t,np.linspace(0,d,12),r.randn(12))); ph=np.cumsum(np.maximum(f,3))/SR; im=np.diff(np.floor(ph),prepend=0)*(1+rough*r.randn(len(t))); im+=.02*r.randn(len(t))*im.max(); y=sum(res(im,ff*(1+.04*r.randn()),q)*g for ff,g in zip(fr,(1,.8,.5,.25))); return y*np.sin(np.pi*np.clip(t/d,0,1))**.5
def step(kind,seed):
    r=np.random.RandomState(seed); d=.34; t=T_(d); v=lambda s:1+s*r.randn()
    th=np.sin(2*np.pi*(72*v(.1))*t*(1-.25*t/d))*np.exp(-t/.032)
    if kind=='grass': y=.35*th+nz(d,1400,7000,1,r)*(env(t,.018,.05)+.5*env(np.maximum(0,t-.07),.02,.05)*(t>.07))*.35
    if kind=='dirt': y=.8*th+nz(d,250,2600,1,r)*env(t,.004,.035)*.45+sum(nz(d,1500,6000,1,r)*env(np.maximum(0,t-q),.001,.006)*(t>q)*.3 for q in r.uniform(.01,.12,5))
    if kind=='sand': y=.4*th+nz(d,700,5200,1,r)*(np.sin(np.pi*np.clip(t/.2,0,1))**2)*.42
    if kind=='stone': y=.55*th+res(nz(d,None,None,2,r)*np.exp(-t/.004),1150*v(.12),9)*2.2+res(nz(d,None,None,2,r)*np.exp(-t/.003),2700*v(.1),12)*1.1+nz(d,2000,8000,1,r)*env(np.maximum(0,t-.03),.004,.02)*(t>.03)*.12
    if kind=='wood': y=.7*th+res(nz(d,None,None,2,r)*np.exp(-t/.005),185*v(.08),12)*4+res(nz(d,None,None,2,r)*np.exp(-t/.004),420*v(.08),10)*2.2+res(nz(d,None,None,2,r)*np.exp(-t/.003),910*v(.1),8)
    if kind=='snow': k=np.abs(np.interp(t,np.linspace(0,d,40),r.uniform(0,1,40)))**2; y=.25*th+nz(d,900,4200,2,r)*k*np.sin(np.pi*np.clip(t/.26,0,1))*.8
    if kind=='water': 
        y=nz(d,500,5000,1,r)*env(t,.01,.07)*.4
        for q in r.uniform(.0,.2,7): f=r.uniform(500,1500); s=np.maximum(0,t-q); y+=np.sin(2*np.pi*f*s*(1+3.5*s))*np.exp(-s/.018)*(t>q)*.3
    return y
