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
O={}
def S(n,x,p=.7,st=False): O[n]=(norm(x,p),st)
def swp(t,f): return np.sin(2*np.pi*np.cumsum(f)/SR)
# ---- bells
hb=bell(1174.7,2.6,1.05,5); y=mixd(3.2,[(0,hb[:,0]),(.21,hb[:,0]*.62)]); S('handbell',verb(y,.35,.7,1.2),.6,True)
for n in ('maud','hob','grey','anker','wynn','heart'):
    b=bell(BF[n] if 0 else dict(maud=146.83,hob=184.997,grey=246.94,anker=164.81,wynn=220.0,heart=73.42)[n],9. if n!='heart' else 12.,.9 if n!='heart' else .75,len(n)+3,1.15); S('bell_'+n,verb(b,.55,1.35,1.5),.85,True)
    if n=='heart': continue
    a=b[:int(5*SR)].copy()
    if n=='maud': a=lp(a,420)*np.exp(-T_(5)/.45)[:,None]
    if n=='hob': a=hp(a,300)
    if n=='grey': t=T_(5); a=lp(a,700,3)*(1+.35*np.sin(2*np.pi*3.1*t))[:,None]
    if n=='wynn': a=hp(a,500)*np.exp(-T_(5)/.5)[:,None]
    S('answer_'+n,lp(verb(a*np.minimum(1,(5-T_(5))/1)[:,None],1.6,1.5,2.),2600),.6,True)
kb=bell(739.99,2.4,1.1,8); S('kid',verb(mixd(2.8,[(0,kb[:,0]),(.16,kb[:,0]*.7),(.34,kb[:,0]*.5)]),.45,.9,1.5),.6,True)
m=Mix(4.5,3); [m.note('chime',.05+i*.09,n,3,.45,(-.4,.4,0)[i],.8) for i,n in enumerate(('E6','B5','F#6'))]; S('glint',m.d+reverb(m.w,1.1),.5,True)
m=Mix(5,3); m.note('chime',.02,'D4',4,.6,0,.6); m.note('glass',.02,'D6',3,.35,0,.8,a=.3,r=1.5,db=-4); S('chime',m.d+reverb(m.w,1.1),.65,True)
m=Mix(5,3); [m.note('chime',.02+.13*i,n,4,.5,.3*i-.3,.7) for i,n in enumerate(('A4','E5','A5'))]; S('letter',m.d+reverb(m.w,1.2),.55,True)
# ---- creatures and voices
def syl(f0,d,vow,f1=None,fs=1.,seed=1,br=.1,am=0,amr=7,att=.03): 
    n=[(f0,d)]; y=voice(n,vow,seed,vib=.05,fs=fs,breath=br,att=att)[:int(d*SR)].astype(float); t=T_(d)[:len(y)]; 
    if f1 is not None: y=resample(y,len(y)); k=np.cumsum(2**(np.linspace(0,(f1-f0)/12,len(y)))); y=np.interp(np.clip(k,0,len(y)-1),np.arange(len(y)),y)
    y*=1+am*np.sin(2*np.pi*amr*t); return y*np.minimum(1,t/.02)*np.minimum(1,(d-t)/.06)
S('baa',verb(lp(np.tanh(3*norm(syl(64,.95,'ah',61.5,1.12,3,.12,.55,8.2),1))*1.,3400),.25,.6,.8),.5)
gg=mixd(3.4,[(t,syl(p,.17,'ah',p-3,1.25,i+3,.35)*g) for i,(t,p,g) in enumerate(((.05,64,.7),(.27,67,1),(.46,66,.95),(.63,64,.85),(.80,62,.7),(1.2,66,.8),(1.38,64,.7),(1.55,61,.5)))]); S('giggle',lp(verb(gg,1.2,1.3,2.2),900,3),.8,True)
lg=mixd(3.4,[(t,syl(p,.34,'oo',p-2,.8,i+20,.2)*g) for i,(t,p,g) in enumerate(((.05,38,.9),(.48,40,1),(.88,39,.9),(1.24,37,.75),(1.58,35,.55)))]); 
def creak(d,f0,f1,q=18,seed=1,rough=.5,fr=(310,690,1240,2100)):
    r=np.random.RandomState(seed); t=T_(d); f=np.interp(t,[0,d*.4,d],[f0,(f0+f1)*.6,f1])*(1+.25*np.interp(t,np.linspace(0,d,12),r.randn(12))); ph=np.cumsum(np.maximum(f,3))/SR; im=np.diff(np.floor(ph),prepend=0)*(1+rough*r.randn(len(t))); im+=.02*r.randn(len(t))*im.max(); y=sum(res(im,ff*(1+.04*r.randn()),q)*g for ff,g in zip(fr,(1,.8,.5,.25))); return y*np.sin(np.pi*np.clip(t/d,0,1))**.5
