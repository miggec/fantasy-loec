"""Writing that cannot disagree with the database.

A sentence is say('text with {calculations}', 'a test', 'another test', ...).
 - Anything in {curly brackets} is worked out from the database with the functions in league.py.
 - Each test is a line of Python that must come out true, or the site is not published.
A sentence is refused if, outside the brackets, it
 - has a digit in it,
 - names a manager or an NFL player who appears in none of its tests or calculations,
 - has a number word, or a word such as "most", "only", "never" or "first", and has no test.
It is also refused if a score has no unit after it: "scored 11.2 points", never "scored 11.2".
"""
import re,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import league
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
class Say:
    def __init__(s,text,*tests): s.text=text; s.tests=tests
    def render(s,where=''):
        at=f'{where}: “{s.text[:70]}”'; src=' '.join(re.findall(r'\{(.+?)\}',s.text))+' '+' '.join(s.tests); lit=re.sub(r'\{.+?\}',' ',s.text); lit=re.sub(r'<[^>]+>',' ',lit)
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
        def calc(m):
            e_,_,fmt=m.group(1).partition(':.'); fmt='.'+fmt if fmt in('1f','2f') else None
            try: v=format(eval(e_,NS),fmt) if fmt else eval(m.group(1),NS)
            except Exception as e: PROBLEMS.append(f'{at} cannot work out {m.group(1)}: {type(e).__name__}: {e}'); return '???'
            return p2(v) if isinstance(v,float) else str(v)
        t=re.sub(r'\{(.+?)\}',calc,s.text)
        for x in bare(t): PROBLEMS.append(f'{at} says {x} with no unit. Write “{x} points”')
        return t
def say(text,*tests): return Say(text,*tests)
def if_true(s,where=''):
    """The sentence, or nothing if it has stopped being true. For pages that must survive a live season: a mistake in a test still stops the build."""
    n=len(PROBLEMS); t=s.render(where); new=PROBLEMS[n:]
    if new and all(' is not true: ' in x and not re.search(r'\[\w+: .*\]$',x) for x in new): del PROBLEMS[n:]; print('LEFT OUT, no longer true:',*new,sep='\n  '); return None
    return t
def finish():
    if PROBLEMS: raise SystemExit(f'{len(PROBLEMS)} problems in the writing:\n - '+'\n - '.join(PROBLEMS))
