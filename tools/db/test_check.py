"""Test the tests. Damages a copy of the database in many ways and makes sure that check.py notices every one. Also makes sure that prose.py refuses false or untested claims.

    python3 tools/db/test_check.py
"""
import os,re,shutil,subprocess,sys,tempfile
from concurrent.futures import ThreadPoolExecutor
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); sys.path.insert(0,os.path.join(HERE,'..'))
import store
def edit(f,a,b,n=1):
    def go(D):
        p=os.path.join(D,f); s=open(p,encoding='utf-8').read(); t=re.sub(a,b,s,count=n,flags=re.M); assert s!=t,f'{f}: nothing to change'; open(p,'w',encoding='utf-8').write(t)
    return go
def add(f,line): return lambda D:open(os.path.join(D,f),'a',encoding='utf-8').write(line+'\n')
def drop(f): return lambda D:os.remove(os.path.join(D,f))
L=str(max(int(f.split('/')[1]) for f in store.files() if f.startswith('seasons/')))
CASES={
 'a changed score in a finished season':(edit('seasons/2023/scores.csv',r'^(\d+,\w+,)\d+',r'\g<1>999'),'has changed since it was locked'),
 'a missing file from a finished season':(drop('seasons/2022/draft.csv'),'locked but has gone'),
 'a changed NFL statistic':(edit('nfl/2020/stats/16.csv','rush_td:6','rush_td:5'),'has changed since it was locked'),
 'a table nobody declared':(add('seasons/2024/extra.csv','x'),'is not a table'),
 'a wrong heading':(edit(f'seasons/{L}/games.csv','^week','wk'),'wrong columns'),
 'words where a number should be':(edit(f'seasons/{L}/scores.csv',r'^(\d+,\w+,)[\d.]+',r'\1lots'),'is not a num'),
 'a score that does not match its game':(edit(f'seasons/{L}/scores.csv',r'^(1,Aaron,)[\d.]+,[\d.]+',r'\g<1>1,1'),'does not match scores.csv'),
 'a win that never happened':(edit(f'seasons/{L}/teams.csv',r'^(Aaron,\d+),\d+',r'\1,14'),'the games give'),
 'a player at a game his team did not play':(edit(f'seasons/{L}/player_teams.csv',r'^(\d+,\w+,)[A-Z]+,sleeper-nfl',r'\1XXX,sleeper-nfl'),'cannot have been at a game'),
 'an unknown manager':(edit(f'seasons/{L}/draft_picks.csv',r',Aaron,',',Nobody,'),'unknown'),
 'an unknown player':(edit(f'seasons/{L}/draft_picks.csv',r'^((?:\d+,){3}\w+,)\d+',r'\g<1>99999999'),'unknown'),
 'a swapped pick credited to the wrong manager':(edit('seasons/2024/draft_picks.csv',r'^(17,3,168,)George',r'\1Rosen'),'held the pick'),
 'an unknown source':(edit(f'seasons/{L}/games.csv',r'sleeper$','a hunch'),'unknown'),
 'a repeated row':(lambda D:(lambda p:open(p,'a').write(open(p).read().splitlines()[1]+'\n'))(os.path.join(D,f'seasons/{L}/teams.csv')),'repeats'),
 'a line-up that does not add up':(edit(f'seasons/{L}/lineups.csv',r'^(\d+,\w+,1,QB,\w+,)[\d.-]+',r'\g<1>500'),'starters add up to'),
 'the wrong champion':(edit('champions.csv','^2024,Nelms','2024,George'),'champion did not win the final'),
 'a champion the bracket does not agree with':(edit('champions.csv','^2017,Phil','2017,Rob'),'not the one the bracket says'),
 'an old score that does not fit the weekly rankings':(lambda D:[edit('seasons/2016/scores.csv','^12,Phil,138.8','12,Phil,130')(D),edit('seasons/2016/games.csv','138.8,','130,')(D)],'do not fit the weekly rankings'),
 'an old table that does not add up':(lambda D:edit('seasons/2016/standings.csv','414.5','424.5')(D),'has different totals for and against'),
 'the wrong toilet bowl winner':(edit('champions.csv','^2024,Nelms,Fiely','2024,Nelms,Rosen'),'toilet bowl'),
 'a gap nobody explained':(edit('gaps.csv',r'^2016,scores.*\n',''),'is incomplete and gaps.csv does not say why'),
 'a league ID':(add('notes.csv','x,,member,1234567890123456789,,member'),'account or league ID'),
 'an email address':(add('notes.csv','x,,member,someone@example.com,,member'),'email address'),
 'old points that do not balance':(edit('seasons/2015/teams.csv','1384,1286','1394,1286'),'points for and against do not balance'),
 'the wrong man in the game for third':(edit('seasons/2015/brackets.csv','^playoffs,4,2,3,George,Phil,George,Phil','playoffs,4,2,3,George,Miguel,George,Miguel'),'not between the beaten semi-finalists'),
 'a guess filled in for an ESPN score':(edit('seasons/2016/teams.csv',r'^(George,\d+,\d+,\d+,\d+),,',r'\1,1500,1500'),'has changed since it was locked'),
}
def run(name):
    change,want=CASES[name]
    with tempfile.TemporaryDirectory() as t:
        D=os.path.join(t,'data'); shutil.copytree(store.DATA,D,copy_function=os.symlink)
        for r,_,F in os.walk(D):   # links are quick to make; turn into real files only what a test may write to
            for f in F:
                p=os.path.join(r,f)
                if '/nfl/' not in p or p.endswith('2020/stats/16.csv'): q=os.path.realpath(p); os.remove(p); shutil.copyfile(q,p)
        change(D); o=subprocess.run([sys.executable,os.path.join(HERE,'check.py')],env=dict(os.environ,LOEC_DATA=D),capture_output=True,text=True)
    return name,o.returncode!=0 and want in o.stdout,(o.stdout+o.stderr)[:300]
def words():
    import prose; out=[]
    for name,s,want in(('a false claim',prose.say('Phil won it.',"champion(2024)=='Phil'"),'is not true'),('a score with no unit',prose.say("Nelms won it with {score(2024,17,'Nelms')}.","champion(2024)=='Nelms'"),'with no unit'),('a figure typed in by hand',prose.say('He scored 40.5 points.'),'typed in by hand'),('a claim with no test',prose.say('Nobody has ever done it.'),'with no test'),('a name with no test',prose.say('Phil was unlucky.'),'no test mentions'),('a calculation that fails',prose.say("{pts(2024,1,'Nobody At All')}"),'cannot work out')):
        prose.PROBLEMS.clear(); s.render('test'); out.append((name,any(want in p for p in prose.PROBLEMS),str(prose.PROBLEMS)))
    prose.PROBLEMS.clear(); prose.say("Nelms won it with {score(2024,17,'Nelms')} points.","champion(2024)=='Nelms'").render('test'); out.append(('a true claim is accepted',not prose.PROBLEMS,str(prose.PROBLEMS))); return out
if __name__=='__main__':
    with ThreadPoolExecutor(os.cpu_count() or 2) as p: R=list(p.map(run,CASES))+words()
    for n,ok,o in R:
        if not ok: print('NOT NOTICED:',n,'\n   ',o)
    print(sum(r[1] for r in R),'of',len(R),'tests passed'); sys.exit(any(not r[1] for r in R))
