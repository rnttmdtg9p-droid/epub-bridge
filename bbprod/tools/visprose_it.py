# usage: visprose_it.py DIR IAID "book description" FROM TO   (DIR has ia/pages.json from djvu.xml; leaves = djvu objects)
import json,os,sys,io,re,base64,urllib.request,concurrent.futures as cf,time
from PIL import Image
D,IAID,DESC,A,B=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5])
os.chdir(D); os.makedirs('vis',exist_ok=True); os.makedirs('img',exist_ok=True)
pages=json.load(open('ia/pages.json'))
SYS=("You transcribe one scanned page of an Italian printed book: "+DESC+". "
"You get the page image and a rough OCR DRAFT (may contain errors, garbage characters, missing lines). Produce an exact transcription of the page, correcting every error against the image. Keep the original spelling, accents (perchè, è, ecc.) and punctuation exactly as printed (including '....' ellipses and dashes —). Use the typographic apostrophe ’.\n"
"Omit the running head, the signature line at the foot (short book title with a sheet number, e.g. 'Costantinopoli.  1') at the top of the page (book or chapter title with page number), page numbers and signature marks at the foot. Rejoin words hyphenated at line ends inside the page; join the lines of a paragraph into ONE line (one output line per printed paragraph).\n"
"Prefixes: '#C ' for a chapter title (large heading starting a chapter); '#T ' for any other heading or centred title line (dedication heading, section number like I, II, roman numerals, ornamental separators as '#T * * *'); '#FN ' for a footnote at the page foot (keep its marker, e.g. '#FN (1) text'); '#V ' for a line of verse or a quotation printed as verse (one output line per verse line); plain lines for prose paragraphs. Write words printed in italics as *word*. Keep footnote reference marks in the text as printed, e.g. (1).\n"
"If the page begins in the middle of a paragraph continued from the previous page, start that first line with '+ '. If the page ends with a word hyphenated to the next page, end the last line with '-'.\n"
"Transcribe EVERY printed line of the body from the very first line to the very last; never skip, summarise or modernise. A blank page gives an empty text. Answer as JSON {\"text\": \"...\"}")
def img(n):
    p=f'img/{n}.jpg'
    if os.path.exists(p) and os.path.getsize(p)>5000: return p
    for k in range(6):
        try:
            u=f'https://archive.org/download/{IAID}/page/n{n}_w1100.jpg'
            r=urllib.request.Request(u,headers={'User-Agent':'BBBot/1.0'}); b=urllib.request.urlopen(r,timeout=120).read()
            if len(b)>5000: open(p,'wb').write(b); return p
        except Exception: time.sleep(5*(k+1))
    raise Exception('img fail %d'%n)
def call(n):
    out=f'vis/{n}.json'
    if os.path.exists(out): return n,'cached'
    try:
        im=Image.open(img(n)).convert('L'); b=io.BytesIO(); im.save(b,'JPEG',quality=82); b64=base64.b64encode(b.getvalue()).decode()
    except Exception as e: return n,'IMG %s'%e
    M=os.environ.get('VMODEL','gpt-5.4')
    body={'model':M,'response_format':{'type':'json_object'},
      **({'temperature':0} if M.startswith('gpt-4') else {'reasoning_effort':'low'}),'messages':[{'role':'system','content':SYS},{'role':'user','content':[{'type':'text','text':'DRAFT OCR:\n'+pages[n]},{'type':'image_url','image_url':{'url':'data:image/jpeg;base64,'+b64,'detail':'high'}}]}]}
    err=None
    for t in range(4):
        try:
            r=urllib.request.Request('https://api.openai.com/v1/chat/completions',data=json.dumps(body).encode(),headers={'Authorization':'Bearer '+os.environ['OPENAI_API_KEY'],'Content-Type':'application/json'})
            d=json.load(urllib.request.urlopen(r,timeout=300))
            txt=json.loads(d['choices'][0]['message']['content'])['text']
            json.dump({'text':txt},open(out,'w'),ensure_ascii=False); return n,'ok'
        except Exception as e: err=e; time.sleep(5)
    return n,'ERR %s'%err
with cf.ThreadPoolExecutor(10) as ex:
    for n,s in ex.map(call,range(A,B+1)):
        if s not in('ok','cached'): print(n,s,flush=True)
print('done',A,B)
