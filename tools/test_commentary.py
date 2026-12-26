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
 'a link to a page that is not there':(sub('commentary.html','archive.html','archives.html'),'goes nowhere'),
}
def run(n):
    change,want=CASES[n]
    with tempfile.TemporaryDirectory() as t:
        D=os.path.join(t,'s'); os.mkdir(D)
        for f in os.listdir(ROOT):
            if f.endswith('.html'): shutil.copy(os.path.join(ROOT,f),D)
        shutil.copytree(os.path.join(ROOT,'img/news'),os.path.join(D,'img/news'))
        for f in('archive','commentary'): shutil.copytree(os.path.join(ROOT,f),os.path.join(D,f))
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
with ThreadPoolExecutor(os.cpu_count() or 2) as p: q=p.submit(belt); R=list(p.map(run,CASES))+[q.result()]
for n,ok,o in R:
    if not ok: print('WRONG:',n,'\n   ',o)
print(sum(r[1] for r in R),'of',len(R),'archive tests passed'); sys.exit(any(not r[1] for r in R))
