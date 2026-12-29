"""Links from every mention of an award to its window in the Trophy hall. page() in base.py puts every page through links(), so nothing has to be written by hand.

 - An award links by its name, as trophies.py and statues.py have it: “the Calvin Johnson Award”, “the Rob Rampton Memorial Trophy”.
 - The names in GENERIC are ordinary words as well (“the championship”, “the toilet bowl”), so they do not link by themselves.
 - Other words for an award, and those in GENERIC, are written <<seven playoff wins|"Most playoff wins">>.
 - In an article in the Gazette or a look-ahead each award is linked once. On the other pages it is linked once in a paragraph, a table cell or a list item. Headlines, captions, buttons and tooltips stay plain, and so does the Trophy hall itself.
"""
import os,re,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
import trophies,statues
from players import INLINE,SKIP,VOID,norm
GENERIC={'cup','toilet','points','silver','bronze'}
_all=[(k,norm(n)) for k,n,*_ in trophies.AWARDS+trophies.MEDALS+trophies.RECORDS+statues.STATUES]
the=lambda n:re.sub(r'^The (?!Chosen)','',n)
NAMES={the(n).lower():k for k,n in _all}; NAMES['calvin johnson award']='almost'
KEYS=[(the(n),k) for k,n in _all if k not in GENERIC]+[('Calvin Johnson Award','almost')]
ANY=re.compile(r'(?<![\w’-])(?:'+'|'.join(f'(?i:{re.escape(n)})' if n.lower() in('league shield','championship belt') else re.escape(n) for n,_ in sorted(KEYS,key=lambda x:-len(x[0])))+r')(?![\w-])')
def url(k): return f'trophies.html#{k}'
def find(name):
    """The key of the award with this name, or None."""
    return NAMES.get(the(norm(name)).lower())
def a(k,words): return f'<a href="{url(k)}">{words}</a>'
def links(t,f='',news=False):
    """A page with every award linked."""
    if f=='trophies.html': return t
    skip=SKIP|({'h1','h2','h3','h4'} if news else {'h1','h2'}); seen=set(); st=[]; out=[]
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
                if (h:=re.match(r'<a href="trophies\.html#([\w-]+)"',x)): seen.add(h[1])
            out.append(x); continue
        if not x.strip() or skip&set(st): out.append(x); continue
        def one(m):
            k=find(m[0])
            if k in seen: return m[0]
            seen.add(k); return a(k,m[0])
        y=x.replace('&#x27;','’').replace('&#39;','’').replace("'",'’'); z=ANY.sub(one,y); out.append(z if z!=y else x)
    return ''.join(out)
