"""wrapcrop.py ID DJVUXML JP2DIR OUTDIR scan...: whiten OCR text words, crop the remaining picture, levels."""
import sys,re,numpy as np,cv2,xml.etree.ElementTree as ET
from PIL import Image
ID,DX,JD,OD=sys.argv[1:5]; scans=sys.argv[5:]
pages={o.find('PARAM').attrib['value'][-9:-5]:o for o in ET.parse(DX).getroot().iter('OBJECT')}
for s in scans:
    im=Image.open(f'{JD}/{ID}_{s}.jp2').convert('L'); a=np.asarray(im).astype(np.float32)
    H,W=a.shape; paper=np.percentile(a,90)
    o=pages[s]; m=np.zeros_like(a,bool)
    for line in o.iter('LINE'):
        ws=list(line.iter('WORD'))
        good=[w for w in ws if re.search(r'[A-Za-z]{2,}',w.text or '')]
        if len(ws)<2 and not good: continue
        if len(good)<max(1,len(ws)//2): continue
        for w in ws:
            x0,y1,x1,y0=map(int,w.attrib['coords'].split(','))
            if (y1-y0)>120: continue
            m[max(0,y0-14):y1+14,max(0,x0-10):x1+10]=True
    b=a.copy(); b[m]=paper
    ink=(paper-b>60).astype(np.uint8)
    ink[:,:60]=0; ink[:,-60:]=0; ink[:60]=0; ink[-60:]=0
    d=cv2.dilate(ink,np.ones((41,41),np.uint8))
    n,lab,st,_=cv2.connectedComponentsWithStats(d)
    k=1+np.argmax(st[1:,4]); x,y,w,h=st[k,:4]
    keep=(lab==k)
    b[~keep]=paper
    c=b[y:y+h,x:x+w]
    lo,hi=np.percentile(c,0.5),np.percentile(c,96)
    c=np.clip((c-lo)/(hi-lo)*255,0,255)
    Image.fromarray(c.astype('uint8')).save(f'{OD}/{s}.png'); print(s,(x,y,w,h))
