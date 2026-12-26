from base import *
C={p:c for p,_,c in PAGES}
L=[('semis.html','This week','The 2026 semi-finals: Nelms v Phil and Miguel v Ben.'),('seasons.html','Historical record','Overall standings, playoff brackets and every season since 2015.'),('rules.html','Rules','The Cuntstitution, with a changelog.')]
card=lambda p,t,d:f'<a href="{p}" style="--t:{C[p]}"><b>{t}</b><span>{d}</span></a>'
body=f'''<style>.playbill{{text-align:center}}.playbill h1{{font-size:clamp(40px,9.6vw,112px)}}.playbill h1 small{{display:block;font:400 clamp(27px,5vw,54px)/1.1 var(--thin);letter-spacing:0;margin-bottom:.12em}}.go{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px;margin-top:36px}}.go a{{display:flex;flex-direction:column;justify-content:center;gap:10px;background:var(--t);border:5px solid var(--ink);outline:2px solid var(--ink);outline-offset:-11px;padding:30px 20px;min-height:210px;box-sizing:border-box;text-decoration:none}}.go b{{font:400 clamp(22px,2.6vw,30px)/1.08 var(--fat);text-wrap:balance}}.go span{{font-size:18px;line-height:1.35;text-wrap:balance}}.go a:hover b{{text-decoration:underline;text-decoration-thickness:3px;text-underline-offset:5px}}.go .lore{{grid-column:1/-1;min-height:0;padding:24px 20px}}@media(max-width:900px){{.go{{grid-template-columns:minmax(0,1fr);gap:14px}}.go b{{font-size:clamp(26px,5vw,34px)}}.go a{{min-height:0;padding:26px 18px}}}}</style>
<div class="playbill"><h1><small>The League of Extraordinary</small>C——s</h1>
{scene('stage','Phil, Nelms, Miguel and Ben in period dress on a music-hall stage, with a gold cup in front of them.')}
<p class="lead">The redraft league, since 2015. Ten teams, superflex, half PPR and one keeper each.</p>
<div class="go">{''.join(card(*x) for x in L)}{card('lore.html','League lore','The cast, the ghost, trades, money, drafts, records and rivals.').replace('<a ','<a class="lore" ')}</div></div>'''
page('index.html','','The redraft league since 2015: this week, the historical record and the rules.',body)
