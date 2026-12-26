"""PROTOTYPE, throwaway. Question: what should “This week” look like in the regular season, beside the tale of the tape in the playoffs?
Uses week 14 of 2026 as if it were the Wednesday before it. Run: python3 prototype/regular/build.py <the main checkout>, then open prototype/regular/out/index.html"""
import sys,os,re,shutil,pathlib
M=pathlib.Path(sys.argv[1]); H=pathlib.Path(__file__).parent; O=H/'out'; sys.path[:0]=[str(M/'tools'),str(M/'tools/db')]; os.chdir(M/'tools')
import league as l,commentary as c
ID=dict(Phil='phil',Nelms='nelms',Ben='ben',Tommy='tommy',Rosen='rosen',Fiely='fiely',Aaron='aaron',Miguel='miguel',George='george'); ID["O'Keefe"]='okeefe'
Y,W=2026,14; nm=lambda m:m.replace("'",'’'); im=lambda m,k:f'<img src="img/box/{ID[m]}-{k}.webp" width="480" height="600" alt="">'
B=[('Miguel','Nelms','First plays second','Miguel has won six in a row and Nelms four. If Nelms wins, they are level at the top with a week to go. Miguel beat him in week 5, but Nelms won their only playoff game, for third place last year.'),
 ('Phil','Aaron','Last place likes playing Phil','Phil needs a win to stay in the top four. Aaron is bottom, but he leads their series 10–8 and has won four of the last six.'),
 ('Ben',"O'Keefe",'O’Keefe has Ben’s number','Ben has won five in a row. O’Keefe beat him the last two times they met, and needs to do it again to keep up with Phil.'),
 ('Tommy','Rosen','Tommy has to win','He is one win behind the last playoff place and has lost two in a row. Rosen beat him in week 5.'),
 ('Fiely','George','The champion is out','George won the title last year and can no longer make the playoffs. He has won his last two anyway. Fiely has lost his last three.')]
T=l.table_after(Y,W-1); R={m:f'{a}–{b}' for m,a,b in T}; P={m:i+1 for i,(m,_,_) in enumerate(T)}
# the claims above, checked
def r(m): return l.run(m,Y,W-1,('regular',))
S=lambda a,b:[m for m in l.series(a,b) if (m[0],m[1])<(Y,W)]
run=lambda m:next((i for i in range(W-1) if not l.won(Y,W-1-i,m)),W-1); lose=lambda m:next((i for i in range(W-1) if l.won(Y,W-1-i,m)),W-1)
assert (run('Miguel'),run('Nelms'),run('Ben'),run('George'),lose('Tommy'),lose('Fiely'))==(6,4,5,2,2,3)
assert [m for m in S('Miguel','Nelms') if m[3]!='regular']==[(2025,17,'Nelms','third')] and S('Miguel','Nelms')[-1][:3]==(2026,5,'Miguel')
assert sum(m[2]=='Aaron' for m in S('Aaron','Phil'))==10 and len(S('Aaron','Phil'))==18 and sum(m[2]=='Aaron' for m in S('Aaron','Phil')[-6:])==4
assert [m[2] for m in S('Ben',"O'Keefe")][-2:]==["O'Keefe"]*2 and S('Tommy','Rosen')[-1][:3]==(2026,5,'Rosen') and l.champion(2025)=='George'
assert R['Phil']==R["O'Keefe"]=='7–6' and P['Phil']==4 and l.against(Y,15,'Phil')=="O'Keefe" and dict((m,a) for m,a,_ in T)['George']+2<7 and dict((m,a) for m,a,_ in T)['Tommy']==6 and T[1][1]>9
def tape(a,b): return ''.join(f'<tr class="w{w}"><td>{x}</td><th scope="row">{t}</th><td>{y}</td></tr>' for t,x,y,w in c.tape(Y,W,a,b,False))
def main(a,b,n,t): return f'''<section class="big"><div class="corner"><div class="cr">{im(a,"red")}<h2>{nm(a)}</h2></div><div class="cb">{im(b,"blue")}<h2>{nm(b)}</h2></div><table><caption>Main event</caption><tbody>{tape(a,b)}</tbody></table></div><div class="say"><h3>{n}</h3><p>{t}</p></div></section>'''
def card(a,b,n,t):
    q=S(a,b); return f'''<article><div class="vs"><div class="cr">{im(a,"red")}<b>{nm(a)}</b></div><div class="cb">{im(b,"blue")}<b>{nm(b)}</b></div></div><p class="strip"><span>{R[a]}</span><span>{sum(m[2]==a for m in q)}<i>Head to head</i>{sum(m[2]==b for m in q)}</span><span>{R[b]}</span></p><h3>{n}</h3><p>{t}</p></article>'''
