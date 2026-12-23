# The trailer's own score (3/4 at 60, so a bar is three seconds and every cut lands on one) and its final mix.
import sys, json, os, numpy as np, soundfile as sf
from synth import *
from score import P, H, oc, pads, arp, B5
from scipy.signal import butter, sosfilt, sosfiltfilt
S='/tmp/claude-0/s/867301911034/scratchpad/'; LEN=110.
def score():
    m=Mix(LEN+2,77); Tm='V/Percussion/Timpani/'; Cy='V/VSCO 1 Percussion/varMetal/Cymbals/susp/'; Bd='V/VSCO 1 Percussion/drums/bass/'; TM={'D':.94,'B':.79,'G':.627,'A':.704,'E':1.055,'F':1.184,'C':.838}
    def tim(t,n,v=.4): perc(m,Tm+'Timpani2_Hit_v4_rr1',t,v,TM[n],0,.4)
    # --- waking. one flute, one drone, one harp
    m.note('bass',.5,'D2',13,.4,a=3,r=2); m.note('glass',1.0,'A5',8,.42,-.4,.9,a=2,r=3); m.note('glass',6.6,'E6',7,.38,.4,.9,a=2,r=3)
    for t,ns in ((3,'D3 A3 D4 E4 A4'),(6,'B2 F#3 B3 D4 F#4'),(9,'G2 D3 B3 D4 A4')):
        for j,n in enumerate(ns.split()): m.note('harp',t+j*.3,n,5,.46+.03*j,-.3+.12*j,.45)
    m.play('trec',4.0,line("A4:2 B4:1 A4:2 F#4:1 E4:3"),60,.55,send=.55,pan=.1); m.chord('violas',6,['F#3' if 0 else 'A3','D4'],3.2,.3,a=1.5,r=1.5,send=.6); m.chord('violas',9,['B3','D4'],3.8,.32,a=1,r=1.2,send=.6); m.note('celli',9,'G2',3.8,.38,-.2,.5,a=1.2,r=1); m.note('vlns',9.2,'A4',3.6,.3,.3,.6,a=1.5,r=1.2)
    # --- a village dance with nobody in it. it stops in the middle of a bar
    b=.5; mel=line("D5:1 E5:1 F#5:1 E5:2 D5:1 B4:1 D5:1 B4:1 A4:3 B4:1 D5:1 E5:1"); m.play('psal',13,mel,120,.5,send=.5,pan=.2,tr=12)
    for i,c in enumerate((['D3','A3','F#4'],['G2','B3','G4'],['D3','A3','F#4'],['A2','C#4','E4'],['G2','B3','G4'])):
        T=13+i*1.5; m.note('bpizz',T,c[0],.6,.42,0,.3); [m.note('harp',T+q*b,n,1,.36-.03*q,-.25,.4) for q in (1,2) for n in c[1:]]
    # --- night. the same dance, remembered
    m.note('bass',21,'E2',6.5,.42,a=1.5,r=1.6); m.chord('vtrem',21,['B5','F#6'],5.6,.2,a=1.5,r=1.5,send=.8); m.note('glass',21.9,'D6',5,.5,0,.9,a=.5,r=2)
    m.play('chime',22.0,line("D5:1 E5:1 F#5:1 E5:2 D5:1 B4:2"),104,.36,send=.9,pan=-.3); m.play('chime',22.35,line("D5:1 E5:1 F#5:1 E5:2 D5:1"),104,.18,send=1.,pan=.5); choir(m,22,['E4','B4','F#5'],4.6,'oo',.34,seed=101,att=1.)
    m.note('celli',26.2,'D2' if 0 else 'C2',2.8,.36,0,.6,a=1.2,r=.9); m.note('glass',26.4,'F#5',2.6,.3,.3,.9,a=1,r=1)
    # --- 30 the bell, 33 the colour
    perc(m,Bd+'bdrum_ff_1',30,.55,.8,0,.5); perc(m,Tm+'Rolls/Timpani2_Roll_v3',31.2,.26,.94,0,.4,2)
    m.note('bass',30.4,'D2',5.8,.5,a=1.5,r=.6); m.chord('violas',30.6,['A3','D4'],5.6,.4,a=2,r=.8,send=.5); m.chord('vlns',31.4,['F#4','A4'],4.8,.4,a=2,r=.8,send=.6)
    perc(m,Cy+'susp_hit_softmall_mp',33,.3,.85,0,.6)
    for j,n in enumerate((50,54,57,62,64,66,69,74,76,78,81,86,88,90)): m.note('harp',32.1+j*.066,n,3.5,.38+.015*j,-.6+.09*j,.5)
    m.note('bass',33,'G2',3.1,.55,a=.2,r=.7); m.note('celli',33,'D3',3.1,.5,-.3,.5,a=.3,r=.7); m.chord('violas',33,['B3','D4'],3.1,.5,a=.3,r=.7); m.chord('vlns',33,['A4','D5'],3.1,.5,a=.3,r=.7,send=.6); choir(m,33,['D4','A4','E5'],3.2,'ah',.42,seed=102,att=.6)
    # --- her tune, walking, then running
    def ost(t,k,v,n=6,hi=True):
        for i,c in enumerate(H[k]):
            for j in range(n):
                T=t+i*3+j*3/n; m.note('cpizz',T,N(c[0])+12 if j%2 or N(c[0])<36 else c[0],.5,v*(1.1 if j==0 else .85),-.3,.35); m.note('vapizz',T,c[1+j%3],.4,v*.8,.3,.35)
                if hi: m.note('vpizz',T+1.5/n,N(c[1+(j+1)%3])+12,.4,v*.6,.45,.4)
    t=36; ost(t,1,.45,6); pads(m,t,1,60,.46); arp(m,t,1,60,vel=.5,pat=(0,1,2,3,1,2,3,2,1,3,2,1)); m.play('flute',t,[(n+12,d) for n,d in P[1]],60,.6,send=.45,pan=.2); m.play('svln',t,P[1],60,.6,send=.5,pan=-.2); m.play('horn',t+6,line("F#3:1 D3:1 A3:3 B3:1"),60,.5,send=.6,pan=-.4)
    for i,n in enumerate('DBGA'): tim(t+3*i,n,.2+.05*i)
    perc(m,Tm+'Rolls/Timpani2_Roll_v5',46.6,.42,.704*1.0,0,.4,1.6); perc(m,Cy+'susp_hit_softmall_mf' if os.path.exists(S+'x') else Cy+'susp_hit_softmall_mp',45,.2,.95,.2,.6)
    # --- 48 the leap: everything
    t=48; perc(m,Cy+'susp_hit_softmall_ff',t,.42,.85,0,.6); perc(m,Bd+'bdrum_fff_1',t,.55,.8,0,.45); pads(m,t,4,60,.72); pads(m,t,4,60,.46,('celli','horn','vlns'),bass='tuba'); ost(t,4,.55,12,False)
    m.play('vlns',t,[(n+12,d) for n,d in P[4]],60,.82,send=.45,pan=-.3,a=.1,r=.4,db=3); m.play('vlns',t,P[4],60,.8,send=.45,pan=-.2,a=.1,r=.4,db=2); m.play('horn',t,[(n if n<72 else n-12,d) for n,d in P[4]],60,.8,send=.5,pan=.2,db=1); m.play('flute',t,[(n+12,d) for n,d in P[4]],60,.75,send=.5,pan=.3); m.play('glock',t,[(n+24,d) for n,d in P[4]],60,.3,send=.5,pan=.4); arp(m,t,4,60,vel=.55,pat=(0,1,2,3,1,2,3,2,1,3,2,1)); arp(m,t,4,60,vel=.35,pat=(1,2,3,1,2,3),up=1)
    for i,c in enumerate(H[4]): choir(m,t+i*3,oc(c[1:],0)+[N(c[3])+12],3.15,'ah',.52,seed=110+i,att=.3,n=4,db=2); tim(t+i*3,c[0][0],.38); tim(t+i*3+2,c[0][0],.2)
    # --- 60 quiet again: a light in a marsh, a stair round a finger
    hum(m,60,line("A4:2 B4:1 A4:1 F#4:1 E4:1"),60,.62,send=.75); arp(m,60,5,60,vel=.42) if 0 else None
    for i,c in enumerate((['D3','A3','D4','F#4'],['B2','F#3','B3','D4'])):
        for j in range(6): m.note('harp',60+i*3+j*.5,c[(0,1,2,3,2,1)[j]],3,.42,-.25+.1*j,.45)
        m.note('celli',60+i*3,N(c[0])-12 if i==0 else c[0],3.2,.4,-.2,.5,a=.5,r=.9); m.chord('violas',60+i*3,['A3','D4'] if i==0 else ['B3','D4'],3.2,.34,a=.6,r=.9,send=.6)
    m.note('glass',60,'A5',6,.42,.4,.9,a=1.2,r=2)
    # --- 66, 69, 72: three bells, and what comes to them
    m.note('bass',66,'D2',12,.62,a=.4,r=.2); m.note('celli',66,'D2',12,.5,-.2,.5,a=1,r=.2); m.chord('violas',66,['A3','Eb4'],12,.4,a=2.5,r=.2,send=.5); m.chord('vtrem',69,['D5','Eb5','A5'],9,.42,a=2.5,r=.2,send=.6); m.chord('vtrem',72,['G#5','D6'],6,.42,a=2.5,r=.2,send=.6); m.note('tuba',69,'D2',3.6,.5,a=1,r=.4,send=.5); m.note('tuba',72,'D2',6,.62,a=.6,r=.2,send=.5); m.chord('bone',72,['D3','A3'],6,.6,a=1.4,r=.2,send=.5); m.chord('horn',74,['Eb4','D4' if 0 else 'A3'],4,.62,a=1.6,r=.2,send=.5)
    choir(m,69,['D3','A3','Eb4'],9.2,'oo',.45,seed=120,att=2.); choir(m,72,['D4','A4','Eb5'],6.4,'ah',.62,seed=121,att=2.6,n=4,db=2)
    for t,g in ((66,.42),(69,.5),(72,.62),(75,.4),(76.5,.45),(77.25,.5)): perc(m,Bd+'bdrum_ff_1',t,g,.72,0,.5)
    perc(m,'V/VSCO 1 Percussion/varMetal/Gong/gong_hit_ff',72,.42,.62,0,.6); perc(m,Tm+'Rolls/Timpani2_Roll_v5',74.6,.55,.94,0,.4,3.6)
    return m
