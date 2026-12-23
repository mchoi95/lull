# LULL — the music. One lullaby, five phrases that never resolve; the sixth is only heard at the bottom of the hill.
import numpy as np, sys, soundfile as sf, os
from synth import *
WAV='/tmp/claude-0/s/867301911034/scratchpad/wav/'; os.makedirs(WAV,exist_ok=True)
P=[None,"A4:2 B4:1 A4:2 F#4:1 E4:1 F#4:1 D4:1 E4:3","A4:2 B4:1 D5:2 B4:1 A4:1 F#4:1 E4:1 F#4:3","D5:2 C5:1 B4:2 G4:1 A4:1 B4:1 G4:1 E4:3","F#4:2 G4:1 A4:2 D5:1 B4:1 A4:1 F#4:1 G4:3","A4:2 B4:1 A4:1 F#4:1 E4:1 D4:1 E4:1 F#4:1 E4:3","A4:2 D5:1 B4:1 A4:1 F#4:1 E4:2 D4:1 D4:3"]
P=[None]+[line(x) for x in P[1:]]
H=[None,[['D2','A3','D4','F#4'],['B1','B3','D4','F#4'],['G2','B3','D4','G4'],['A2','A3','D4','E4']],[['D2','A3','D4','F#4'],['G2','B3','D4','G4'],['E2','B3','D4','G4'],['F#2','A3','D4','F#4']],[['C2','G3','C4','E4'],['G2','G3','B3','D4'],['A2','G3','C4','E4'],['E2','G3','B3','E4']],[['D2','A3','D4','F#4'],['F#2','A3','C#4','F#4'],['B1','A3','D4','F#4'],['G2','G3','B3','D4']],[['D2','A3','D4','F#4'],['B1','B3','D4','F#4'],['G2','B3','D4','E4'],['A2','G3','B3','D4']],[['B1','B3','D4','F#4'],['G2','B3','D4','G4'],['A2','G3','C#4','E4'],['D2','A3','D4','F#4']]]
def oc(c,k): return [N(x)+12*k for x in c]
def pads(m,t,k,bpm,vel=.45,insts=('celli','violas','vlns'),send=.45,bass='bass',up=0,**kw_):
    b=180/bpm
    for i,c in enumerate(H[k]):
        T=t+i*b; 
        if bass: m.note(bass,T,c[0],b*1.05,vel,-.0,.3,a=.25,r=.7)
        v=oc(c[1:],up)
        for j,q in enumerate(v): ins=insts[min(j,len(insts)-1)]; m.note(ins,T,q if ins!='vlns' else max(q,55),b*1.08,vel,(-.35,.15,.4)[j%3],send,a=.45,r=.8,**kw_)
def arp(m,t,k,bpm,inst='harp',vel=.5,pat=(0,1,2,3,2,1),up=0,send=.35,**kw_):
    b=60/bpm; 
    for i,c in enumerate(H[k]):
        cc=[N(x) for x in c]; cc[0]+=12 if cc[0]<40 and inst=='psal' else 0
        for j,p in enumerate(pat): m.note(inst,t+i*3*b+j*3*b/len(pat),cc[p]+12*up,3*b,vel*(1.12 if j==0 else .86+.1*np.sin(j+i)),-.25+.1*p,send,**kw_)
def B5(m,name,t,g=.5,pan=0,send=.6,T=9): y=bell(BF[name],T,1. if name!='heart' else .7,seed=len(name)); m.add(y,t,g*.5,pan,send)
BF=dict(maud=146.83,hob=184.997,grey=246.94,anker=164.81,wynn=220.0,heart=73.42)
# ------------------------------------------------------------ places
def landfall():
    m=Mix(66,1); m.note('bass',0,'D2',16,.4,a=3,r=3); m.note('celli',1,'A2',15,.35,-.3,.5,a=3.5,r=3); m.note('pedal',0,'D2',30,.4,0,.5,a=5,r=4)
    for t,n,p in ((1.5,'A5',-.5),(6,'D6',.5),(11,'E6',-.2),(17,'A5',.4),(29,'D6',-.5),(41,'E6',.4)): m.note('glass',t,n,7,.5,p,.8,a=1.8,r=3)
    for i,(t,ns) in enumerate(((3,'D3 A3 D4 E4 A4'),(9,'B2 F#3 B3 D4 F#4'),(15,'G2 D3 B3 D4 A4'),(21,'A2 E3 A3 D4 E4'))):
        for j,n in enumerate(ns.split()): m.note('harp',t+j*.33,n,5,.5+.04*j,-.3+.12*j,.45)
    m.play('trec',12.6,line("A4:2 B4:1 A4:3.4"),56,.55,send=.5,pan=.12); m.play('trec',19.8,line("F#4:1 E4:1 F#4:1 D4:1 E4:4"),56,.5,send=.5,pan=.12)
    for t,c in ((27,['G2','D3','B3','D4']),(33,['E2','B2','G3','D4']),(39,['C2','G2','E3','D4']),(45,['A1','E3','G3','D4'])): 
        m.note('bass',t,c[0],6.3,.5,a=.8,r=1.6); m.note('celli',t,c[1],6.3,.5,-.3,.5,a=1,r=1.6); m.note('violas',t,c[2],6.3,.5,.2,.5,a=1,r=1.6); m.note('vlns',t+.1,max(55,N(c[3])+12),6.3,.45,.4,.6,a=1.4,r=1.8)
    arp(m,27,2,60,vel=.45); arp(m,39,3,60,vel=.42); m.play('flute',33,line("B4:2 D5:1 E5:3 D5:1 B4:1 A4:1 B4:3"),60,.5,send=.55,pan=-.2); m.play('trec',46,line("A4:2 B4:1 A4:2 F#4:1 E4:6"),58,.5,send=.6); B5(m,'maud',52,.35,-.4,.95); choir(m,45,['D4','A4','E5'],14,'oo',.35,seed=2); return m.out(-21,1.15)
