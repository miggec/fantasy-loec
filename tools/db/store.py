"""Reading and writing the CSV files. Everything that touches the database goes through here."""
import csv,datetime as dt,glob,io,os,hashlib
from schema import T,cols
ROOT=os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..')); DATA=os.environ.get('LOEC_DATA') or os.path.join(ROOT,'data')
def path(t,season=None,week=None):
    s=T[t][0]
    if s=='all': return f'{t}.csv'
    if s=='season': return f'seasons/{season}/{t}.csv'
    if s=='nfl': return f'nfl/{season}/{t}.csv'
    return f'nfl/{season}/{t}/{week:02d}.csv'
def text(v):
    if v is None: return ''
    if isinstance(v,bool): return 'yes' if v else 'no'
    if isinstance(v,float): return f'{v:.4f}'.rstrip('0').rstrip('.') if v==v else ''
    return str(v)
def value(s,kind):
    if s=='': return None
    if kind in('int','season'): return int(s)
    if kind=='num': return float(s)
    if kind=='bool': return {'yes':True,'no':False}[s]
    return s
def write(t,rows,season=None,week=None):
    C=cols(t); key=[i for i,c in enumerate(C) if c[3]]
    conv=lambda r:[r.get(c[0]) for c in C]
    L=sorted((conv(r) for r in rows),key=lambda r:tuple((r[i] is not None,(0,r[i],'') if isinstance(r[i],(int,float)) else (1,0,str(r[i]))) for i in key))
    b=io.StringIO(); w=csv.writer(b,lineterminator='\n'); w.writerow([c[0] for c in C]); w.writerows([text(v) for v in r] for r in L)
    p=os.path.join(DATA,path(t,season,week)); os.makedirs(os.path.dirname(p),exist_ok=True)
    s=b.getvalue()
    if os.path.exists(p) and open(p,encoding='utf-8').read()==s: return False
    open(p,'w',encoding='utf-8',newline='').write(s); return True
def read(t,season=None,week=None):
    p=os.path.join(DATA,path(t,season,week))
    if not os.path.exists(p): return []
    C={c[0]:c[1] for c in cols(t)}
    with open(p,encoding='utf-8',newline='') as f: return [{k:value(v,C[k]) for k,v in r.items()} for r in csv.DictReader(f)]
def weeks(t,season): return sorted(int(os.path.basename(p)[:2]) for p in glob.glob(os.path.join(DATA,f'nfl/{season}/{t}/*.csv')))
def sha(rel): return hashlib.sha256(open(os.path.join(DATA,rel),'rb').read()).hexdigest()
def files(season=None):
    L=[os.path.relpath(p,DATA).replace(os.sep,'/') for p in glob.glob(os.path.join(DATA,'**','*.csv'),recursive=True)]
    return sorted(x for x in L if season is None or f'/{season}/' in x)
def holders(picks,held):
    """Who held each pick: [(round, slot, team it is credited to)] and {(round, first owner): last owner}. A slot belongs to the team with most of its picks. So it does not matter whether Sleeper has already applied the swaps, as it does now, or ignored them, as it did in 2018."""
    n={}
    for r,s,t in picks: n.setdefault(s,{}); n[s][t]=n[s].get(t,0)+1
    home={s:max(c,key=c.get) for s,c in n.items()}
    return [held.get((r,home[s]),home[s]) for r,s,t in picks]
def over(season,days):
    """Has the whole NFL season been over for this many days? The NFL corrects its statistics for about a week."""
    d=[g['date'] for g in read('nfl_games',season) if g['date']]
    return bool(d) and dt.date.fromisoformat(max(d))+dt.timedelta(days)<=dt.date.today()
