import sys, re, os, numpy as np
sys.path.insert(0,'/home/claude/work')
from PIL import Image
import tp, eng
from runs import ocr_words, group_runs
LANG={'ES':'Spanish','FR':'French','DE':'German','EN':'English'}
CTRY={'ES':'Spain','FR':'France','DE':'Germany','UK':'United Kingdom'}
CODE=r'(ES|FR|DE|EN|UK)'
def rules(w,r,prev):
    t=w['t']; rt=r['text']
    m=re.fullmatch(r'\((\d+)d\)',t)
    if m: return ('rep','(%sd left)'%m.group(1),{})
    m=re.fullmatch(r'\('+CODE+r'\)(\.?)',t)
    if m:
        code,dot=m.group(1),m.group(2)
        if prev and re.fullmatch(r'(Spain|France|Germany|Kingdom)',prev['t']): return ('del' if not dot else 'attach',dot,{})
        if code=='UK': return None
        return ('rep','(%s)%s'%(LANG[code],dot),{})
    m=re.fullmatch(CODE+r'(,?)',t)
    if m:
        code,com=m.group(1),m.group(2)
        if re.search(r'(PREMIERES|READY) IN',rt): return ('rep',CTRY.get(code,code).upper()+com,dict(tracks=(1.0,1.5,2.0)))
        if 'testing in' in rt: return ('rep',CTRY[code]+com,{})
        if 'audio' in rt or 'fallback' in rt or 'Synopsis' in rt or 'Subtitles' in rt: return ('rep',LANG.get(code,code)+com,{})
        if len(rt)<=3 and code in LANG: return ('rep',LANG[code],{})   # lone language cell
    return None
def attach_op(A,w,r,dot):
    # replace '(ES).' by '.' glued to previous word
    return eng.word_op(A,w,r,dot,attach=True)
def apply_ops(A,W,skip=lambda w,r:False):
    R=group_runs(W); n=0
    for r in R:
        ws=sorted(r['words'],key=lambda w:w['x'])
        for i,w in sorted(enumerate(ws),key=lambda t:-t[1]['x']):
            if skip(w,r): continue
            prev=ws[i-1] if i>0 else None
            op=rules(w,r,prev)
            if not op: continue
            kind,new,kw=op
            if kind=='del': ok=eng.word_op(A,w,r,'',**kw)
            elif kind=='attach': ok=eng.word_op(A,w,r,new,attach=True,**kw)
            else: ok=eng.word_op(A,w,r,new,**kw)
            n+=1; print('  op',kind,w['t'],'->',new,(w['x'],w['y']))
    return n

def push(A,y0,y1,xa,dx,xend):
    tp.shift_band(A,y0,y1,xa,xend-dx,dx)

def find_cluster_left(A,y,x_from,y0,y1,bg=None,gap=9,maxw=140):
    """scan left from x_from for the cluster of non-bg columns (a pill); return (left,right)"""
    bg=A[y0:y1,x_from-2]
    c=tp.ink_cols(A,y0,y1,max(0,x_from-maxw),x_from,th=18,bg=bg)
    idx=np.where(c)[0]
    if len(idx)==0: return None
    base=max(0,x_from-maxw); right=idx[-1]; left=right; 
    for k in idx[::-1][1:]:
        if left-k>gap: break
        left=k
    return base+left,base+right

def selector_fix(A,W):
    R=group_runs(W)
    for r in R:
        sp=[w for w in r['words'] if w['t']=='Spain']
        if sp and r['y0']<240 and r['x0']>1500:
            w=sp[0]; cy=w['y']+w['h']//2
            cl=find_cluster_left(A,0,w['x']-3,cy-6,cy+6)
            if not cl: print('  !! no selector pill'); return
            pl,pr=cl; print('  selector pill',cl,'Spain at',w['x'])
            y0,y1=cy-23,cy+23
            sx0=w['x']-2; sx1=w['x']+w['w']+3
            seg=A[y0:y1,sx0:sx1].copy()
            bg=tp.rowbg(A,pl-2,sx1+1,y0,y1,win=60)
            A[y0:y1,pl-2:sx1+1]=bg[:,None,:]
            A[y0:y1,pl+10:pl+10+seg.shape[1]]=seg
            return
def deliveries_fix(A,W,x_badge=2170,x_text=2240,xend=2700):
    # remove the country code badges of the Deliveries list, text moves to the badge position
    R=group_runs(W)
    ys=sorted(w['y'] for r in R for w in r['words'] if w['t'] in('ES','DE','FR','UK') and w['x']>2150 and w['x']<2230)
    for y in ys:
        y0,y1=y-34,y+68
        tx=min(w['x'] for r in R for w in r['words'] if y-30<=w['y']<=y+60 and w['x']>=2230)
        dx=-(tx-2178)
        tp.shift_band(A,y0,y1,tx-6,xend,dx+0)
        print('  delivery row',y,'shift',dx)
def chip_stretch(A,w,new,reach=120,tracks=(0.5,1.0,1.5)):
    """stretch a small rounded chip around OCR word w so that it holds `new` (text drawn in the fitted style)"""
    H,Wd,_=A.shape; ym=w['y']+w['h']//2
    y0,y1=w['y']-26,w['y']+w['h']+26
    box=(w['x']-6,w['y']-8,w['x']+w['w']+6,w['y']+w['h']+9)
    a_,fg_=tp.alpha_of(A,box)
    mk=np.zeros_like(a_); mk[:, 3:3+w['w']+6]=1
    ib=tp.ink_bbox(a_*mk)
    f=dict(size=21.0,wt=500,tr=0.8,fg=fg_,by=ib[3]+0,score=1)
    inner=A[ym,w['x']-3].copy()
    def edge(d):
        x=w['x']-4 if d<0 else w['x']+w['w']+4
        for k in range(40):
            xx=x+d*k
            if np.abs(A[ym,xx]-inner).sum()>18: return xx
    L,R=edge(-1),edge(1)
    cx0=L-2; cx1=R+3      # outer chip x range (approx incl. border)
    padl=w['x']-cx0; padr=cx1-(w['x']+w['w'])
    nl,nw=eng.new_ink(new,f['size'],f['wt'],f['tr'])
    dw=int(round(padl+padr+nw-(cx1-cx0)))
    # 1 erase old text with interior colour
    ty0,ty1=w['y']-3,w['y']+w['h']+4
    for yy in range(ty0,ty1): A[yy,w['x']-3:w['x']+w['w']+3]=A[yy,cx0+9]
    # 2 widen at the centre
    xm=(cx0+cx1)//2
    tp.shift_band(A,y0,y1,xm,cx1+reach,dw)
    # 3 draw text centred in the new chip
    ncx0,ncx1=cx0,cx1+dw
    left=(ncx0+ncx1)/2-nw/2
    tp.draw_text(A,left-nl,(w['y']-8)+f['by'],new,f['size'],f['wt'],f['fg'],f['tr'])
    print('  chip',w['t'],'->',new,(cx0,cx1),'dw',dw)
    return dw
