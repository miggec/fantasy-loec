"""Test the whole database. Run by GitHub before every publish. It exits with an error if anything is wrong, and then nothing is published.

    python3 tools/db/check.py            all the tests
    python3 tools/db/check.py --audit    also work out every fantasy score again from the NFL statistics, and list the differences
"""
import csv,os,re,subprocess,sys
from collections import defaultdict,Counter
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import store
from schema import T,STAGES,GAME_STATUS,KINDS,cols
E=[]
def bad(*a): E.append(' '.join(str(x) for x in a))
near=lambda a,b,t=.015: abs(a-b)<=t
def where(rel):
    p=rel[:-4].split('/')
    if len(p)==1: return p[0],None,None
    if p[0]=='seasons' and len(p)==3: return p[2],int(p[1]),None
    if p[0]=='nfl': return (p[2],int(p[1]),None) if len(p)==3 else (p[2],int(p[1]),int(p[3]))
    return None,None,None
RX={'date':r'\d{4}-\d\d-\d\d','time':r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ'}
def load():
    """Shape: declared tables, exact columns, the right types, no blanks where a value is needed, no repeated keys."""
    DB=defaultdict(dict)
    for rel in store.files():
        t,y,w=where(rel)
        if t not in T or store.path(t,y,w)!=rel: bad(rel,'is not a table in schema.py'); continue
        C=cols(t); raw=open(os.path.join(store.DATA,rel),encoding='utf-8',newline='').read(); R=list(csv.reader(raw.splitlines()))
        if not R or R[0]!=[c[0] for c in C]: bad(rel,'has the wrong columns'); continue
        if '\r' in raw or not raw.endswith('\n'): bad(rel,'has the wrong line endings')
        out=[]; keys=set()
        for n,r in enumerate(R[1:],2):
            if len(r)!=len(C): bad(rel,'line',n,'has',len(r),'values'); continue
            d={}
            for (c,k,opt,_),v in zip(C,r):
                if v=='' and not opt: bad(rel,'line',n,c,'is blank')
                try: d[c]=store.value(v,k)
                except (ValueError,KeyError): bad(rel,'line',n,c,'is not a',k,'→',v); d[c]=None
                if v and k in RX and not re.fullmatch(RX[k],v): bad(rel,'line',n,c,'is not a',k,'→',v)
            key=tuple(d[c[0]] for c in C if c[3])
            if key in keys: bad(rel,'line',n,'repeats',key)
            keys.add(key); out.append(d)
        DB[t][(y,w)]=out
        if store.sha(rel) and t not in('stats','projections'):
            if any(any(ch in v for v in r for ch in '\t') for r in R): bad(rel,'has a tab in it')
    return DB
def main():
    DB=load(); one=lambda t,y=None,w=None:DB[t].get((y,w),[])
    if E: return DB
    M={r['manager'] for r in one('managers')}; P={r['player'] for r in one('players')}; S={r['source']:r for r in one('sources')}; Y={r['season']:r for r in one('seasons')}
    # links between tables
    for t,parts in DB.items():
        C=[(c[0],c[1]) for c in cols(t) if c[1] in('manager','player','src','season')]
        for (y,w),rows in parts.items():
            for c,k in C:
                ok={'manager':M,'player':P,'src':S}.get(k)
                if ok is not None:
                    x={r[c] for r in rows if r[c] is not None}-set(ok)
                    if x: bad(store.path(t,y,w),c,'unknown:',sorted(x)[:5])
            if y and y not in Y: bad(store.path(t,y,w),'is for a season that seasons.csv does not have')
    for r in S.values():
        if r['kind'] not in KINDS: bad('sources.csv',r['source'],'kind must be one of',KINDS)
    if sorted(Y)!=list(range(min(Y),max(Y)+1)): bad('seasons.csv has a hole in it')
    gaps=defaultdict(set)
    for g in one('gaps'):
        if g['table'] not in T: bad('gaps.csv names a table that does not exist:',g['table'])
        gaps[g['season'],g['table']].add(g['column'])
    must=['settings','teams','games','scores','lineups','draft','draft_picks','transactions','brackets']
    for y,s in Y.items():
        name=f'{s["platform"]} {y}:'; TM=one('teams',y); team={r['manager']:r for r in TM}
        for t in must:
            if not one(t,y) and '*' not in gaps[y,t]: bad(name,t,'is empty and gaps.csv does not say why')
            if one(t,y) and '*' in gaps[y,t] and not any(g['season']==y and g['table']==t and g['weeks'] for g in one('gaps')): bad(name,t,'has data, but gaps.csv says it is missing')
        for t,c in(('teams','points_for'),('teams','points_against'),('draft_picks','pick'),('champions','toilet_bowl'),('seasons','playoff_start'),('seasons','last_week')):
            rows=one(t,y) if T[t][0]=='season' else [r for r in one(t) if r['season']==y]
            if any(r[c] is None for r in rows) and c not in gaps[y,t]: bad(name,t,c,'has blanks and gaps.csv does not say why')
        if s['status']=='final':
            for t,full in(('scores',s['teams']*s['regular_weeks']),('games',s['teams']*s['regular_weeks']//2)):
                if sum(r['week']<=s['regular_weeks'] for r in one(t,y))<full and '*' not in gaps[y,t]: bad(name,t,'is incomplete and gaps.csv does not say why')
        if len(TM)!=s['teams']: bad(name,len(TM),'teams, expected',s['teams'])
        if sorted(r['rank'] for r in TM)!=list(range(1,len(TM)+1)): bad(name,'the ranks are not 1 to',len(TM))
        # scores and games agree with each other and with the table
        sc={(r['week'],r['manager']):r for r in one('scores',y)}; W=Counter(); L=Counter(); D=Counter(); PF=defaultdict(float); PA=defaultdict(float); seen=set(); perweek=Counter()
        for r in sc.values():
            if r['manager'] not in team: bad(name,'a score for',r['manager'],'who has no team')
            if r['overridden']!=(r['sleeper_points'] is not None and r['points']!=r['sleeper_points']): bad(name,'week',r['week'],r['manager'],'overridden is wrong')
        for g in one('games',y):
            a,b,w=g['a'],g['b'],g['week']; at=f'week {w} {a} v {b}'
            if g['stage'] not in STAGES or g['status'] not in GAME_STATUS: bad(name,at,'has an unknown stage or status')
            if not a<b: bad(name,at,'must be in alphabetical order')
            for o,p in((a,g['a_points']),(b,g['b_points'])):
                if (w,o) in seen: bad(name,'week',w,o,'plays twice')
                seen.add((w,o))
                if g['status']!='scheduled' and (p is None or (w,o) not in sc or sc[w,o]['points']!=p): bad(name,at,'does not match scores.csv for',o)
            if (g['stage']=='regular')!=(w<=s['regular_weeks']): bad(name,at,'stage does not fit the week')
            if g['stage']=='regular':
                perweek[w]+=2
                if g['status']=='final':
                    x,z=g['a_points'],g['b_points']; PF[a]+=x;PF[b]+=z;PA[a]+=z;PA[b]+=x
                    if x==z: D[a]+=1;D[b]+=1
                    else: W[a if x>z else b]+=1; L[b if x>z else a]+=1
        some=any(g['season']==y and g['table']=='games' and (g['weeks'] or '').startswith('all but') for g in one('gaps'))   # only a few games are known
        if one('games',y) and not some:
            for w in range(1,s['regular_weeks']+1):
                if perweek[w]!=s['teams']: bad(name,'week',w,'has',perweek[w],'teams playing')
            for o,r in team.items():
                if (r['wins'],r['losses'],r['ties'])!=(W[o],L[o],D[o]): bad(name,o,'is',(r['wins'],r['losses'],r['ties']),'in the table but the games give',(W[o],L[o],D[o]))
                for c,v in(('points_for',PF[o]),('points_against',PA[o])):
                    if r[c] is None or not near(r[c],v): bad(name,o,c,'is',r[c],'in the table but the games give',round(v,2))
        if not one('games',y) and all(r['points_for'] is not None and r['points_against'] is not None for r in TM) and abs(sum(r['points_for']-r['points_against'] for r in TM))>.05: bad(name,'points for and against do not balance')
        if sum(r['wins'] for r in TM)!=sum(r['losses'] for r in TM): bad(name,'wins and losses do not balance')
        order=sorted(TM,key=lambda r:(-r['wins']-.5*r['ties'],-(r['points_for'] or 0),r['rank']))
        if [r['manager'] for r in order]!=[r['manager'] for r in sorted(TM,key=lambda r:r['rank'])]: bad(name,'the ranks do not follow wins and then points')
        for r in one('results',y):
            g=next((g for g in one('games',y) if g['week']==r['week'] and r['manager'] in(g['a'],g['b'])),None)
            if g and ((g['a_points']>g['b_points'])==(g['a']==r['manager']))!=r['won']: bad(name,'week',r['week'],r['manager'],'win mark does not match the game')
        st=defaultdict(list)
        for r in one('standings',y): st[r['week']].append(r)
        for w,v in st.items():
            if len(v)!=s['teams'] or any(r['wins']+r['losses']+r['ties']!=w for r in v) or sum(r['wins']-r['losses'] for r in v): bad(name,'the table after week',w,'has the wrong number of games')
            if abs(sum(r['points_for']-r['points_against'] for r in v))>.051*2*len(v): bad(name,'the table after week',w,'has different totals for and against')
            for r in v:
                if r['wins']>team[r['manager']]['wins'] or r['losses']>team[r['manager']]['losses']: bad(name,'the table after week',w,'has more wins or losses for',r['manager'],'than the final table')
        rk=defaultdict(list)
        for r in one('weekly_ranks',y): rk[r['week']].append(r['beaten'])
        for w,v in rk.items():
            if len(v)!=s['teams'] or max(v)>=s['teams']: bad(name,'week',w,'rankings are wrong')
            k=sorted((r['beaten'],sc[w,r['manager']]['points']) for r in one('weekly_ranks',y) if r['week']==w and (w,r['manager']) in sc)
            if any(a[1]>b[1] or a[0]<b[0] and a[1]==b[1] for a,b in zip(k,k[1:])): bad(name,'week',w,'the scores do not fit the weekly rankings')
        # line-ups add up to the score, and fill the slots the league has
        slots=[r for r in one('settings',y) if r['section']=='slots' and r['key'] not in('BN','IR','TAXI')]; need=Counter({r['key']:int(float(r['value'])) for r in slots}); L_=defaultdict(list)
        for r in one('lineups',y): L_[r['week'],r['manager']].append(r)
        if L_ and set(L_)!=set(sc): bad(name,'line-ups and scores cover different weeks')
        for k,R in L_.items():
            st=[r for r in R if r['slot']!='BN']; tot=sum(r['points'] or 0 for r in st)
            if not near(tot,sc[k]['sleeper_points'],.02): bad(name,'week',k[0],k[1],'starters add up to',round(tot,2),'not',sc[k]['sleeper_points'])
            if Counter(r['slot'] for r in st)!=need: bad(name,'week',k[0],k[1],'has the wrong line-up slots')
            pl=[r['player'] for r in R if r['player']]
            if len(pl)!=len(set(pl)): bad(name,'week',k[0],k[1],'has a player twice')
        for w in {k[0] for k in L_}:
            c=Counter(r['player'] for k,R in L_.items() if k[0]==w for r in R if r['player']); x=[p for p,n in c.items() if n>1]
            if x: bad(name,'week',w,'has a player on two teams:',x[:5])
        # draft
        dp=one('draft_picks',y)
        if dp:
            pl=[r['player'] for r in dp if r['player']]
            if len(pl)!=len(set(pl)): bad(name,'a player was drafted twice')
            if len(dp)!=s['teams']*max(r['round'] for r in dp): bad(name,'the draft has',len(dp),'picks')
            for r,o in zip(dp,store.holders([(r['round'],r['slot'],r['manager']) for r in dp],{(t['round'],t['original']):t['owner'] for t in one('traded_picks',y) if t['season']==y})):
                if r['manager']!=o: bad(name,'round',r['round'],r['player_name'],'is credited to',r['manager'],'but',o,'held the pick')
        # transactions
        tx={r['tx'] for r in one('transactions',y)}
        for t in('transaction_moves','transaction_picks','transaction_budget'):
            x={r['tx'] for r in one(t,y)}-tx
            if x: bad(name,t,'has a transaction that is not in transactions.csv')
        # the champion won the final, and the toilet bowl went the way the league had it set
        ch=next((r for r in one('champions') if r['season']==y),None)
        if s['status']=='final' and not ch: bad(name,'is finished but has no champion')
        if ch:
            if (team.get(ch['champion']) or {'rank':99})['rank']>s['playoff_teams']: bad(name,'the champion was not in the playoffs')
            f=next((g for g in one('games',y) if g['stage']=='final'),None)
            if f and ch['champion']!=(f['a'] if f['a_points']>f['b_points'] else f['b']): bad(name,'the champion did not win the final')
            f=next((g for g in one('games',y) if g['stage']=='toilet final'),None)
            if f:
                hi,lo=(f['a'],f['b']) if f['a_points']>f['b_points'] else (f['b'],f['a'])
                if ch['toilet_bowl']!=(lo if s['toilet_rule'].startswith('losers') else hi): bad(name,'the toilet bowl winner does not fit the last game')
        br=[b for b in one('brackets',y) if b['bracket']=='playoffs']; f=next((b for b in br if b['place']==1),None)
        if ch and f and f['advances'] and f['advances']!=ch['champion']: bad(name,'the champion is not the one the bracket says')
        if f and f['a'] and f['b'] and {f['a'],f['b']}!={b['advances'] for b in br if not b['place']}: bad(name,'the finalists did not win their semi-finals')
        t=next((b for b in br if b['place']==3),None)
        if t and t['a'] and t['b'] and {t['a'],t['b']}!={b['other'] for b in br if not b['place']}: bad(name,'the game for third is not between the beaten semi-finalists')
        for b in br:
            if not b['place'] and b['a'] and b['b'] and team[b['a']]['rank']+team[b['b']]['rank']!=s['playoff_teams']+1: bad(name,'the semi-finals do not follow the seeding')
        semis={o for g in one('games',y) if g['stage']=='semi' for o in(g['a'],g['b'])}
        if semis and semis!={r['manager'] for r in TM if r['rank']<=s['playoff_teams']}: bad(name,'the semi-finalists are not the top',s['playoff_teams'])
    # nobody was at a game that his team did not play
    for (y,_),R in DB['player_teams'].items():
        on={(g['week'],t) for g in one('nfl_games',y) for t in(g['home'],g['away'])}; teams={t for _,t in on}
        for r in R:
            if r['team'] not in teams or r['src']=='sleeper-nfl' and (r['week'],r['team']) not in on: bad(store.path('player_teams',y),'week',r['week'],'player',r['player'],'cannot have been at a game with',r['team'])
    # finished seasons are locked
    lock={r['file']:r for r in one('locks')}; final={y for y,s in Y.items() if s['status']=='final'}
    want={f for y in final for f in store.files(y)}; due={f for y in final if store.over(y,21) for f in store.files(y)}
    for f in sorted(due-set(lock)): bad(f,'belongs to a finished season but is not locked. Run tools/db/lock.py')
    for f,r in lock.items():
        if f not in want: bad(f,'is locked but has gone, or its season is not finished')
        elif store.sha(f)!=r['sha256']: bad(f,'has changed since it was locked. Put it back, or follow "Correcting a finished season" in data/README.md')
    for r in one('corrections'):
        if len(r['reason'])<10: bad('corrections.csv',r['date'],r['file'],'needs a proper reason')
        if r['approved_by'] not in M and r['approved_by']!='automatic': bad('corrections.csv',r['date'],'approved_by must be a member of the league')
    # the history of the locks: a lock can only change together with a correction
    try:
        if os.environ.get('CHECK_BASE') and subprocess.run(['git','cat-file','-e',os.environ['CHECK_BASE']+'^{commit}'],cwd=store.ROOT,capture_output=True).returncode: bad('cannot find the last published version to compare with:',os.environ['CHECK_BASE'])
        base=subprocess.run(['git','show',f'{os.environ.get("CHECK_BASE","HEAD")}:data/locks.csv'],cwd=store.ROOT,capture_output=True,text=True)
        if base.returncode==0:
            old={r['file']:r['sha256'] for r in csv.DictReader(base.stdout.splitlines())}; C=subprocess.run(['git','show',f'{os.environ.get("CHECK_BASE","HEAD")}:data/corrections.csv'],cwd=store.ROOT,capture_output=True,text=True).stdout.splitlines()
            cor=open(os.path.join(store.DATA,'corrections.csv'),encoding='utf-8').read().splitlines(); fresh=set(cor)-set(C)
            for l in set(C)-set(cor): bad('corrections.csv: a line was removed or changed. It can only be added to →',l[:80])
            for f,h in old.items():
                if f not in lock or lock[f]['sha256']!=h:
                    if not any(f in l for l in fresh): bad(f,'was unlocked and changed without a new line in corrections.csv')
        # rows entered by hand, and rows about finished seasons, can be added to but not changed without a correction
            for t in('managers','owners','seasons','champions','notes','gaps'):
                was=subprocess.run(['git','show',f'{os.environ.get("CHECK_BASE","HEAD")}:data/{t}.csv'],cwd=store.ROOT,capture_output=True,text=True)
                if was.returncode: continue
                now={tuple(x) for x in csv.reader(open(os.path.join(store.DATA,t+'.csv'),encoding='utf-8'))}
                for x in list(csv.DictReader(was.stdout.splitlines())):
                    if tuple(x.values()) in now or t=='seasons' and x['status']=='live': continue
                    k=next(iter(x.values()))
                    if not any(l.split(',')[1]==t+'.csv' and k in l for l in fresh): bad(t+'.csv','row',k,'was changed or removed without a new line in corrections.csv')
    except FileNotFoundError: pass
    # privacy: this repository is public
    for rel in store.files():
        s=open(os.path.join(store.DATA,rel),encoding='utf-8').read()
        if re.search(r'(?<![0-9a-f.])\d{15,}(?![0-9a-f])',s): bad(rel,'has a Sleeper account or league ID in it')
        if re.search(r'[\w.]+@[\w-]+\.\w',s): bad(rel,'has an email address in it')
    return DB
def audit(DB):
    """Work out fantasy points again from the NFL statistics. Not a test: the NFL corrects its figures after Sleeper has scored a week."""
    n=d=0
    for (y,_),L in DB['lineups'].items():
        rule={r['key']:float(r['value']) for r in DB['settings'][(y,None)] if r['section']=='scoring'}; diff=[]
        for r in L:
            if not r['player'] or r['points'] is None: continue
            st=DB.setdefault('_s',{}).setdefault((y,r['week']),{x['player']:dict(p.split(':',1) for p in x['stats'].split()) for x in DB['stats'].get((y,r['week']),[])}).get(r['player'])
            if st is None: continue
            v=round(sum(float(st[k])*p for k,p in rule.items() if k in st),2); n+=1
            if abs(v-r['points'])>.011: diff.append((r['week'],r['manager'],r['player'],r['points'],v))
        d+=len(diff); print(y,len(diff),'differ, for example',diff[:4])
    print(n,'player scores worked out again,',d,'differ')
if __name__=='__main__':
    DB=main()
    if E:
        print(f'{len(E)} problem{"s" if len(E)>1 else ""}:'); [print(' -',e) for e in E[:60]]; sys.exit(1)
    print('The database is sound:',sum(len(r) for t in DB.values() for r in t.values()),'rows in',sum(len(t) for t in DB.values()),'files.')
    if '--audit' in sys.argv: audit(DB)
