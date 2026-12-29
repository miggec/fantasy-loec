"""Writing that cannot disagree with the database.

A sentence is say('text with {calculations}', 'a test', 'another test', ...).
 - Anything in {curly brackets} is worked out from the database with the functions in league.py.
 - Each test is a line of Python that must come out true, or the site is not published.
A sentence is refused if, outside the brackets, it
 - has a digit in it,
 - names a manager or an NFL player who appears in none of its tests or calculations,
 - has a number word, or a word such as "most", "only", "never" or "first", and has no test.

A game that is mentioned links to its page in the data. A score, a margin or a player's points link by themselves: {score(…)}, {margin(…)}, {pts(…)}.
A player links by himself too (players.py), and a surname that comes without the full name is written <<Lamb|"CeeDee Lamb">>.
So does an award (honours.py). Other words for one are written <<seven playoff wins|"Most playoff wins">>.
Anything else is written <<the words|season, week, a manager who played in it>>, as in <<lost to Miguel|2022,15,"Phil">>. Pages that are not made of say() write the same, without quotes.
A link is refused if there was no such game, or if a figure in its words is not from that game. .html() gives the sentence with its links, .render() without, for headings, tooltips and messages.
It is also refused if a score has no unit after it: "scored 11.2 points", never "scored 11.2".
"""
import re,sys,os
from urllib.parse import quote,unquote
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import league,players
W='zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split()
O='zeroth first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth thirteenth fourteenth fifteenth sixteenth seventeenth eighteenth nineteenth twentieth'.split()
TENS='twenty thirty forty fifty sixty seventy eighty ninety'.split()
def word(n):
    n=int(n); return W[n] if n<=20 else TENS[n//10-2]+('-'+W[n%10] if n%10 else '') if n<100 else str(n)
def nth(n): return O[int(n)] if n<=20 else f'{n}th'
def names(L):
    L=[show(x) for x in L]; return L[0] if len(L)==1 else ', '.join(L[:-1])+' and '+L[-1]
def show(m): return {'Taco':'the Taco team','Spreadsheet':'the spreadsheet','Ghost':'the ghost'}.get(m,m)
def cap(s): return s[:1].upper()+s[1:]
def p2(x): return f'{x:.2f}' if round(x*10,6)%1 else f'{x:.1f}'
NS={k:getattr(league,k) for k in dir(league) if not k.startswith('__')}; NS.update(word=word,nth=nth,names=names,show=show,cap=cap,p2=p2)
ABSOLUTE=set(W[1:]+O[1:]+TENS+'once twice half double hundred last only never ever every everyone everybody nobody none always all both most least best worst highest lowest more less fewer than longest shortest widest record won win wins beat lost lose drafted traded dropped champion title kept'.split())-{'second'} | {'second'}
SKIP={'one'}   # "one of them", "the one"
PROBLEMS=[]
def _names():
    m={x:x for x in league.MANAGER}; full={}
    for n in league._names():
        full[n]=n
        s=[w for w in n.replace('.','').split() if w not in('Jr','Sr','II','III','IV','V')]
        if len(s)>1: full.setdefault(s[-1],n)
    return m,full
MAN,PLAY=_names()
COMMON={'Christmas','Day','New','Love','Rice','Brown','White','Green','Smith','Best','Will','Sleeper','November','December','October','September','The','Taco','Sunday','Bell','London','Washington','May','March','Young','Champion','Chase','Rush','Gold','Bills','Bears'}
def bare(t):
    """The scores in a sentence with no unit after them. A result, such as 138.80 to 138.76 or 159.86–114.46, needs none, and neither does a figure that stands alone."""
    t=re.sub(r'<[^>]+>','',t).replace('\u2060',''); n=r'\d[\d,]*\.\d+'
    if re.fullmatch(rf'\W*{n}\W*',t): return []
    t=re.sub(rf'{n}(?: to |–)\d[\d.,]*\d','',t)
    return re.findall(rf'(?<![\d.$]){n}(?![\d%]| (?:points?|per cent|yards|dollars)\b)',t)
MARK=re.compile(r'<<((?:(?!<<|>>).)+?)\|((?:(?!>>).)+?)>>',re.S)
def _game(y,w,m): return next((g for g in league.R('games',y) if g['week']==w and m in(g['a'],g['b']) and g['a_points'] is not None),None)
def _figures(y,w,g):
    """Every figure that belongs to a game: both scores, the margin, and what every player in it scored."""
    F={g['a_points'],g['b_points'],abs(g['a_points']-g['b_points'])}|{abs(r['points'] or 0) for m in(g['a'],g['b']) for r in league.lineup(y,w,m)}; return {round(f,2) for f in F}
def link(words,y,w=None,m=None,where=''):
    """The words, linked to a game's page in the data, or to a player's if there is only his name."""
    if w is None:
        if p:=players.find(y): return players.a(p,words)
        import honours
        if k:=honours.find(y): return honours.a(k,words)
        PROBLEMS.append(f'{where}: “{words}” links to {y}, who is not in the database'); return words
    y,w=int(y),int(w); g=_game(y,w,m); plain=re.sub(r'<[^>]+>','',words)
    if not g: PROBLEMS.append(f'{where}: “{plain}” links to a game that is not on record: {m}, week {w} of {y}'); return words
    for n in re.findall(r'\d[\d,]*\.\d+',plain):
        if float(n.replace(',','')) not in {round(x,len(n.split('.')[1])) for x in _figures(y,w,g)}: PROBLEMS.append(f'{where}: “{plain}” links to {g["a"]} v {g["b"]}, week {w} of {y}, but {n} is not from that game')
    return f'<a href="history-seasons.html#/game/{y}/{w}/{quote(m)}">{words}</a>'
A_=re.compile(r'<a href="(?:data|history-seasons)\.html#/game/(\d+)/(\d+)/([^"]+)">(.*?)</a>',re.S)
def once(t):
    """Text with each game linked the first time only, and a result such as 138.80 to 138.76 as one link."""
    t=re.sub(r'(<a href="(?:data|history-seasons)\.html#/game/(\d+/\d+/)[^"]+">)([\d.]+)</a>( to |–)<a href="(?:data|history-seasons)\.html#/game/\2[^"]+">([\d.]+)</a>',r'\1\3\4\5</a>',t); seen=set()
    def f(m):
        g=_game(int(m[1]),int(m[2]),unquote(m[3])); k=(m[1],m[2],g and g['a'])
        if k in seen: return m[4]
        seen.add(k); return m[0]
    return A_.sub(f,t)
def unlink(t): return re.sub(r'</?a\b[^>]*>','',t)
def games(t,where=''):
    """Turn <<words|2023,2,Tommy>> into links, on a page that is not made of say()."""
    t=MARK.sub(lambda m:link(m[1],*[x.strip().strip('"') for x in m[2].split(',')],where=where),t)
    if re.search(r'<<|>>',re.sub(r'<(script|style)\b.*?</\1>','',t,flags=re.S)): PROBLEMS.append(f'{where}: a link to a game is not finished. It is written <<words|season, week, manager>>')
    return t
class Say:
    def __init__(s,text,*tests): s.text=text; s.tests=tests
    def render(s,where=''): return s.html(where,False)
    def html(s,where='',links=True):
        at=f'{where}: “{s.text[:70]}”'; src=' '.join(re.findall(r'\{(.+?)\}',s.text))+' '+' '.join(s.tests); lit=re.sub(r'\{.+?\}',' ',MARK.sub(r'\1',s.text)); lit=re.sub(r'<[^>]+>',' ',lit)
        if re.search(r'\d',lit): PROBLEMS.append(f'{at} has a figure typed in by hand')
        words=re.findall(r"[A-Za-z][A-Za-z’'-]*",lit)
        for w in words:
            b=re.sub(r"[’']s?$",'',w).replace('’',"'")
            if b in MAN and b not in src: PROBLEMS.append(f'{at} names {b}, but no test mentions them')
            elif b in PLAY and b not in COMMON and b[0].isupper() and b not in src: PROBLEMS.append(f'{at} names {b}, but no test mentions them')
        if not s.tests and '{' not in s.text:
            x=[w for w in words if w.lower() in ABSOLUTE-SKIP]
            if x: PROBLEMS.append(f'{at} makes a claim ({", ".join(x)}) with no test')
        for t in s.tests:
            try: ok=eval(t,NS)
            except Exception as e: ok=False; t+=f'  [{type(e).__name__}: {e}]'
            if not ok: PROBLEMS.append(f'{at} is not true: {t}')
        def calc(m,auto=False):
            e_,_,fmt=m.group(1).partition(':.'); fmt='.'+fmt if fmt in('1f','2f') else None
            try: v=format(eval(e_,NS),fmt) if fmt else eval(m.group(1),NS)
            except Exception as e: PROBLEMS.append(f'{at} cannot work out {m.group(1)}: {type(e).__name__}: {e}'); return '???'
            v=p2(v) if isinstance(v,float) else str(v); return v+(m.group(2) or '') if not auto else own(m.group(1),v,m.group(2) or '')
        def own(e,v,unit):
            """A score, a margin or a player's points, linked to the game they come from."""
            C=re.findall(r'''\b(score|margin|pts)\((\d{4}),(\d+),("[^"]+"|'[^']+')\)''',e); n=re.sub('[^0-9.]','',v)
            if len(C)!=1 or not n: return v+unit
            f,y,w,m=C[0]; y,w,m=int(y),int(w),eval(m); m=league.on_team(y,w,m) if f=='pts' else m; g=m and _game(y,w,m); F=_figures(y,w,g) if g else set()
            return link(v+unit,y,w,m,at) if float(n) in F or '.' not in n and int(n) in {round(x) for x in F} else v+unit
        CALC=r'\{(.+?)\}( points?\b)?'; out=''; i=0
        for m in MARK.finditer(s.text):
            out+=re.sub(CALC,lambda k:calc(k,links),s.text[i:m.start()]); w_=re.sub(CALC,calc,m[1]); i=m.end()
            try: a=eval('('+m[2]+')',NS); a=(a,) if isinstance(a,str) else a
            except Exception as e: PROBLEMS.append(f'{at} cannot work out which game {m[2]} is: {type(e).__name__}: {e}'); a=None
            z=link(w_,*a,where=at) if a else w_; out+=z if links else w_
        t=out+re.sub(CALC,lambda k:calc(k,links),s.text[i:])
        for x in bare(t): PROBLEMS.append(f'{at} says {x} with no unit. Write “{x} points”')
        return once(t) if links else t
def say(text,*tests): return Say(text,*tests)
def if_true(s,where=''):
    """The sentence, or nothing if it has stopped being true. For pages that must survive a live season: a mistake in a test still stops the build."""
    n=len(PROBLEMS); t=s.html(where); new=PROBLEMS[n:]
    if new and all(' is not true: ' in x and not re.search(r'\[\w+: .*\]$',x) for x in new): del PROBLEMS[n:]; print('LEFT OUT, no longer true:',*new,sep='\n  '); return None
    return t
def finish():
    if PROBLEMS: raise SystemExit(f'{len(PROBLEMS)} problems in the writing:\n - '+'\n - '.join(PROBLEMS))
