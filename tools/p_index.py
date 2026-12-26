from base import *
import commentary as c
C={p:x for p,_,x in PAGES}
L=[('commentary.html','News','A look at the week ahead, a look back at the last one, and an archive.'),('league.html','League','The rules, the managers and the trophy hall.'),('history.html','History','Overall standings, a summary of every season since 2015, and all the data.')]
card=lambda p,t,d:f'<a href="{p}" style="--t:{C[p]}"><b>{t}</b><span>{d}</span></a>'
# The picture changes by itself when a final has been decided: there is one drawing for every manager
Y=max(CHN); W=CHN[Y]; g=next((g for g in league.games(Y,'final')),None); w=nm(W)
beaten=f", beating {nm(league.against(Y,g['week'],W))} {league.score(Y,g['week'],W):.2f}–{league.score(Y,g['week'],league.against(Y,g['week'],W)):.2f} in the final" if g else ''
name='champion-'+re.sub('[^a-z]','',W.lower())
picture=scene(name if os.path.exists(os.path.join(OUT,'img',f's-{name}.webp')) else 'stage',f'{w} on a music-hall stage with both arms in the air, next to a gold cup. The rest of the league stands in the front row.',f'{w} is the champion. He won the {Y} title{beaten}.')
# The top two stories of the newest look-ahead and the newest look-back. They change whenever an article is saved
def fight(g):
    who=lambda m,k:f'<span class="{k}"><img src="img/box/{ID[m]}-{"red" if k=="cr" else "blue"}.webp" width="480" height="600" alt=""><b>{nm(m)}</b></span>'
    r=g['rounds'][0] if g['rounds'] else None; t=f'<b>{r["title"]}.</b> {r["body"]}' if r else g.get('stake') or g['text']
    return f'<a class="hot" href="this-week.html#{c.anchor(g["a"],g["b"])}"><span class="ring2">{who(g["a"],"cr")}{who(g["b"],"cb")}</span><span class="txt"><strong>{g["name"]}</strong><span>{t}</span></span></a>'
def clip(s): return f'<a class="cut2" href="last-week.html{"#"+s["id"] if s["id"] else ""}">'+(f'<img src="{s["photo"]}" width="1200" height="800" alt="{html.escape(s["alt"])}">' if s['photo'] else '')+f'<span class="txt">{f"<em>{s["kicker"]}</em>" if s["kicker"] else ""}<strong>{s["title"]}</strong><span>{s["deck"]}</span></span></a>'
def top(a):
    if a['kind']=='ahead': G=a['games']; return [fight(g) for g in sorted(G,key=lambda g:not(g['rounds'] or g.get('main')))[:2]]
    return [clip(s) for s in sorted(a['stories'],key=lambda s:['main','second','minor'].index(s['size']))[:2]]
band=lambda a,p,t:f'<section class="band"><h2><a href="{p}">{t}</a><small>Week {a["week"]}</small></h2><div class="pair">{"".join(top(a))}</div></section>' if a else ''
ahead,back=c.newest('ahead'),c.newest('back')
stories=band(ahead,'this-week.html','This week')+band(back,'last-week.html','Last week')
body=f'''<style>.playbill{{text-align:center}}.playbill .band{{margin:26px 0 0;text-align:left}}.playbill .band h2{{border:0;padding:0;margin:0 0 10px;display:flex;align-items:baseline;gap:14px;font:400 clamp(34px,5.2cqw,54px)/1 var(--thin);text-transform:uppercase;letter-spacing:0;text-align:left}}.band h2 a{{color:inherit;text-decoration-thickness:3px;text-underline-offset:5px}}.band small{{font-size:.55em}}
.pair{{display:grid;grid-template-columns:1fr 1fr;gap:16px}}.pair a{{display:flex;flex-direction:column;color:#141414;text-decoration:none;border:4px solid var(--ink);box-shadow:5px 6px 0 #0003}}.pair img{{display:block;max-width:none}}.pair .txt{{display:block;padding:12px 16px 16px;flex:1}}.pair strong{{display:block;margin-bottom:5px}}.pair .txt span{{font-size:18px;line-height:1.4}}.pair a:hover strong{{text-decoration:underline;text-decoration-thickness:3px;text-underline-offset:4px}}
.hot{{background:#ffd90f}}.hot strong{{font:400 34px/1 var(--thin);text-transform:uppercase}}.ring2{{display:grid;grid-template-columns:1fr 1fr;border-bottom:4px solid var(--ink)}}.ring2>span{{position:relative;height:clamp(190px,24cqw,250px);overflow:hidden;color:#fff}}.ring2 .cr{{background:#d81e2a}}.ring2 .cb{{background:#1c56c9}}.ring2 img{{position:absolute;left:50%;top:12px;width:clamp(150px,20cqw,206px);height:auto;transform:translateX(-50%)}}.ring2 b{{position:absolute;left:0;right:0;bottom:0;padding:7px 12px 3px;background:#0009;font:400 clamp(30px,4.6cqw,44px)/1 var(--thin);text-transform:uppercase}}.ring2 .cb b{{text-align:right}}
.cut2{{background:#f1ebdc}}.cut2 img{{width:100%;height:auto;border-bottom:4px solid var(--ink)}}.cut2 strong{{font:800 clamp(27px,3.9cqw,40px)/1.05 Playfair,Georgia,serif}}.cut2 em{{display:inline-block;background:#8f0d18;color:#fff;font:400 20px/1 var(--thin);text-transform:uppercase;padding:5px 8px 3px;margin-bottom:8px}}.playbill .band+.scene{{margin-top:34px}}
@container(max-width:640px){{.pair{{grid-template-columns:minmax(0,1fr)}}.pair .txt{{padding:11px 13px 14px}}.ring2>span{{height:210px}}.ring2 img{{width:168px}}}}
.playbill h1{{font-size:clamp(40px,9.6cqw,112px)}}.playbill h1 small{{display:block;font:400 clamp(27px,5cqw,54px)/1.1 var(--thin);letter-spacing:0;margin-bottom:.12em}}.go{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px;margin-top:36px}}.go a{{display:flex;flex-direction:column;justify-content:center;gap:10px;background:var(--t);border:5px solid var(--ink);outline:2px solid var(--ink);outline-offset:-11px;padding:30px 20px;min-height:210px;box-sizing:border-box;text-decoration:none}}.go b{{font:400 clamp(22px,2.6cqw,30px)/1.08 var(--fat);text-wrap:balance}}.go span{{font-size:18px;line-height:1.35;text-wrap:balance}}.go a:hover b{{text-decoration:underline;text-decoration-thickness:3px;text-underline-offset:5px}}@container(max-width:900px){{.go{{grid-template-columns:minmax(0,1fr);gap:14px}}.go b{{font-size:clamp(26px,5cqw,34px)}}.go a{{min-height:0;padding:26px 18px}}}}</style>
<div class="playbill"><h1><small>The League of Extraordinary</small>C——s</h1>
{stories}
{picture}
<p class="lead">The redraft league, since 2015. Ten teams, superflex, half PPR and one keeper each.</p>
<div class="go">{''.join(card(*x) for x in L)}{card('lore.html','League lore','The ghost, trades, money, drafts, records and rivals.')}</div></div>'''
page('index.html','','The redraft league since 2015: this week, the full history and the rules.',body)
