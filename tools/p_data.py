"""The six pages of records under History, and the Data page. explore.js draws all of them from the CSV files in data/."""
import hashlib,store,ratings
from schema import T,cols
from base import *
F={}
for rel in store.files():
    if rel=='owners.csv': continue
    F[rel[:-4]]=store.sha(rel)[:6]
import commentary
notes={}   # the commentary on each week, so that the game pages can link to it
for a in commentary.articles(): notes.setdefault(f"{a['year']}/{a['week']}",{})[a['kind']]=dict(u=commentary.address(a['year'],a['week'],a['kind']),g={m:commentary.anchor(g['a'],g['b']) for g in a['games'] for m in(g['a'],g['b'])})
R=ratings.script(); open(os.path.join(OUT,'ratings.js'),'w',encoding='utf-8').write(R)   # made by every build, and not kept in git
X=dict(ratings=hashlib.sha1(R.encode()).hexdigest()[:8],tables={t:dict(scope=s[0],about=s[1+1],cols=[[c[0],c[1]] for c in cols(t)]) for t,s in T.items() if t!='owners'},files=F,notes=notes,faces={m:[ID[m],COL[ID[m]]] for m in league.MANAGER})
DB=f'const DB={json.dumps(X,ensure_ascii=False,separators=(",",":"))}\n'; open(os.path.join(OUT,'db.js'),'w',encoding='utf-8').write(DB)   # made by every build too
v=lambda f:f+'?v='+hashlib.sha1(open(os.path.join(OUT,f),'rb').read()).hexdigest()[:8]
SAYS=dict(Seasons='Every season, week and game',Drafts='Every draft and every pick',Moves='Every trade, waiver claim and free agent',Managers='Every season, game, pick and move of every manager',Players='Every player anyone has had',Ratings='The star ratings of the managers, and the figures behind them')
def show(f,title,desc,tabs=''):
    page(f,title,desc,f'''<h1 style="font-size:clamp(32px,7cqw,68px)">{title}</h1>
{tabs}{ratings.DEFS}<div id="app" aria-live="polite"><p class="msg">Loading…</p></div><noscript><p class="msg">This page needs JavaScript. The files are in the data folder of the site’s repository.</p></noscript>
<link rel="stylesheet" href="{v('explore.css')}">''',f'<script>const PAGE="{f}"</script>\n<script src="{v("db.js")}"></script>\n<script src="{v("explore.js")}"></script>')
for f,t,_ in RECORDS: show(f,t,f'{SAYS[t]} in the redraft league since {league.YEARS[0]}.')
show('data.html','Data','The tables behind the site, to read, download or question.','<nav class="tabs" aria-label="Data"><a href="#/tables">Tables</a><a href="#/ask">Ask</a><a href="#/sources">Sources</a></nav>\n')
