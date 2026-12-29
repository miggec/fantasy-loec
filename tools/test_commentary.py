"""Test the protection of the archive: damages a copy of the site in several ways and makes sure tools/commentary.py notices each one."""
import json,os,re,shutil,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.normpath(os.path.join(HERE,'..'))
A='archive/2026-week-16-look-ahead.html'; J='commentary/2026/16-ahead.json'
def sub(f,a,b):
    def go(D): p=os.path.join(D,f); s=open(p,encoding='utf-8').read(); t=s.replace(a,b); assert s!=t,f; open(p,'w',encoding='utf-8').write(t)
    return go
def rm(f): return lambda D:os.remove(os.path.join(D,f))
CASES={
 'nothing wrong':(lambda D:None,None),
 'an archived page that has gone':(rm(A),'no longer opens'),
 'an old address that has gone':(rm('semis.html'),'no longer opens'),
 'an address taken off the list':(sub('commentary/addresses.txt',A+'\n',''),'can only be added to'),
 'a game whose place on the page has changed':(sub(A,'id="nelms-v-phil"','id="phil-nelms"'),'the part after the # has gone'),
 'a saved article that was rewritten':(sub(J,'Phil leads the series','Phil trails the series'),'without a correction'),
 'a saved article that was deleted':(rm(J),'has been deleted'),
 'a saved article moved to another week':(sub(J,'"week": 16','"week": 14'),'has changed'),
 'a photograph that has gone':(rm('img/news/2026-15-sanders.webp'),'has gone'),
 'a chat preview that has gone':(rm('share/2026-15-back.jpg'),'picture for the chat preview'),
 'a look-ahead with nothing for the group chat':(rm('share/2026-16-ahead.json'),'what the group chat is told'),
 'a link to a page that is not there':(sub('index.html','archive.html','archives.html'),'goes nowhere'),
}
def run(n):
    change,want=CASES[n]
    with tempfile.TemporaryDirectory() as t:
        D=os.path.join(t,'s'); os.mkdir(D)
        for f in os.listdir(ROOT):
            if f.endswith('.html'): shutil.copy(os.path.join(ROOT,f),D)
        shutil.copytree(os.path.join(ROOT,'img/news'),os.path.join(D,'img/news'))
        for f in('archive','commentary','share'): shutil.copytree(os.path.join(ROOT,f),os.path.join(D,f))
        git=lambda *a:subprocess.run(['git','-c','user.name=t','-c','user.email=t@localhost','-c','commit.gpgsign=false',*a],cwd=D,capture_output=True,check=True)
        git('init','-q'); git('add','-A'); git('commit','-qm','before'); change(D)
        o=subprocess.run([sys.executable,os.path.join(HERE,'commentary.py'),'check'],env=dict({k:v for k,v in os.environ.items() if k!='CHECK_BASE'},LOEC_ROOT=D),capture_output=True,text=True)
    return n,(o.returncode==0 if want is None else o.returncode!=0 and want in o.stdout),(o.stdout+o.stderr)[:400]
def belt():
    """A newspaper that leaves out the belt changing hands is refused. In week 15 of 2026 Miguel took it from Ben, and that paper came out before there was a belt."""
    with tempfile.TemporaryDirectory() as t:
        os.makedirs(os.path.join(t,'commentary/2026')); shutil.copy(os.path.join(ROOT,'commentary/2026/15-back.py'),os.path.join(t,'commentary/2026')); shutil.copytree(os.path.join(ROOT,'img/news'),os.path.join(t,'img/news'))
        o=subprocess.run([sys.executable,os.path.join(HERE,'commentary.py'),'write','2026','15','back'],env=dict(os.environ,LOEC_ROOT=t),capture_output=True,text=True)
    return 'a newspaper that leaves out the belt',o.returncode!=0 and 'Championship belt went to Miguel' in o.stderr,(o.stdout+o.stderr)[:400]
