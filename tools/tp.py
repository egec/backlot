import os, subprocess, re, numpy as np
from PIL import Image, ImageDraw, ImageFont
FONT=os.path.expanduser('~/.fonts/Manrope[wght].ttf')
_fc={}
def font(size,wt):
    k=(round(size*2),wt)
    if k not in _fc:
        f=ImageFont.truetype(FONT,round(size*2)/2 if False else size)
        try: f.set_variation_by_axes([wt])
        except Exception: pass
        _fc[k]=f
    return _fc[k]
def lum(a): return a[...,0]*0.299+a[...,1]*0.587+a[...,2]*0.114
def rowbg(A,x0,x1,y0,y1,side='both',win=36):
    """per-row background: median over a wide window around [x0,x1) (text pixels are a minority)"""
    H,W,_=A.shape; out=np.zeros((y1-y0,3),float)
    for i,y in enumerate(range(y0,y1)):
        segs=[]
        if side in('both','left'): segs.append(A[y,max(0,x0-win):x0])
        if side in('both','right'): segs.append(A[y,x1:min(W,x1+win)])
        c=np.concatenate([g for g in segs if len(g)],0) if any(len(g) for g in segs) else A[y,x0:x0+1]
        out[i]=np.median(c,0)
    return out
def render_mask(s,size,wt,w,h,ox,by,tracking=0):
    m=Image.new('L',(w,h),0); d=ImageDraw.Draw(m); f=font(size,wt)
    if tracking==0: d.text((ox,by),s,font=f,fill=255,anchor='ls')
    else:
        x=ox
        for ch in s:
            d.text((x,by),ch,font=f,fill=255,anchor='ls'); x+=f.getlength(ch)+tracking
    return np.asarray(m,float)/255
def alpha_of(A,box,pad=0):
    x0,y0,x1,y1=box; W=A.shape[1]
    crop=A[y0:y1,x0:x1]
    bg=np.median(A[y0:y1,max(0,x0-44):min(W,x1+44)],axis=1)[:,None,:]
    d=crop-bg
    L=np.abs(d).sum(2)
    idx=np.argsort(L.ravel())[-max(3,int(L.size*0.01)):]
    ys,xs=np.unravel_index(idx,L.shape); fg=crop[ys,xs].mean(0)
    i=np.unravel_index(np.argmax(L),L.shape)
    v=crop[i]-bg[i[0],0]; n=(v*v).sum()+1e-9
    a=np.clip((d*v).sum(2)/n,0,1)
    return a,fg
def ink_bbox(a,th=0.3):
    ys,xs=np.where(a>th)
    if len(xs)==0: return None
    return xs.min(),ys.min(),xs.max()+1,ys.max()+1
def _ink(m,th=0.3):
    ys,xs=np.where(m>th)
    if len(xs)==0: return None
    return xs.min(),ys.min(),xs.max()+1,ys.max()+1
def render_at(s,size,wt,w,h,ib,tr=0):
    """render s so that its ink bbox left/bottom align with ib (observed ink bbox); returns mask and (ox,by)"""
    f=font(size,wt)
    big=Image.new('L',(int(f.getlength(s)+len(s)*abs(tr)+80),int(size*3)),0); d=ImageDraw.Draw(big)
    base=int(size*2); x=20
    if tr==0: d.text((x,base),s,font=f,fill=255,anchor='ls')
    else:
        for ch in s:
            d.text((x,base),ch,font=f,fill=255,anchor='ls'); x+=f.getlength(ch)+tr
    bm=np.asarray(big,float)/255; bb=_ink(bm)
    if bb is None: return None
    ox=ib[0]-bb[0]+20; by=ib[3]-bb[3]+base
    m=render_mask(s,size,wt,w,h,ox,by,tr)
    return m,ox,by,bb[2]-bb[0]
def fit(A,s,box,wts=(400,500),tracks=(0,),sizes=None,margin=0.03,inner=None):
    """fit Manrope style of known string s inside box. returns dict(size,wt,ox,by,tr,fg,score) in box coords"""
    x0,y0,x1,y1=box; w,h=x1-x0,y1-y0
    a,fg=alpha_of(A,box)
    if inner is not None:
        ix0,iy0,ix1,iy1=[int(v) for v in inner]; mk=np.zeros_like(a); mk[max(0,iy0-y0):max(0,iy1-y0),max(0,ix0-x0):max(0,ix1-x0)]=1; a=a*mk
    ib=ink_bbox(a)
    if ib is None: return None
    ow=ib[2]-ib[0]
    am=a-a.mean(); an=np.sqrt((am**2).sum())+1e-9
    best=None
    for wt in wts:
      for tr in tracks:
        for sz in (sizes or np.arange(14,44,0.5)):
            r=render_at(s,sz,wt,w,h,ib,tr)
            if r is None: continue
            m,ox,by,iw=r
            if abs(iw-ow)>2.5: continue
            mm=m-m.mean(); sc=(am*mm).sum()/(an*np.sqrt((mm**2).sum())+1e-9)
            if best is None or sc>best['score']+(margin if wt!=wts[0] else 0): best=dict(size=float(sz),wt=wt,tr=tr,ox=int(ox),by=int(by),fg=fg,score=float(sc))
    return best
