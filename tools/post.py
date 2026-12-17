import sys,re,os; sys.path.insert(0,'/home/claude/work')
import numpy as np, tp
from PIL import Image
from runs import ocr_words, group_runs
CFG={'pub-dashboard':(557,2093,94),'ed-dashboard':(557,2093,99),'upload-widget':(152,2008,82),'pub-reviews':(1033,2800,94)}
WARN=np.array([232,199,102.]); RED=np.array([242,154,152.]); DT=np.array([13,9,3.])
def tint_row(A,xa,xb,y0,y1):
    for y in range(y0,y1):
        seg=A[y,xa:xb]
        q=(seg//4).astype(np.int32); key=q[:,0]*4096+q[:,1]*64+q[:,2]
        vals,cnt=np.unique(key,return_counts=True); k=vals[np.argmax(cnt)]; bg=seg[key==k].mean(0)
        md=np.abs(seg-bg).max(1)
        wgt=np.clip(1-md/36.,0,1)[:,None]
        A[y,xa:xb]=np.clip(seg+DT[None,:]*wgt,0,255)
def recolor(A,x0,x1,y0,y1,newc):
    seg=A[y0:y1,x0:x1]
    bg=np.median(A[y0:y1,max(0,x0-30):x0],axis=1) if x0>30 else seg[:,0]
    # row-wise bg from mode over wider window
    bgs=np.zeros((y1-y0,3))
    for i,y in enumerate(range(y0,y1)):
        w=A[y,max(0,x0-30):x1+30]; q=(w//4).astype(np.int32); key=q[:,0]*4096+q[:,1]*64+q[:,2]
        vals,cnt=np.unique(key,return_counts=True); bgs[i]=w[key==vals[np.argmax(cnt)]].mean(0)
    d=seg-bgs[:,None,:]
    L=np.abs(d).sum(2); i=np.unravel_index(np.argmax(L),L.shape); v=seg[i]-bgs[i[0]]
    a=np.clip((d*v).sum(2)/((v*v).sum()+1e-9),0,1)[...,None]
    A[y0:y1,x0:x1]=bgs[:,None,:]+(seg-bgs[:,None,:])*(1-a)+a*(newc-bgs[:,None,:])
def run(name,src):
    xa,xb,pitch=CFG[name]
    im=Image.open(src).convert('RGB'); A=np.asarray(im,float).copy()
    W=ocr_words(im); R=group_runs(W); n=0
    for r in R:
        m=re.search(r'\((\d+)d left\)',r['text'])
        if not m: continue
        N=int(m.group(1))
        if N>7 or not (xa<=r['x0']<xb): continue
        yc=(r['y0']+r['y1'])//2; y0=yc-pitch//2+2; y1=yc+pitch//2-1
        # recolour date text + icon (icon = cluster left of run)
        ic=tp.ink_cols(A,r['y0']-2,r['y1']+2,max(0,r['x0']-44),r['x0']-2,th=40)
        idx=np.where(ic)[0]; x0=r['x0']
        if len(idx): x0=max(0,r['x0']-44)+idx[0]
        recolor(A,x0-2,r['x1']+4,r['y0']-6,r['y1']+7,WARN)
        tint_row(A,xa,xb,y0,y1); n+=1; print('  urgent row',N,yc,'icon' if len(idx) else '')
    return A
if __name__=='__main__':
    for name in CFG:
        src=f'/home/claude/work/out/shots/{name}.png'
        A=run(name,src); Image.fromarray(np.clip(A,0,255).astype('uint8')).save(src)
