import sys,os,glob; sys.path.insert(0,'/home/claude/work')
import numpy as np, shots, eng, tp
from PIL import Image
from runs import ocr_words, group_runs
SRC='/home/claude/backlot'
OUT='/home/claude/work/out'; os.makedirs(OUT+'/shots',exist_ok=True); os.makedirs(OUT+'/proto',exist_ok=True)
CFG={
 'shots/v2/season-assets.webp':dict(pushes=[(285,365,853,42,1700)],chips=True,selector=True),
 'shots/v2/upload-widget.webp':dict(pushes=[(285,365,853,42,1700),(596,1388,497,52,2008),(596,1388,862,61,2008)],selector=True),
 'shots/v2/pub-dashboard.webp':dict(deliveries=True),
 'shots/v2/ed-workspace.webp':dict(pushes=[(440,1110,2395,46,2800)]),
 'shots/v2/reject.webp':dict(pushes=[(295,390,855,52,1500),(560,640,2272,56,2730)]),
 'proto/rejection/ac.webp':dict(pushes=[(295,390,855,52,1500)],enstyle=True),
 'proto/rejection/rc.webp':dict(pushes=[(295,390,855,52,1500)]),
 'proto/rejection/cs.webp':dict(pushes=[(295,390,855,52,1500)]),
 'proto/rejection/sc.webp':dict(pushes=[(295,390,855,52,1500),(560,640,2272,56,2730)]),
 'proto/rejection/cr.webp':dict(pushes=[(295,390,855,52,1500),(560,640,2272,56,2730),(675,735,1257,56,1840)]),
 'proto/versions/v2.webp':dict(pushes=[(295,390,855,52,1500),(560,640,2272,56,2730)]),
 'proto/versions/v1.webp':dict(pushes=[(295,390,820,52,1500)]),
 'shots/v2/ed-dashboard.webp':dict(dropfr=True),
 'shots/v2/pub-reviews.webp':dict(pushes=[(450,1105,2392,46,2800)]),
}
def do(rel):
    cfg=CFG.get(rel,{}); path=f'{SRC}/{rel}'
    im=Image.open(path).convert('RGB'); A=np.asarray(im,float).copy()
    print('==',rel)
    for (y0,y1,xa,dx,xe) in cfg.get('pushes',[]): shots.push(A,y0,y1,xa,dx,xe)
    if cfg.get('pushes'): im2=Image.fromarray(np.clip(A,0,255).astype('uint8'))
    else: im2=im
    W=ocr_words(im2)
    sk=lambda w,r:False
    if cfg.get('chips'): sk=lambda w,r: w['t']=='ES' and w['y']>1400
    if cfg.get('deliveries'): sk=lambda w,r: w['t'] in ('ES','DE','FR','UK') and 2150<w['x']<2230
    if cfg.get('enstyle'):
        cim=Image.open(f'{SRC}/proto/rejection/cr.webp').convert('RGB'); CA=np.asarray(cim,float)
        cw=[w for w in ocr_words(cim) if w['t']=='(EN)' and w['y']>1500][0]
        cb=(cw['x']-8,cw['y']-12,cw['x']+cw['w']+8,cw['y']+cw['h']+14)
        cf=tp.fit(CA,'(EN)',cb,wts=(400,500),inner=(cw['x']-3,cw['y']-3,cw['x']+cw['w']+3,cw['y']+cw['h']+3))
        print('  EN style from cr',cf['size'],cf['wt'],round(cf['score'],2))
        sk0=sk; sk=lambda w,r: sk0(w,r) or w['t']=='(EN)'
        wen=[w for w in W if w['t']=='(EN)' and w['y']>1700][0]
        rr=[r for r in shots.group_runs(W) if wen in r['words']][0]
        bx=(wen['x']-8,wen['y']-12,wen['x']+wen['w']+8,min(1800,wen['y']+wen['h']+14))
        _a,_fg=tp.alpha_of(A,bx); cf=dict(cf); cf['fg']=_fg
        eng.word_op(A,wen,rr,'(English)',style=cf)
    n=shots.apply_ops(A,W,skip=sk)
    if cfg.get('selector'): shots.selector_fix(A,W)
    if cfg.get('chips'):
        for w in sorted([w for w in W if w['t']=='ES' and w['y']>1400],key=lambda w:-w['x']): shots.chip_stretch(A,w,'Spain')
    if cfg.get('deliveries'): shots.deliveries_fix(A,W)
    if cfg.get('dropfr'):
        w={'x':1466,'y':1004,'w':44,'h':22,'t':'(FR)','conf':90}
        r={'x0':1338,'x1':1510,'y0':1004,'y1':1025,'words':[w],'text':'Left off S4-E7 (FR)'}
        eng.word_op(A,w,r,'')
    out=OUT+'/'+rel.replace('shots/v2/','shots/').replace('proto/','proto/')
    os.makedirs(os.path.dirname(out),exist_ok=True)
    Image.fromarray(np.clip(A,0,255).astype('uint8')).save(out.replace('.webp','.png'))
    return n
if __name__=='__main__':
    for rel in sys.argv[1:]: do(rel)
