"""The weekly commentary: a look-ahead before each week and a look-back after it. COMMENTARY.md explains how to write one.

    python3 tools/commentary.py due                       what needs writing today, or "nothing"
    python3 tools/commentary.py write 2026 15 back        check commentary/2026/15-back.py against the database and save it for good
    python3 tools/commentary.py write 2026 15 back --correct "why"    save a corrected version at the same address
    python3 tools/commentary.py check                     nothing saved has been changed, moved or lost

The .py file is the writing, with its tests. The .json file beside it is the finished article. Pages are built from the .json alone,
so an old article still says what it said that week, whatever happens in the database afterwards.
"""
import argparse,datetime as dt,glob,html,json,os,re,subprocess,sys
from zoneinfo import ZoneInfo
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,os.path.join(HERE,'db')]
ROOT=os.environ.get('LOEC_ROOT') or os.path.normpath(os.path.join(HERE,'..')); DIR=os.path.join(ROOT,'commentary'); LIST=os.path.join(DIR,'addresses.txt')
import store
KIND={'ahead':'Look-ahead','back':'Look-back'}
def key(m): return re.sub('[^a-z]','',m.lower())
def anchor(a,b): return '-v-'.join(sorted((key(a),key(b))))          # the same whichever way round the game is given
def address(y,w,k): return f'archive/{y}-week-{w}-look-{k}.html'
def file(y,w,k,ext='json'): return os.path.join(DIR,str(y),f'{w}-{k}.{ext}')
def articles():
    """Every saved article, oldest first."""
    L=[json.load(open(p,encoding='utf-8')) for p in glob.glob(os.path.join(DIR,'*','*.json'))]
    return sorted(L,key=lambda a:(a['year'],a['week'],a['kind']=='back'))
def newest(k): return next((a for a in reversed(articles()) if a['kind']==k),None)
def addresses(): return [l.strip() for l in open(LIST,encoding='utf-8') if l.strip() and l[0]!='#'] if os.path.exists(LIST) else []
def matches(y,w): return [g for g in store.read('games',y) if g['week']==w]
def played(y,w):
    """Are all the NFL games of the week over? Sleeper can take a day longer to call its own games final."""
    N=[g for g in store.read('nfl_games',y) if g['week']==w]; return bool(N) and all(g['status']=='complete' for g in N)
def due(now=None):
    t=(now or dt.datetime.now(dt.timezone.utc)).astimezone(ZoneInfo('Europe/London')).date(); y=max(s['season'] for s in store.read('seasons')); out=[]
    D={}
    for g in store.read('nfl_games',y):
        if g['date']: D.setdefault(g['week'],[]).append(dt.date.fromisoformat(g['date']))
    for w in sorted({g['week'] for g in store.read('games',y)}):
        if w not in D: continue
        if min(D[w])>=t and (min(D[w])-t).days<=6 and t.weekday()>=2 and not os.path.exists(file(y,w,'ahead')): out.append((y,w,'ahead'))
        if max(D[w])<t and (t-max(D[w])).days<=6 and not os.path.exists(file(y,w,'back')): out.append((y,w,'back') if played(y,w) else (y,w,'back, once the results are in. Refresh the data first'))
    return sorted(out,key=lambda x:x[1])
