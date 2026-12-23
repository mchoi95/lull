# Cuts the trailer: frames + titles + mix -> mp4.   python3 trailer/cut.py frames titles audio.wav out.mp4 [step]
import sys, json, os, subprocess, numpy as np
from PIL import Image
from multiprocessing import Pool
F,TT,AU,OUT=sys.argv[1:5]; E=json.load(open('trailer/edit.json')); FPS=24; N=int(E['len']*FPS); W,H,h=1920,1080,804; Y0=(H-h)//2
TX=[('boat',.8,2.75,.5,.4),('tables',16.1,18.35,.35,.25),('nobody',18.9,21.75,.4,.25),('every',60.35,62.85,.4,.3),('hears',63.3,65.85,.4,.15),('wake',88.3,92.2,.7,.5),('logo',97.6,106.6,1.8,.9),('sub',99.8,106.6,1.4,.9),('end',107.0,109.9,.5,.6)]
FADE=[(3,4.3,0,1),(79.5,80.1,0,1),(96,97.6,0,1),(105.9,106.9,1,0)]  # picture only
ss=lambda x:(lambda t:t*t*(3-2*t))(min(1,max(0,x)))
_t={}
def png(k):
    if k not in _t: a=np.asarray(Image.open(f'{TT}/{k}.png').convert('RGBA')).astype(np.float32)/255; _t[k]=(a[...,:3]*255,a[...,3:])
    return _t[k]
def frame(i):
    t=(i+.5)/FPS; im=np.zeros((H,W,3),np.float32)
    for c in E['cuts']:
        a=round(c['at']*FPS); b=a+round(c['d']*FPS)
        if a<=i<b:
            k=round(c['i']*FPS)+i-a; p=f"{F}/{c['s']}_{k:04d}.jpg"
            if not os.path.exists(p): p=f"{F}/{c['s']}_{k-1:04d}.jpg"
            q=Image.open(p).convert('RGB'); q=q if q.size==(W,h) else q.resize((W,h)); g=1.
            for u,v,x,y in FADE:
                if u<=t<=v or (y==0 and t>v and t<v+2): g=x+(y-x)*ss((t-u)/(v-u))
            im[Y0:Y0+h]=np.asarray(q).astype(np.float32)*g
    for k,u,v,fi,fo in TX:
        if u<=t<=v: c,a=png(k); al=a*(ss((t-u)/fi)*ss((v-t)/fo)); im=im*(1-al)+c*al
    return np.clip(im+.5,0,255).astype(np.uint8).tobytes()
if __name__=='__main__':
    if len(sys.argv)>5: # contact frames only
        for s in sys.argv[5].split(','): i=int(float(s)*FPS); Image.frombytes('RGB',(W,H),frame(i)).save(f'{OUT}_{s}.jpg',quality=92)
        sys.exit()
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',AU,'-map','0:v','-map','1:a','-c:v','libx264','-preset','slow','-crf','24','-tune','film','-maxrate','6500k','-bufsize','13M','-pix_fmt','yuv420p','-profile:v','high','-level','4.1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','-shortest',OUT],stdin=subprocess.PIPE)
    with Pool(4) as P:
        for b in P.imap(frame,range(N),chunksize=6): p.stdin.write(b)
    p.stdin.close(); p.wait(); print('done',p.returncode)
