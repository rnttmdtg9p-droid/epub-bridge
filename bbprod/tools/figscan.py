# figscan.py DIR OUT.json -- find illustration blocks on page thumbnails: dense non-text regions.
# text lines are thin horizontal runs; woodcuts are large connected blobs after closing.
import sys,os,json,cv2,numpy as np
D=sys.argv[1]; res={}
for f in sorted(os.listdir(D),key=lambda f:int(f.split('.')[0])):
    img=cv2.imread(os.path.join(D,f),0)
    if img is None: continue
    H,W=img.shape
    bw=cv2.adaptiveThreshold(img,255,cv2.ADAPTIVE_THRESH_MEAN_C,cv2.THRESH_BINARY_INV,31,15)
    # remove text: open with a vertical kernel taller than x-height so thin text strokes vanish less... instead use density
    k=cv2.getStructuringElement(cv2.MORPH_RECT,(9,9))
    cl=cv2.morphologyEx(bw,cv2.MORPH_CLOSE,k)
    n,lab,st,_=cv2.connectedComponentsWithStats(cl,8)
    boxes=[]
    for i in range(1,n):
        x,y,w,h,a=st[i]
        if w>W*0.15 and h>H*0.06 and w<W*0.97 and a/(w*h)>0.25:
            # text paragraphs also close into blobs; distinguish by row-profile periodicity: fraction of empty rows inside
            sub=bw[y:y+h,x:x+w]; rows=(sub.mean(1)>8).mean()
            dens=sub.mean()/255
            if rows>0.93 and dens>0.12: boxes.append([int(x),int(y),int(x+w),int(y+h),round(float(dens),2)])
    if boxes: res[f.split('.')[0]]={'W':W,'H':H,'b':boxes}
json.dump(res,open(sys.argv[2],'w'))
print(len(res))