def paperdate(y,w): return (max(dt.date.fromisoformat(g['date']) for g in store.read('nfl_games',y) if g['week']==w)+dt.timedelta(1)).isoformat()   # the paper is dated the morning after the last game
def story(head,text,size='minor',kicker=None,deck=None,pair=None,photo=None,alt=None,caption=None): return dict(head=head,text=text,size=size,kicker=kicker,deck=deck,pair=pair,photo=photo,alt=alt,caption=caption)
def write(y,w,k,correct=None):
    import league
    league.COUNT_PLAYED={(y,w)} if k=='back' else set()
    import prose
    from base import med,table,nm
    src,dst=file(y,w,k,'py'),file(y,w,k); old=json.load(open(dst,encoding='utf-8')) if os.path.exists(dst) else None
    if old and not correct: sys.exit('That article is already saved. To correct a mistake in it, use --correct "why".')
    G=matches(y,w)
    if not G: sys.exit(f'There are no games in week {w} of {y}.')
    if k=='back' and not played(y,w): sys.exit(f'Week {w} is not over yet.')
    X=dict(say=prose.say,story=story); exec(compile(open(src,encoding='utf-8').read(),src,'exec'),X)
    at=f'{y} week {w}, {k}'; one=lambda s:s.render(at); para=lambda L:''.join(f'<p>{" ".join(one(s) for s in p)}</p>' for p in L); bad=[]
    stage=G[0]['stage']; reg=lambda g:g['stage']=='regular'; before=w-1; games=[]; stories=[]
    if k=='back': X['GAMES']={}
    want={anchor(g['a'],g['b']):g for g in G}; have={anchor(*p):v for p,v in X['GAMES'].items()}
    if k=='ahead':
        for a in want.keys()-have.keys(): bad.append(f'{a} is missing')
    for a in have.keys()-want.keys(): bad.append(f'{a} is not a game in week {w}')
    for pair,(title,paras) in X['GAMES'].items():
        g=want.get(anchor(*pair))
        if not g: continue
        a,b=pair; sc={g['a']:g['a_points'],g['b']:g['b_points']}
        if before<1: mid=''
        else: R={x[0]:f'{x[1]}–{x[2]}' for x in league.table_after(y,min(before,league.SEASON[y]['regular_weeks']))}; mid=f'{R[a]} against {R[b]}'
        games.append(dict(a=a,b=b,stage=g['stage'],body=f'<div class="tie">{med(a)}<div>{f"<p class=gt>{mid}</p>" if mid else ""}<h3>{one(title)}</h3></div>{med(b)}</div><div class="tale">{para(paras)}</div>'))
    more=[dict(title=one(t),body=f'<div class="tale">{para(p)}</div>') for t,p in X.get('MORE',[])]
    if k=='back':
        # the newspaper. Each story belongs to one game, or to none; every score is listed on the page anyway
        told=set(); size=[t['size'] for t in X['STORIES']]
        if size[:1]!=['main'] or size.count('main')!=1: bad.append('The first story must have size="main", and no other story')
        if not 2<=size.count('second')<=3: bad.append('Two or three stories must have size="second"')
        if X['STORIES'][0]['photo'] is None or sum(t['photo'] is not None for t in X['STORIES'])<2: bad.append('The main story needs a photograph, and so does at least one other')
        for t in X['STORIES']:
            i=anchor(*t['pair']) if t['pair'] else None; h=one(t['head']); body=para(t['text']); words=len(re.sub('<[^>]+>',' ',body).split())
            if i and i not in want: bad.append(f'{i} is not a game in week {w}')
            if i in told: bad.append(f'{i} has two stories. Give the second one no pair')
            if i: told.add(i)
            if len(h)>(24 if t['size']=='main' else 32): bad.append(f'The headline “{h}” is too long. Make it short, and put the facts in the deck')
            if not t['deck']: bad.append(f'“{h}” needs a deck that says plainly what happened')
            if words>(230 if t['size']=='main' else 150): bad.append(f'“{h}” runs to {words} words. Cut it')
            if re.search(r'(?<!\d)\d{1,2}–\d{1,2}(?!\d)',h+body): bad.append(f'“{h}” gives a team’s record. Tell the news of the week instead')
            f=f'img/news/{y}-{w}-{t["photo"]}.webp' if t['photo'] else None
            if f and not os.path.exists(os.path.join(ROOT,f)): bad.append(f'{f} has not been drawn. Run node tools/photos.js {y} {w}')
            if f and not(t['alt'] and t['caption']): bad.append(f'“{h}” needs alt and caption for its photograph')
            stories.append(dict(id=i,size=t['size'],title=h,body=body,photo=f,**{x:one(t[x]) if t[x] else None for x in('kicker','deck','alt','caption')}))
        for g in sorted(G,key=lambda g:-max(g['a_points'],g['b_points'])):
            a,b,p,o=(g['a'],g['b'],g['a_points'],g['b_points']) if g['a_points']>=g['b_points'] else (g['b'],g['a'],g['b_points'],g['a_points']); games.append(dict(a=a,b=b,stage=g['stage'],score=[p,o]))
    if k=='back' and stage=='regular':
        more.append(dict(title=f'The table after week {w}',body=table(['','','Won','Lost'],[[i+1,nm(m),a,b] for i,(m,a,b) in enumerate(league.table_after(y,w))],num=(2,3))))
    A=dict(year=y,week=w,kind=k,title=one(X['TITLE']),lead=' '.join(one(s) for s in X['LEAD']) if k=='ahead' else stories[0]['deck'],written=old['written'] if old else dt.date.today().isoformat(),corrected=(old or {}).get('corrected',[])+([dict(date=dt.date.today().isoformat(),why=correct)] if old else []),**(dict(paper=paperdate(y,w),stories=stories,briefs=[dict(title=one(t),body=one(b)) for t,b in X['BRIEFS']],ads=[dict(title=one(t),body=one(b)) for t,b in X['ADS']]) if k=='back' else {}),games=games,more=more)
    if bad: sys.exit('\n'.join(bad))
    prose.finish(); save(A)
def save(A):
    p=file(A['year'],A['week'],A['kind']); os.makedirs(os.path.dirname(p),exist_ok=True)
    open(p,'w',encoding='utf-8').write(json.dumps(A,ensure_ascii=False,indent=1)+'\n')
    u=address(A['year'],A['week'],A['kind']); L=addresses(); new=[x for x in [u]+[f'{u}#{anchor(g["a"],g["b"])}' for g in A['games']] if x not in L]
    if new: open(LIST,'a',encoding='utf-8').write('\n'.join(new)+'\n')
    print('Saved',os.path.relpath(p,ROOT),'→',u)
