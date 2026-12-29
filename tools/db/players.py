"""Links from every mention of an NFL player to his page in the data. page() in base.py puts every page through links(), so nothing has to be written by hand.

 - A full name links by itself. So does a surname once the full name has been used on the page, and a defence (“the Green Bay defence”).
 - A surname that comes without the full name is written <<Lamb|"CeeDee Lamb">> (or <<Lamb|CeeDee Lamb>> on a page that is not made of say()).
 - In an article in the Gazette or a look-ahead, each player is linked once, at the first mention of his full name. Surnames after that are plain.
 - On the other pages each player is linked once in a paragraph, a table cell or a list item. Newspaper headlines, captions, buttons and tooltips stay plain.
"""
import csv,glob,os,re,html
from urllib.parse import quote,unquote
import league
ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','data')
norm=lambda s:html.unescape(s).replace("'",'’')
SUFFIX=re.compile(r' (?:Jr\.?|Sr\.?|II|III|IV|V)$')
def _load():
    rows=lambda f:csv.DictReader(open(f,encoding='utf-8')); used=set(); N={}; D={}
    for t in('lineups','draft_picks','transaction_moves'):
        for f in glob.glob(os.path.join(ROOT,'seasons','*',t+'.csv')): used|={r['player'] for r in rows(f)}
    P=list(rows(os.path.join(ROOT,'players.csv')))
    def add(d,k,p): d.setdefault(k,set()).add(p)
    for r in P:
        n=norm(r['name'])
        if r['position']=='DEF':
            city,nick=n.rsplit(' ',1)
            for k in(n,city,nick): add(D,k,r['player'])
        elif ' ' in n:
            add(N,n,r['player'])
    for n in list(N):
        if SUFFIX.search(n) and SUFFIX.sub('',n) not in N: N[SUFFIX.sub('',n)]=set(N[n])
    one=lambda d:{k:next(iter(v if len(v)==1 else v&used)) for k,v in d.items() if len(v)==1 or len(v&used)==1}   # two players with one name: the one the league has had
    return one(N),one(D)
NAMES,DEFENCES=_load()
def surname(n):
    n=SUFFIX.sub('',n); return n.split(' ',1)[1]
NOT={'Love','Rush','Chase','May','March','Sleeper','Will','Best','Champion','Gold','Day','New','White','Green'}|set(league.MANAGER)   # words that are not safe to take for a surname
alt=lambda L:'|'.join(sorted(map(re.escape,L),key=len,reverse=True))
FULL=re.compile(rf'(?<![\w’-])(?:(?P<full>{alt(NAMES)})(?! Award)|(?P<team>{alt(DEFENCES)})(?= defences?\b))(?![\w-])')
SURNAMES={surname(n) for n in NAMES}-NOT
ANY=re.compile(rf'(?<![\w’-])(?:(?P<full>{alt(NAMES)})(?! Award)|(?P<team>{alt(DEFENCES)})(?= defences?\b)|(?P<last>{alt(SURNAMES)})(?! Award))(?![\w-])')
def url(p): return f'history-players.html#/player/{quote(p)}'
def find(name):
    """The player with this name, or None."""
    n=norm(name); return NAMES.get(n) or DEFENCES.get(n)
def a(p,words): return f'<a href="{url(p)}">{words}</a>'
INLINE={'a','b','i','em','strong','span','small','u','sup','sub','br','img','x-pip','abbr','time','wbr'}
SKIP={'a','button','script','style','svg','select','option','textarea','figcaption','nav','title','noscript'}
VOID={'br','img','input','hr','meta','link','source','wbr','path','use'}
def ahead(t):
    """The surnames that can only be one player, because one full name on the page has them."""
    d={}
    for m in FULL.finditer(norm(re.sub(r'<(script|style)\b.*?</\1>|<[^>]+>',' ',t,flags=re.S))):
        if m['full']: d.setdefault(surname(m[0]),set()).add(NAMES[m[0]])
    return {k:next(iter(v)) for k,v in d.items() if len(v)==1}
def unplaced(t,year):
    """Surnames in an article that belong to somebody in this season's line-ups and link to nobody."""
    S={surname(norm(league.PLAYER[r['player']]['name'])) for r in league.R('lineups',year) if r['player'] and r['player'] in league.PLAYER and league.PLAYER[r['player']]['position']!='DEF'}&SURNAMES
    x=re.sub(r'<a [^>]*>.*?</a>|<[^>]+>',' ',links(t),flags=re.S); k=ahead(t)
    return sorted({m['last'] for m in ANY.finditer(norm(x)) if m['last'] and m['last'] in S and m['last'] not in k})
def links(t,news=False):
    """A page with every player linked. In an article (news) only the first full name is, not the surname afterwards."""
    skip=SKIP|({'h1','h2','h3','h4'} if news else {'h1','h2'}); known=ahead(t); seen=set(); st=[]; out=[]
    for x in re.split(r'(<!--.*?-->|<[^>]+>)',t,flags=re.S):
        if x.startswith('<'):
            m=re.match(r'</?([\w-]+)',x)
            if m:
                g=m[1].lower()
                if x[1]=='/':
                    if g in st:
                        while st.pop()!=g: pass
                elif g not in VOID and not x.endswith('/>'): st.append(g)
                if g not in INLINE and not news: seen=set()
                if (h:=re.match(r'<a href="(?:data|history-players)\.html#/player/([^"]+)"',x)): seen.add(h[1])
            out.append(x); continue
        if not x.strip() or st and st[-1] in('script','style'): out.append(x); continue
        y=x.replace('&#x27;','’').replace('&#39;','’').replace("'",'’')
        def f(m):
            if m['full']:
                p=NAMES[m[0]]; known[surname(m[0])]=p
            elif m['team']: p=DEFENCES[m[0]]
            else: p=None if news else known.get(m[0])
            if not p or quote(p) in seen or skip&set(st): return m[0]
            seen.add(quote(p)); return a(p,m[0])
        z=ANY.sub(f,y); out.append(z if z!=y else x)
    return ''.join(out)
def positions(h):
    """A player's position after his name, wherever a table lists him. Not in a cell that is a sentence, or where the heading or the name says it already."""
    def one(t):
        heads=[re.sub('<[^>]+>','',x) for x in re.findall(r'<th\b[^>]*>(.*?)</th>',t.split('</thead>')[0],re.S)] if '</thead>' in t else []
        def row(m):
            n=iter(range(99))
            def cell(c):
                i=next(n); text=re.sub('<[^>]+>','',re.sub('<a .*?</a>','',c[2])).strip()   # without the links, because Odell Beckham Jr. is not a sentence
                if c[1].startswith('<td') and not text.endswith('.') and not(i<len(heads) and heads[i]=='Quarterback'):
                    return c[1]+re.sub(r'(<a href="[^"]*#/player/([^"]+)">)[^<]*</a>(?! defences?\b)',lambda a:f'{a[0]} <small class="pos">{league.PLAYER[unquote(a[2])]['position']}</small>',c[2])+c[3]
                return c[0]
            return re.sub(r'(<t[dh]\b[^>]*>)(.*?)(</t[dh]>)',cell,m[0],flags=re.S)
        return re.sub(r'<tr\b.*?</tr>',row,t,flags=re.S)
    return re.sub(r'<table\b.*?</table>',lambda m:one(m[0]),h,flags=re.S)