def under():  # everything below the lid, kept apart so that 78 can be cut dead
    m=Mix(LEN+2,78)
    m.note('pedal',79.8,'D2',13.1,.5,0,.5,a=2,r=.3); choir(m,80,['D3','A3','Eb4'],7.2,'oo',.42,seed=130,att=2.2); m.chord('vtrem',84,['D5','A5','Eb6'],3.0,.45,a=1.6,r=.15,send=.6); m.note('celli',80,'D2',6.8,.4,0,.5,a=2,r=.4)
    for i in range(12): m.note('vapizz',84+i*.25,50+i*2 if 0 else (74-i*2),.4,.3+.02*i,(-1)**i*.5,.5)
    choir(m,87,['D3','A3','E4'],6.2,'oo',.5,seed=131,att=.8); choir(m,88,['E5'],5,'mm',.3,seed=132,att=1.2); m.play('chime',88.4,line("A4:1.5 B4:.75 A4:2"),60,.38,send=.95,pan=.3); m.note('glass',87.3,'A5',5.6,.4,-.3,.9,a=1,r=.5)
    # --- the name of the place. it does not finish
    B=96.; arp(m,B,1,64,vel=.42); hum(m,B,line("A4:2 B4:1 A4:2 F#4:1 E4:1 F#4:1 D4:1 E4:4"),64,.66,send=.65); m.note('bass',B,'D2',6,.42,a=.6,r=1.5); m.note('bass',B+5.6,'G2',3,.4,a=.6,r=1.2); m.note('bass',B+8.4,'A2',4.5,.4,a=.6,r=2.5); m.chord('violas',B+2.8,['B3','D4'],3,.32,a=1.2,r=1.5,send=.6); m.chord('violas',B+5.6,['B3','G4'],3,.34,a=1,r=1.5,send=.6); m.chord('violas',B+8.4,['A3','E4'],4.6,.34,a=1,r=3,send=.6); m.chord('vlns',B+5.6,['D5'],3,.3,a=1.4,r=1.4,send=.7); m.chord('vlns',B+8.4,['A4','E5'],4.6,.3,a=1.4,r=3,send=.7); m.note('glass',B,'D6',6,.4,.4,.9,a=1,r=3); m.note('glass',B+8.4,'E6',5,.36,-.4,.9,a=1.5,r=3)
    return m
