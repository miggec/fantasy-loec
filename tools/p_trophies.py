"""The Trophy hall: a cabinet for every award, newest first. The awards are in trophies.py."""
from base import *
import trophies
def item(k,n,y,m): return f'<li><a href="seasons.html#y{y}"><img src="img/trophies/{k}-{ID[m]}.webp" width="440" height="533" loading="lazy" alt=""><span><b>{nm(m)}</b> {y}</span></a></li>'
def cabinet(k,n,why,W,t): return f'<section class="cab" id="{k}"><h2>{n}</h2><p class="sub">{why} {tip(t,"About this award")}</p><ul>{"".join(item(k,n,y,W[y]) for y in sorted(W,reverse=True))}</ul></section>'
body=f'''<style>.cab{{scroll-margin-top:16px}}.cab>h2{{border:0;padding:0;margin:0 0 .2em}}.cab>h2+p.sub{{margin:0 auto 18px;font-size:20px}}
.cab ul{{--h:268px;list-style:none;margin:0;padding:0 10px;display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));grid-auto-rows:var(--h);border:16px solid #5b3018;outline:4px solid var(--ink);box-shadow:inset 0 0 0 4px var(--ink),inset 0 18px 30px #000a,8px 12px 0 4px #0003;
background:linear-gradient(#0000 calc(100% - 46px),var(--ink) 0 calc(100% - 42px),#a4663a 0 calc(100% - 36px),#7a4526 0 calc(100% - 4px),var(--ink) 0) 0 0/100% var(--h),radial-gradient(ellipse 60% 90% at 50% 30%,#2f7558,#0000) 0 0/100% var(--h),#174534}}
.cab li{{margin:0;min-width:0}}.cab a{{display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:100%;text-decoration:none}}.cab img{{height:204px;width:auto;margin-bottom:-13px;position:relative;filter:drop-shadow(0 3px 2px #0007)}}
.cab span{{position:relative;display:block;margin-bottom:7px;padding:5px 11px 1px;min-width:118px;height:30px;text-align:center;white-space:nowrap;font:400 23px/1 var(--thin);color:#1a1418;background:#f3cf63;border:2px solid var(--ink);border-radius:3px}}.cab b{{font-weight:400}}.cab a:hover span{{background:#ffe89a;text-decoration:underline;text-underline-offset:3px}}
@container(max-width:560px){{.cab>h2{{font-size:8cqw}}.cab ul{{--h:214px;grid-template-columns:repeat(2,minmax(0,1fr));border-width:10px;padding:0 4px}}.cab img{{height:152px}}.cab span{{min-width:108px}}}}</style>
<h1>Trophy hall</h1>
{''.join(cabinet(*a) for a in trophies.AWARDS)}'''
page('trophies.html','Trophy hall','Every championship, league shield and toilet bowl in the redraft league, and who won it.',body)
