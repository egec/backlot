import sys,subprocess,re,glob,os,csv,io
from PIL import Image
from multiprocessing import Pool
def ocr(path):
    im=Image.open(path).convert('RGB')
    tmp=f'/tmp/_s{os.getpid()}.png'; im.save(tmp)
    out=subprocess.run(['tesseract',tmp,'-','--psm','11','tsv'],capture_output=True,text=True).stdout
    rows=[]
    for l in out.split('\n')[1:]:
        c=l.split('\t')
        if len(c)<12 or not c[11].strip(): continue
        rows.append((int(c[6]),int(c[7]),int(c[8]),int(c[9]),float(c[10]),c[11]))
    return path,rows
if __name__=='__main__':
    files=sorted(glob.glob('/home/claude/work/out/shots/*.png')+glob.glob('/home/claude/work/out/proto/*/*.png'))
    with Pool(2) as p:
        for path,rows in p.imap(ocr,files):
            hits=[r for r in rows if re.search(r'\b(ES|FR|DE|UK|EN|IT)\b|\(\w*d\)|\bES\)|^\(?[A-Z]{2}\)?$|amber',r[5])]
            print(os.path.basename(path),len(rows),'hits',len(hits))
            for r in hits: print('   ',r)
