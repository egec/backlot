import subprocess,os,re,sys,glob
from PIL import Image
def ocr_words(img,psm=11):
    tmp=f'/tmp/_r{os.getpid()}.png'; img.save(tmp)
    out=subprocess.run(['tesseract',tmp,'-','--psm',str(psm),'tsv'],capture_output=True,text=True).stdout
    W=[]
    for l in out.split('\n')[1:]:
        c=l.split('\t')
        if len(c)<12 or not c[11].strip(): continue
        W.append(dict(x=int(c[6]),y=int(c[7]),w=int(c[8]),h=int(c[9]),conf=float(c[10]),t=c[11]))
    return W
def group_runs(W,gap=0.9):
    """group words into runs: same line (center y within 0.6 h) and x gap < gap*h"""
    W=sorted(W,key=lambda w:(w['y']+w['h']/2,w['x']))
    runs=[]
    for w in sorted(W,key=lambda w:w['x']):
        cy=w['y']+w['h']/2; placed=False
        for r in runs:
            ref=r['words'][-1]; rcy=ref['y']+ref['h']/2; hh=max(ref['h'],w['h'],14)
            if abs(cy-rcy)<0.55*hh and 0<=w['x']-(ref['x']+ref['w'])<gap*hh*1.2:
                r['words'].append(w); placed=True; break
        if not placed: runs.append(dict(words=[w]))
    for r in runs:
        ws=r['words']; r['text']=' '.join(w['t'] for w in ws)
        r['x0']=min(w['x'] for w in ws); r['x1']=max(w['x']+w['w'] for w in ws)
        r['y0']=min(w['y'] for w in ws); r['y1']=max(w['y']+w['h'] for w in ws)
    return sorted(runs,key=lambda r:(r['y0']//20,r['x0']))
TARG=re.compile(r'\b(ES|FR|DE|UK|EN|IT)\b|\(\w{1,3}\)|\bES\b|\(\d+d\)|\(ES\)|Spain')
if __name__=='__main__':
    for p in sys.argv[1:]:
        im=Image.open(p).convert('RGB'); W=ocr_words(im); R=group_runs(W)
        print('==',os.path.basename(p),im.size)
        for r in R:
            if TARG.search(r['text']): print(f"  ({r['x0']},{r['y0']},{r['x1']},{r['y1']}) {r['text']}")
