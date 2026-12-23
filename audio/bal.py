# Balance: loudness of each voice in each cue, relative to the whole, while it is sounding
import sys, numpy as np, inspect, synth
from synth import *; from collections import defaultdict
from multiprocessing import Pool
import score
def one(c):
    acc=defaultdict(lambda:None); oa=Mix.add
    def add(s,y,t,g=1.,pan=0.,send=.3):
        fr=sys._getframe(1); lab=fr.f_code.co_name; lab=fr.f_locals.get('inst',lab) if lab=='note' else (lab+'_'+str(fr.f_locals.get('vow','')) if lab in('hum','choir') else fr.f_locals.get('path',lab)); 
        k=kw((y if y.ndim==1 else y.mean(1))*g)**2; b=int(.5*SR); m=len(k)//b+1; k=np.pad(k,(0,m*b-len(k))).reshape(m,b).sum(1); i=int(t*2); a=acc[lab]; 
        if a is None: a=acc[lab]=np.zeros(s.n//b+40)
        e=min(len(a),i+m); a[max(i,0):e]+=k[:max(0,e-max(i,0))]; oa(s,y,t,g,pan,send)
    Mix.add=add; score.CUES[c](); tot=sum(acc.values())+1e-12; o=[]
    for l,a in acc.items(): on=a>a.max()*.02; o.append((10*np.log10(a[on].sum()/tot[on].sum()),l,on.mean()))
    return c.ljust(9)+' '.join(f"{l.split('/')[-1]}:{d:.0f}({p*100:.0f}%)" for d,l,p in sorted(o,reverse=True))
if __name__=='__main__':
    N=sys.argv[1:] or list(score.CUES)
    with Pool(4) as p:
        for r in p.imap_unordered(one,N,1): print(r)
