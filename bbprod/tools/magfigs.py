# magfigs.py PAGE.jpg OUTPREFIX [minfrac=0.04] -- extract drawings from a magazine page:
# binarize, close small gaps, keep connected components much larger than letters, merge overlapping boxes.
import sys,cv2,numpy as np
img=cv2.imread(sys.argv[1]); H,W=img.shape[:2]
mf=float(sys.argv[3]) if len(sys.argv)>3 else 0.04
g=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)
bw=cv2.adaptiveThreshold(g,255,cv2.ADAPTIVE_THRESH_MEAN_C,cv2.THRESH_BINARY_INV,51,25)
k=max(3,W//300)
cl=cv2.morphologyEx(bw,cv2.MORPH_CLOSE,np.ones((k,k),np.uint8))
n,lab,st,_=cv2.connectedComponentsWithStats(cl,8)
boxes=[]
for i in range(1,n):
    x,y,w,h,a=st[i]
    if w*h>mf*W*H and w>W*0.12 and h>H*0.08 and w<W*0.98: boxes.append([x,y,x+w,y+h])
# merge overlapping/near boxes
ch=True
while ch:
    ch=False
    for i in range(len(boxes)):
        for j in range(i+1,len(boxes)):
            a,b=boxes[i],boxes[j]; m=W//80
            if a[0]-m<b[2] and b[0]-m<a[2] and a[1]-m<b[3] and b[1]-m<a[3]:
                boxes[i]=[min(a[0],b[0]),min(a[1],b[1]),max(a[2],b[2]),max(a[3],b[3])]; boxes.pop(j); ch=True; break
        if ch: break
for k2,(x0,y0,x1,y1) in enumerate(sorted(boxes,key=lambda b:(b[1],b[0]))):
    cv2.imwrite(f'{sys.argv[2]}_{k2}.jpg',img[y0:y1,x0:x1],[cv2.IMWRITE_JPEG_QUALITY,92]); print(sys.argv[2],k2,(x0,y0,x1,y1),(x1-x0,y1-y0))
