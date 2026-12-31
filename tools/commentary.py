"""The weekly commentary: a look-ahead before each week and a look-back after it. COMMENTARY.md explains how to write one.

    python3 tools/commentary.py due                       what needs writing today, or "nothing"
    python3 tools/commentary.py write 2026 15 back        check commentary/2026/15-back.py against the database and save it for good
    python3 tools/commentary.py write 2026 15 back --correct "why"    save a corrected version at the same address
    python3 tools/commentary.py chat 2026 16              check commentary/2026/16-chat.py and save what the group chat is told about a look-ahead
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
def preview(a): return f"share/{a['year']}-{a['week']}-{a['kind']}.jpg"          # the picture a chat shows with the link, from tools/preview.js
def told(y,w): return os.path.join(ROOT,'share',f'{y}-{w}-ahead.json')          # a look-ahead's stories as the group chat gets them, the main one first
def headlines(a): return json.load(open(told(a['year'],a['week']),encoding='utf-8'))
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
    # look-aheads come out on Thursday evening, London time. If the NFL has started by then (a Wednesday game, Thanksgiving, Christmas), on Tuesday
    def day(w): a=min(D[w]); return 1 if a.weekday()==2 or a.weekday()==3 and D[w].count(a)>1 else 3
    for w in sorted({g['week'] for g in store.read('games',y)}):
        if w not in D: continue
        if min(D[w])>=t and (min(D[w])-t).days<=6 and t.weekday()>=day(w) and not os.path.exists(file(y,w,'ahead')): out.append((y,w,'ahead'))
        if max(D[w])<t and (t-max(D[w])).days<=6 and not os.path.exists(file(y,w,'back')): out.append((y,w,'back') if played(y,w) else (y,w,'back, once the results are in. Refresh the data first'))
    return sorted(out,key=lambda x:x[1])
def paperdate(y,w): return (max(dt.date.fromisoformat(g['date']) for g in store.read('nfl_games',y) if g['week']==w)+dt.timedelta(1)).isoformat()   # the paper is dated the morning after the last game
def weekend(y,w):
    """The days a week is played over, as in 24 to 28 December."""
    D=sorted(dt.date.fromisoformat(g['date']) for g in store.read('nfl_games',y) if g['week']==w); a,b=D[0],D[-1]; return f'{a.day}{"" if a.month==b.month else f" {a:%B}"} to {b.day} {b:%B %Y}'
AFTER=r'[A-Z][\w.’-]+, an? (?:[\w’-]+ ){0,3}?(?:quarterback|running back|fullback|wide receiver|receiver|tight end|kicker)\b|\b(?:Quarterback|Running Back|Fullback|Wide Receiver|Tight End|Kicker) [A-Z]\w+'   # a player explained after his name, or a position in capitals
def story(head,text,size='minor',kicker=None,deck=None,pair=None,photo=None,alt=None,caption=None): return dict(head=head,text=text,size=size,kicker=kicker,deck=deck,pair=pair,photo=photo,alt=alt,caption=caption)
def rnd(figure,corner,head,text): return dict(figure=figure,corner=corner,head=head,text=text)   # a round of a playoff game: a big figure, whose corner it belongs to, and the story
def bout(name,*x,stake=None): return dict(name=name,stake=stake,rounds=[r for r in x if isinstance(r,dict)],text=[r for r in x if not isinstance(r,dict)])   # a game in a look-ahead: a name for it, then rounds or a sentence or two
def tape(y,w,a,b,playoff):
    """The tale of the tape: what each side brings, worked out from the database. (label, a's, b's, who has the better of it)"""
    import league as l
    before=min(w-1,l.SEASON[y]['regular_weeks']); L=[]
    def row(t,f,better=1,show=str): p,q=f(a),f(b); L.append([t,show(p),show(q),'' if p==q or not better or None in(p,q) else 'ab'[(p<q)==(better>0)]])
    if before>0:
        R={x[0]:x for x in l.table_after(y,before)}; row('Finished' if playoff else 'Place',lambda m:l.rank(y,m) if playoff else l.rank_after(y,before,m),-1,lambda n:f"{n}{'th' if 10<n<14 else {1:'st',2:'nd',3:'rd'}.get(n%10,'th')}"); row('Record',lambda m:R[m][1],1,lambda n:f'{n}–{before-n}')
    M=[m for m in l.series(a,b) if (m[0],m[1])<(y,w)]; row('Head to head',lambda m:sum(x[2]==m for x in M))
    if before>0: row('Winning run',lambda m:next((i for i in range(before) if not l.won(y,before-i,m)),before))
    if playoff: row('Finals since 2018',lambda m:l.finals_since(m,2018))
    row('Titles',lambda m:sum(z<y for z in l.titles(m)))
    if playoff: row('Last title',lambda m:max((z for z in l.titles(m) if z<y),default=None),1,lambda z:str(z or '–')); row('Waiver moves',lambda m:len([t for t in l.moves(y,m) if t['week']<w]),0)
    return L
DULL=r'(?<![\d.])\d{2,3}\.\d+ (?:to|against) \d|\b(?:bench(?:ed|es)?|line-?ups?|slots?|starters?|sit|sat)\b'   # scores, and who was started or left out
def write(y,w,k,correct=None):
    import league
    league.COUNT_PLAYED={(y,w)} if k=='back' else set()
    import prose
    say_fig=lambda f,x:prose.say(f,*x['text'].tests)
    import trophies
    prose.NS.update(belt=trophies.belt,holder=trophies.holder,streak=trophies.streak,high_score=trophies.high,high_season=trophies.season,most_playoff_wins=trophies.playoff_wins)
    from base import med,table,nm
    src,dst=file(y,w,k,'py'),file(y,w,k); old=json.load(open(dst,encoding='utf-8')) if os.path.exists(dst) else None
    if old and not correct: sys.exit('That article is already saved. To correct a mistake in it, use --correct "why".')
    G=matches(y,w)
    if not G: sys.exit(f'There are no games in week {w} of {y}.')
    if k=='back' and not played(y,w): sys.exit(f'Week {w} is not over yet.')
    X=dict(say=prose.say,story=story,rnd=rnd,bout=bout); exec(compile(open(src,encoding='utf-8').read(),src,'exec'),X)
    at=f'{y} week {w}, {k}'; one=lambda s:s.render(at); full=lambda s:s.html(at); para=lambda L:''.join(prose.once(f'<p>{" ".join(full(s) for s in p)}</p>') for p in L); bare=prose.unlink; bad=[]   # full() has the links to the games, one() does not
    stage=G[0]['stage']; reg=lambda g:g['stage']=='regular'; before=w-1; games=[]; stories=[]
    if k=='back': X['GAMES']={}
    want={anchor(g['a'],g['b']):g for g in G}; have={anchor(*p):v for p,v in X['GAMES'].items()}
    if k=='ahead':
        for a in want.keys()-have.keys(): bad.append(f'{a} is missing')
    for a in have.keys()-want.keys(): bad.append(f'{a} is not a game in week {w}')
    fight=k=='ahead' and stage=='regular'; top=[anchor(*p) for p in X.get('MAIN',[])]
    if k=='ahead' and len(one(X['STORY'][0]))>28: bad.append('The headline in STORY is over 28 characters. Make it shorter')
    if fight:
        import fights
        S=fights.stakes(y,w)
        if not 1<=len(top)<=2 or not set(top)<=want.keys(): bad.append('MAIN must name one or two games of the week')
        X['GAMES']=dict(sorted(X['GAMES'].items(),key=lambda x:top.index(anchor(*x[0])) if anchor(*x[0]) in top else 9))
    for pair,B in X['GAMES'].items():
        g=want.get(anchor(*pair))
        if not g: continue
        a,b=pair; playoff=g['stage'] in('semi','final'); at_=f'{a} v {b}'
        if playoff and not 3<=len(B['rounds'])<=5: bad.append(f'{at_} needs three to five rounds')
        main=fight and anchor(a,b) in top
        if not playoff and not 1<=len(B['text'])<=(4 if main else 3): bad.append(f'{at_} needs one to {"four" if main else "three"} sentences')
        if B['stake'] and not main: bad.append(f'{at_} is not a main event, so the page would not show its stake. Put it in the text')
        if main and not B['stake']: bad.append(f'{at_} is a main event, so it needs stake=say(…): what happens if he wins and if he loses')
        r=[dict(figure=one(say_fig(x['figure'],x)),corner='ab'[x['corner']==b],title=one(x['head']),body=full(x['text'])) for x in B['rounds']]; t=prose.once(' '.join(full(x) for x in B['text'])); z=full(B['stake']) if B['stake'] else None
        for x in r:
            if x['corner']=='a' and B['rounds'][r.index(x)]['corner']!=a: bad.append(f'{at_}: a round belongs to neither of them')
        for x in map(bare,[q['body'] for q in r]+[t]+([z] if z else [])):
            if re.search(DULL,x): bad.append(f'{at_}: “{x[:60]}…” is about scores or who was started. Tell the story instead')
            if len(x.split())>55: bad.append(f'{at_}: “{x[:60]}…” runs to {len(x.split())} words. All the sentences of a game together may have 55')
        games.append(dict(a=a,b=b,stage=g['stage'],name=one(B['name']),rounds=r,text=t,tape=tape(y,w,a,b,playoff),**(dict(main=main,stake=z,place=[S['now'].get(m) for m in(a,b)],ways=[S['ways'].get(m) for m in(a,b)]) if fight else {})))
    more=[dict(title=one(t),body=para(p)) for t,p in X.get('MORE',[])]
    if k=='ahead':
        import league
        circle=[(a,b,*[sum(m[2]==o for m in league.series(a,b)) for o in(a,b)]) for a,b in X.get('CIRCLE',[])]
        for a,b,p,q in circle:
            if p<=q: bad.append(f'{a} does not have the better of {b}')
        card=dict(headline=dict(title=one(X['STORY'][0]),body=para(X['STORY'][1])),circle=dict(sides=circle,text=full(X['CIRCLE_TEXT'])) if circle else None)
        if fight: card['card']=dict(final=S['final'],swing=round(S['swing']),top=S['top'],weeks=w-1,cut=[list(r) for r in league.table_after(y,w-1)] if w>1 else [])
    if k=='back':
        # the newspaper. Each story belongs to one game, or to none; every score is listed on the page anyway
        told=set(); size=[t['size'] for t in X['STORIES']]
        if size[:1]!=['main'] or size.count('main')!=1: bad.append('The first story must have size="main", and no other story')
        if not 2<=size.count('second')<=3: bad.append('Two or three stories must have size="second"')
        if X['STORIES'][0]['photo'] is None or sum(t['photo'] is not None for t in X['STORIES'])<2: bad.append('The main story needs a photograph, and so does at least one other')
        for t in X['STORIES']:
            i=anchor(*t['pair']) if t['pair'] else None; h=one(t['head']); body=para(t['text']); words=len(re.sub('<[^>]+>',' ',bare(body)).split())
            if i and i not in want: bad.append(f'{i} is not a game in week {w}')
            if i in told: bad.append(f'{i} has two stories. Give the second one no pair')
            if i: told.add(i)
            if len(h)>(24 if t['size']=='main' else 32): bad.append(f'The headline “{h}” is too long. Make it short, and put the facts in the deck')
            if not t['deck']: bad.append(f'“{h}” needs a deck that says plainly what happened')
            if words>(230 if t['size']=='main' else 150): bad.append(f'“{h}” runs to {words} words. Cut it')
            if re.search(r'(?<!\d)\d{1,2}–\d{1,2}(?!\d)',h+bare(body)): bad.append(f'“{h}” gives a team’s record. Tell the news of the week instead')
            if m:=re.search(AFTER,re.sub('<[^>]+>',' ',f"{one(t['deck']) if t['deck'] else ''} {bare(body)}")): bad.append(f'“{h}” says “{m[0].strip()}”. Put his team and position in front of his name, in lower case: {{intro("Raheim Sanders")}} gives “Browns running back Raheim Sanders”')
            f=f'img/news/{y}-{w}-{t["photo"]}.webp' if t['photo'] else None
            if f and not os.path.exists(os.path.join(ROOT,f)): bad.append(f'{f} has not been drawn. Run node tools/photos.js {y} {w}')
            if f and not(t['alt'] and t['caption']): bad.append(f'“{h}” needs alt and caption for its photograph')
            stories.append(dict(id=i,size=t['size'],title=h,body=body,photo=f,**{x:one(t[x]) if t[x] else None for x in('kicker','deck','alt','caption')}))
        for g in sorted(G,key=lambda g:-max(g['a_points'],g['b_points'])):
            a,b,p,o=(g['a'],g['b'],g['a_points'],g['b_points']) if g['a_points']>=g['b_points'] else (g['b'],g['a'],g['b_points'],g['a_points']); games.append(dict(a=a,b=b,stage=g['stage'],score=[p,o]))
    if k=='back' and not(old and (y,w)==(2026,15)):   # that paper came out before there was a belt
        # a record that was taken, matched or extended is news, and so is the belt when it changes hands
        A_=[re.sub('<[^>]+>',' ',f'{s["title"]} {s["deck"]} {bare(s["body"])}') for s in stories]+[f'{one(t)} {one(b)}' for t,b in X['BRIEFS']]
        for r,n,_,new in trophies.news(y,w):
            for m in new:
                if not any(re.search(trophies.NEWS[r],t,re.I) and re.search(rf'\b{re.escape(trophies.show(m))}\b',t) for t in A_): bad.append(f'{n} went to {m} this week, or he extended it, and no story or brief says so. See python3 tools/trophies.py {y} {w}')
        import occasions
        bad+=occasions.missing(y,w,A_)+occasions.behind(y,w)
    if k=='back' and stage=='regular':
        more.append(dict(title=f'The table after week {w}',body=table(['','','Won','Lost'],[[i+1,nm(m),a,b] for i,(m,a,b) in enumerate(league.table_after(y,w))],num=(2,3))))
    A=dict(year=y,week=w,kind=k,title=one(X['TITLE']),lead=' '.join(one(s) for s in X['LEAD']) if k=='ahead' else stories[0]['deck'],written=old['written'] if old else dt.date.today().isoformat(),corrected=(old or {}).get('corrected',[])+([dict(date=dt.date.today().isoformat(),why=correct)] if old else []),**(dict(paper=paperdate(y,w),stories=stories,briefs=[dict(title=one(t),body=full(b)) for t,b in X['BRIEFS']],ads=[dict(title=one(t),body=one(b)) for t,b in X['ADS']]) if k=='back' else card),games=games,more=more)
    if k=='ahead' and dt.date.today()>min(dt.date.fromisoformat(g['date']) for g in store.read('nfl_games',y) if g['week']==w): A['late']=(old or {}).get('late',not old)
    if bad: sys.exit('\n'.join(bad))
    prose.finish(); save(A)
    import players
    text=lambda x:' '.join(map(text,x.values() if isinstance(x,dict) else x)) if isinstance(x,(dict,list)) else x if isinstance(x,str) else ''
    if n:=players.unplaced(text(A),y): print('These may be players who have no link:',', '.join(n)+'. Use the full name once, or write <<Lamb|"CeeDee Lamb">>')
def chat(y,w):
    """What the group chat is told about a look-ahead. It is not part of the article, so it can be written again."""
    import league; league.COUNT_PLAYED=set()
    import prose
    import trophies; prose.NS.update(belt=trophies.belt,holder=trophies.holder,streak=trophies.streak,high_score=trophies.high,high_season=trophies.season,most_playoff_wins=trophies.playoff_wins)
    src=file(y,w,'chat','py'); X=dict(say=prose.say); exec(compile(open(src,encoding='utf-8').read(),src,'exec'),X); at=f'{y} week {w}, chat'
    L=[dict(title=h.render(at),text=t.render(at)) for h,t in X['CHAT']]; bad=[]
    if not 2<=len(L)<=3: bad.append('CHAT needs two or three stories')
    for i,s in enumerate(L):
        if len(s['title'].split())<6: bad.append(f'“{s["title"]}” is too short to say what the story is. Name who it is about and what is at stake')
        if len(s['title'])>85: bad.append(f'“{s["title"]}” is over 85 characters')
        if not any(re.search(rf'\b{re.escape(m)}\b',s['title'].replace('’',"'")) for m in league.MANAGER): bad.append(f'“{s["title"]}” names nobody')
        if len(s['text'].split())>20: bad.append(f'“{s["title"]}” has over 20 words under it. One short sentence is enough')
    if bad: sys.exit('\n'.join(bad))
    prose.finish(); open(told(y,w),'w',encoding='utf-8').write(json.dumps(L,ensure_ascii=False,indent=1)+'\n'); print('Saved',os.path.relpath(told(y,w),ROOT))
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
        if not os.path.exists(os.path.join(ROOT,preview(a))): E.append(f'{preview(a)}, the picture for the chat preview, is missing. Run node tools/preview.js {a["year"]} {a["week"]} {a["kind"]}')
        if a['kind']=='ahead' and not os.path.exists(told(a['year'],a['week'])): E.append(f'share/{a["year"]}-{a["week"]}-ahead.json, what the group chat is told, is missing. Write commentary/{a["year"]}/{a["week"]}-chat.py and run python3 tools/commentary.py chat {a["year"]} {a["week"]}')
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
    p=argparse.ArgumentParser(); p.add_argument('do',choices=['due','write','chat','check']); p.add_argument('year',nargs='?',type=int); p.add_argument('week',nargs='?',type=int); p.add_argument('kind',nargs='?',choices=list(KIND)); p.add_argument('--correct'); a=p.parse_args()
    if a.do=='due':
        for x in due(): print('write',*x)
        for x in stale(): print('correct',x)
        if not due() and not stale(): print('nothing')
    elif a.do=='chat': chat(a.year,a.week)
    elif a.do=='write': write(a.year,a.week,a.kind,a.correct)
    else:
        E=problems(); print('\n'.join(E) or 'Every article and address is safe.'); sys.exit(bool(E))