def crook():
    m=Mix(64,2); bpm=104; b=60/bpm; t=0; dance=[line("D5:1 E5:1 F#5:1 E5:2 D5:1 B4:1 D5:1 B4:1 A4:3"),line("B4:1 D5:1 E5:1 D5:1 B4:1 A4:1 F#4:1 A4:1 B4:1 A4:3"),line("D5:1 E5:1 F#5:1 A5:2 F#5:1 E5:1 D5:1 E5:1 C5:3"),line("B4:1 C5:1 D5:1 B4:1 G4:1 A4:1 F#4:1 E4:1 F#4:1 D4:3")]
    ch=[['D3','A3','F#4'],['G2','B3','G4'],['D3','A3','F#4'],['A2','C#4','E4']],[['G2','B3','G4'],['D3','A3','F#4'],['E3','B3','G4'],['A2','C#4','E4']],[['D3','A3','F#4'],['D3','C4','F#4'],['G2','B3','G4'],['C3','C4','E4']],[['G2','B3','D4'],['E3','B3','G4'],['A2','C#4','G4'],['D3','A3','F#4']]
    def bar(t,c,v=.45): m.note('bpizz',t,N(c[0]),.6,v,0,.3); m.note('harp',t+b,c[1],1,v*.8,-.25,.35); m.note('harp',t+b,c[2],1,v*.8,-.2,.35); m.note('harp',t+2*b,c[1],1,v*.7,-.25,.35); m.note('harp',t+2*b,c[2],1,v*.7,-.2,.35)
    for rep in range(2):
        for k in range(4):
            stop=(rep==0 and k==3)
            for i,c in enumerate(ch[k]):
                if stop and i>1: break
                bar(t+i*3*b,c)
            ln=dance[k] if not stop else line("B4:1 C5:1 D5:1 B4:1 G4:1 A4:1")
            m.play('psal' if rep==0 else 'srec',t,ln,bpm,.52,send=.45,pan=.2,tr=12 if rep==0 else 12)
            if rep: m.play('chime',t,[(n,d) for n,d in ln],bpm,.35,send=.6,pan=-.4,db=-5); m.play('svln',t,[(next(n-q for q in (8,9,7) if (n-q)%12 in (2,4,6,7,9,11)),d) for n,d in ln],bpm,.34,send=.5,pan=-.3,db=-5)
            t+=12*b
            if stop: # the dance stops halfway, for a year
                m.note('chime',t-4*b,'E5',5,.4,.2,.8); choir(m,t-4.6*b,['E4','B4'],6,'oo',.22,seed=4); t+=3.2
    m.play('psal',t+.3,line("A4:2 B4:1 A4:3"),84,.45,send=.6,tr=12,pan=.2); m.note('harp',t+.3,'D3',5,.4); m.note('glass',t+.2,'A5',5,.4,0,.8,a=1.5,r=2); return m.out(-22,.9)