def raw(m,hall): 
    y=m.d+reverb(m.w,hall); y=sosfilt(butter(2,28,'hp',fs=SR,output='sos'),y,axis=0); return y
def lufs(y):
    k=kw(y.mean(1)); b=int(.4*SR); p=np.array([(k[i:i+b]**2).mean() for i in range(0,len(k)-b,b//2)]); p=p[p>1e-7]; p=p[p>p.mean()*.1]; return -.691+10*np.log10(p.mean()*2)
def ramp(pts,n): t=np.arange(n)/SR; return np.interp(t,[a for a,_ in pts],[b for _,b in pts])
_c={}
def wav(d,n):
    if (d,n) not in _c: x,sr=sf.read(S+d+'/'+n+'.wav',always_2d=True); assert sr==SR,(n,sr); _c[d,n]=np.repeat(x,2,1) if x.shape[1]==1 else x
    return _c[d,n].astype(np.float32)
def mix():
    n=int(LEN*SR); mus=np.load(S+'tr/score.npy')[:n]; fx=np.zeros((n,2),np.float32); wet=np.zeros((n,2),np.float32); amb=np.zeros((n,2),np.float32); log=[]
    def hit(t,name,g=1.,p=0.,lp=None,r=1.,w=.05,cut=None):
        x=wav('sfx',name); x=rs(x,r,int(len(x)/r)) if abs(r-1)>.001 else x
        if lp and lp<15500: x=sosfilt(butter(1,lp,'lp',fs=SR,output='sos'),x,axis=0)
        i=int(t*SR); e=min(n,i+len(x)); 
        if cut: e=min(e,int(cut*SR))
        if e<=i: return
        x=x[:e-i].copy(); 
        if cut: q=min(len(x),int(.05*SR)); x[-q:]*=np.linspace(1,0,q)[:,None] if i+len(x)>=int(cut*SR)-2 else 1
        p=float(np.clip(p,-1,1)); x*=np.array([np.cos((p+1)*np.pi/4),np.sin((p+1)*np.pi/4)])*1.414*g; fx[i:e]+=x; wet[i:e]+=x*w; log.append((round(t,2),name,round(g,2)))
    E=json.load(open('/home/user/lull/trailer/edit.json'))
    for c in E['cuts']:
        if not os.path.exists(S+'fin/'+c['s']+'.json'): print('missing',c['s']); continue
        d=json.load(open(S+'fin/'+c['s']+'.json')); t0=d['t0']+c['i']; end=c['at']+c['d']
        for e in d['ev']:
            if not e['k'].startswith('s_') or e['t']<t0-.01 or e.get('cue') or e.get('top'): continue
            if e['k'] in('s_heartbeat','s_ui') or e['k'].startswith('s_bell') : continue
            if c['s'] in('title','lake') and e['k'] in('s_splash','s_jump') or c['s']=='title' and e['k'].startswith('s_step'): continue
            if c['s'] in('title','heart') and e['k'] in ('s_far','s_giggle','s_kid','s_whisper'): continue
            hit(c['at']+e['t']-t0,e['k'][2:],e['g'],e['p'],e['lp'],e['r'],e['w'],None if c['s'] not in('far5','cloth','fall') else end)
        fr=[f for f in d['fr'] if f['t']>=t0-1e-6]; T=[f['t']-t0 for f in fr]; i0=int(c['at']*SR); L=int(c['d']*SR); xf=int(.12*SR); tt=np.arange(-xf,L+xf)/SR
        for k in fr[0]:
            if k in('t','hush','dk'): continue
            g=np.interp(tt,T,[f[k][0] for f in fr]); 
            if g.max()<.004: continue
            x=wav('loop',k); off=int((c['at']*7.3%max(.1,len(x)/SR-1))*SR); idx=(off+np.arange(len(tt)))%len(x); y=x[idx]; lp=float(np.median([f[k][2] for f in fr])); y=sosfilt(butter(1,min(lp,15000),'lp',fs=SR,output='sos'),y,axis=0); p=np.interp(tt,T,[f[k][1] for f in fr]); y=y*np.stack([np.cos((p+1)*np.pi/4),np.sin((p+1)*np.pi/4)],1)*1.414*g[:,None]
            w=np.ones(len(tt)); w[:2*xf]=np.sin(np.linspace(0,np.pi/2,2*xf))**2; w[-2*xf:]=np.cos(np.linspace(0,np.pi/2,2*xf))**2; a=i0-xf; s=max(0,-a); e=min(len(y),n-a); amb[a+s:a+e]+=(y*w[:,None])[s:e]
    # surf over the black, before there is anything to see
    x=wav('loop','surf')[:int(3.4*SR)]; e=ramp([(0,0),(1.6,.5),(3,.42),(3.4,0)],len(x)); amb[:len(x)]+=x*e[:,None]
    # hand-placed
    hit(30.0,'bell_maud',1.15,-.1,w=.35); hit(30.62,'bell_maud',.2,.5,850,w=.6)
    hit(31.75,'bell_maud',.55,-.1,w=.35)
    for t,b,g in ((66,'anker',.85),(69,'grey',.8),(72,'heart',1.1)): hit(t,'bell_'+b,g,(-.3 if b=='anker' else .3 if b=='grey' else 0),w=.45,cut=78)
    hit(72.1,'under',.9,cut=78)
    for t in (78.35,): hit(t,'heartbeat',.8)
    for i in range(5): hit(87.0+i*1.25,'heartbeat',.75+.06*i,w=.2)
    hit(94.35,'giggle',.62,.35,w=.5)
    yw=reverb(wet,1.2)[:n]; S_=fx+yw
    # nothing survives the cut at 78 except silence; the hush after the cloth; the hush before the child laughs
    cut=ramp([(0,1),(77.93,1),(78.0,0),(78.2,0),(78.3,1),(110,1)],n); hush=ramp([(0,1),(29.0,1),(29.55,.0),(29.97,.0),(29.99,1),(92.9,1),(93.05,0),(94.2,0),(94.3,1),(95.4,1),(96,1),(107.5,1),(109.9,0),(110,0)],n)
    duck=ramp([(0,1),(29.9,1),(30.0,.55),(32.2,1),(65.95,1),(66.05,.7),(67.2,1),(110,1)],n)
    ambg=ramp([(0,.9),(33,.95),(36,.6),(60,.6),(61,.9),(66,.8),(78,.8),(110,.95)],n)
    mus=mus*10**((-18.5-lufs(mus))/20); mus*=ramp([(0,1),(2.5,.62),(13,.62),(13.1,.85),(21,.9),(30,1),(60,1),(65.9,1.05),(66.1,1.5),(72,1.8),(75,1.6),(78,1.6),(79,1.3),(86.9,1.25),(87,1.7),(93,1.7),(96,1.1),(110,1.1)],len(mus))[:,None]; y=(mus*duck[:,None]+S_*.62+amb*ambg[:,None]*.75)*(cut*hush)[:,None]
    # glue, loudness, ceiling
    from scipy.ndimage import maximum_filter1d, uniform_filter1d
    y=y*10**((-16-lufs(y))/20); pk=.84
    for _ in range(2): e=np.abs(y).max(1); g=np.minimum(1,pk/np.maximum(maximum_filter1d(e,int(.008*SR)),1e-6)); g=uniform_filter1d(g,int(.008*SR)); y=y*g[:,None]; y*=10**((-16-lufs(y))/20) if _==0 else 1
    y=np.clip(y,-.89,.89); sf.write(S+'tr/trailer.wav',y,SR,subtype='PCM_24'); print('lufs %.1f peak %.2f'%(lufs(y),np.abs(y).max())); 
    for a in range(0,110,3): z=y[a*SR:(a+3)*SR]; mm=mus[a*SR:(a+3)*SR]; f=lambda q:10*np.log10((q**2).mean()+1e-9); print(a,'mix %.0f mus %.0f fx %.0f amb %.0f'%(f(z),f(mm),f(S_[a*SR:(a+3)*SR]),f(amb[a*SR:(a+3)*SR])))
    print([l for l in log if l[2]>.25][:90])
if __name__=='__main__':
    if 'score' in sys.argv:
        import time; T=time.time(); a=raw(score(),1.2); n=len(a); k=ramp([(0,1),(29.1,1),(29.6,0),(29.95,0),(29.99,1),(77.94,1),(78.0,0),(112,0)],n); b=raw(under(),1.35); np.save(S+'tr/score.npy',(a*k[:,None]+b*.9).astype(np.float32)); print('score',round(time.time()-T),'s')
    if 'mix' in sys.argv: mix()
