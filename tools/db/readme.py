"""Write the list of tables in data/README.md from schema.py."""
import os,re,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import store
from schema import T
W={'all':'data/','season':'data/seasons/<year>/','nfl':'data/nfl/<year>/','week':'data/nfl/<year>/<table>/<week>.csv'}
def tables(): return '\n'.join(f'\n**`{w}`**\n\n| Table | What it holds |\n|---|---|\n'+'\n'.join(f'| `{t}` | {s[2]} |' for t,s in T.items() if s[0]==k) for k,w in W.items())
def write():
    p=os.path.join(store.ROOT,'data','README.md'); s=open(p).read(); t=re.sub(r'(<!-- tables -->\n).*(<!-- /tables -->)',lambda m:m[1]+tables()+'\n\n'+m[2],s,flags=re.S)
    if s!=t: open(p,'w').write(t)
if __name__=='__main__': write()
