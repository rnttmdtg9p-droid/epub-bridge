import json,os,sys,io,re,base64,urllib.request,concurrent.futures as cf
from PIL import Image
os.makedirs('vis',exist_ok=True)
SYS=("You transcribe one scanned page of an Italian printed book: Luigi Pirandello, Maschere nude (Treves, Milano 1918), plays 'Così è (se vi pare)' and 'Il piacere dell’onestà'. "
"You get the page image and a rough OCR DRAFT (wiki markup, may contain errors, garbage characters, missing or misplaced lines). Produce an exact transcription of the page body, correcting every error against the image. Keep the original spelling, accents (perchè, è, ecc.), punctuation (including the ellipsis '....' as printed, dashes —) exactly as printed. Use the typographic apostrophe ’.\n"
"Omit the running head at the top of the page, page numbers and signature marks. Rejoin words hyphenated at line ends inside the page; join the lines of a paragraph into one line.\n"
"Output one item per line using these prefixes:\n"
"'#A ' act heading (e.g. '#A ATTO PRIMO'); '#S ' scene heading (e.g. '#S SCENA PRIMA'); '#P ' the line listing characters present under a scene heading; "
"'#T ' any other heading (e.g. PERSONAGGI, FINE DELLA COMMEDIA, a play title); "
"'@' + speaker name, for each speaker heading (small capitals, centred), written in normal case as in 'Laudisi', 'Signora Frola', 'Agazzi', 'Amalia' (e.g. '@Laudisi'); "
"'#D ' a stage direction or character description printed in the smaller type (often as an indented block on the right, or a block after the speaker); "
"plain lines (no prefix) for each paragraph of spoken text (larger type), and for the cast list lines. "
"IMPORTANT: when a character speaks for the first time, the speaker heading (e.g. 'DINA' or 'AMALIA', small capitals, sometimes without a final period) may be followed directly by a small-type description block of that character, set to the right; output it as '@Dina' on its own line, then '#D ' + the description, then the speech paragraphs. A speech that follows such a block is NOT a continuation; use '+ ' only for text continued from the previous page. "
"Write words printed in italics as *word*. Inline stage directions inside a speech keep their parentheses if printed. "
"If the page begins in the middle of a paragraph (speech or stage direction) continued from the previous page, start that first line with '+ '. If the page ends with a word hyphenated to the next page, end the last line with '-'.\n"
"The DRAFT often lacks speaker headings or puts them wrongly (e.g. a name merged into a description); always follow the IMAGE: every small-capital name line above a speech or description block is a speaker heading. Transcribe EVERY printed line of the body from the very first line to the very last; never skip or summarise. Answer as JSON {\"text\": \"...\"}")
def draft(n):
    if not os.path.exists(f'raw/{n}.txt'): return open(f'iaocr/{n}.txt').read()
    t=open(f'raw/{n}.txt').read()
    t=re.sub(r'<noinclude>.*?</noinclude>','',t,flags=re.S)
    t=re.sub(r'\{\{Ct\|c=pers\|([^}]*)\}\}',r'@\1',t)
    for _ in range(3): t=re.sub(r'\{\{Ct\|c=\w+\|((?:[^{}]|\{\{[^{}]*\}\})*)\}\}',r'\1',t)
    return t
def b64(n):
    im=Image.open(f'img/{n}.jpg').convert('L'); b=io.BytesIO(); im.save(b,'JPEG',quality=85); return base64.b64encode(b.getvalue()).decode()
def call(n):
    out=f'vis/{n}.json'
    if os.path.exists(out): return n,'cached'
    body={'model':'gpt-4.1','temperature':0,'response_format':{'type':'json_object'},
      'messages':[{'role':'system','content':SYS},{'role':'user','content':[{'type':'text','text':'DRAFT OCR:\n'+draft(n)},{'type':'image_url','image_url':{'url':'data:image/jpeg;base64,'+b64(n),'detail':'high'}}]}]}
    err=None
    for t in range(4):
        try:
            r=urllib.request.Request('https://api.openai.com/v1/chat/completions',data=json.dumps(body).encode(),headers={'Authorization':'Bearer '+os.environ['OPENAI_API_KEY'],'Content-Type':'application/json'})
            d=json.load(urllib.request.urlopen(r,timeout=300))
            txt=json.loads(d['choices'][0]['message']['content'])['text']
            json.dump({'text':txt},open(out,'w'),ensure_ascii=False); return n,'ok'
        except Exception as e: err=e
    return n,'ERR %s'%err
ns=[int(x) for x in sys.argv[1:]] if len(sys.argv)>2 else range(int(sys.argv[1].split('-')[0]),int(sys.argv[1].split('-')[1])+1)
ns=[n for n in ns if os.path.exists(f'img/{n}.jpg') ]
with cf.ThreadPoolExecutor(8) as ex:
    for n,s in ex.map(call,ns): print(n,s,flush=True)
