# Sculpts the far isle as a signed distance field and bakes it to compact meshes: body, head, two arms, and the hushing arm.
import numpy as np, struct, sys
from skimage.measure import marching_cubes
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b*(1-h)+a*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def sph(p,c,r): return np.linalg.norm(p-np.array(c),axis=-1)-r
def ell(p,c,r): q=(p-np.array(c)); r=np.array(r,float); k0=np.linalg.norm(q/r,axis=-1); k1=np.linalg.norm(q/(r*r),axis=-1); return k0*(k0-1)/np.maximum(k1,1e-6)
def cap(p,a,b,ra,rb=None):
    a=np.array(a,float); b=np.array(b,float); rb=ra if rb is None else rb; ab=b-a; t=np.clip(((p-a)@ab)/(ab@ab),0,1); return np.linalg.norm(p-(a+t[...,None]*ab),axis=-1)-(ra+(rb-ra)*t)
def curve(p,P,R,n=14,k=6):
    P=np.array(P,float); m=len(P); ts=np.linspace(0,m-1,n); pts=[]; rs=[]
    for t in ts:
        i=min(int(t),m-2); f=t-i; p0=P[max(i-1,0)];p1=P[i];p2=P[i+1];p3=P[min(i+2,m-1)]
        pts.append(.5*((2*p1)+(-p0+p2)*f+(2*p0-5*p1+4*p2-p3)*f*f+(-p0+3*p1-3*p2+p3)*f**3)); rs.append(np.interp(t,range(m),R))
    d=None
    for i in range(n-1):
        q=cap(p,pts[i],pts[i+1],rs[i],rs[i+1]); d=q if d is None else smin(d,q,k)
    return d