def before(rel):
    """A file as it was in the last version that was published."""
    r=subprocess.run(['git','show',f'{os.environ.get("CHECK_BASE") or "HEAD"}:{rel}'],cwd=ROOT,capture_output=True,text=True); return r.stdout if r.returncode==0 else None
def problems():
    E=[]; ids={}
    def anchors(f):
        if f not in ids:
            p=os.path.join(ROOT,f); ids[f]=set(re.findall(r'\sid="?([^"\s>]+)',open(p,encoding='utf-8').read())) if os.path.exists(p) else None
        return ids[f]
    # every address ever given out still opens, at the right place
    now=addresses()
    for l in (before('commentary/addresses.txt') or '').splitlines():
        if l.strip() and l[0]!='#' and l.strip() not in now: E.append(f'commentary/addresses.txt: {l} was removed. The list can only be added to')
    for u in now:
        f,_,i=u.partition('#')
        if anchors(f) is None: E.append(f'{u} no longer opens')
        elif i and i not in anchors(f): E.append(f'{u} opens, but the part after the # has gone')
    for a in articles():
        for t in a.get('stories',[]):
            if t.get('photo') and not os.path.exists(os.path.join(ROOT,t['photo'])): E.append(f'{t["photo"]}, a photograph in week {a["week"]} of {a["year"]}, has gone')
    # a saved article changes only as a correction
    base=os.environ.get('CHECK_BASE') or 'HEAD'
    for rel in subprocess.run(['git','ls-tree','-r','--name-only',base,'commentary/'],cwd=ROOT,capture_output=True,text=True).stdout.split('\n'):
        if not rel.endswith('.json'): continue
        p=os.path.join(ROOT,rel); was=json.loads(before(rel))
        if not os.path.exists(p): E.append(f'{rel} has been deleted'); continue
        is_=json.load(open(p,encoding='utf-8'))
        if is_!=was:
            if any(is_[k]!=was[k] for k in('year','week','kind','written')): E.append(f'{rel}: the season, week, kind or date has changed')
            if is_['corrected'][:len(was['corrected'])]!=was['corrected'] or len(is_['corrected'])<=len(was['corrected']): E.append(f'{rel} was changed without a correction. Use --correct')
    for a in articles():
        for u in [address(a['year'],a['week'],a['kind'])]+[f"{address(a['year'],a['week'],a['kind'])}#{anchor(g['a'],g['b'])}" for g in a['games']]:
            if u not in now: E.append(f'{u} is not in commentary/addresses.txt')
    # every link inside the site goes somewhere
    for p in glob.glob(os.path.join(ROOT,'*.html'))+glob.glob(os.path.join(ROOT,'archive','*.html')):
        f=os.path.relpath(p,ROOT).replace(os.sep,'/')
        for h in set(re.findall(r'<a [^>]*?href="([^"]*)"',open(p,encoding='utf-8').read())):
            if re.match(r'[a-z]+:',h): continue
            q,_,i=h.partition('#'); t=os.path.normpath(os.path.join(os.path.dirname(f),q)).replace(os.sep,'/') if q else f
            if t in('.','..'): t='index.html'
            if anchors(t) is None: E.append(f'{f}: the link to {h} goes nowhere')
            elif i and i[0]!='/' and i not in anchors(t): E.append(f'{f}: the link to {h} opens a page with no such place on it')
    return E
def stale():
    """Look-backs whose scores have since been changed by an NFL correction."""
    out=[]
    for a in articles():
        if a['kind']!='back': continue
        S={r['manager']:r['points'] for r in store.read('scores',a['year']) if r['week']==a['week']}
        for g in a['games']:
            m=g['score']
            if abs(m[0]-S[g['a']])>.001 or abs(m[1]-S[g['b']])>.001: out.append(f"{a['year']} week {a['week']}: {g['a']} v {g['b']} says {m[0]:.2f}–{m[1]:.2f}, now {S[g['a']]:.2f}–{S[g['b']]:.2f}")
    return out
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('do',choices=['due','write','check']); p.add_argument('year',nargs='?',type=int); p.add_argument('week',nargs='?',type=int); p.add_argument('kind',nargs='?',choices=list(KIND)); p.add_argument('--correct'); a=p.parse_args()
    if a.do=='due':
        for x in due(): print('write',*x)
        for x in stale(): print('correct',x)
        if not due() and not stale(): print('nothing')
    elif a.do=='write': write(a.year,a.week,a.kind,a.correct)
    else:
        E=problems(); print('\n'.join(E) or 'Every article and address is safe.'); sys.exit(bool(E))