S('hoblaugh',lp(verb(norm(lg,1)+.4*mixd(3.4,[(.1,norm(creak(.5,22,40,seed=4),1)),(.9,norm(creak(.7,30,18,seed=5),1)),(1.7,norm(creak(.9,16,9,seed=6),1))]),.8,1.2,1.5),1800),.8,True)
t=T_(3.6); S('purr',lp(nz(3.6,30,260)*(.25+.75*np.maximum(0,np.sin(2*np.pi*23*t+1.5*np.sin(2*np.pi*.8*t)))**2)*np.sin(np.pi*t/3.6)**.7+.7*np.sin(2*np.pi*46*t)*(.5+.5*np.sin(2*np.pi*23*t))*np.sin(np.pi*t/3.6),500),.85)
def whisper(d,seed): 
    r=np.random.RandomState(seed); x=nz(d,300,9000,1,r); t=T_(d); k=int(d*5.5); f1=np.interp(t,np.linspace(0,d,k),r.uniform(350,900,k)); f2=np.interp(t,np.linspace(0,d,k),r.uniform(900,2600,k)); e=np.abs(np.interp(t,np.linspace(0,d,k*2),r.uniform(0,1,k*2)*np.tile([1,.25],k))); y=np.zeros(len(t)); H=441
    for i in range(0,len(t)-2*H,H): 
        g=np.hanning(2*H)*x[i:i+2*H]; y[i:i+2*H]+=res(g,f1[i],5)+.8*res(g,f2[i],9)+.10*g*(e[i]<.35)
    return y*e*np.sin(np.pi*t/d)**.5
S('whisper',verb(np.stack([whisper(2.6,1)+.6*whisper(2.6,2),whisper(2.6,3)+.6*whisper(2.6,2)],1),.9,1.3,1.5),.6,True)
t=T_(5.); f=np.interp(t,[0,1.2,2.6,5],[34,52,41,27]); S('under',verb(np.tanh(2.2*(swp(t,f)+.5*swp(t,f*2.01)+.25*swp(t,f*3.02)))*np.sin(np.pi*t/5)**.8+.35*nz(5,40,180)*np.sin(np.pi*t/5)+.25*norm(creak(5,7,4,12,9,fr=(90,170,260,420)),1),.8,1.5,1.5),.9,True)
m=Mix(11,8); hum(m,.3,[(38,2.),(45,3.6),(43,2.2)],60,.6,vow='mm',send=1.); hum(m,.35,[(50,2.),(57,3.6),(55,2.2)],60,.5,vow='oo',send=1.,seed=9); choir(m,.4,['D3','A3'],7,'mm',.5,seed=77,send=1.); S('far',lp(m.d*.4+reverb(m.w,1.7)*1.4,1500),.75,True)
# ---- body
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
LVS=dict(grass=.42,dirt=.5,sand=.42,stone=.5,wood=.55,snow=.45,water=.5)
for k in LVS: 
    for i in range(4): S(f'step_{k}{i}',step(k,i*7+len(k)),LVS[k])