def draw_text(A,x,by,s,size,wt,fg,tr=0,bgrows=None,x0=None,y0=None):
    """alpha-composite string s at absolute (x,by baseline) into float array A using row-wise bg"""
    H,W,_=A.shape; f=font(size,wt)
    wd=int(f.getlength(s)+len(s)*abs(tr)+8); top=int(size*1.6); bot=int(size*0.6)
    m=Image.new('L',(wd,top+bot),0); d=ImageDraw.Draw(m); xx=2
    if tr==0: d.text((xx,top),s,font=f,fill=255,anchor='ls')
    else:
        for ch in s: d.text((xx,top),ch,font=f,fill=255,anchor='ls'); xx+=f.getlength(ch)+tr
    m=np.asarray(m,float)/255
    X0=int(round(x))-2; Y0=int(round(by))-top
    for j in range(m.shape[0]):
        y=Y0+j
        if y<0 or y>=H: continue
        xs0=max(0,X0); xs1=min(W,X0+m.shape[1])
        if xs1<=xs0: continue
        row=m[j,xs0-X0:xs1-X0][:,None]
        A[y,xs0:xs1]=A[y,xs0:xs1]*(1-row)+np.array(fg)[None,:]*row
    return wd
def erase(A,box,pad=1):
    """fill box with per-row background from left/right neighbours"""
    x0,y0,x1,y1=box; x0-=pad;x1+=pad;y0-=pad;y1+=pad
    bg=rowbg(A,x0,x1,y0,y1)
    A[y0:y1,x0:x1]=bg[:,None,:]
def shift_band(A,y0,y1,xa,xb,dx):
    """move columns [xa,xb) right by dx in rows y0..y1 (dx may be negative); vacated area filled by replicate of col xa-1"""
    seg=A[y0:y1,xa:xb].copy()
    if dx>0:
        A[y0:y1,xa+dx:xb+dx]=seg
        A[y0:y1,xa:xa+dx]=A[y0:y1,xa-1:xa]
    else:
        A[y0:y1,xa+dx:xb+dx]=seg
        A[y0:y1,xb+dx:xb]=A[y0:y1,xb:xb+1]

def col_ink(A,x,y0,y1,bg,th=22):
    d=np.abs(A[y0:y1,x]-bg[:,None,:][:,0]).sum(1)
    return (d>th).any()
def ink_cols(A,y0,y1,xa,xb,th=22,bg=None):
    """boolean per column: any pixel in rows y0..y1 deviating from the row-wise background"""
    W=A.shape[1]
    if bg is None:
        a0=max(0,xa-60); a1=min(W,xb+60); bg=np.median(A[y0:y1,a0:a1],axis=1)
    d=np.abs(A[y0:y1,xa:xb]-bg[:,None,:]).sum(2)
    return (d>th).any(0)
def run_extent(A,y0,y1,x_from,gapT,maxlen=700,bg=None):
    """text run starting within gapT of x_from: returns (first_ink_x,last_ink_x) or None"""
    W=A.shape[1]; xb=min(W,x_from+maxlen)
    c=ink_cols(A,y0,y1,x_from,xb,bg=bg)
    idx=np.where(c)[0]
    if len(idx)==0 or idx[0]>=gapT: return None
    last=idx[0]
    for k in idx[1:]:
        if k-last>=gapT: break
        last=k
    return x_from+idx[0],x_from+last
def left_bg(A,y0,y1,x):
    """row background taken just left of x (clean area); None if not uniform"""
    W=A.shape[1]; a0=max(0,x-14); a1=max(a0+1,x-4)
    seg=A[y0:y1,a0:a1]
    if seg.shape[1]<2: return None
    if seg.std(1).max()>6: return None
    return np.median(seg,1)

def mode_bg(A,y0,y1,xa,xb):
    """per-row most frequent colour in [xa,xb) (quantised) = background"""
    W=A.shape[1]; xa=max(0,xa); xb=min(W,xb)
    seg=A[y0:y1,xa:xb]; out=np.zeros((y1-y0,3))
    q=(seg//4).astype(np.int32); key=q[...,0]*4096+q[...,1]*64+q[...,2]
    for i in range(y1-y0):
        vals,cnt=np.unique(key[i],return_counts=True); k=vals[np.argmax(cnt)]
        m=key[i]==k; out[i]=seg[i][m].mean(0)
    return out
