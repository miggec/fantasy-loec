from base import *
C={p:c for p,_,c in PAGES}
L=[('commentary.html','Commentary','A look at the week ahead, a look back at the last one, and an archive.'),('history.html','History','Overall standings, a summary of every season since 2015, and all the data.'),('rules.html','Rules','The Cuntstitution, with a changelog.')]
card=lambda p,t,d:f'<a href="{p}" style="--t:{C[p]}"><b>{t}</b><span>{d}</span></a>'
# The picture changes by itself when a final has been decided: there is one drawing for every manager
Y=max(CHN); W=CHN[Y]; g=next((g for g in league.games(Y,'final')),None); w=nm(W)
beaten=f", beating {nm(league.against(Y,g['week'],W))} {league.score(Y,g['week'],W):.2f}–{league.score(Y,g['week'],league.against(Y,g['week'],W)):.2f} in the final" if g else ''
name='champion-'+re.sub('[^a-z]','',W.lower())
picture=scene(name if os.path.exists(os.path.join(OUT,'img',f's-{name}.webp')) else 'stage',f'{w} on a music-hall stage with both arms in the air, next to a gold cup. The rest of the league stands in the front row.',f'{w} is the champion. He won the {Y} title{beaten}.')
body=f'''<style>.playbill{{text-align:center}}.playbill h1{{font-size:clamp(40px,9.6cqw,112px)}}.playbill h1 small{{display:block;font:400 clamp(27px,5cqw,54px)/1.1 var(--thin);letter-spacing:0;margin-bottom:.12em}}.go{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:18px;margin-top:36px}}.go a{{display:flex;flex-direction:column;justify-content:center;gap:10px;background:var(--t);border:5px solid var(--ink);outline:2px solid var(--ink);outline-offset:-11px;padding:30px 20px;min-height:210px;box-sizing:border-box;text-decoration:none}}.go b{{font:400 clamp(22px,2.6cqw,30px)/1.08 var(--fat);text-wrap:balance}}.go span{{font-size:18px;line-height:1.35;text-wrap:balance}}.go a:hover b{{text-decoration:underline;text-decoration-thickness:3px;text-underline-offset:5px}}@container(max-width:900px){{.go{{grid-template-columns:minmax(0,1fr);gap:14px}}.go b{{font-size:clamp(26px,5cqw,34px)}}.go a{{min-height:0;padding:26px 18px}}}}</style>
<div class="playbill"><h1><small>The League of Extraordinary</small>C——s</h1>
{picture}
<p class="lead">The redraft league, since 2015. Ten teams, superflex, half PPR and one keeper each.</p>
<div class="go">{''.join(card(*x) for x in L)}{card('lore.html','League lore','The cast, the ghost, trades, money, drafts, records and rivals.')}</div></div>'''
page('index.html','','The redraft league since 2015: this week, the full history and the rules.',body)
