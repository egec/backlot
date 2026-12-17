import sys,numpy as np,cv2
from PIL import Image
def review(orig,new,out,maxh=14):
    a=np.asarray(Image.open(orig).convert('RGB'),float); b=np.asarray(Image.open(new).convert('RGB'),float)
    d=(np.abs(a-b).sum(2)>25).astype(np.uint8)
    d=cv2.dilate(d,np.ones((25,90),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(d)
    boxes=[tuple(st[i][:4]) for i in range(1,n) if st[i][4]>400]
    boxes.sort(key=lambda t:(t[1]//60,t[0]))
    tiles=[]
    for (x,y,w,h) in boxes[:maxh]:
        x0=max(0,x-10);y0=max(0,y-6);x1=min(a.shape[1],x+w+10);y1=min(a.shape[0],y+h+6)
        t=np.concatenate([a[y0:y1,x0:x1],np.full((4,x1-x0,3),90.),b[y0:y1,x0:x1]],0)
        tiles.append(Image.fromarray(t.astype('uint8')))
    W=max(t.width for t in tiles); H=sum(t.height+10 for t in tiles)
    c=Image.new('RGB',(W,H),(60,0,60)); y=0
    for t in tiles: c.paste(t,(0,y)); y+=t.height+10
    c.save(out); print(len(boxes),'regions',c.size)
review(sys.argv[1],sys.argv[2],sys.argv[3])
