# Builds a tuned, trimmed sampler bank from the two CC0 libraries (VSCO 2 CE, VCSL).
import numpy as np, soundfile as sf, re, os, sys, glob, pickle
from scipy.signal import resample_poly
S='/tmp/claude-0/s/867301911034/scratchpad/samples/'; OUT='/tmp/claude-0/s/867301911034/scratchpad/bank/'; SR=44100
V=S+'VSCO-2-CE/'; C=S+'VCSL/'; AE=C+'Aerophones/Edge-blown Aerophones/'; ID=C+'Idiophones/'
I={'horn':V+'Brass/F Horn/sus/*','bone':V+'Brass/Tenor Trombone/sus/*','tuba':V+'Brass/Tuba/sus/*','celli':V+'Strings/Cello Section/susvib/*','cpizz':V+'Strings/Cello Section/pizzT/*','bass':V+'Strings/Solo Contrabass/SusVib/*','bpizz':V+'Strings/Solo Contrabass/Pizz/*','svln':V+'Strings/Solo Violin/Arco Vib/*','violas':V+'Strings/Viola Section/susvib/*','vapizz':V+'Strings/Viola Section/pizz/*','vlns':V+'Strings/Violin Section/susVib/*','vtrem':V+'Strings/Violin Section/Trem/*','vpizz':V+'Strings/Violin Section/Pizz/*','clar':V+'Woodwinds/Clarinet/susLong/*','flute':V+'Woodwinds/Flute/susvib/*','oboe':V+'Woodwinds/Oboe/Vib/*',
 'trec':AE+'Baroque Tenor Recorder/SusVib/*','brec':AE+'Baroque Bass Recorder/SusVib/*','arec':AE+'Baroque Alto Recorder/SusVib/*','srec':AE+'Baroque Soprano Recorder/Sustain/*','organ':AE+'Pipe Organ/Quiet/*','organL':AE+'Pipe Organ/Loud/*','pedal':AE+'Pipe Organ/Quiet Pedal/*','rorg':AE+"Renaissance Organ/8'/*",'harp':C+'Chordophones/Composite Chordophones/Folk Harp/*','psal':C+'Chordophones/Zithers/Psaltery, Bowed and Plucked/Pluck/*','psalb':C+'Chordophones/Zithers/Psaltery, Bowed and Plucked/LongBow/*','glass':ID+'Friction Idiophones/Wine Glasses/Sustains/Slow/*','glock':ID+'Struck Idiophones/Glockenspiel/*','chime':ID+'Struck Idiophones/Hand Chimes/*','tub':ID+'Struck Idiophones/Tubular Bells 1/*'}
PC=dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11); STR={'harp','psal','glock','chime','tub','cpizz','bpizz','vapizz','vpizz'}
from scipy.signal import lfilter
def kw(m): # K-weighting, so that levels are set by how loud a thing sounds
    m=lfilter([1.53512485958697,-2.69169618940638,1.19839281085285],[1,-1.69065929318241,.73248077421585],m); return lfilter([1,-2,1],[1,-1.99004745483398,.99007225036621],m)
def load(f,mx=11):
    x,sr=sf.read(f,always_2d=True,dtype='float32'); x=x[:,:2] if x.shape[1]>1 else np.repeat(x,2,1)
    if sr!=SR: from math import gcd; g=gcd(sr,SR); x=resample_poly(x,SR//g,sr//g,axis=0).astype('float32')
    e=np.abs(x).max(1); pk=e.max()+1e-9; i=np.argmax(e>pk*.02); i=max(0,i-int(.004*SR)); x=x[i:i+int(mx*SR)]; return x
def f0(x,strk):
    m=x.mean(1); a=int((.12 if strk else .5)*SR); m=m[a:a+int(1.2*SR)]; 
    if len(m)<8000: m=x.mean(1)
    m=m-m.mean(); n=1<<17; sp=np.abs(np.fft.rfft(m*np.hanning(len(m)),n)); fr=SR/n
    lo=int(28/fr); hi=int(5000/fr); s2=sp.copy(); best=None
    if strk: k=lo+np.argmax(sp[lo:hi]); return k*fr,sp,fr
    L=np.log1p(sp/sp.max()*300); grid=np.exp(np.arange(np.log(30),np.log(2200),.004)); sc=np.zeros(len(grid))
    for h in range(1,9): ix=np.minimum((grid*h/fr).round().astype(int),len(L)-1); sc+=L[ix]/h**.55
    for h in (.5,1.5): ix=np.minimum((grid*h/fr).round().astype(int),len(L)-1); sc-=.35*L[ix]
    return grid[np.argmax(sc)],sp,fr
def build(name):
    fs=sorted(f for f in glob.glob(glob.escape(os.path.dirname(I[name]))+'/*.wav')); R=[]; D=[]
    for f in fs:
        b=os.path.basename(f)[:-4]; m=re.findall(r'(?:^|_|\d_)([A-G]#?)(-?\d)(?=_|$)',b); 
        if not m: continue
        n=PC[m[0][0][0]]+(1 if '#' in m[0][0] else 0)+12*(int(m[0][1])+1); v=re.search(r'_v(\d)',b); vl=int(v.group(1)) if v else {'pp':1,'p':1,'mp':2,'f':3,'ff':4,'fff':4}.get((re.search(r'_(pp|p|mp|fff|ff|f)(?:_|$)',b) or [0,'mp'])[1],2); 
        if re.search(r'rr[2-9]|_2$|_3$',b) and name in('cpizz','bpizz','vapizz','vpizz'): continue
        x=load(f,8 if name in STR else 11); f_,sp,fr=f0(x,name in('glock','chime')); D.append(69+12*np.log2(f_/440)-n); R.append([n,vl,x,f_,sp,fr])
    o=12*round(float(np.median(D))/12); o=12 if name in('tub','organL') else o; out=[]
    for n,vl,x,f_,sp,fr in R:
        nn=n+o; t=440*2**((nn-69)/12); num=den=0
        for h in ((1,) if name in('glock','chime') else (1,2,3)):
            a=int(t*h*2**(-.7/12)/fr); b=int(t*h*2**(.7/12)/fr)+2; k=a+np.argmax(sp[a:b]); w=sp[k]; num+=w*12*np.log2(k*fr/(t*h)); den+=w
        c=0. if name=='tub' else float(np.clip(num/den,-.6,.6)); y=x[:, :]; r=np.sqrt((kw(y[:int(1.6*SR)].mean(1))[int(.03*SR):]**2).mean())+1e-6; out.append((nn+c,vl,x,r))
    # level the layers: one loudness for the instrument, colour kept
    pickle.dump(out,open(OUT+name+'.pkl','wb')); return f"{name:7s} n={len(out):3d} shift={o:+d} spread={np.std(np.array(D)-o):.2f} cents={np.mean([abs(a[0]-round(a[0])) for a in out])*100:.0f} range={min(a[0] for a in out):.0f}-{max(a[0] for a in out):.0f}"
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True); from multiprocessing import Pool
    with Pool(4) as p:
        for r in p.imap_unordered(build,sorted(I),1): print(r)