def tress():
    m=Mix(64,3); bpm=92; b=60/bpm; bl="D2 r A2 r F2 G2 | D2 r A2 C3 B2 A2 | G2 r D3 r B2 A2 | E2 r B2 r G2 A2".replace('|','').split(); t=1.5; 
    m.note('brec',0,'D3' if 0 else 'A3',4,.4,.3,.7,a=.6,r=1)
    riddle=[line("D4:1 F4:.5 G4:.5 A4:1 r:.5 G#4:.5 A4:2"),line("C5:.5 B4:.5 A4:1 F4:1 G4:3"),line("D4:1 F4:.5 G4:.5 B4:1 A4:1 G4:.5 F4:.5 E4:1"),line("r:1 A4:.5 G4:.5 E4:1 D4:3")]
    for rep in range(3):
        for i,n in enumerate(bl*1):
            if n!='r': m.note('bpizz',t+i*b,n,.7,.5,-.1,.3); 
            if n!='r' and rep: m.note('cpizz',t+i*b,N(n)+12,.5,.32,.2,.3)
            if i%6 in(2,5) : m.note('vapizz',t+(i+.5)*b,('A3','C4','B3','G3')[i//6],.4,.35,.45,.4); m.note('vpizz',t+(i+.5)*b,('F4','E4','D4','B4')[i//6],.4,.3,.5,.4)
        if rep!=1:
            T=t
            for k,l in enumerate(riddle): m.play('clar',T,l,bpm,.5,leg=.9,send=.4,pan=-.25,tr=0 if rep==0 else -12); T+=6*b
        else:
            for k,(a,c) in enumerate(((0,'D5'),(1,'E5'),(2,'G5'))): m.note('chime',t+(5+6*k)*b,c,4,.5,-.6+.6*k,.8); m.note('glock',t+(5.02+6*k)*b,N(c)+12,3,.35,-.6+.6*k,.8)
            m.play('brec',t+6*b,line("D4:2 F4:1 E4:3 G4:1.5 A4:.5 F4:1 D4:3"),bpm,.5,send=.5,pan=.3)
        t+=24*b
    perc(m,'C/Idiophones/Struck Idiophones/Bell Tree/Stroke/BellTree_Stroke_3',t-24*b-1.2,.12,1.,.4,.8); m.chord('violas',t-24*b,['D3','A3'],15,.3,a=3,r=3,send=.6); m.chord('vlns',t-12*b,['E5','G5'],7,.28,a=2,r=3,send=.7); m.note('bpizz',t,'D2',2,.5); m.note('clar',t,'A4',3,.35,-.2,.6); return m.out(-22,.9)
def waters():
    m=Mix(68,4); bpm=54; b=60/bpm; ch=[['B1','F#3','B3','D4','F#4','C#5'],['G2','D3','B3','D4','F#4','A4'],['E2','E3','B3','D4','G4','F#4'],['F#2','C#3','A3','B3','E4','F#4'],['B1','F#3','B3','D4','F#4','A4'],['D2','A3','D4','E4','F#4','B4'],['G2','D3','G3','B3','D4','F#4'],['A2','E3','G3','B3','D4','E4']]
    for r in range(2):
        for i,c in enumerate(ch):
            T=1+(r*8+i)*3*b; L=3*b
            for j in range(6): m.note('harp',T+j*L/6,c[(0,1,2,3,4,5)[j] if i%2==0 else (0,2,3,4,5,3)[j]],4,.42+.05*(j==0),-.4+.14*j,.5)
            m.note('celli' if r else 'bass',T,N(c[0])+(12 if r and N(c[0])<43 else 0),L*1.1,.4,0,.4,a=.5,r=1); 
            if r: m.note('violas',T,c[2],L*1.1,.36,.3,.5,a=.7,r=1); m.note('vlns',T,N(c[3])+12,L*1.1,.32,.5,.6,a=.9,r=1)
            if i%2==0: m.note('glass',T+.4,('F#5','B5','A5','E6')[i//2],L*1.8,.45,(-.6,.6,-.2,.3)[i//2],.85,a=1.2,r=2)
    T=1+6*b; m.play('celli',T+0,line("B3:3 D4:3 C#4:2 B3:1 A3:3 r:3"),bpm,.5,send=.45,pan=-.1); T=1+24*b
    m.play('svln',T,line("F#5:3 E5:2 D5:1 B4:3 A4:3 D5:2 C#5:1 B4:1.5 A4:1.5 G4:3 E4:3"),bpm,.5,send=.6,pan=-.2); T2=T+24*b; m.note('glass',T2-.5,'F#5',7,.5,.2,.9,a=1.5,r=3); m.note('harp',T2,'B2',6,.4); m.note('harp',T2+.3,'F#3',6,.4); m.note('harp',T2+.6,'C#4',6,.4); m.note('harp',T2+.9,'D4',6,.4); return m.out(-22,1.2)
def heights():
    m=Mix(66,5); m.chord('vtrem',0,['A5','D6'],20,.25,a=5,r=4,send=.7); m.note('pedal',0,'D2',62,.45,0,.5,a=6,r=5); m.note('bass',2,'D2',18,.4,0,.4,a=4,r=3)
    m.play('horn',6,line("F#3:2 G3:1 A3:4 D4:1 B3:1 A3:1 F#3:1 G3:5"),56,.55,send=.75,pan=-.25); m.play('horn',14.8,line("A3:4 D4:1 B3:1 A3:1 F#3:1 E3:5"),56,.42,send=.85,pan=.4)
    for t,c in ((22,['G1','D3','B3','F#4']),(28,['A1','E3','A3','E4']),(34,['B1','F#3','B3','D4']),(40,['G1','D3','B3','A4']),(46,['C2','G3','C4','E4']),(52,['D2','A3','D4','F#4'])): m.note('bass',t,max(N(c[0]),30),6.3,.5,a=.8,r=1.4); m.note('celli',t,c[1],6.3,.5,-.3,.5,a=1.2,r=1.5); m.note('violas',t,c[2],6.3,.5,.2,.5,a=1.2,r=1.5); m.note('vlns',t,N(c[3])+12,6.3,.5,.4,.6,a=1.5,r=1.8); m.note('organ',t,c[2],6.3,.4,0,.7,a=1,r=1.5)
    m.play('flute',23,line("D5:2 E5:1 F#5:3 A5:2 F#5:1 E5:3"),58,.5,send=.7,pan=.2); m.play('horn',34,line("D4:3 C#4:1 B3:2 A3:3 B3:3"),58,.6,send=.6,pan=-.2); m.play('horn',46,line("G3:2 C4:1 E4:3 D4:6"),58,.65,send=.6); choir(m,40,['D4','G4','B4'],6.2,'oo',.35,seed=6); choir(m,46.2,['C4','G4','E5'],6,'oo',.4,seed=7); choir(m,52.2,['D4','A4','F#5'],8,'ah',.35,seed=8); perc(m,'V/VSCO 1 Percussion/varMetal/Cymbals/susp/susp_hit_softmall_mp',52,.22,.8,0,.6); return m.out(-21,1.35)
def lap():
    m=Mix(64,6); bpm=100; b=60/bpm; t=.4
    for rep,ks in enumerate(((2,4),(2,3,4,5))):
        for k in ks:
            for i,c in enumerate(H[k]):
                T=t+i*3*b; m.note('cpizz',T,N(c[0])+12 if N(c[0])<36 else c[0],.8,.5,-.1,.3)
                for j in (1,2): m.note('vapizz',T+j*b,c[1],.6,.36,.25,.35); m.note('vpizz',T+j*b,c[2],.6,.34,.4,.35); m.note('harp',T+j*b*.97,c[3],1.2,.32,-.35,.35)
            m.play('flute' if (k+rep)%2==0 else 'oboe',t,P[k],bpm,.55,send=.42,pan=-.15 if (k+rep)%2==0 else .2,tr=12 if (k+rep)%2==0 else 0)
            if rep: 
                for i,c in enumerate(H[k]): m.note('celli',t+i*3*b,c[1],3*b*1.05,.38,-.3,.4,a=.35,r=.6); m.note('vlns',t+i*3*b,N(c[3])+12,3*b*1.05,.32,.4,.5,a=.5,r=.7)
            t+=12*b
        t+=.6*b
    m.play('trec',t,line("D5:2 B4:1 A4:3"),80,.5,send=.5); arp(m,t,1,80,vel=.4) ; return m.out(-21.5,.95,fade=5)
def fen():
    m=Mix(68,7); r=np.random.RandomState(5); m.note('bass',0,'E2',26,.42,0,.5,a=4,r=4); m.note('bass',25,'C2',18,.42,0,.5,a=3,r=4); m.note('bass',42,'E2',22,.4,0,.5,a=3,r=5); m.note('clar',2,'E3',7,.35,-.3,.6,a=1.5,r=2); m.note('clar',14,'G3',7,.35,.3,.6,a=1.5,r=2); m.note('clar',30,'F#3',7,.35,-.3,.6,a=1.5,r=2)
    for i in range(22): t=2+i*2.75+r.rand()*1.2; n=('E5','B4','F#5','G5','D5','A5','B5')[r.randint(7)]; p=r.rand()*1.6-.8; m.note('chime',t,n,4,.32,p,.85); m.note('chime',t+.62,N(n)+(0,7,-5)[r.randint(3)],4,.2,-p,.95)
    m.play('arec',8,line("E5:2.5 F#5:.5 G5:3 r:2 F#5:1 D5:1 E5:4"),60,.42,send=.8,pan=.3); m.play('arec',26,line("B5:2 A5:1 F#5:3 r:1 G5:1 F#5:1 D5:1 E5:4"),60,.4,send=.85,pan=-.35); m.play('trec',43,line("A4:2 B4:1 A4:2 F#4:1 E4:4"),56,.42,send=.85,pan=.1)
    choir(m,18,['E3','B3','F#4'],9,'oo',.3,seed=9); choir(m,33,['C4','G4','D5'],9,'oo',.3,seed=10); choir(m,50,['E4','B4','F#5'],11,'mm',.4,seed=11); m.chord('vtrem',24,['B5','F#6'],9,.2,a=3,r=3,send=.8); m.note('glass',36,'D6',8,.4,.4,.9,a=2,r=3); return m.out(-23,1.3)
def keep():
    m=Mix(66,8); bpm=58; mel=line("D4:2 E4:1 F4:2 A4:1 G4:1 F4:1 E4:1 F4:3 A4:2 C5:1 B4:1 G4:1 E4:1 F4:1 E4:1 C#4:1 D4:3"); m.play('rorg',1,mel,bpm,.5,send=.6,pan=-.2,a=.05,r=.2); m.play('rorg',1+6*60/bpm,[(n-5 if n else n,d) for n,d in mel],bpm,.42,send=.6,pan=.3,a=.05,r=.2)
    t=1+24*60/bpm+4; ch=[['D2','D3','F3','A3'],['Bb1','D3','F3','A3'],['G1','D3','G3','Bb3'],['A1','C#3','E3','G3'],['D2','D3','F3','A3'],['C2','C3','G3','E4'],['F2','C3','F3','A3'],['A1','E3','A3','C#4'],['D2','A2','F3','D4']]
    for i,c in enumerate(ch): T=t+i*3*60/bpm; m.note('bass',T,max(30,N(c[0])),3.3,.45,a=.4,r=.9); m.note('celli',T,c[1],3.3,.45,-.3,.5,a=.5,r=.9); m.note('violas',T,max(48,N(c[2])),3.3,.42,.2,.5,a=.5,r=.9); m.note('violas',T,max(48,N(c[3])),3.3,.42,.4,.5,a=.5,r=.9)
    m.play('svln',t,line("A4:2 D5:1 F5:2 E5:1 D5:1 C5:1 Bb4:1 A4:3 F5:2 E5:1 E5:1 D5:1 C5:1 A4:1 Bb4:1 G4:1 A4:3 D4:3"),bpm,.58,send=.55,pan=-.1); m.note('drum',0,60,1) if 0 else None; return m.out(-22,1.25)
def heart():
    # forty beats of 1.35 s, overlapping its own beginning so that it loops
    D=54.; m=Mix(D+7,9); 
    for i in range(45):
        t=i*1.35; 
        for dt,g in ((0,.55),(.30,.34)): k=np.arange(int(.5*SR))/SR; y=np.sin(2*np.pi*(46*k+18*(1-np.exp(-k*22))/22*2))*np.exp(-k*9)*np.minimum(1,k/.006); m.add(y.astype(np.float32),t+dt,g,0,.25)
    m.note('pedal',0,'D2',D+4,.5,0,.5,a=4,r=4); m.note('bass',0,'D2',D+4,.4,0,.4,a=5,r=4)
    seq=[(0,['D3','A3','E4']),(10.8,['Bb2','F3','D4']),(21.6,['G2','D3','Bb3']),(32.4,['C3','G3','E4']),(43.2,['A2','E3','D4'])]
    for i,(t,c) in enumerate(seq): choir(m,t,oc(c,0),12,'oo',.5,seed=20+i,att=2.); choir(m,t+3,[N(c[2])+12],8,'mm',.35,seed=30+i,att=2.); m.note('celli',t,max(36,N(c[0])),12,.35,-.2,.5,a=2.5,r=2.5)
    m.play('chime',8.1,line("A4:4 B4:2 A4:4 F#4:2"),60/1.35*2,.35,send=.9,pan=.3); m.play('chime',29.7,line("E4:2 F4:2 D4:2 E4:6"),60/1.35*2,.32,send=.9,pan=-.3); y=m.out(-21,1.4,fade=0); n=int(D*SR); x=y[:n].copy(); q=len(y)-n;  w=np.linspace(0,1,q)[:,None]; x[:q]=x[:q]*np.sin(w*np.pi/2)+y[n:]*np.cos(w*np.pi/2); return np.concatenate([x,x[:3*SR]])
# ------------------------------------------------------------ the two ways it ends
def end_lull():
    m=Mix(108,10); bpm=62; b=60/bpm; B5(m,'heart',0,.8,0,.6,12); m.note('pedal',1,'D2',12,.4,0,.5,a=3,r=3); m.chord('violas',3,['D3' if 0 else 'A3','D4'],8,.3,a=3,r=2,send=.6); arp(m,8,1,bpm,vel=.36); t=8+12*b
    hum(m,t-.0,P[1],bpm,.55); arp(m,t,1,bpm,vel=.42); m.note('glass',t,'A5',8,.4,.5,.9,a=2,r=3); t+=12*b
    hum(m,t,P[2],bpm,.58); arp(m,t,2,bpm,vel=.44); pads(m,t,2,bpm,.30,bass=None); m.play('chime',t+6*b,line("A5:1 F#5:1 E5:1 F#5:3"),bpm,.3,send=.8,pan=.5); t+=12*b
    hum(m,t,P[3],bpm,.6); m.play('celli',t,line("E3:3 D3:3 C3:3 B2:3"),bpm,.45,send=.4,pan=-.3); arp(m,t,3,bpm,vel=.45); pads(m,t,3,bpm,.36); t+=12*b
    hum(m,t,P[4],bpm,.62); m.play('trec',t,[(n+12 if n else n,d) for n,d in P[4]],bpm,.4,send=.6,pan=.3); arp(m,t,4,bpm,vel=.46); pads(m,t,4,bpm,.42); choir(m,t,['D4','F#4','A4'],12*b*.5,'oo',.28,seed=41); choir(m,t+6*b,['D4','G4','B4'],6*b,'oo',.3,seed=42); t+=12*b
    hum(m,t,P[5],bpm,.6); arp(m,t,5,bpm,vel=.44); pads(m,t,5,bpm,.38); t+=12*b*1.02
    hum(m,t,P[6],bpm*.90,.55,vow='mm'); arp(m,t,6,bpm*.90,vel=.40); pads(m,t,6,bpm*.90,.32); t+=12*b/.90
    for i,k in enumerate(('maud','hob','grey','anker','wynn')): B5(m,k,t+.2+i*1.5,.18,(-.6,.6,-.3,.4,0)[i],.95)
    for j,n in enumerate(('D3','A3','D4','F#4','A4','D5')): m.note('harp',t+.2+j*.42,n,6,.36,-.3+.1*j,.6)
    m.note('glass',t+2,'D6',8,.35,0,.9,a=2,r=4); return m.out(-20.5,1.25,fade=4)
def end_wake():
    m=Mix(118,11); bpm=72; b=60/bpm; B5(m,'heart',0,1.,0,.6,12); perc(m,'V/Percussion/Timpani/Rolls/Timpani2_Roll_v5',.2,.5,.94,0,.4,8); perc(m,'V/VSCO 1 Percussion/varMetal/Gong/gong_hit_ff',0,.5,.8,0,.6)
    for t,g in ((0,.6),(1.35,.5),(2.7,.55),(4.05,.6)): perc(m,'V/VSCO 1 Percussion/drums/bass/bdrum_ff_1',t,g,.8,0,.4)
    m.chord('vtrem',1.5,['D5','E5','A5'],17,.4,a=4,r=1,send=.6); m.note('bass',1,'D2',17,.6,a=2,r=1); m.note('tuba',3,'D2',7,.45,a=2,r=1,send=.5); choir(m,5,['D4','A4','E5'],13,'oo',.5,seed=50,att=3); m.note('glass',6.2,'A5',9,.6,0,.9,a=2,r=3)
    m.play('horn',9,line("A3:2 B3:1 A3:4"),60,.55,send=.7,pan=-.3); m.play('horn',13.2,line("A3:1 B3:1 D4:3"),60,.65,send=.7,pan=.3); perc(m,'V/Percussion/Timpani/Rolls/Timpani1_Roll_v5',14.6,.55,1.12,0,.4,4); perc(m,'V/VSCO 1 Percussion/varMetal/Cymbals/susp/susp_FX_scrape_2',15,.0)
    # the hand
    t=18.
    def ost(t,k,v=.5):
        for i,c in enumerate(H[k]):
            for j in range(6): m.note('violas' if 0 else 'vapizz',t+(i*3+j*.5)*b,c[1+(j%3)],.4,v*.8,.3,.35); m.note('cpizz',t+(i*3+j*.5)*b,N(c[0])+12 if j%2 else max(36,N(c[0])),.5,v,-.3,.35)
    for k,v in ((4,.5),(5,.6)):
        ost(t,k,v); pads(m,t,k,bpm,v*.9,('celli','violas','vlns')); m.play('horn',t,[(n-12 if n else n,d) for n,d in P[k]],bpm,v+.1,send=.5,pan=-.2); m.play('bone',t,line("D3:3 D3:3 B2:3 G2:3") if k==4 else line("D3:3 B2:3 G2:3 A2:3"),bpm,v*.9,send=.5,pan=.3); 
        for i in range(4): perc(m,'V/Percussion/Timpani/Timpani2_Hit_v3_rr1',t+i*3*b,.4*v+.1,.94 if i in(0,3) else .84,0,.4)
        t+=12*b
    perc(m,'V/VSCO 1 Percussion/varMetal/Gong/gong_roll_long_f',t-3.6,.35,1.,0,.6,4)
    # her
    for k,v in ((1,.8),(2,.85),(6,.95)):
        bp=bpm if k<6 else bpm*.86; bb=60/bp; perc(m,'V/VSCO 1 Percussion/varMetal/Cymbals/susp/susp_hit_softmall_ff',t,.42,.85,0,.6); perc(m,'V/VSCO 1 Percussion/drums/bass/bdrum_fff_1',t,.6,.8,0,.45); pads(m,t,k,bp,v*.8,('celli','violas','vlns')); pads(m,t,k,bp,v*.55,('celli','horn','vlns'),bass='tuba',up=0)
        m.play('vlns',t,[(n+12 if n else n,d) for n,d in P[k]],bp,v,send=.45,pan=-.3,a=.1,r=.4,db=3); m.play('vlns',t,P[k],bp,v,send=.45,pan=-.2,a=.1,r=.4,db=2); m.play('horn',t,[(n if n<72 else n-12,d) for n,d in P[k]],bp,v,send=.5,pan=.2,db=1); m.play('flute',t,[(n+12,d) for n,d in P[k]],bp,v,send=.5,pan=.3); m.play('glock',t,[(n+24,d) for n,d in P[k]],bp,.35,send=.5,pan=.4)
        arp(m,t,k,bp,vel=.6,pat=(0,1,2,3,1,2,3,2,1,3,2,1),up=0); arp(m,t,k,bp,vel=.4,pat=(1,2,3,1,2,3),up=1)
        for i,c in enumerate(H[k]): choir(m,t+i*3*bb,oc(c[1:],0)+[N(c[3])+12],3*bb*1.05,'ah',.62*v+.05,seed=60+k*5+i,att=.35,n=4,db=2); perc(m,'V/Percussion/Timpani/Timpani2_Hit_v4_rr1',t+i*3*bb,.42,{'D':.94,'B':.79,'G':.94*.667,'A':.94*.749,'E':.94*1.122,'F':.94*1.26}.get(c[0][0],.94)*(2 if c[0][0]=='G' else 1)*(1.0),0,.4)
        B5(m,('maud','hob','wynn')[(1,2,6).index(k)],t,.5,-.5,.7); B5(m,('grey','anker','heart')[(1,2,6).index(k)],t+6*bb,.45,.5,.7); t+=12*bb
    B5(m,'heart',t-3*bb,.7,0,.7,12); B5(m,'maud',t-3*bb+.02,.5,-.4,.8)
    # and then only her
    t+=1.5; m.chord('violas',t-3,['A3','D4','F#4'],10,.3,a=3,r=4,send=.6); m.chord('vlns',t-3,['A4','D5'],10,.25,a=3,r=4,send=.7); hum(m,t,P[1],58,.55); arp(m,t,1,58,vel=.34); t+=12*60/58; hum(m,t,P[6],50,.5); arp(m,t,6,50,vel=.3); t+=12*60/50; m.note('glass',t-2,'D6',8,.3,0,.9,a=2,r=4)
    for j,n in enumerate(('D3','A3','D4','F#4','A4')): m.note('harp',t+j*.5,n,6,.28,0,.6)
    return m.out(-18.5,1.3,fade=5)
def seat():
    m=Mix(34,12); m.note('bass',0,'D2',9,.5,a=3,r=2); 
    for i,n in enumerate(('A3','D4','E4','A4','D5','E5','A5')): m.note('violas' if i<3 else 'vlns',i*1.0,n,8.5-i,.45+.03*i,-.5+.16*i,.6,a=1.2,r=2)
    for j in range(14): m.note('harp',3.8+j*.23,(50,54,57,62,64,66,69,74,76,78,81,86,88,90)[j],3,.3+.02*j,-.6+.09*j,.5)
    choir(m,6.6,['D4','A4','E5','A5'],8,'ah',.5,seed=70,att=1.8,n=4); m.note('pedal',7,'D2',18,.5,0,.5,a=1.5,r=4); m.note('glass',7,'A5',9,.6,0,.9,a=1.5,r=3); m.chord('vtrem',7,['D6','A6' if 0 else 'E6'],9,.3,a=2,r=3,send=.7); B5(m,'heart',7,.5,0,.8,10); hum(m,14.5,line("A4:2 B4:1 A4:2 F#4:1 E4:1 F#4:1 D4:1 E4:5"),62,.6,send=.75); m.chord('celli',14.5,['D3','A3'],14,.35,a=2,r=4,send=.5); m.chord('violas',20.3,['G3','D4'],6,.3,a=2,r=3,send=.6); return m.out(-19.5,1.4,fade=4)
def intro():
    m=Mix(30,13); m.note('bass',0,'D2',12,.4,a=4,r=3); m.note('glass',1,'A5',8,.5,-.4,.9,a=2,r=3); m.note('glass',7,'E6',8,.4,.4,.9,a=2,r=3)
    for j,n in enumerate(('D3','A3','D4','E4','A4')): m.note('harp',2+j*.4,n,5,.42,-.3+.12*j,.5)
    m.play('trec',5.4,line("A4:2 B4:1 A4:2 F#4:1 E4:1 F#4:1 D4:1 E4:5"),58,.5,send=.6,pan=.1); m.chord('violas',8,['G3','D4'],8,.32,a=3,r=3,send=.6); m.chord('vlns',13,['A4','E5'],9,.28,a=3,r=4,send=.6); m.note('celli',13,'A2',9,.36,-.2,.5,a=2,r=4); hum(m,17.5,line("A4:2 B4:1 A4:4"),56,.3,send=.95,pan=-.4,db=-4); return m.out(-21,1.3,fade=5)
# ------------------------------------------------------------ the five phrases, each as its own bell would have it
def phrase(k):
    m=Mix(20,20+k); bpm=63; b=60/bpm; t=.9; ln=P[k]; nm=('maud','hob','grey','anker','wynn')[k-1]; arp(m,t,k,bpm,vel=.45)
    if k==1: m.play('trec',t,ln,bpm,.6,send=.5); pads(m,t,k,bpm,.36)
    if k==2: m.play('clar',t,ln,bpm,.55,send=.45,pan=-.2); m.play('chime',t,[(n+12,d) for n,d in ln],bpm,.35,send=.7,pan=.3); pads(m,t,k,bpm,.36); arp(m,t,k,bpm,'vapizz',.35,(0,1,2,3,2,1) if 0 else (1,2,3,1,2,3))
    if k==3: m.play('svln',t,ln,bpm,.6,send=.55,pan=-.15); m.play('celli',t,line("E3:3 D3:3 C3:3 B2:3"),bpm,.5,send=.4,pan=.2); pads(m,t,k,bpm,.42); m.note('glass',t,'G5',7,.45,.4,.9,a=1.5,r=3); m.note('glass',t+6,'E6',7,.4,-.4,.9,a=1.5,r=3)
    if k==4: m.play('horn',t,[(n-12,d) for n,d in ln],bpm,.65,send=.6,pan=-.2); m.play('flute',t,[(n+12,d) for n,d in ln],bpm,.45,send=.6,pan=.3); pads(m,t,k,bpm,.52)
    if k==5: m.play('vlns',t,[(n+12,d) for n,d in ln],bpm,.6,send=.5,a=.12,db=3); m.play('horn',t,[(n-12,d) for n,d in ln],bpm,.55,send=.6,pan=-.3); pads(m,t,k,bpm,.6); [choir(m,t+i*3*b,c[1:],3*b*1.05,'ah',.4,seed=80+i,att=.6) for i,c in enumerate(H[5])]; m.note('pedal',t,'D2',12*b,.5,0,.5,a=1,r=2)
    e=t+12*b; m.note('glass',e-1.5,'E5',5,.4,0,.9,a=1.5,r=2.5); m.note('harp',e,'A2',4,.35); m.note('harp',e+.3,'E3',4,.32); return m.out(-20,1.25,fade=3)
# ------------------------------------------------------------ stingers
def st_wonder():
    m=Mix(9,40); 
    for j,n in enumerate((62,66,69,71,74,76,78,81,83,86)): m.note('harp',.05+j*.075,n,3,.42+.02*j,-.5+.1*j,.5)
    for j,n in enumerate(('F#6','A6','D7')): m.note('glock',.8+j*.13,n,3,.4,.3,.7)
    m.chord('vlns',.5,['A4','D5','E5'],5,.4,a=.9,r=2,send=.6); m.chord('violas',.5,['G3','D4'],5,.4,a=.9,r=2,send=.5); m.note('celli',.5,'G2',5,.45,a=.8,r=2); m.note('glass',.9,'B5',5,.6,0,.9,a=.8,r=2); m.note('chime',.85,'E5',4,.45,-.3,.7); return m.out(-21,1.2)
def st_secret():
    m=Mix(8,41); 
    for j,(n,t) in enumerate((('D4',0),('F4',.17),('G4',.34),('B4',.51),('E5',.72))): m.note('vapizz',t,n,.5,.6,-.3+.15*j,.4); m.note('harp',t,n,2.5,.45,-.3+.15*j,.4)
    m.note('chime',.74,'E5',5,.5,.2,.8); m.note('chime',1.0,'B5',5,.4,-.2,.8); m.chord('clar',.8,['G3','B3'],3.5,.35,a=.5,r=1.4,send=.6); m.chord('vtrem',.8,['E5','B5'],3.6,.3,a=.8,r=1.6,send=.7); m.note('bpizz',.72,'C2',2,.6); return m.out(-21,1.1)
def st_great():
    m=Mix(12,42); m.play('horn',.1,line("D3:.5 A3:.5 D4:1 E4:.5 F#4:3"),92,.7,send=.55,pan=-.2); m.play('horn',.1,line("D3:.5 F#3:.5 A3:1 A3:.5 D4:3"),92,.65,send=.55,pan=.25); m.chord('vlns',1.2,['A4','D5','F#5'],4,.6,a=.7,r=1.8,send=.5); m.chord('violas',1.2,['F#3' if 0 else 'A3','D4'],4,.55,a=.7,r=1.8); m.note('celli',1.2,'G2',2,.6,a=.4); m.note('celli',3.1,'D2',3,.6,a=.3,r=2); m.note('bass',3.1,'D2',3,.6,a=.3,r=2); perc(m,'V/Percussion/Timpani/Rolls/Timpani2_Roll_v3',1.4,.3,.94,0,.4,2); perc(m,'V/VSCO 1 Percussion/varMetal/Cymbals/susp/susp_hit_softmall_f',3.1,.25,.9,0,.6)
    for j in range(10): m.note('harp',2.3+j*.08,(50,54,57,62,66,69,74,78,81,86)[j],3,.5,-.5+.1*j,.5)
    choir(m,3.0,['D4','A4','F#5'],4,'ah',.4,seed=90,att=.5); return m.out(-19,1.2,fade=3)
def st_letter():
    m=Mix(10,43); hum(m,.3,line("E4:1 A4:4.5"),60,.6,send=.8); m.note('chime',.9,'A5',5,.45,.3,.8); m.note('chime',2.0,'E6',5,.35,-.3,.9); m.chord('violas',.8,['A3','E4'],5.5,.35,a=1.5,r=2,send=.6); m.chord('vlns',1.4,['B4','E5'],5,.32,a=1.5,r=2.2,send=.7); m.note('celli',.8,'F2',5.5,.4,a=1.2,r=2); m.note('glass',1.3,'E6',6,.5,0,.9,a=1,r=3); return m.out(-20.5,1.4,fade=3)
def st_dread():
    m=Mix(11,44); perc(m,'V/VSCO 1 Percussion/varMetal/Gong/gong_hit_mp',.1,.45,.6,0,.6); m.chord('celli',.2,['D2','D#2' if 0 else 'Eb2','A2'],6,.55,a=1.8,r=2.5,send=.5); m.note('bass',.1,'D2',7,.6,a=1.5,r=2.5); m.note('tuba',.8,'D2',4,.4,a=1.6,r=2,send=.6); m.chord('vtrem',1.2,['G#5','A5','Eb6'],4.8,.35,a=1.8,r=2,send=.7); choir(m,1.2,['D3','A3','Eb4'],5,'oo',.4,seed=95,att=1.6); perc(m,'V/VSCO 1 Percussion/drums/bass/bdrum_ff_1',.1,.5,.7,0,.5); return m.out(-20,1.4,fade=3)
def st_place():
    m=Mix(9,45); 
    for j,n in enumerate(('D3','A3','E4','F#4')): m.note('harp',.1+j*.16,n,4,.42,-.3+.2*j,.5)
    m.play('trec',1.0,line("A4:1.4 B4:.6 A4:2.4"),76,.42,send=.65,pan=.15); m.chord('violas',.4,['A3','D4'],4.4,.32,a=1.2,r=2,send=.6); m.note('glass',.8,'E6',5,.35,-.3,.9,a=1.2,r=2.5); return m.out(-23,1.2)
CUES=dict(landfall=landfall,crook=crook,tress=tress,waters=waters,heights=heights,lap=lap,fen=fen,keep=keep,heart=heart,end_lull=end_lull,end_wake=end_wake,seat=seat,intro=intro,maud=lambda:phrase(1),hob=lambda:phrase(2),grey=lambda:phrase(3),anker=lambda:phrase(4),wynn=lambda:phrase(5),s_wonder=st_wonder,s_secret=st_secret,s_great=st_great,s_letter=st_letter,s_dread=st_dread,s_place=st_place)
def go(n):
    import time; t=time.time(); y=CUES[n](); e=np.abs(y).max(1); q=np.nonzero(e>.0016)[0]; y=y[:min(len(y),q[-1]+SR//4)] if n!='heart' else y; sf.write(WAV+n+'.wav',y,SR,subtype='PCM_16'); k=kw(y.mean(1)); w=[10*np.log10((k[int(i*len(k)/12):int((i+1)*len(k)/12)]**2).mean()+1e-9) for i in range(12)]; return f"{n:9s} {len(y)/SR:5.1f}s pk {np.abs(y).max():.2f} "+' '.join(f'{x:.0f}' for x in w)+f"  ({time.time()-t:.1f}s)"
if __name__=='__main__':
    from multiprocessing import Pool; L=sys.argv[1:] or list(CUES)
    with Pool(4) as p:
        for r in p.imap_unordered(go,L,1): print(r,flush=True)