t=T_(.4); S('jump',nz(.4,300,2600,1)*np.sin(np.pi*t/.4)**2,.3); t=T_(1.6); sp=nz(1.6,300,6000,1)*(env(t,.008,.12)+.5*env(np.maximum(0,t-.1),.05,.35))+.8*np.sin(2*np.pi*70*t)*np.exp(-t/.07)
for q in R.uniform(.08,1.1,26): f=R.uniform(450,1700); s=np.maximum(0,t-q); sp+=np.sin(2*np.pi*f*s*(1+3*s))*np.exp(-s/.022)*(t>q)*.28*(1.2-q)
S('splash',verb(sp,.25,.6,.6),.8); t=T_(.8); st=nz(.8,350,3200,1)*np.sin(np.pi*t/.8)**2*.6
for q in R.uniform(.2,.7,9): f=R.uniform(400,1100); s=np.maximum(0,t-q); st+=np.sin(2*np.pi*f*s*(1+3*s))*np.exp(-s/.025)*(t>q)*.3
S('stroke',st,.45)
t=T_(.7); fl=nz(.7,120,1600,1)*(env(t,.05,.12)*(1+.7*np.sin(2*np.pi*17*t))); S('cloth',fl+.3*nz(.7,1500,6000,1)*env(t,.04,.09),.5); t=T_(1.1); S('open',nz(1.1,90,900,1)*env(t,.012,.10)*2+nz(1.1,250,2500,1)*env(t,.09,.3)*(1+.6*np.sin(2*np.pi*13*t))*.6+np.sin(2*np.pi*62*t)*np.exp(-t/.07),.7)
t=T_(.9); S('thud',np.sin(2*np.pi*(58*t+8*(1-np.exp(-t*30))/30*3))*np.exp(-t/.10)+nz(.9,60,500,1)*np.exp(-t/.05)*.6,.85); k=T_(1.2); hbt=lambda g:np.sin(2*np.pi*(44*k+26*(1-np.exp(-k*24))/24))*np.exp(-k/.11)*np.minimum(1,k/.005)*g; S('heartbeat',verb(mixd(1.6,[(0,hbt(1)),(.29,hbt(.65))]),.35,1.1,1.),.95)
# ---- things
t=T_(.5); S('lamp_on',mixd(1.1,[(0,res(nz(.05)*np.exp(-T_(.05)/.004),3300,14)*3),(.09,res(nz(.05)*np.exp(-T_(.05)/.004),2900,14)*3),(.16,nz(.8,180,1500,1)*env(T_(.8),.05,.18)*.8)]),.45); S('lamp_off',nz(.4,250,2600,1)*env(T_(.4),.02,.08),.3)
def page(s): r=np.random.RandomState(s); t=T_(.55); k=np.abs(np.interp(t,np.linspace(0,.55,34),r.randn(34))); return nz(.55,1200,9000,1,r)*k*np.sin(np.pi*np.clip(t/.5,0,1))**.7+.4*nz(.55,300,1200,1,r)*env(np.maximum(0,t-.33),.01,.03)*(t>.33)
S('page',page(3),.42); S('creak',verb(norm(creak(1.1,26,14,seed=2),1),.3,.7,.6),.5); S('straw',nz(.9,1500,8000,1)*np.abs(np.interp(T_(.9),np.linspace(0,.9,50),R.randn(50)))*np.sin(np.pi*T_(.9)/.9),.4)
def grind(d,s=1): r=np.random.RandomState(s); t=T_(d); k=.4+.6*np.abs(np.interp(t,np.linspace(0,d,int(d*14)),r.randn(int(d*14)))); return np.tanh(1.5*(nz(d,40,320,2,r)*2.2+nz(d,300,1500,1,r)*.5)*k)+sum(mixd(d,[(q,res(nz(.3,None,None,2,r)*np.exp(-T_(.3)/.01),r.uniform(160,520),8)*2)]) for q in r.uniform(0,d*.9,int(d*3)))
t=T_(6.5); S('stone',verb(grind(6.5)*np.minimum(1,t/.4)*np.minimum(1,(6.5-t)/1.4)+.7*np.sin(2*np.pi*36*t)*np.sin(np.pi*t/6.5),.6,1.3,1.5),.9,True); t=T_(1.8); cr=nz(1.8,150,1300,1)*(env(t,.09,.35))
for q in .05+R.exponential(.35,26): 
    if q<1.7: cr+=mixd(1.8,[(q,nz(.03,1200,7000,1)*np.exp(-T_(.03)/.003)*R.uniform(.3,1.4))])
