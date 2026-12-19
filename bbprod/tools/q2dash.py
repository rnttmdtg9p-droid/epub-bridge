import re,sys
# convert «»-dialogue paragraphs (starting with «) into Italian dash style
def conv(t,cont):
    # tokens
    out=[];i=0;depth=0;first=True;n=len(t)
    res=''
    j=0
    while j<n:
        c=t[j]
        if c=='«':
            if depth==0:
                if j==0 and cont: res+='«'
                elif j==0: res+='— '
                else: res+='— '
            else: res+='«'
            depth+=1
        elif c=='»':
            depth-=1
            if depth==0:
                rest=t[j+1:]
                if rest.strip()=='' : pass
                elif rest[0] in ',;': res+=rest[0]+' —'; j+=1
                elif rest[0] in '.': res+='. —'; j+=1
                else: res+=' —'
            else: res+='»'
        else: res+=c
        j+=1
    res=re.sub(r' — — ',' — ',res)
    res=re.sub(r'  +',' ',res)
    return res,depth
for f in sys.argv[1:]:
    L=open(f).read().split('\n');O=[];open_=False;ch=0
    for l in L:
        if not l.strip(): O.append(l);continue
        i,k,t=l.split('\t',2)
        if k=='P' and t.startswith('«'):
            nt,d=conv(t,open_); open_=d>0
            if nt!=t: ch+=1
            O.append(f'{i}\t{k}\t{nt}')
        else:
            open_=False; O.append(l)
    open(f+'.new','w').write('\n'.join(O)); print(f,ch)