cut=''.join(f'<li{" class=in" if i<4 else ""}><i>{i+1}</i><img src="img/{ID[m]}.webp" width="480" height="600" alt=""><div style="--w:{a/(W+1)*100:.1f}%"><b>{nm(m)}</b><span>{a}–{b}</span></div></li>' for i,(m,a,b) in enumerate(T))
body=f'''<main class="bill tape fight"><div class="in"><header><h1>Fight night</h1><p>Week {W}, {c.weekend(Y,W)}. Five fights, and two weeks left to make the playoffs.</p></header>
<section class="belt"><h2>The last place</h2><p>Miguel and Nelms are through. Phil and O’Keefe are level on 7–6, and only one of them is in the top four. They play each other next week.</p></section>
{main(*B[0])}<section class="bouts">{''.join(card(*x) for x in B[1:])}</section>
<section class="rest"><h2>The cut</h2><ol class="cut">{cut}</ol></section></div></main>'''
CSS='''
/* PROTOTYPE: the regular season */
.fight .corner>div{min-height:clamp(440px,50cqw,540px)}.fight table{height:calc(100% - 54px);width:clamp(280px,34cqw,350px)}.fight .corner img{width:min(74%,360px)}
.say{display:grid;grid-template-columns:minmax(0,2fr) minmax(0,3fr);gap:6px 28px;align-items:center;padding:18px 22px;border-top:4px solid var(--ink)}.fight .say h3{font-size:clamp(36px,5.6cqw,60px);line-height:.94;margin:0}.say p{font-size:19px;line-height:1.42}
.fight .bouts{border-width:4px 0}.fight .vs>div{height:260px}.fight .vs img{width:215px}.fight .vs b{font-size:46px}
.tape .strip{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;gap:10px;padding:8px 14px 5px;background:repeating-linear-gradient(90deg,#141414 0 2px,#0000 2px 12px) 0 0/100% 7px no-repeat,var(--y);font:400 30px/1.1 var(--thin);font-variant-numeric:lining-nums}.strip span:last-child{text-align:right}.strip i{font-style:normal;font-size:19px;margin:0 9px;text-transform:uppercase;vertical-align:3px}
.fight .bouts h3{font-size:32px}.fight .bouts p:last-child{font-size:18px;line-height:1.42}
.cut{list-style:none;padding:0;display:grid;gap:5px}.cut li{display:grid;grid-template-columns:26px 46px minmax(0,1fr);gap:8px;align-items:end;height:50px;overflow:hidden}.cut i{font:400 30px/50px var(--thin)}.cut img{width:46px;align-self:start}.cut div{position:relative;height:44px;align-self:center;display:flex;align-items:center;gap:12px;padding-left:12px;font:400 27px/1 var(--thin);text-transform:uppercase;color:#fff;background:linear-gradient(#141414,#141414) 0 0/var(--w) 100% no-repeat,repeating-linear-gradient(90deg,#14141466 0 2px,#0000 2px calc(100%/15)) 0 0/100% 100%}.cut .in div{background:linear-gradient(var(--cr),var(--cr)) 0 0/var(--w) 100% no-repeat,repeating-linear-gradient(90deg,#14141466 0 2px,#0000 2px calc(100%/15)) 0 0/100% 100%}.cut b,.cut span{font-weight:400;position:relative;top:2px}.tape .cut span{margin-left:auto;padding-right:8px;color:var(--ink);background:var(--y);padding-left:8px}.cut li:nth-child(4){height:62px;padding-bottom:12px;border-bottom:5px dashed var(--ink);margin-bottom:6px}
@container(max-width:760px){.fight .corner>div{height:clamp(260px,68cqw,440px);min-height:0}.fight .corner img{width:100%}.fight table{width:100%;height:auto}.say{grid-template-columns:minmax(0,1fr);padding:14px}}
@container(max-width:560px){.fight .vs>div{height:210px}.fight .vs img{width:172px}.cut div{font-size:23px;gap:8px;padding-left:8px}}
'''
s=(M/'this-week.html').read_text(); i=s.index('<main'); j=s.index('</main>')+7; s=s[:i]+body+s[j:]
s=re.sub(r'<title>.*?</title>','<title>Fight night mock</title>\n<meta name="claude:search" content="A mock design for a fantasy football league’s regular-season weekly preview, drawn as a boxing fight card: a main event with a tale of the tape, four smaller fights and a playoff cut-off chart.">',s,flags=re.S); s=re.sub(r'<meta property="og:[^>]+>\n|<link rel="preload"[^>]+>\n','',s); s=re.sub(r'bill\.css\?v=\w+','bill.css',s)
s=re.sub(r'href="(?!img/|bill\.css|http|#|mailto)([^"]*)"',lambda m:f'href="https://loec.miguelcortes.co.uk/{m[1].removeprefix("./")}"',s)
shutil.rmtree(O,ignore_errors=True); (O/'fonts').mkdir(parents=True); (O/'img/box').mkdir(parents=True)
for f in('elite','gothic','gravitas','vollkorn'): shutil.copy(M/f'fonts/{f}.woff2',O/'fonts')
for f in set(re.findall(r'img/([\w/-]+\.webp)',s)): shutil.copy(M/'img'/f,O/'img'/f)
(O/'bill.css').write_text((M/'bill.css').read_text()+CSS); (O/'index.html').write_text(s); print('built',O,len(os.listdir(O/'img/box')))