def days():
    """Look-aheads are due on Thursday evening, or on Tuesday when the NFL has started by then: a Wednesday opener in 2026, Thanksgiving in 2026 (Wednesday) and 2025 (three games on the Thursday)."""
    sys.path[:0]=[HERE,os.path.join(HERE,'db')]
    import datetime as dt,commentary as c,store
    real=c.file; read=store.read; c.file=lambda *a:'/nowhere'; out=[]
    try:
        for y,s,w in((2026,'2026-09-08',1),(2026,'2026-09-15',None),(2026,'2026-09-16',None),(2026,'2026-09-17',2),(2026,'2026-11-24',12),(2025,'2025-11-25',13),(2025,'2025-12-02',None),(2025,'2025-12-04',14)):
            store.read=lambda t,*a:[r for r in read(t,*a) if t!='seasons' or r['season']<=y]
            got=[x[1] for x in c.due(dt.datetime.fromisoformat(s+'T12:00+00:00')) if x[2]=='ahead']
            if got!=([w] if w else []): out.append(f'{s}: {got}, not {w}')
    finally: c.file=real; store.read=read
    return 'the day a look-ahead is due',not out,'; '.join(out)
def occasions():
    """The first paper has to mention the draft, and the one after the trade deadline the deadline. Byes are only ever a suggestion. In the playoffs the Season summaries page has to keep up. In week 10 of 2026 Rosen started three players who had no game."""
    sys.path[:0]=[HERE,os.path.join(HERE,'db')]
    import occasions as o
    bad=[n for n,ok in (('draft left out',o.missing(2026,1,['A quiet week'])),('draft in',not o.missing(2026,1,['He drafted him first'])),('deadline left out',o.missing(2026,10,['A quiet week'])),('deadline in',not o.missing(2026,10,['Nothing','The trade deadline came and went'])),('no occasion',not o.missing(2026,9,['A quiet week'])),
        ('story behind',any('not been brought up' in x for x in o.behind(2025,17,{2025:16}))),('story up to date',not o.behind(2025,17,{2025:17})),('no playoffs yet',not o.behind(2025,12,{})),
        ('byes',[len(x[1]) for x in o.squeeze(2026,10) if x[0]=='Rosen']==[3])) if not ok]
    return 'the draft, the deadline, the byes and the story of the playoffs',not bad,', '.join(bad)