S('ignite',cr,.6); t=T_(4.4); ic=np.zeros(len(t))
for q in np.sort(R.uniform(0,3.4,34)): ic+=mixd(4.4,[(q,res(nz(.5)*np.exp(-T_(.5)/.0025),R.uniform(900,4200),40)*R.uniform(.5,2))])
for q in (.4,1.3,2.2,3.0): ic+=mixd(4.4,[(q,nz(.9,900,7000,1)*np.exp(-T_(.9)/.12)*.9)])
for q in R.uniform(1.5,4.,26): s=T_(.3); ic+=mixd(4.4,[(q,np.sin(2*np.pi*R.uniform(700,1900)*s*(1+2.5*s))*np.exp(-s/.02)*.35)])
S('ice',verb(ic,.5,1.1,1.2),.75,True); S('chest',verb(mixd(2.,[(0,norm(creak(1.1,18,30,seed=8),.8)),(1.15,step('wood',5)*1.2)]),.3,.7,.6),.6)
S('door',verb(mixd(1.6,[(0,step('wood',2)),(.12,norm(creak(.9,20,11,seed=12),.6)),(1.1,step('wood',9)*1.3)]),.35,.7,.6),.6); S('stairs',verb(mixd(2.4,[(.05+i*.34+.03*R.randn(),step('wood' if 1 else 'stone',i+30)*(1-.13*i)) for i in range(6)]),.4,.8,.6),.55)
S('wheel',verb(mixd(3.,[(0,norm(creak(2.4,13,20,seed=15,fr=(210,480,980,1700)),1))]+[(.1+i*.27,res(nz(.12)*np.exp(-T_(.12)/.004),620,16)*2.6+res(nz(.12)*np.exp(-T_(.12)/.004),1500,16)) for i in range(9)]),.35,.8,.8),.7)
t=T_(9.5); dr=nz(9.5,90,900,1)*1.6+nz(9.5,700,5000,1)*.5; dr*=np.interp(t,[0,.8,3,7,9.5],[0,.6,1,.8,0])*(1+.35*np.interp(t,np.linspace(0,9.5,60),R.randn(60)))
for q in R.uniform(.5,9,150): s=T_(.3); dr+=mixd(9.5,[(q,np.sin(2*np.pi*R.uniform(160,700)*s*(1+3*s))*np.exp(-s/.05)*.7)])
S('drain',verb(dr,.4,1.1,1.2),.9,True); m=Mix(6,5); 
for i,n in enumerate(('A5','E5','B4','F#4','D4')): m.note('glass' if i<1 else 'harp',.05+i*.34,n,4,.4,.3*(-1)**i,.8,a=.4 if i<1 else None)
S('sleep',m.d+reverb(m.w,1.4),.5,True); m=Mix(4,6); m.note('chime',.02,'E5',2.6,.4,-.2,.9); m.note('chime',.02,'F#5',2.6,.35,.2,.9); e=(m.d+reverb(m.w,1.3)*1.3)[:int(1.7*SR)][::-1]*np.linspace(0,1,int(1.7*SR))[:,None]**2; S('echo',np.concatenate([e[:-400],(m.d*.3+reverb(m.w,1.3))[:int(2.3*SR)]*np.linspace(1,0,int(2.3*SR))[:,None]]),.5,True)
# ---- wildlife: one-shots the engine scatters about
def chirps(d,L,fs=1.,rough=0.): 
    y=np.zeros(int(d*SR))
    for q,ln,f0,f1,g in L: s=T_(ln); f=np.interp(s,[0,ln*.5,ln],[f0,(f0+f1)/2*(1.04),f1])*fs; y+=mixd(d,[(q,(swp(s,f)+.12*swp(s,2*f))*np.sin(np.pi*s/ln)**.8*g*(1+rough*nz(ln,None,60 if 0 else 200)))])
    return y
def bird(s): 
    r=np.random.RandomState(s); L=[]; q=.02; b=r.uniform(2300,3600)
    for _ in range(r.randint(4,8)): k=r.randint(4); f=b*2**(r.choice([0,2,4,7,-3])/12); ln=(.07,.13,.2,.045)[k]; L+= [(q+i*.055,.045,f*1.2,f*.95,.8) for i in range(r.randint(3,7))] if k==3 else [(q,ln,f*r.uniform(.8,1.1),f*r.uniform(.9,1.25),1)]; q+=ln+r.uniform(.04,.13)+(.2 if k==3 else 0)
    return chirps(q+.2,L)
