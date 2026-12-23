# The island when nobody is speaking: seamless beds (content wraps; every file carries 1 s of overlap so the loop points are safe after MP3)
import numpy as np, soundfile as sf, os
from synth import *; import sfx_lib as F
W='/tmp/claude-0/s/867301911034/scratchpad/loop/'; os.makedirs(W,exist_ok=True); R=np.random.RandomState(5)
def slow(n,rate,lo,hi,r=R,p=1.): k=max(4,int(n/SR*rate)); v=r.rand(k)**p; v=np.concatenate([v,v[:3]]); x=np.arange(n)/n*k; i=x.astype(int); f=x-i; f=f*f*(3-2*f); return lo+(hi-lo)*(v[i]*(1-f)+v[i+1]*f)   # periodic
def pn(n,a=1.,r=R): X=np.fft.rfft(r.randn(n)); f=np.maximum(np.arange(len(X)),20*n/SR); return norm_(np.fft.irfft(X/(f**(a/2)),n))                                             # periodic coloured noise
def norm_(x): return x/(np.sqrt((x**2).mean())+1e-9)
def band(x,lo,hi,s=.35): n=len(x); f=np.fft.rfftfreq(n,1/SR)+1; g=1/(1+np.exp(-(np.log2(f/lo))/s*2))/(1+np.exp((np.log2(f/hi))/s*2)); return np.fft.irfft(np.fft.rfft(x)*g,n)
def ring(x,f,q): n=len(x); w=np.fft.rfftfreq(n,1/SR)+1; H=1/(1+1j*q*(w/f-f/w)); return np.fft.irfft(np.fft.rfft(x)*H,n)
def sweep(x,fs,q,k=10): # time-varying resonance by crossfading fixed ones (periodic)
    fr=np.geomspace(fs.min()*.98,fs.max()*1.02,k); y=np.zeros(len(x)); p=np.interp(np.log(fs),np.log(fr),np.arange(k))
    for i,f in enumerate(fr): w=np.maximum(0,1-np.abs(p-i)); y+=ring(x,f,q)*np.sqrt(w)
    return y
def add(y,t,x): i=(int(t*SR)+np.arange(len(x)))%len(y); np.add.at(y,i,x)
def st(a,b,w=.7): m=(a+b)*.5; s=(a-b)*.5*w; return np.stack([m+s,m-s],1)
O={}
def S(n,x,rms): O[n]=x/np.sqrt((x**2).mean())*10**(rms/20)
L=lambda s:int(s*SR)
n=L(16); g=slow(n,.45,.25,1); S('wind',st(*[band(pn(n,1.5),70,900)*g+sweep(pn(n,.6),260*2**(slow(n,.45,0,1.)*1.2),3)*g**2*.8 for _ in (0,1)],1.),-20)
n=L(18); g=slow(n,.5,.05,1,p=1.5); f=480*2**(slow(n,.6,0,1)*.9); S('whistle',st(*[sweep(pn(n,.3),f*(1+.01*i),22,16)*g+sweep(pn(n,.3),f*1.51,26,16)*g**2*.35 for i in (0,1)],1.),-22)
n=L(12); g=slow(n,.9,.2,1,p=1.3); S('leaves',st(*[band(pn(n,.4),1500,7500)*g*(.7+.3*slow(n,14,0,1))+.5*band(pn(n,.7),500,1500)*g for _ in (0,1)],1.),-22)
n=L(24); t=np.arange(n)/SR; sL=np.zeros(n); sR=np.zeros(n)
for k,(t0,a,pan) in enumerate(((0.,1,.2),(6.1,.75,-.3),(11.6,1.1,.05),(18.2,.8,.4))):
    d=9.; m=L(d); u=np.arange(m)/SR; e=np.where(u<2.4,(u/2.4)**2.6,np.exp(-(u-2.4)/1.5)); br=.25+.75*np.clip((u-1.6)/1.0,0,1)*np.exp(-np.maximum(0,u-2.6)/2.2)
    for c,s in enumerate((sL,sR)): lo=F.nz(d,90,700,1); hi=F.nz(d,900,6500,1); hs=F.nz(d,3000,9000,1)*np.clip((u-2.6)/.6,0,1)*np.exp(-np.maximum(0,u-3)/1.6); add(s,t0+.05*c,(lo*1.1*e+hi*.55*e*br+hs*.22)*a*(1+(pan if c else -pan)))
S('surf',np.stack([sL+.16*band(pn(n,1.),80,900)*3*.1*norm_(sL).std(),sR+.16*band(pn(n,1.),80,900)*.3],1),-19)
n=L(12); y=np.zeros(n)
def blip(f,d,k=2.5): s=np.arange(L(min(.4,d*7)))/SR; return np.sin(2*np.pi*f*s*(1+k*s))*np.exp(-s/d)*np.minimum(1,s/.0015)
def bub(n,rate,f0,f1,d0,d1,g=1.,r=R):
    y=np.zeros(n)
    for _ in range(int(n/SR*rate)): f=np.exp(r.uniform(np.log(f0),np.log(f1))); add(y,r.rand()*n/SR,blip(f,r.uniform(d0,d1)*(700/f)**.5,r.uniform(.5,4))*r.rand()**2*g)
    return y