def links():
    """A game that is mentioned links to its page, and a link to the wrong game, or to one that is not on record, is refused."""
    sys.path[:0]=[HERE,os.path.join(HERE,'db')]
    import prose
    def go(t,*a): n=len(prose.PROBLEMS); s=prose.say(t,*a); r=s.html('a test'),s.render('a test'); bad=prose.PROBLEMS[n:]; del prose.PROBLEMS[n:]; return r,bad
    won="won(2023,2,'Tommy')"; (h,p),b=go('He won by {margin(2023,2,"Tommy")} points.'); (h2,p2),b2=go('He <<won in style|2023,2,"Tommy">>.',won); D='<a href="history-seasons.html#/game/2023/2/Tommy">'
    n=len(prose.PROBLEMS); prose.games('<p><<half a link</p>'); half=len(prose.PROBLEMS)>n; del prose.PROBLEMS[n:]
    bad=[n for n,ok in (('a margin',h==f'He won by {D}67.04 points</a>.' and p=='He won by 67.04 points.' and not b),('words',h2==f'He {D}won in style</a>.' and p2=='He won in style.' and not b2),
        ('no such game',go('He <<won it|2015,16,"Rosen">>.')[1]),('he was not in it',go('He <<won it|2016,12,"Rob">>.')[1]),('another game’s figure',go('He won by <<{margin(2023,2,"Tommy")} points|2023,11,"Tommy">>.')[1]),('half a link',half)) if not ok]
    import players as P
    J='<a href="history-players.html#/player/4984">'; L=P.links
    bad+=[n for n,ok in (('a full name',L('<p>Josh Allen ran. Allen ran.</p><p>Allen’s day.</p>')==f'<p>{J}Josh Allen</a> ran. Allen ran.</p><p>{J}Allen</a>’s day.</p>'),('a surname first',L('<p>Allen ran.</p><p>Josh Allen</p>').startswith(f'<p>{J}Allen')),
        ('a surname alone',L('<p>Allen ran.</p>')=='<p>Allen ran.</p>'),('two of them',L('<p>Josh Allen and Keenan Allen.</p><p>Tyreek Hill</p>').count('<a ')==3),('a link inside a link',L('<a href="x">Josh Allen</a>').count('<a ')==1),('the award',L('<p>The Calvin Johnson Award</p>').count('<a ')==0),
        ('a defence',L('<p>The Green Bay defence. The Green Bay weather.</p>').count('#/player/GB"')==1),('an article',L('<p>Josh Allen ran.</p><p>Allen ran. Josh Allen sat.</p>',True)==f'<p>{J}Josh Allen</a> ran.</p><p>Allen ran. Josh Allen sat.</p>'),('a headline',L('<h2>Josh Allen</h2>',True).count('<a ')==0),
        ('his position',P.positions(L('<table><tr><td>Josh Allen</td><td>He took Josh Allen.</td></tr></table><p>Josh Allen</p>')).count('</a> <small class="pos">QB</small></td>')==1==P.positions(L('<table><tr><td>Josh Allen</td><td>He took Josh Allen.</td></tr></table><p>Josh Allen</p>')).count('pos')),
        ('in a sentence',go('He <<caught it|"CeeDee Lamb">>.')==(('He <a href="history-players.html#/player/6786">caught it</a>.','He caught it.'),[])),('nobody',go('He <<caught it|"Nobody Here">>.')[1]),('not placed',P.unplaced('<p>Lamb ran. Josh Allen ran. Allen ran.</p>',2026)==['Lamb'])) if not ok]
    import honours as H
    A='<a href="trophies.html#almost">'
    bad+=[n for n,ok in (('an award',H.links('<p>The Calvin Johnson Award. The Calvin Johnson Award.</p><p>The Calvin Johnson Award for Almost Winning</p>')==f'<p>The {A}Calvin Johnson Award</a>. The Calvin Johnson Award.</p><p>The {A}Calvin Johnson Award for Almost Winning</a></p>'),
        ('an award in an article',H.links('<h2>Calvin Johnson Award</h2><p>Calvin Johnson Award</p><p>Calvin Johnson Award</p>','',True)==f'<h2>Calvin Johnson Award</h2><p>{A}Calvin Johnson Award</a></p><p>Calvin Johnson Award</p>'),
        ('an ordinary word',H.links('<p>He won the toilet bowl and the championship.</p>').count('<a ')==0),('an award in a button',H.links('<button>League shield</button>').count('<a ')==0),
        ('other words for an award',go('His <<shelf|"Most playoff wins">>.')==(('His <a href="trophies.html#playoffs">shelf</a>.','His shelf.'),[])),
        ('the same game twice',prose.once(f'{D}67.04 points</a> and {D}67.04 points</a>').count('<a ')==1)) if not ok]
    return 'links to games, players and awards',not bad,', '.join(bad)
def chat():
    """The WhatsApp message has plain characters only and refuses a story that is not in the article."""
    sys.path[:0]=[HERE]
    import whatsapp as w
    a=json.load(open(os.path.join(ROOT,'commentary/2026/15-back.json'),encoding='utf-8')); t=w.message(a,['Bench pressed'])
    try: w.message(a,['No such story']); bad=True
    except SystemExit: bad=False
    return 'the WhatsApp message',t.isascii() and t.startswith('*Main headline: Colonel Blunder*') and re.search(r'/archive/2026-week-15-look-back\.html\?v=[0-9a-f]{4}$',t) is not None and not bad,t
with ThreadPoolExecutor(os.cpu_count() or 2) as p: q=p.submit(belt); R=list(p.map(run,CASES))+[q.result()]
R+=[days(),chat(),occasions(),links()]
for n,ok,o in R:
    if not ok: print('WRONG:',n,'\n   ',o)
print(sum(r[1] for r in R),'of',len(R),'archive tests passed'); sys.exit(any(not r[1] for r in R))
