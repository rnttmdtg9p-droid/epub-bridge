"""iathumbs.py JP2DIR THDIR -> thumbs + stats (name sat dark)"""
import sys,os,numpy as np
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
D,T=sys.argv[1],sys.argv[2]; fs=sorted(f for f in os.listdir(D) if f.endswith('.jp2'))
os.makedirs(T,exist_ok=True)
def f(fn):
    im=Image.open(os.path.join(D,fn))
    try: im=im.convert('RGB')
    except Exception:
        import subprocess,tempfile
        out=tempfile.mktemp(suffix='.png'); subprocess.run(['opj_decompress','-i',os.path.join(D,fn),'-o',out,'-r','2'],capture_output=True)
        try: im=Image.open(out).convert('RGB')
        except Exception: return fn,-1,-1
    t=im.copy(); t.thumbnail((240,320)); t.save(os.path.join(T,fn.replace('.jp2','.jpg')))
    a=np.asarray(im).astype(float); sat=(a.max(2)-a.min(2)).mean(); g=a.mean(2)
    return fn,sat,(g<100).mean()
if __name__=='__main__':
    with ProcessPoolExecutor(8) as ex:
        for fn,s,d in ex.map(f,fs): print(fn,round(s,1),round(d,3))