for i in range(6): S(f'bird{i}',verb(bird(i+40),.45,.9,.9),.35)
def gull(s): 
    r=np.random.RandomState(s); L=[]; q=.02
    for i in range(r.randint(2,6)): ln=.34-.03*i; t=T_(ln); f=np.interp(t,[0,ln*.25,ln],[900,1250,820])*(1+.03*r.randn()); L.append((q,np.tanh(2.5*(swp(t,f)+.7*swp(t,2*f)+.45*swp(t,3*f)+.2*nz(ln,800,4000,1,r)))*np.sin(np.pi*t/ln)**.6)); q+=ln+.07
    return lp(mixd(q+.1,L),4200)
for i in range(3): S(f'gull{i}',verb(gull(i+3),.6,1.1,1.2),.35)
def crow(s): r=np.random.RandomState(s); L=[]; q=.02
def crow(s):
    r=np.random.RandomState(s); L=[]; q=.02
    for i in range(r.randint(2,4)): ln=.30; t=T_(ln); f=np.interp(t,[0,.08,ln],[520,560,470])*(1+.02*r.randn()); src=np.sign(swp(t,f))*(.5+.5*np.abs(nz(ln,None,300,1,r))*6); L.append((q,(res(src,1300,4)+.8*res(src,2300,5)+.3*nz(ln,900,4000,1,r))*np.sin(np.pi*t/ln)**.5)); q+=ln+.16
    return mixd(q+.1,L)
for i in range(3): S(f'crow{i}',verb(crow(i+9),.5,1.,1.),.4)
def hoot(L): 
    y=np.zeros(int(3.2*SR))
    for q,ln,g in L: t=T_(ln); y+=mixd(3.2,[(q,(swp(t,np.interp(t,[0,ln*.3,ln],[350,375,350]))+.1*nz(ln,300,500,1))*np.sin(np.pi*t/ln)**.7*g)])
    return y
S('owl',verb(hoot(((.02,.5,1),(1.0,.14,.6),(1.22,.8,1))),.8,1.4,1.5),.4,True); t=T_(1.4); S('cricket',np.sin(2*np.pi*4350*t)*np.clip(np.sin(2*np.pi*31*t),0,1)**1.5*(np.sin(2*np.pi*2.2*t+.5)>.1)*np.minimum(1,t/.02)*np.minimum(1,(1.4-t)/.02),.22)
def frog(s): r=np.random.RandomState(s); d=.5; t=T_(d); im=np.diff(np.floor(t*(58+20*r.rand())),prepend=0); return (res(im,520*r.uniform(.8,1.3),10)+.7*res(im,1250*r.uniform(.85,1.2),12))*np.sin(np.pi*t/d)
for i in range(3): S(f'frog{i}',verb(frog(i),.4,.9,.8),.35)
def drip(s): r=np.random.RandomState(s); t=T_(.5); f=r.uniform(700,1500); return np.sin(2*np.pi*f*t*(1+1.6*t))*np.exp(-t/.03)*np.minimum(1,t/.002)
for i in range(3): S(f'drip{i}',verb(drip(i),1.2,1.1,1.6),.35)
S('ui',res(nz(.12)*np.exp(-T_(.12)/.004),1500,9)+.4*res(nz(.12)*np.exp(-T_(.12)/.004),700,9),.25)
for n,(x,st) in O.items():
    x=x if x.ndim==2 else x[:,None]; x=x if st else x.mean(1,keepdims=True); e=np.abs(x).max(1); q=np.nonzero(e>.002)[0]; x=x[:min(len(x),q[-1]+int(.02*SR))]; f=min(len(x)//4,int(.05*SR)); x[-f:]*=np.linspace(1,0,f)[:,None]; assert np.isfinite(x).all(),n; sf.write(W+n+'.wav',x,SR,subtype='PCM_16')
print(len(O),sum(len(x[0]) for x in O.values())/SR,'s')
