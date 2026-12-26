"""The Historical data page. The page itself is explore.js, which reads the CSV files in data/ straight from the site."""
import hashlib,store
from schema import T,cols
from base import *
F={}
for rel in store.files():
    if rel=='owners.csv': continue
    F[rel[:-4]]=store.sha(rel)[:6]
X=dict(tables={t:dict(scope=s[0],about=s[1+1],cols=[[c[0],c[1]] for c in cols(t)]) for t,s in T.items() if t!='owners'},files=F,faces={m:[ID[m],COL[ID[m]]] for m in league.MANAGER})
js=open(os.path.join(OUT,'explore.js'),'rb').read()
body=f'''<h1 style="font-size:clamp(26px,7vw,68px)">Historical data</h1>
<nav class="tabs" aria-label="Data"><a href="#/">Seasons</a><a href="#/managers">Managers</a><a href="#/players">Players</a><a href="#/tables">Tables</a><a href="#/ask">Ask</a><a href="#/sources">Sources</a></nav>
<div id="app" aria-live="polite"><p class="msg">Loading…</p></div><noscript><p class="msg">This page needs JavaScript. The files are in the data folder of the site’s repository.</p></noscript>
<link rel="stylesheet" href="explore.css?v={hashlib.sha1(open(os.path.join(OUT,'explore.css'),'rb').read()).hexdigest()[:8]}">'''
page('data.html','Historical data','Every game, line-up, draft pick, trade and waiver claim in the redraft league since 2015.',body,f'<script>const DB={json.dumps(X,ensure_ascii=False,separators=(",",":"))}</script>\n<script src="explore.js?v={hashlib.sha1(js).hexdigest()[:8]}"></script>')
