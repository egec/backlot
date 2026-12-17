import subprocess,sys,numpy as np
def frames(path,w,h,sw=257,sh=161):
    cmd=['ffmpeg','-v','error','-i',path,'-vf',f'scale={sw}:{sh}:flags=area,format=gray','-f','rawvideo','-']
    p=subprocess.Popen(cmd,stdout=subprocess.PIPE); n=sw*sh
    while True:
        b=p.stdout.read(n)
        if len(b)<n: break
        yield np.frombuffer(b,np.uint8).astype(np.int16).reshape(sh,sw)
for name in sys.argv[1:]:
    prev=None; cnt=0; tot=0; segs=[]
    for f in frames(f'/home/claude/backlot/{name}.mp4',0,0):
        tot+=1
        if prev is None or (np.abs(f-prev)>20).sum()>=2:
            cnt+=1; prev=f
    print(name,tot,'distinct',cnt)