S('brook',st(*[bub(n,70,280,1900,.012,.05)+.10*norm_(band(pn(n,.8),350,4200))*.35*slow(n,3,.7,1) for _ in (0,1)],.9),-22)
n=L(8); S('fall',st(*[band(pn(n,.9),110,5200)*(.85+.15*slow(n,5,0,1))+.5*band(pn(n,1.6),50,260) for _ in (0,1)],1.),-20)
n=L(8); S('rain',st(*[band(pn(n,.2),1200,9500)*.5+bub(n,120,1400,5200,.003,.008,1.6)*.8 for _ in (0,1)],1.),-24)
n=L(10); y=band(pn(n,1.4),60,480)*slow(n,4,.3,1)*.5
for _ in range(130): q=R.rand()*10; m=L(.05); add(y,q,F.nz(.05,1200,8000,1)*np.exp(-np.arange(m)/SR/R.uniform(.0015,.006))*R.rand()**2.2*4.2)
S('fire',y[:,None],-24)
n=L(14); a=[]
for c in (0,1): 
    y=bub(n,5,90,420,.03,.11,1.2)+.05*norm_(band(pn(n,1.2),120,900))*slow(n,.6,.3,1); t=np.arange(n)/SR
    for k in range(3): f=np.round((3100+k*710+c*90)*n/SR)/n*SR; am=np.clip(np.sin(2*np.pi*np.round((19+k*5)*n/SR)/(n/SR)*t),0,1)**2; y+=.035*np.sin(2*np.pi*f*t)*am*slow(n,.9,0,1,p=2.)
    a.append(y)
S('fen',st(*a,1.),-26)
n=L(10); t=np.arange(n)/SR; a=[]
for c in (0,1):
    y=np.zeros(n)
    for k in range(5): f=np.round((3900+k*230+R.uniform(-60,60))*n/SR)/(n/SR); pr=np.round(R.uniform(1.6,2.9)*10)/10; ph=R.rand(); tr=np.clip(np.sin(2*np.pi*np.round(R.uniform(26,38)*10)/10*t),0,1)**1.4; gate=np.clip(np.sin(2*np.pi*(pr*t+ph))*3+.6,0,1); y+=np.sin(2*np.pi*f*t)*tr*gate*R.uniform(.3,1)
    a.append(y)
S('crickets',st(*a,1.),-30)
n=L(18); t=np.arange(n)/SR; dr=lambda f,a:np.sin(2*np.pi*np.round(f*18)/18*t)*a; S('cave',st(*[band(pn(n,1.8),32,300)*slow(n,.4,.5,1)+.22*sweep(pn(n,.9),170*2**(slow(n,.3,0,1)*.8),14)*3*slow(n,.3,.2,1)+dr(55.0,.35)*slow(n,.3,.2,1)+dr(82.4,.16)*slow(n,.3,.1,1) for _ in (0,1)],1.),-22)
n=L(6); t=np.arange(n)/SR; y=0
for k in range(9): f0=np.round(R.uniform(165,240)*6)/6; ph=2*np.pi*f0*t+2.*(slow(n,1.5,-1,1)); y=y+sum(np.sin(h*ph+R.rand()*6)/h**.8 for h in range(1,9))*slow(n,1.2,.05,1,p=2.)
S('bees',band(y,150,2200)[:,None],-28)
n=L(9); y=np.zeros(n)
for i in range(4): u=np.arange(L(2.2))/SR; add(y,i*2.25,F.nz(2.2,120,900,1)*np.sin(np.pi*u/2.2)**2*.8); add(y,i*2.25+.9,F.creak(.8,9,14,seed=i+3)/6*(.8+.3*R.rand())); add(y,i*2.25+1.4,F.step('wood',i+50)*.35)
S('mill',y[:,None],-24)
n=L(8); y=bub(n,60,220,1200,.02,.06)+.4*band(pn(n,.9),200,3000)*.25
for i in range(8): add(y,i*1.,F.nz(.6,250,2600,1)*np.sin(np.pi*np.arange(L(.6))/L(.6))**2*.5); add(y,i+.35,F.step('wood',i+70)*.5); 
for i in (1,5): add(y,i*1.,F.creak(1.4,8,12,seed=i+9)/6)
S('wheelrun',y[:,None],-23)
n=L(12); a=[]
for c in (0,1):
    y=bub(n,16,180,800,.025,.07,1.); 
    for i in range(7): q=i*1.72+R.uniform(-.25,.25); u=np.arange(L(1.3))/SR; add(y,q+.06*c,F.nz(1.3,140,1100,1)*np.sin(np.pi*u/1.3)**2*R.uniform(.3,.6))
    a.append(y)
S('lapping',st(*a,.9),-24)
for k,x in O.items(): x=np.concatenate([x,x[:SR]]); pk=np.abs(x).max(); x=x*min(1,.95/pk); assert np.isfinite(x).all(); sf.write(W+k+'.wav',x,SR,subtype='PCM_16'); print(k,round(len(x)/SR-1,1),'s pk %.2f'%min(pk,.95),'rms %.1f'%(20*np.log10(np.sqrt((x**2).mean()))))