def rx(p,a): c,s=np.cos(a),np.sin(a); return np.stack([p[...,0],p[...,1]*c+p[...,2]*s,-p[...,1]*s+p[...,2]*c],-1)
sm=lambda a,b,x: (lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
HC=np.array([0,786,46.]); BOW=.30
rng=np.random.RandomState(4)
# ---- head, in head space (before the bow); returns distances per material: skin, hair
def head_skin(q):
    ax=np.abs(q[...,0]); p=np.stack([ax,q[...,1],q[...,2]],-1)
    d=ell(p,(0,26,-6),(86,94,100)); d=smin(d,ell(p,(0,-22,22),(67,96,74)),26); d=smin(d,ell(p,(0,-66,24),(52,48,58)),30); d=smin(d,ell(p,(0,-104,58),(24,19,22)),26)
    d=smin(d,ell(p,(40,-34,64),(27,30,26)),26)
    d=smin(d,cap(p,(8,26,92),(60,24,62),9,8),18)
    d=smax(d,-ell(p,(35,3,98),(25,15,17)),13); d=smin(d,ell(p,(34,0,71),(21.5,16,18)),5)
    d=smin(d,cap(p,(0,16,90),(0,-32,107),8,10.5),13); d=smin(d,sph(p,(0,-35,108),11.5),7); d=smin(d,ell(p,(10,-39,98),(8,7,9)),6)
    d=smax(d,-cap(p,(0,-48,101),(0,-62,96),2.6),6)
    d=smin(d,ell(p,(9,-68,92),(13,5.6,8)),5); d=smin(d,ell(p,(15,-70,87),(10,4,7)),5); d=smin(d,ell(p,(0,-79,91),(17,6.6,8)),4.5); d=smax(d,-cap(p,(0,-73.2,102),(22,-72.5,91),1.6),4)
    d=smax(d,-ell(p,(0,-92,92),(15,5,8)),9)
    return d
def head_hair(q):
    x,y,z=q[...,0],q[...,1],q[...,2]; ax=np.abs(x); p=np.stack([ax,y,z],-1)
    shell=ell(p,(0,30,-16),(103,110,116)); shell=smin(shell,ell(p,(0,-60,-54),(98,130,78)),30)
    ang=np.arctan2(ax,y-10+1e-6); shell=shell+3.2*np.sin(ang*11+z*.035+np.sin(y*.03)*1.4)+1.5*np.sin(ang*29+z*.05)
    part=np.exp(-(x/7.)**2)*5*sm(0,60,y); shell=shell+part
    # the opening: a pointed arch for the face
    w=66*np.sqrt(np.clip(1-((y+50)/140.)**2,0,1)); w=np.where(y<-50,66+(-50-y)*.02,w); face=np.maximum(ax-w*1.02,-(z-20)); face=np.maximum(face,y-92)
    return smax(shell,-face,16)
def bow(p): return rx(p-HC,BOW)
LOCK=[]
for s_ in (1,-1):
    for i in range(7):
        a=i/6.; j=rng.randn(8)
        LOCK.append((s_,a,[[s_*(62+16*a),812-14*a,70-70*a],[s_*(84+16*a),745,72-92*a],[s_*(90+20*a+j[0]*2),672,62-100*a],[s_*(98+34*a+j[1]*4),602,72+10*np.sin(i*2.1)-118*a],[s_*(100+50*a+j[2]*9),530,104+12*np.sin(i*1.7)-150*a],[s_*(96+56*a+j[3]*12),462+j[4]*16,132+10*np.sin(i*2.9)-168*a],[s_*(104+52*a+j[5]*14),400+j[6]*18,146-176*a]],[13,17,17,16,14,10,3]))
def locks(p):
    x,y,z=p[...,0],p[...,1],p[...,2]; h=None
    for s,a,P,R in LOCK:
        d=curve(p,P,R,13,7); cx=np.interp(-y,[-q[1] for q in P],[q[0] for q in P]); cz=np.interp(-y,[-q[1] for q in P],[q[2] for q in P]); d=d+1.5*np.sin(np.arctan2(z-cz,x-cx)*4+y*.05+a*9)
        h=d if h is None else smin(h,d,4)
    return h
def body(p):
    x,y,z=p[...,0],p[...,1],p[...,2]; ax=np.abs(x); q=np.stack([ax,y,z],-1); A=np.arctan2(z,x)
    neck=cap(p,(0,700,18),(0,560,-14),47,56); neck=smin(neck,cap(q,(16,672,58),(26,585,42),11,13),18)
    t=curve(q,[(0,590,-20),(120,572,-20),(214,534,-12),(268,470,0)],[70,78,80,72],10,30)
    tor=np.sqrt((x/(188+.05*(560-y).clip(0)))**2+((z+8)/(128+.06*(560-y).clip(0)))**2); tor=(tor-1)*128; tor=np.maximum(tor,y-548); bust=ell(q,(78,430,92),(88,92,74)); 
    cl=smin(smin(t,tor,70),bust,46)
    fold=np.sin(A*17+np.sin(y*.012)*2.2+x*.004)*.6+np.sin(A*31+1.3+np.sin(y*.02)*1.5)*.4; dr=sm(560,380,y); cl=cl+fold*(2+7*dr)
    # the shawl lies in three laps across the breast
    for k,(yy,am) in enumerate(((560,8),(500,9),(432,9))): e=y-(yy-.0016*(ax-0)**2-.10*z.clip(0)-.0*x+(x*.10 if k==1 else -x*.06)); cl=cl-am*np.exp(-np.clip(e,0,None)/40.)*sm(-9,9,e)*sm(20,90,z+40)*sm(270,170,ax)
    ring=curve(q,[(0,560,74),(66,592,52),(98,628,-4),(70,640,-62),(0,642,-84)],[17,19,22,24,24],12,10); cl=smin(cl,ring,12)
    return neck,cl
def limb(p,P,R,k=26,n=12): return curve(p,P,R,n,k)
def hand(p,c,U,F,N,curl,s,sc=1.,point=False):
    # c palm centre, F finger direction, N palm normal, U across (towards thumb)
    c=np.array(c,float); F=np.array(F,float);F/=np.linalg.norm(F);N=np.array(N,float);N-=F*(N@F);N/=np.linalg.norm(N);U=np.cross(F,N)*s
    q=np.stack([(p-c)@U,(p-c)@F,(p-c)@N],-1)/sc
    d=ell(q,(0,0,0),(31,36,14)); d=smin(d,cap(q,(0,-30,0),(0,-62,0),20,24),20)
    for i,(o,l) in enumerate(((22,52),(8,60),(-7,56),(-21,44))):
        cu=curl if not(point and i==0) else .06; a=np.array([o,26,0.]); 
        if point and i>0: cu=1.35
        P=[a]; an=cu*.5
        for j,f in enumerate((.45,.33,.25)): P.append(P[-1]+l*f*1.05*np.array([o*.004,np.cos(an),np.sin(an)])); an+=cu*(1.0 if j==0 else .7)
        for j in range(3): d=smin(d,cap(q,P[j],P[j+1],9.2-j*.9,8.3-j*.9),4.5)
    th=[np.array([24,-14,4.]),np.array([42,10,14.]),np.array([44,34,24.])] if not point else [np.array([24,-12,6.]),np.array([32,12,22.]),np.array([14,28,32.])]
    d=smin(d,cap(q,th[0],th[1],12,10),9); d=smin(d,cap(q,th[1],th[2],10,7.5),5); return d*sc
def arm(p,s):
    x=p[...,0]*s; q=np.stack([x,p[...,1],p[...,2]],-1)
    P=[(0,0,0),(46,-150,2),(48,-262,26),(30,-392,108),(6,-486,196)]; d=limb(q,P,[74,60,52,50,58]); A=np.arctan2(q[...,0]-30,q[...,2]-20); d=d+(4+5*sm(-180,-420,p[...,1]))*np.sin(A*7+p[...,1]*.012)*sm(40,-90,p[...,1])*.8
    hol=cap(q,(10,-470,180),(-2,-540,246),34,50); cl=smax(d,-hol,8); cut=(q-np.array([4,-500,210]))@(np.array([-.25,-.72,.66])/np.linalg.norm([-.25,-.72,.66])); cl=smax(cl,cut,8)
    sk=limb(q,[(30,-392,108),(8,-476,190),(-4,-520,236)],[30,27,24]); sk=smin(sk,hand(q,(-10,-566,282),None,(-.12,-.55,.83),(.0,.80,.60),.62,1,1.18),12); return sk,cl
def armh(p):
    # her right arm, folded up to her mouth
    P=[(0,0,0),(-26,-120,52),(6,-236,150),(70,-120,196),(148,20,206)]; d=limb(p,P,[74,62,56,50,54]); A=np.arctan2(p[...,0],p[...,2]); d=d+5*np.sin(p[...,1]*.055+p[...,0]*.03)*sm(-20,-100,p[...,1])
    cut=(p-np.array([140,8,206]))@np.array([.55,.83,0]); cl=smax(d,cut,8); hol=cap(p,(130,-10,206),(190,90,206),32,46); cl=smax(cl,-hol,8)
    sk=limb(p,[(70,-120,196),(150,24,206),(196,96,196)],[30,26,22]); sk=smin(sk,hand(p,(222,140,186),None,(.36,.92,-.10),(.15,-.1,-1.),.5,-1,1.0,True),12); return sk,cl
def bake(name,f,lo,hi,h):
    lo=np.array(lo,float); hi=np.array(hi,float); n=((hi-lo)/h).astype(int)+1; g=np.stack(np.meshgrid(*[lo[i]+np.arange(n[i])*h for i in range(3)],indexing='ij'),-1)
    D=[]
    for sl in np.array_split(np.arange(n[0]),max(1,n[0]//12)): D.append(np.stack(f(g[sl]),-1))
    D=np.concatenate(D,0); d=D.min(-1); v,t,_,_=marching_cubes(d,0,spacing=(h,)*3); v=v+lo
    F=lambda p: np.stack(f(p),-1).min(-1); e=1.2; gr=np.stack([F(v+np.eye(3)[i]*e)-F(v-np.eye(3)[i]*e) for i in range(3)],-1); gr/=np.linalg.norm(gr,axis=-1,keepdims=True)+1e-9
    ao=np.zeros(len(v)); 
    for k,s in enumerate((5,12,26,52)): ao+=np.clip((s-F(v+gr*s))/s,0,1)*(.34,.3,.22,.14)[k]
    ao=np.clip(1-1.25*ao,0,1); kd=np.stack(f(v),-1).argmin(-1)
    # winding agrees with the gradient
    fn=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]); 
    if (fn*gr[t[:,0]]).sum()<0: t=t[:,::-1]
    c=(lo+hi)/2; sc=(hi-lo).max()/2; q=np.round((v-c)/sc*32000).astype('<i2'); N=np.round(gr*127).astype('i1'); M=np.stack([kd.astype('u1'),(ao*255).astype('u1')],-1)
    # vertices in order of first use, so index deltas stay small and compress well
    print(name,len(v),len(t)); assert len(v)<65536; return name,c,sc,q,N,M,t
def run(w):
    if w=='head': return bake('head',lambda p:(head_skin(bow(p)),smin(head_hair(bow(p)),locks(p),12)),(-190,372,-130),(190,930,210),4.6)
    if w=='body':
        return bake('body',body,(-350,130,-190),(350,720,240),8.4)
    if w=='armL': return bake('armL',lambda p:arm(p,1),(-90,-690,-90),(130,90,420),7)
    if w=='armR': return bake('armR',lambda p:arm(p,-1),(-130,-690,-90),(90,90,420),7)
    if w=='armH': return bake('armH',armh,(-110,-310,-90),(300,260,290),6.2)
if __name__=='__main__':
    from multiprocessing import Pool; import zlib
    with Pool(4) as P: R=P.map(run,['head','body','armL','armH'],1)
    out=bytearray(struct.pack('<I',len(R)))
    for name,c,sc,q,N,M,t in R:
        t=t.astype('<i4'); fl=t.reshape(-1); de=np.diff(fl,prepend=0); out+=struct.pack('<4s4fII',name.encode(),*c,sc,len(q),len(fl)); qd=np.diff(q.astype('<i4'),axis=0,prepend=np.zeros((1,3),int)).astype('<i2')
        out+=qd.T.astype('<i2').tobytes()+N.T.tobytes()+M.T.tobytes(); b=de.astype('<i4').tobytes(); a=np.frombuffer(b,'u1').reshape(-1,4); out+=a.T.tobytes(); out+=b'\0'*((-len(out))%4)
    z=zlib.compress(bytes(out),9); open('assets/mother.bin','wb').write(z); print(len(out),len(z))
