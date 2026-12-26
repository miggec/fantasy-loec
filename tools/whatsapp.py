"""The WhatsApp message for a news page, and a link that opens WhatsApp with it written.

    python3 tools/whatsapp.py 2026 16 ahead                                   the message for a look-ahead, from commentary/2026/16-chat.py
    python3 tools/whatsapp.py 2026 15 back                                    what there is to choose from
    python3 tools/whatsapp.py 2026 15 back "Bench pressed" "Milton gains"     the message with the main headline and these stories

A look-back uses the headlines and decks on the page. A look-ahead has its own, because the names of its games mean nothing outside the page. All of it has been checked against the database. Nothing is sent: a person picks the chat and presses send.
Only plain characters are used, because WhatsApp's link shows a black diamond in place of emoji.
"""
import hashlib,html,json,os,re,sys,unicodedata
from urllib.parse import quote
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import commentary as c
SITE='https://loec.miguelcortes.co.uk/'
PLAIN=str.maketrans({'‘':"'",'’':"'",'“':'"','”':'"','–':'-','—':'-','\u00a0':' ','…':'...'})
def plain(s): return unicodedata.normalize('NFKD',html.unescape(re.sub('<[^>]+>','',s)).translate(PLAIN)).encode('ascii','ignore').decode().strip()
def stop(s): return s if s[-1:] in '.!?' else s+'.'
def parts(a):
    """The main headline with the line under it, then every other story: (headline, line)."""
    if a['kind']=='back': L=[(s['title'],s['deck']) for s in a['stories']]
    else: L=[(s['title'],s['text']) for s in c.headlines(a)]
    return [(plain(h),plain(d)) for h,d in L]
def page(a):
    """The page's address with a short mark on the end. WhatsApp keeps the first preview it sees of an address, so the mark changes whenever the preview does."""
    u=c.address(a['year'],a['week'],a['kind']); h=hashlib.sha1()
    for l in open(os.path.join(c.ROOT,u),encoding='utf-8'):
        if 'property="og:' in l: h.update(l.encode())
    h.update(open(os.path.join(c.ROOT,c.preview(a)),'rb').read()); return f'{SITE}{u}?v={h.hexdigest()[:4]}'
def message(a,pick):
    (h,d),*rest=parts(a); rest=dict(rest); pick=[plain(p) for p in pick]
    for p in pick:
        if p not in rest: raise SystemExit(f'There is no story called “{p}”. Choose from: {"; ".join(rest)}')
    if not 1<=len(set(pick))<=2 or len(set(pick))!=len(pick): raise SystemExit('Choose one or two stories to go with the main headline')
    return '\n\n'.join([f'*Main headline: {h}*\n{stop(d)}']+[f'*{p}*\n{stop(rest[p])}' for p in pick]+[page(a)])
def link(t): return 'https://wa.me/?text='+quote(t,safe='')
if __name__=='__main__':
    if len(sys.argv)<4: sys.exit(__doc__)
    y,w,k,*pick=sys.argv[1:]; p=c.file(int(y),int(w),k)
    if not os.path.exists(p): sys.exit('That article has not been saved yet.')
    a=json.load(open(p,encoding='utf-8'))
    if k=='ahead': pick=pick or [h for h,_ in parts(a)[1:]]
    if pick: t=message(a,pick); print(t+'\n\n'+link(t))
    else: print('\n'.join(f'{"Main headline: " if i==0 else ""}{h}  |  {d}' for i,(h,d) in enumerate(parts(a))))
