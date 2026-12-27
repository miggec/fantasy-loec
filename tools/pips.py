"""The gold pips after a manager's name, one for each championship. page() in base.py puts every page through add(), so nothing has to be written by hand.
Only a name that stands alone gets them: a heading, a name plate, a caption. Never a name in a sentence or a table, and never anything in the newspaper.
Pages that write names in the browser (Data and Rivals) also get SCRIPT, which does the same there."""
import html,json,re
import league
N={m:len(league.titles(m)) for m in league.MANAGER if league.titles(m)}
_tag=re.compile(r'''(<!--.*?-->|<script\b.*?</script>|<(?:"[^"]*"|'[^']*'|[^'">])*>)''',re.S)
SKIP={'table','script','style','title','select','option','textarea','svg','noscript'}
INLINE={'a','b','i','em','strong','span','small','u'}   # a sentence can run on through these
def pip(n): return f'<x-pip style="--n:{n}"></x-pip>'
def by(m,y): return sum(z<=y for z in league.titles(m)) if m in league.MANAGER else 0   # how many he had when a season ended
def add(h):
    """After <!--pips 2015--> every name shows the titles he had by the end of 2015, until the next mark. <!--pips--> goes back to today."""
    L=_tag.split(h); off=[]; ok=[]; cut=9999
    def beside(i,d):
        """The text that touches this one, if nothing but inline tags is in between."""
        i+=d
        while 0<=i<len(L):
            if L[i][:1]=='<':
                if re.match(r'</?([\w-]*)',L[i])[1].lower() not in INLINE: return ''
            elif L[i]: return L[i]
            i+=d
        return ''
    for i,t in enumerate(L):
        if k:=re.fullmatch(r'<!--pips ?(\d*)-->',t): cut=int(k[1] or 9999); continue
        if t.startswith('<script'): continue   # a whole script, which may have a bare < in it
        g=re.match(r'<(/?)([a-zA-Z][\w-]*)',t)
        if g and g[2].lower() in SKIP:
            if not g[1]: off.append(1)
            elif off: off.pop()
        elif not g and not off:
            n=html.unescape(t).strip().replace('’',"'")
            if n in N and not re.search(r'[\w,;:(] $',beside(i,-1)+(' ' if t[:1]==' ' else '')) and not re.match(r'\s*[,.;:’)]|\s+\w',(' ' if t[-1:]==' ' else '')+beside(i,1)): ok.append((i,by(n,cut)))
    for i,n in ok:
        if n: s=L[i].rstrip(); L[i]=s+pip(n)+L[i][len(s):]
    return ''.join(L)
if N.get('Miguel'):
    a=pip(N['Miguel']); same=lambda s:add(s)==s
    assert add('<script>if(1<2)0</script><b>Miguel</b>')=='<script>if(1<2)0</script><b>Miguel'+a+'</b>'
    assert add('<h3><a title="Miguel">Miguel</a></h3><option>Miguel</option>')==f'<h3><a title="Miguel">Miguel{a}</a></h3><option>Miguel</option>'
    assert same('<table><tr><td>Miguel</td></tr></table>') and same('<p>Miguel won.</p>') and same('<p><b>Miguel</b> won.</p>') and same('<p>Ask <b>Miguel</b>.</p>') and same('<p>Beat <a>Miguel</a></p>')
    y=league.titles('Miguel')[0]; assert add(f'<!--pips {y-1}--><b>Miguel</b><!--pips {y}--><b>Miguel</b><!--pips--><b>Miguel</b>')==f'<!--pips {y-1}--><b>Miguel</b><!--pips {y}--><b>Miguel{pip(1)}</b><!--pips--><b>Miguel{a}</b>'
SCRIPT='<script>(()=>{const N='+json.dumps(N)+''',I=/^(A|B|I|EM|STRONG|SPAN|SMALL|U)$/,skip='table,script,style,select,option,textarea,svg';
const beside=(t,d)=>{for(let n=t;;){while(!n[d]){n=n.parentNode;if(!n||!I.test(n.nodeName))return''}n=n[d];if(n.nodeType===1&&!I.test(n.nodeName))return'';if(n.textContent)return n.textContent}};
const go=r=>{const w=document.createTreeWalker(r,4),L=[];while(w.nextNode())L.push(w.currentNode);for(const t of L){const n=N[t.data.trim().replace('’',"'")];if(!n||t.nextSibling?.nodeName==='X-PIP'||t.parentElement?.closest(skip)||/[\\w,;:(] $/.test(beside(t,'previousSibling'))||/^\\s*[,.;:’)]|^\\s+\\w/.test(beside(t,'nextSibling')))continue;const p=document.createElement('x-pip');p.style.setProperty('--n',n);t.after(p)}};
document.querySelectorAll('#app,#hist').forEach(e=>{go(e);new MutationObserver(()=>go(e)).observe(e,{childList:true,subtree:true})})})()</script>'''
