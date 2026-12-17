import sys,glob,re,os
from multiprocessing import Pool
from scan import ocr
if __name__=='__main__':
    files=sorted(glob.glob('/tmp/vs/*.png'))
    pat=re.compile(r'^\(?(ES|FR|DE|UK|EN|IT)\)?$|\(\d+d\)|\bES\)|\(ES|\(FR|\(DE|\(EN|\bamber')
    with Pool(2) as p:
        for path,rows in p.imap(ocr,files):
            hits=[(r[0],r[1],r[5]) for r in rows if pat.search(r[5])]
            print(os.path.basename(path),hits)
