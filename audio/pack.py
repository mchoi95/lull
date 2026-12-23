# wav -> mp3 -> one text pack (name \t base64 per line) that index.html carries in an inert script tag
import subprocess, glob, os, base64, sys
from multiprocessing.pool import ThreadPool
S='/tmp/claude-0/s/867301911034/scratchpad/'; O=S+'mp3/'; os.makedirs(O,exist_ok=True)
J=[]
for k,d in (('m','wav'),('s','sfx'),('l','loop')):
    for f in sorted(glob.glob(S+d+'/*.wav')): n=k+'_'+os.path.basename(f)[:-4]; J.append((n,f,k))
def enc(j):
    n,f,k=j; o=O+n+'.mp3'
    if not os.path.exists(o) or os.path.getmtime(o)<os.path.getmtime(f):
        ch=int(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=channels','-of','csv=p=0',f]).strip()); q={'m':['-ar','32000','-abr','1','-b:a','68k'],'s':['-ar','44100','-abr','1','-b:a','80k' if ch==2 else '56k'],'l':['-ar','32000','-abr','1','-b:a','64k' if ch==2 else '48k']}[k]
        subprocess.check_call(['ffmpeg','-v','error','-y','-i',f,'-map_metadata','-1','-c:a','libmp3lame',*q,'-compression_level','0','-write_xing','1',o])
    return n,os.path.getsize(o)
R=ThreadPool(4).map(enc,J); 
with open('assets/sound.txt','w') as w:
    for n,_ in R: w.write(n+'\t'+base64.b64encode(open(O+n+'.mp3','rb').read()).decode()+'\n')
for k in 'msl': print(k,sum(z for n,z in R if n[0]==k)/1e6,'MB')
print('pack',os.path.getsize('assets/sound.txt')/1e6)
