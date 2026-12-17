import numpy as np, re, sys
from PIL import Image, ImageDraw
import tp
from runs import ocr_words, group_runs
LOG=[]
def log(*a):
    LOG.append(' '.join(str(x) for x in a)); print(*a)

def new_ink(new,size,wt,tr):
    f=tp.font(size,wt)
    m=Image.new('L',(int(f.getlength(new)+len(new)*abs(tr)+60),int(size*3)),0); d=ImageDraw.Draw(m); xx=20
    if tr==0: d.text((xx,int(size*2)),new,font=f,fill=255,anchor='ls')
    else:
        for ch in new: d.text((xx,int(size*2)),ch,font=f,fill=255,anchor='ls'); xx+=f.getlength(ch)+tr
    nb=tp._ink(np.asarray(m,float)/255)
    return nb[0]-20, nb[2]-nb[0]   # ink left offset from origin, ink width

def word_op(A,w,run,new,tracks=(0,),align='auto',attach=False,wts=(400,500),minfit=0.7,fgover=None,old=None,style=None):
    old=old or w['t']; H,Wd,_=A.shape
    bx0=max(0,w['x']-8); by0=max(0,w['y']-12); bx1=min(Wd,w['x']+w['w']+8); by1=min(H,w['y']+w['h']+14)
    box=(bx0,by0,bx1,by1)
    core=re.sub(r'[^A-Za-z0-9]','',old)
    f=dict(style) if style else None
    if f is None and len(core)<=3:
        others=[o for o in run['words'] if o is not w and len(re.sub(r'[^A-Za-z]','',o['t']))>=4 and o['conf']>60]
        others.sort(key=lambda o:-len(o['t']))
        best_=None
        for o in others[:3]:
            ob=(max(0,o['x']-8),max(0,o['y']-12),min(Wd,o['x']+o['w']+8),min(H,o['y']+o['h']+14))
            fo=tp.fit(A,o['t'],ob,wts=wts,tracks=tracks,inner=(o['x']-3,o['y']-3,o['x']+o['w']+3,o['y']+o['h']+3))
            if fo and fo['score']>=0.7 and (best_ is None or fo['score']>best_[0]['score']): best_=(fo,ob)
        if best_:
            fo,ob=best_
            f=dict(size=fo['size'],wt=fo['wt'],tr=fo['tr'],fg=fo['fg'],score=fo['score'],by=(ob[1]+fo['by'])-by0,ox=0)
    if f is None: f=tp.fit(A,old,box,wts=wts,tracks=tracks,inner=(w['x']-3,w['y']-3,w['x']+w['w']+3,w['y']+w['h']+3))
    if f is None: log('  !! no fit',old,w['x'],w['y']); return False
    if f['score']<minfit: log('  ?? low fit',old,round(f['score'],2),w['x'],w['y'])
    a,fg=tp.alpha_of(A,box)
    _mk=np.zeros_like(a); _mk[max(0,w['y']-3-by0):max(0,w['y']+w['h']+3-by0),max(0,w['x']-3-bx0):max(0,w['x']+w['w']+3-bx0)]=1
    ib=tp.ink_bbox(a*_mk)
    ax0,ax1=bx0+ib[0],bx0+ib[2]; ay0,ay1=by0+ib[1],by0+ib[3]
    BY=by0+f['by']; size=f['size']; wt=f['wt']; tr=f['tr']
    fg=fgover if fgover is not None else f['fg']
    band0=max(0,min(run['y0'],ay0)-3); band1=min(H,max(run['y1'],ay1)+4)
    gapT=max(14,int(size*0.9)); sp=int(round(size*0.3))
    bg0=tp.mode_bg(A,band0,band1,ax0-90,ax1+90)
    tail=tp.run_extent(A,band0,band1,ax1+2,gapT,bg=bg0)
    head=None
    if run['x0']<ax0-3:
        lo=max(0,ax0-int(size*2.2)); c=tp.ink_cols(A,band0,band1,lo,ax0-1,bg=bg0); idx=np.where(c)[0]
        if len(idx): head=lo+idx[-1]
    if new: nl,nw=new_ink(new,size,wt,tr)
    else: nl,nw=0,0
    old_w=ax1-ax0
    bg=tp.rowbg(A,ax0-2,ax1+2,band0,band1,win=60)
    dxg=nw-old_w
    if align=='auto':
        if tail:
            t1_=tail[1]; nx=tp.ink_cols(A,band0,band1,t1_+gapT-4,min(Wd,t1_+260),bg=bg0); ix=np.where(nx)[0]
            free=(gapT-4+ix[0]) if len(ix) else 9999
            align='right' if (dxg>0 and free<dxg+10 and head is not None) else 'left'
        else:
            seg=tp.ink_cols(A,band0,band1,ax1+2,min(Wd,ax1+220),bg=bg0); idx=np.where(seg)[0]
            room=(idx[0]+2) if len(idx) else 9999
            align='right' if (dxg>0 and room<dxg+14 and head is not None) else 'left'
    if align=='left':
        new_left = ((head+1+1) if (attach and head is not None) else ax0) if new else ((head+1+sp) if head is not None else ax0)
        if tail:
            t0,t1=tail; seg=A[band0:band1,t0:t1+1].copy()
            t_new0 = (new_left+nw+(t0-ax1)) if new else new_left
            clr0=min(new_left,ax0)-1; clr1=max(ax1,t1)+3
            # collision check beyond the run
            tn1=t_new0+(t1-t0)
            if tn1>t1:
                nxt=tp.ink_cols(A,band0,band1,t1+gapT-4,min(Wd,t1+260),bg=bg0); idx=np.where(nxt)[0]
                if len(idx) and t1+gapT-4+idx[0]<tn1+10: log('  !! COLLISION',old,'->',new,w['x'],w['y'],'free',t1+gapT-4+idx[0]-t1,'need',tn1-t1)
            A[band0:band1,clr0:min(Wd,clr1)]=bg[:,None,:] if False else tp.rowbg(A,clr0,min(Wd,clr1),band0,band1,win=60)[:,None,:]
            wmax=min(Wd,t_new0+seg.shape[1])
            A[band0:band1,t_new0:wmax]=seg[:,:wmax-t_new0]
        else:
            clr0=(new_left if not new else ax0)-1
            A[band0:band1,clr0:ax1+3]=bg[:,None,:]
        if new: tp.draw_text(A,new_left-nl,BY,new,size,wt,fg,tr)
    else:   # right aligned: keep right edge fixed, move head
        hs=None
        lo=max(0,run['x0']-4); hs=lo
        if new:
            seg=A[band0:band1,hs:ax0-1].copy()
            clr=(hs,ax1+3); sh=-(nw-old_w)
            A[band0:band1,clr[0]:clr[1]]=tp.rowbg(A,clr[0],clr[1],band0,band1,win=60)[:,None,:]
            A[band0:band1,hs+sh:hs+sh+seg.shape[1]]=seg
            tp.draw_text(A,ax1-nw-nl,BY,new,size,wt,fg,tr)
        else:
            if head is None: A[band0:band1,ax0-1:ax1+3]=bg[:,None,:]; return True
            seg=A[band0:band1,hs:head+1].copy(); sh=ax1-head
            A[band0:band1,hs:ax1+3]=tp.rowbg(A,hs,ax1+3,band0,band1,win=60)[:,None,:]
            A[band0:band1,hs+sh:hs+sh+seg.shape[1]]=seg
    return True
