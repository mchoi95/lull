import numpy as np, soundfile as sf, sys, glob
from synth import *
from multiprocessing import Pool
def yin(x,lo=30,hi=2500):
    x=x-x.mean(); W=int(.09*SR); mx=int(SR/lo); a=x[:W]; e2=np.convolve(x[:W+mx]**2,np.ones(W),'valid')[:mx]; c=np.correlate(x[:W+mx],a,'valid')[:mx]; d=e2[0]+e2-2*c; cm=d*np.arange(mx)/np.maximum(np.cumsum(d),1e-9); cm[0]=1; m=int(SR/hi); 
    for i in range(m,mx-1):
        if cm[i]<.12 and cm[i]<=cm[i+1]: break
    else: i=m+np.argmin(cm[m:mx-1])
    y0,y1,y2=cm[i-1],cm[i],cm[i+1]; return SR/(i+.5*(y0-y2)/(y0-2*y1+y2+1e-12))
RG=dict(horn=(38,74),bone=(38,64),tuba=(31,58),celli=(38,74),cpizz=(38,70),bass=(31,55),bpizz=(31,55),svln=(57,90),violas=(50,80),vapizz=(50,80),vlns=(57,84),vtrem=(57,88),vpizz=(57,84),clar=(50,86),flute=(60,92),oboe=(60,84),trec=(60,82),brec=(53,74),arec=(66,86),srec=(72,94),organ=(40,90),organL=(40,84),pedal=(36,60),rorg=(38,86),harp=(38,90),psal=(70,90),glass=(74,88),glock=(80,105),chime=(60,95),tub=(60,78))
def one(i):
    o=[]; 
    for m in range(RG[i][0],RG[i][1]+1,3):
        x=Mix(2.6,1); x.note(i,.05,m,2.2,.55,0,0,hum=False); y=x.d.mean(1); y=y[int(.35*SR):]; f=yin(y); o.append((m,69+12*np.log2(f/440)-m,20*np.log10(np.abs(y).max()+1e-9)))
    bad=[f"{m}:{d:+.1f}" for m,d,l in o if abs(d)>.25]; return f"{i:7s} mean|cents|={np.mean([abs(d)*100 for m,d,l in o if abs(d)<.5]):4.0f} level {min(l for *_,l in o):.0f}..{max(l for *_,l in o):.0f}  off: {' '.join(bad)}"
if __name__=='__main__':
    with Pool(4) as p:
        for r in p.imap_unordered(one,list(RG)): print(r)
    K='D C#C# '; NM='C C# D D# E F F# G G# A A# B'.split()
    for f in sorted(glob.glob('/tmp/claude-0/s/867301911034/scratchpad/wav/*.wav')):
        x,_=sf.read(f); x=x.mean(1); n=1<<14; ch=np.zeros(12); fr=np.fft.rfftfreq(n,1/SR); ok=(fr>90)&(fr<2200); pc=(np.round(69+12*np.log2(np.maximum(fr,1)/440))%12).astype(int); cents=[]
        for i in range(0,len(x)-n,n):
            s=np.abs(np.fft.rfft(x[i:i+n]*np.hanning(n)))**2; ch+=np.bincount(pc[ok],s[ok],12)
        ch/=ch.sum(); print(f.split('/')[-1][:-4].ljust(9),' '.join(f"{NM[j]}{ch[j]*100:.0f}" for j in np.argsort(-ch) if ch[j]>.015))
