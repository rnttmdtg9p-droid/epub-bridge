import json,os,sys,io,base64,urllib.request,concurrent.futures as cf,glob
from PIL import Image
os.chdir(sys.argv[1]); BOOK=open('book.txt').read().strip(); os.makedirs('vis2',exist_ok=True)
SYS=("You transcribe one scanned page of an Italian printed book of its period: "+BOOK+" "
"You get the page image and a rough OCR DRAFT. Produce an exact transcription of the page text, correcting every OCR error against the image. Keep the original spelling, accents (perchè, è, ecc.), punctuation and dialogue exactly as printed. "
"Omit the running head (e.g. 'Casa di bambola', 'ATTO PRIMO' at top of page used as running head), page numbers, signature marks and printer lines. Rejoin words hyphenated at line ends; join the lines of a paragraph into one line. "
"Output one paragraph per line using these prefixes:\n"
"'#A ' + act heading (e.g. '#A ATTO PRIMO'); '#S ' + scene heading (e.g. '#S SCENA PRIMA'); '#P ' + the list of characters present under a scene heading; "
"'#T ' + a heading or title that is not an act/scene (e.g. PREFAZIONE, PERSONAGGI); '#D ' + a stage-direction paragraph standing on its own (keep its parentheses if printed); "
"'NAME| speech' for a speech, where NAME is the speaker as printed but in normal case (e.g. as in the cast list, in normal case), and inside the speech keep inline stage directions in parentheses; "
"plain text lines for prose (preface, cast list lines). Write words printed in italics as *word*. "
"If the page begins in the middle of a paragraph or speech continued from the previous page, start that first line with '+ ' (and no speaker). If the page ends in the middle of a word hyphenated to the next page, end the last line with '-'. "
"Transcribe EVERY printed line of the body, starting from the very first line under the running head and ending with the very last line; never skip or summarise anything. If the page is blank or only an image, answer with an empty text. Answer as JSON {\"text\": \"...\"}")
def b64(n):
    im=Image.open(f'up/{n}.png').convert('L'); w,h=im.size
    im=im.resize((1300,int(h*1300/w))); b=io.BytesIO(); im.save(b,'JPEG',quality=82); return base64.b64encode(b.getvalue()).decode()
def call(n):
    out=f'vis2/{n}.json'
    if os.path.exists(out): return n,'cached'
    dr=open(f'ocr/{n}.txt').read() if os.path.exists(f'ocr/{n}.txt') else ''
    body={'model':'gpt-4.1','temperature':0,'response_format':{'type':'json_object'},
      'messages':[{'role':'system','content':SYS},{'role':'user','content':[{'type':'text','text':'DRAFT OCR:\n'+dr},{'type':'image_url','image_url':{'url':'data:image/jpeg;base64,'+b64(n),'detail':'high'}}]}]}
    for t in range(4):
        try:
            r=urllib.request.Request('https://api.openai.com/v1/chat/completions',data=json.dumps(body).encode(),headers={'Authorization':'Bearer '+os.environ['OPENAI_API_KEY'],'Content-Type':'application/json'})
            d=json.load(urllib.request.urlopen(r,timeout=300))
            txt=json.loads(d['choices'][0]['message']['content'])['text']
            json.dump({'text':txt},open(out,'w'),ensure_ascii=False); return n,'ok'
        except Exception as e: err=e
    return n,'ERR %s'%err
ns=sorted(os.path.basename(f)[:-4] for f in glob.glob('up/*.png'))
if len(sys.argv)>2: ns=sys.argv[2:]
with cf.ThreadPoolExecutor(8) as ex:
    for n,s in ex.map(call,ns): print(n,s,flush=True)
