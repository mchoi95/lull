# A small offline orchestra: sampler, humming voice, choir, bells, hall.
import numpy as np, pickle, re, numba as nb
from scipy.signal import fftconvolve, butter, sosfilt, lfilter
from bank import OUT, SR, kw
B={}
def bank(n):
    if n not in B: B[n]=pickle.load(open(OUT+n+'.pkl','rb'))
    return B[n]
NN=dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)
def mid(s): m=re.match(r'([A-G])([#b]?)(-?\d)$',s); return NN[m[1]]+(m[2]=='#')-(m[2]=='b')+12*(int(m[3])+1)
def N(x): return mid(x) if isinstance(x,str) else x
def line(s): # "A4:2 B4:1 r:1" -> [(midi|None,beats)]
    o=[]
    for w in s.replace('|',' ').split(): a,b=w.split(':'); o.append((None if a=='r' else mid(a),float(b)))
    return o
@nb.njit(cache=True)
def rs(x,ratio,n):
    y=np.zeros((n,2),np.float32); L=len(x)
    for i in range(n):
        p=i*ratio; k=int(p); f=p-k
        if k+2>=L: break
        for c in range(2):
            a=x[k-1,c] if k>0 else x[0,c]; b=x[k,c]; d=x[k+1,c]; e=x[k+2,c]
            y[i,c]=b+.5*f*(d-a+f*(2*a-5*b+4*d-e+f*(3*(b-d)+e-a)))
    return y
