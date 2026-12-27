"""The yard George was short of in the 2015 semi-final, and the change to decimals. George told us the story. The catch is in the database."""
from base import *
import prose
from prose import say
CATCH="stat(2015,15,'Calvin Johnson','rec_yd')==19 and stat(2015,15,'Calvin Johnson','rec')==1"
STORY="note('semi-final-2015') and beat(2015,'Rosen','George')"
MNF="max(g['date'] for g in R('nfl_games',2015) if g['week']==15)==next(g['date'] for g in R('nfl_games',2015) if g['week']==15 and {g['home'],g['away']}=={'NO','DET'})=='2015-12-21' and date(2015,12,21).weekday()==0"
s=lambda *a:say(*a).html('One yard')
import datetime; prose.NS['date']=datetime.date
close=sorted(((abs(g['a_points']-g['b_points']),y,g) for y,g in league.all_games() if y>2016 and 0<abs(g['a_points']-g['b_points'])<1),key=lambda x:x[0])
def row(d,y,g):
    a,b=(g['a'],g['b']) if g['a_points']>g['b_points'] else (g['b'],g['a']); f=lambda m:f'{league.score(y,g["week"],m):.2f}'
    return [f'{d:.2f}',f'<<{nm(a)} {f(a)}, <span>{nm(b)} {f(b)}</span>|{y},{g["week"]},{a}>>',f'<span>Week {g["week"]},</span> {y}'+{'semi':' (semi-final)','final':' (final)'}.get(g['stage'],'')]
body=f'''<style>section>p{{max-width:640px;margin-inline:auto}}td span{{white-space:nowrap}}.pts{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px;text-align:center;margin:0 0 8px}}.pts>div{{border:4px solid var(--ink);background:#fff;padding:16px 10px 14px}}.pts h3{{margin:0 0 10px}}.pts dl{{display:grid;grid-template-columns:1fr 1fr;margin:0}}.pts dl div+div{{border-left:3px solid var(--ink)}}.pts dt{{font-size:18px}}.pts dd{{margin:0;font:400 clamp(44px,9cqw,88px)/1 var(--fat)}}.pts small{{display:block;font-size:17px}}.pts .now{{background:#ffc928}}@container(max-width:560px){{.pts{{grid-template-columns:1fr}}}}</style>
<h1>One yard</h1><p class="lead">{s('In {2015} George lost his semi-final to Rosen by one point. Calvin Johnson had caught one pass for him, for {stat(2015,15,"Calvin Johnson","rec_yd")} yards.',STORY,CATCH)}</p>
{scene('yard','A football one yard short of the marker, with George in tears on one side and Rosen celebrating on the other.','Twenty yards would have made it level.')}
{sec('What happened '+tip('George remembers the game. ESPN has deleted the league, so the score is lost, but the catch is in the NFL’s figures.','Where this comes from'),P(
 s('George had finished first and Rosen fourth. George had Calvin Johnson, his pick in the {nth(draft_round(2015,"Calvin Johnson"))} round.',"first(2015)=='George' and rank(2015,'Rosen')==4","drafted_by(2015,'Calvin Johnson')=='George'"),
 s('Detroit played at New Orleans on Monday night, in the last game of week {15}. They threw to Johnson once. He caught it and gained {stat(2015,15,"Calvin Johnson","rec_yd")} yards.',MNF,CATCH,"stat(2015,15,'Calvin Johnson','rec_tgt')==1"),
 s('The league only counted whole points then, one for every ten yards. {cap(word(stat(2015,15,"Calvin Johnson","rec_yd")))} yards were worth one point. {cap(word(stat(2015,15,"Calvin Johnson","rec_yd")+1))} would have been worth two, and the game would have been level.',STORY,CATCH,"note('decimals-2016')"),
 s('Rosen won by one, and went on to win the title.',STORY,"champion(2015)=='Rosen'")))}
{sec('What it changed '+tip('ESPN deleted the settings, but members remember that 2015 had its standard scoring in whole points. The only scores we have from 2016 are in decimals, which fits what George remembers.','How we know'),P(s('The league changed to decimals afterwards. It has used them ever since, and they are in <a href="rules.html">the Cuntstitution</a>.',"note('decimals-2016')","all(isinstance(p,float) for p,y in all_scores())","any(p%1 for p,y in all_scores() if y==2016)"))
 +f'<div class="pts"><div><h3>Then</h3><dl><div><dt>19 yards</dt><dd>1</dd><small>point</small></div><div><dt>20 yards</dt><dd>2</dd><small>points</small></div></dl></div><div class="now"><h3>Now</h3><dl><div><dt>19 yards</dt><dd>1.9</dd><small>points</small></div><div><dt>20 yards</dt><dd>2.0</dd><small>points</small></div></dl></div></div>')}
{sec('Won by less than a point '+tip('Every game since 2017 decided by less than one point, playoffs and consolation games included.','What is counted'),table(['By','Result','When'],[row(*x) for x in close],num=(0,)))}'''
prose.finish()
page('yard.html','One yard','How George lost the 2015 semi-final by a point, one yard short of a tie, and why the redraft league counts decimals.',body)