LV=dict(horn=-24,bone=-25,tuba=-26,celli=-25,cpizz=-24,bass=-26,bpizz=-24,svln=-24,violas=-27,vapizz=-25,vlns=-27,vtrem=-30,vpizz=-26,clar=-24,flute=-24,oboe=-25,trec=-23,brec=-24,arec=-24,srec=-26,organ=-29,organL=-28,pedal=-29,rorg=-28,harp=-23,psal=-26,psalb=-29,glass=-31,glock=-29,chime=-26,tub=-28)
PER={'cpizz','bpizz','vapizz','vpizz','harp','psal','glock','chime','tub'}
class Mix:
    def __init__(s,dur,seed=1): s.n=int(dur*SR); s.d=np.zeros((s.n,2),np.float32); s.w=np.zeros((s.n,2),np.float32); s.r=np.random.RandomState(seed)
    def add(s,y,t,g=1.,pan=0.,send=.3):
        i=int(t*SR); 
        if i<0: y=y[-i:]; i=0
        m=min(len(y),s.n-i)
        if m<=0: return
        l=np.cos((pan+1)*np.pi/4)*1.414; r=np.sin((pan+1)*np.pi/4)*1.414; y=y[:m]
        if y.ndim==1: z=np.stack([y*l,y*r],1)
        else: md=y.mean(1); sd=(y[:,0]-y[:,1])*.5*.7; z=np.stack([md*l+sd,md*r-sd],1)
        s.d[i:i+m]+=z*g*(1-send*.45); s.w[i:i+m]+=z*g*send
    def note(s,inst,t,m,dur,vel=.6,pan=0.,send=.3,a=None,r=None,hum=True,db=0.):
        if m is None: return
        m=N(m); bk=bank(inst); per=inst in PER; 
        if hum: t+=s.r.randn()*(.007 if per else .012); vel*=1+s.r.randn()*.05
        best=min(bk,key=lambda q:abs(q[0]-m)+ (0 if q[0]>=m-.5 else .4)); near=[q for q in bk if abs(q[0]-best[0])<.7]; vs=sorted({q[1] for q in near}); vl=vs[min(len(vs)-1,int(np.clip(vel,0,.999)*len(vs)))]; q=min((q for q in near if q[1]==vl),key=lambda q:abs(q[0]-m)); ratio=2**((m-q[0])/12); x=q[2]
        if per: a=.001 if a is None else a; r=.5 if r is None else r; L=dur+r if inst in('harp','psal','chime','glock','tub') else 3.; full=inst in('chime','glock','tub'); L=8 if full else max(L,.6)
        else: a=.09 if a is None else a; r=.35 if r is None else r; L=dur+r
        n=int(L*SR); av=int(len(x)/ratio)-(0 if per else int(.35*SR))
        if inst in('cpizz','bpizz','vapizz','vpizz'): q_=np.abs(x[:int(.2*SR)]).max(1); t-=min(.09,max(0,np.argmax(q_>.35*q_.max())/SR/ratio-.006))
        y=rs(x,ratio,min(n,av))
        if not per and n>av: # bow change: overlap a later stretch of the same note
            st=int(1.2*SR); xf=int(.7*SR); seg=rs(x[int(st*ratio):],ratio,av-st); 
            while len(y)<n: 
                w=np.linspace(0,1,xf)[:,None]**.5; k=len(y); y2=np.zeros((min(n,k-xf+len(seg)),2),np.float32); y2[:k]=y; y2[k-xf:k]*=w[::-1]; sg=seg[:len(y2)-(k-xf)].copy(); sg[:xf]*=w[:len(sg)]; y2[k-xf:]+=sg; y=y2
        n=len(y); e=np.ones(n,np.float32); ia=min(n,max(8,int(a*SR))); e[:ia]=np.sin(np.linspace(0,np.pi/2,ia))**2
        if not(per and inst in('chime','glock','tub')): o=int(dur*SR); 
        else: o=n-int(.5*SR)
        if o<n: k=np.arange(n-max(o,0))/SR; e[max(o,0):]*=np.exp(-k/(max(r,.02)*.33)) if per else np.cos(np.clip(k/r,0,1)*np.pi/2)**2
        if per and n>=av-2: k=min(n,int(.04*SR)); e[-k:]*=np.linspace(1,0,k)
        g=10**((LV[inst]+db)/20)/q[3]*(vel/.6)**1.5*.9; s.add(y*e[:,None],t,g,pan,send)
    def play(s,inst,t,ln,bpm,vel=.6,leg=1.03,tr=0,ph=None,**k):
        b=60/bpm; T=t; tot=sum(d for _,d in ln); acc=0
        for m,d in ln:
            v=vel*(1+.16*np.sin(np.pi*min(1,acc/tot)))*(1.05 if acc%3==0 else .97)
            if m is not None: s.note(inst,T,m+tr,d*b*leg,v,**k)
            T+=d*b; acc+=d
        return T
    def chord(s,inst,t,ms,dur,vel=.5,spread=.5,roll=0.,**k):
        for i,m in enumerate(ms): s.note(inst,t+i*roll,m,dur-i*roll*.0,vel,pan=(i/(max(1,len(ms)-1))-.5)*2*spread,**k)
    def out(s,lufs=-20,hall=1.,wet=1.,fade=2.5,peak=.9):
        y=s.d+reverb(s.w,hall)*wet; y=y-y.mean(0); y=sosfilt(butter(2,28,'hp',fs=SR,output='sos'),y,axis=0)
        k=kw(y.mean(1)); blk=int(.4*SR); p=np.array([(k[i:i+blk]**2).mean() for i in range(0,max(1,len(k)-blk),blk//2)]); p=p[p>1e-7]; p=p[p>p.mean()*.1] if len(p) else np.array([1e-4]); L=-.691+10*np.log10(p.mean()*2); y=y*10**((lufs-L)/20)
        # look-ahead limiter
        from scipy.ndimage import maximum_filter1d, uniform_filter1d
        e=np.abs(y).max(1); g=np.minimum(1,peak/np.maximum(maximum_filter1d(e,int(.006*SR)),1e-6)); g=uniform_filter1d(g,int(.006*SR)); y=y*g[:,None]; f=int(fade*SR); 
        if f: y[-f:]*=np.cos(np.linspace(0,np.pi/2,f))[:,None]**2
        return np.clip(y,-.98,.98).astype(np.float32)
_ir={}
def reverb(x,hall=1.):
    if hall not in _ir:
        rs_=np.random.RandomState(7); T=3.1*hall; n=int(T*1.25*SR); t=np.arange(n)/SR; ir=np.zeros((n,2))
        for lo,hi,rt,g in ((60,250,1.05,.9),(250,1200,1.0,1.),(1200,4000,.78,.8),(4000,11000,.45,.5)):
            z=rs_.randn(n,2); sos=butter(2,[lo,hi],'bp',fs=SR,output='sos'); ir+=sosfilt(sos,z,axis=0)*np.exp(-6.9*t/(T*rt))[:,None]*g
        ir*=(1-np.exp(-t/.018))[:,None]; er=np.zeros((n,2))
        for k in range(14): d=int((.011+.0075*k+rs_.rand()*.006)*SR); er[d,k%2]+=.55*.86**k*(1 if rs_.rand()>.5 else -1); er[d+int(.0004*SR),1-k%2]+=.35*.86**k
        er=sosfilt(butter(1,5000,'lp',fs=SR,output='sos'),er,axis=0); ir=ir/np.sqrt((ir**2).sum(0))*1.0+er*.34; ir=np.concatenate([np.zeros((int(.022*SR),2)),ir]); _ir[hall]=ir
    ir=_ir[hall]; return np.stack([fftconvolve(x[:,c],ir[:,c])[:len(x)] for c in (0,1)],1).astype(np.float32)
FM=dict(mm=((260,60,1.),(1050,120,.10),(2300,200,.05),(3100,300,.02)),oo=((330,70,1.),(780,90,.32),(2500,200,.05),(3300,260,.035)),ah=((720,110,1.),(1180,120,.62),(2750,180,.16),(3500,250,.09)))
def voice(notes,vow='mm',seed=1,vib=.30,rate=5.2,fs=1.,det=0.,breath=.02,port=.085,bpm=60,leg=True,att=.12):
    r=np.random.RandomState(seed); b=60/bpm; tot=sum(d for _,d in notes)*b+1.2; n=int(tot*SR); t=np.arange(n)/SR; p=np.zeros(n); e=np.zeros(n); T=0; last=None
    for m,d in notes:
        i,j=int(T*SR),int((T+d*b)*SR)
        if m is not None:
            p[i:]=m; k=np.arange(j-i)/SR; D=d*b; en=np.minimum(1,(k/att))**.8*np.minimum(1,np.maximum(0,(D-k)/.16+.55)); en*=.86+.14*np.sin(np.pi*np.clip(k/D,0,1)); e[i:j]=en
        elif last is None: p[i:]=notes[1][0] if len(notes)>1 and notes[1][0] else 60
        last=m; T+=d*b
    first=next(m for m,_ in notes if m); p[p==0]=first; a=1-np.exp(-1/(port*.5*SR)); p=lfilter([a],[1,-(1-a)],p-p[0])+p[0]; p=lfilter([a],[1,-(1-a)],p-p[0])+p[0]; e=lfilter([.0009],[1,-.9991],e)
    dr=lfilter([1e-4],[1,-.9999],r.randn(n)); dr=dr/(np.abs(dr).max()+1e-9)*.10; vd=vib*np.clip(lfilter([5e-5],[1,-.99995],(e>.5)*1.)*1.1,0,1); ph=np.cumsum(rate*(1+.06*np.sin(t*.7+seed)))/SR*2*np.pi; f=440*2**((p+dr+det+vd*np.sin(ph)*.6-69)/12); P=np.cumsum(f)/SR*2*np.pi; y=np.zeros(n)
    for h in range(1,26):
        fh=f*h; 
        if fh.min()>7500: break
        A=np.zeros(n)
        for c,bw,g in FM[vow]: c=c*fs; A+=g/(1+((fh-c)/(bw*1.6+c*.05))**2)
        A+=.012 if vow!='mm' else .004; y+=A/h**.55*np.sin(P*h+h*1.3)*(1+.10*np.sin(ph*1.0+h))*(fh<9000)
    nz=sosfilt(butter(2,[500,3800],'bp',fs=SR,output='sos'),r.randn(n)); y=y*e+nz*breath*e*e; return (y/(np.sqrt((y**2).mean())+1e-9)*.1).astype(np.float32)
def choir(mx,t,ms,dur,vow='oo',vel=.5,n=3,send=.7,att=1.2,seed=0,db=0.):
    for i,m in enumerate(ms):
        for v in range(n):
            s=seed*97+i*11+v; r=np.random.RandomState(s+5); y=voice([(N(m),dur-r.rand()*.2)],vow,s,vib=.22+.12*r.rand(),rate=4.7+r.rand()*1.1,fs=.94+.14*r.rand(),det=(r.rand()-.5)*.22,breath=.03,att=att*(.8+.5*r.rand())); k=len(y); f=int(min(1.4,dur*.4)*SR); e=np.ones(k); q=int(dur*SR); e[max(0,q-f):q]=np.cos(np.linspace(0,np.pi/2,q-max(0,q-f)))**2; e[q:]=0; mx.add(y*e,t+r.rand()*.09,10**((-24+db-10*np.log10(len(ms)*n))/20)/.1*(vel/.5)**1.4,(r.rand()-.5)*1.5,send)
def hum(mx,t,ln,bpm=60,vel=.6,tr=0,vow='mm',send=.6,pan=0.,seed=3,db=0.): # her
    y=voice([(None if m is None else m+tr,d) for m,d in ln],vow,seed,vib=.36,rate=5.0,fs=1.04,bpm=bpm); y2=voice([(None if m is None else m+tr,d) for m,d in ln],vow,seed+1,vib=.30,rate=5.3,fs=1.0,det=.05,bpm=bpm); g=10**((-22+db)/20)/.1*(vel/.6)**1.4; mx.add(y,t,g*.8,pan-.06,send); mx.add(y2,t+.012,g*.42,pan+.12,send)
def bell(f,T=9.,bright=1.,seed=2,warm=1.): # true-harmonic minor-third bell: hum, prime, tierce, quint, nominal, and the rest
    r=np.random.RandomState(seed); n=int(T*SR); t=np.arange(n)/SR; y=np.zeros((n,2)); q=f/220.
    for k,g,d in ((.5,.62*warm,1.),(1.,.80,.62),(1.19,.72,.50),(1.5,.28,.34),(2.0,1.,.36),(2.51,.30,.20),(2.66,.26,.18),(3.01,.48,.17),(4.02,.40,.11),(4.6,.13,.08),(5.12,.22,.075),(6.2,.16,.055),(7.3,.12,.042),(8.6,.09,.033),(10.1,.06,.025)):
        for c in (0,1):
            for s in (-1,1): w=k*f*(1+s*(.00055+.0005*r.rand())*(1.4 if k<2 else .8)); 
            y[:,c]+=g*bright**(k/4)*(np.sin(2*np.pi*k*f*(1-.00042*(1+c*.3))*t+r.rand()*6)+.75*np.sin(2*np.pi*k*f*(1+.00055*(1+c*.2))*t+r.rand()*6))*np.exp(-t*6.9/(T*d*1.55))*(1-np.exp(-t/(.0016+.0025/k)))
    nz=sosfilt(butter(2,[900,5200],'bp',fs=SR,output='sos'),r.randn(n))*np.exp(-t/.018)*.5*bright; th=np.sin(2*np.pi*f*.72*t)*np.exp(-t/.05)*.4; y+=nz[:,None]+th[:,None]; y*=np.minimum(1,(T-t)/1.)[:,None]; return (y/np.abs(y).max()*.7).astype(np.float32)
def perc(mx,path,t,g=1.,rate=1.,pan=0.,send=.35,mxl=9):
    from bank import V,C,load
    key=(path,'p')
    if key not in B: import glob; f=sorted(glob.glob((V if path[0]=='V' else C)+path[2:]+'*.wav')); B[key]=load(f[0],mxl)
    x=B[key]; y=rs(x,rate,int(len(x)/rate)); mx.add(y/np.abs(y).max()*.5,t,g,pan,send)
