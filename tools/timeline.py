"""The timeline on the History page. To add a moment, add a line to EVENTS, with a test that proves it, as on the Summaries page.
Pictures are either managers, [(name, mood)…], or one of the drawings from tools/props.js."""
from base import *
from prose import say,finish
RULES=say('ESPN deleted the settings for this season. A member remembers the change, and the scores from the time fit it.')
EVENTS=[ # year, title, text, picture, explanation
(2015,say('The first draft',"min(YEARS)==2015"),say('Miguel has the first pick and takes Adrian Peterson.',"picks(2015,'Miguel')[0]=='Adrian Peterson' and pick(2015,'Adrian Peterson')['pick']==1"),'board',None),
(2015,say('The first season',"min(YEARS)==2015"),say("{cap(word(SEASON[2015]['teams']))} teams on ESPN, with one quarterback each.","SEASON[2015]['platform']=='ESPN'"),[(m,'') for m in('Aaron','George','Miguel','Phil','Rob','Rosen')],None),
(2016,say("{cap(word(SEASON[2016]['teams']))} teams"),say('Abs and the Taco team join.',"set(newcomers(2016))=={'Abs','Taco'}"),[('Abs',''),('Taco','')],None),
(2016,say('Half a point per catch',"note('half-ppr-2016')"),say('Standard scoring is dropped for half PPR.',"note('half-ppr-2016')"),'half',RULES),
(2017,say('Two quarterbacks',"note('two-quarterbacks-2017')"),say('Everyone has to start a second one.',"note('two-quarterbacks-2017')","rule(2018,'QB')==2"),'twoqb',RULES),
(2018,say('The move to Sleeper',"SEASON[2017]['platform']=='ESPN' and SEASON[2018]['platform']=='Sleeper'"),say('O’Keefe joins and Rob leaves.',"newcomers(2018)==[\"O'Keefe\"] and leavers(2017)==['Rob']"),'van',None),
(2019,say('The first keepers',"keepers(2018)==[] and keepers(2019)!=[]"),say("{cap(word(len(keepers(2019))))} players are kept from the year before.","keepers(2018)==[]"),'lock',say("Rosen kept Saquon Barkley, O’Keefe kept DeAndre Hopkins and Miguel kept James Conner. These are the first in the records: there are none in the {2018} draft, and the drafts of {2016} and {2017} are lost.","{(r['manager'],r['player_name']) for r in R('draft_picks',2019) if r['keeper']}=={('Rosen','Saquon Barkley'),(\"O'Keefe\",'DeAndre Hopkins'),('Miguel','James Conner')}","keepers(2018)==[]")),
(2019,say('Phil goes from last to first',"last(2018)=='Phil' and champion(2019)=='Phil'"),say('Miguel goes the other way.',"champion(2018)=='Miguel' and last(2019)=='Miguel'"),[('Phil','win'),('Miguel','sad')],None),
(2020,say("{cap(word(SEASON[2020]['teams']))} teams"),say('Ben, Fiely, Tommy and a spreadsheet join. Abs and the Taco team leave.',"set(newcomers(2020))=={'Ben','Fiely','Tommy','Spreadsheet'} and set(leavers(2019))=={'Abs','Taco'}"),[('Ben',''),('Fiely',''),('Tommy',''),('Spreadsheet','')],None),
(2020,say('The Cuntstitution'),say('The rules are written down, in lockdown. <a href="rules.html">Read them</a>.'),'scroll',None),
(2021,say('The ghost'),say('A team with no owner fills the empty place. <a href="ghost.html">It does well</a>.',"newcomers(2021)==['Ghost']","wins(2021,'Ghost')>losses(2021,'Ghost')"),[('Ghost','')],None),
(2021,say('The toilet bowl turns round',"SEASON[2020]['toilet_rule']=='losers go through' and SEASON[2021]['toilet_rule']=='winners go through'"),say('The winner of each round now goes through, not the loser, so the teams who miss the playoffs have to compete for the first overall pick.',"SEASON[2020]['toilet_rule']=='losers go through'"),'toilet',None),
(2022,say('Nelms joins',"newcomers(2022)==['Nelms']"),say("He takes the ghost’s place.{' The ten managers have not changed since.' if all(set(managers(y))==set(managers(2022)) for y in YEARS if y>2022) else ''}","leavers(2021)==['Ghost']"),[('Nelms','')],None),
(2022,say('Bigger line-ups'),say('A third receiver and a second flex.',"rule(2021,'WR')==2 and rule(2022,'WR')==3 and rule(2021,'FLEX')==1 and rule(2022,'FLEX')==2"),'clipboard',None),
(2023,say("Tommy scores {score(2023,2,'Tommy')}"),say('Nobody had ever scored more.',"score(2023,2,'Tommy')>max(p for p,y in all_scores() if y<2023)"),'score',say('Most of the scores from before {2017} are lost.')),
(2025,say('Superflex',"rule(2024,'SUPER_FLEX')==0 and rule(2025,'SUPER_FLEX')==1"),say('The second quarterback can be anyone. Nelms chose it as his champion rule.',"champion(2024)=='Nelms' and rule(2024,'QB')==2 and rule(2025,'QB')==1"),'flex',None),
(2025,say('George wins one',"champion(2025)=='George'"),say("He had lost {word(len(lost_finals('George')))} finals before this.","max(lost_finals('George'))<2025 and titles('George')==[2025]"),[('George','win')],None),
(2026,say("{wins(2026,'Nelms')} wins"),say("Nelms and Miguel both finish {record(2026,'Nelms')}. Nobody had won more than {word(max(t['wins'] for y in YEARS if y<2026 for t in table(y)))}.","record(2026,'Nelms')==record(2026,'Miguel')","wins(2026,'Nelms')>max(t['wins'] for y in YEARS if y<2026 for t in table(y))"),[('Nelms','win'),('Miguel','win')],None),
]
CSS='''.tl{list-style:none;margin:0;padding:0 0 26px;position:relative}.tl:before{content:"";position:absolute;top:20px;bottom:0;left:50%;width:18px;margin-left:-9px;border:4px solid var(--ink);border-radius:9px;background:repeating-linear-gradient(135deg,#b3121d 0 12px,#ffc928 12px 18px)}
.tl>li{position:relative;padding-bottom:34px}.tl .yr{position:relative;display:flex;align-items:center;justify-content:center;gap:12px;width:max-content;max-width:100%;margin:0 auto 26px;padding:7px 22px 7px 12px;background:#ffe08a;border:5px solid var(--ink);outline:2px solid var(--ink);outline-offset:-10px;transform:rotate(-1.2deg)}.tl>li:nth-child(even) .yr{transform:rotate(1.2deg)}.tl .yr h3{font-size:34px;line-height:1.1;margin:0}.tl .yr span{display:block;font:400 21px/1.1 var(--thin)}.tl .yr img{width:58px;height:73px;object-fit:contain}.tl .yr.no{padding-left:22px}.tl .won{margin:30px auto 0;background:#fff;transform:rotate(1deg)}.tl .yr.no:not(.won)+.won{margin-top:0}.tl .won b{display:block;font:400 25px/1.1 var(--fat)}
.tl .ev{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:26px 92px}.tl .ev>div{position:relative;text-align:center}.tl .ev>div:before{content:"";position:absolute;top:96px;width:42px;border-top:5px solid var(--ink)}.tl .ev>.l:before{right:-42px}.tl .ev>.r:before{left:-42px}.tl .r{grid-column:2}.tl .ev .l{grid-column:1}.tl .ev>div+div{grid-row:1}
.tl .pic{background:var(--c);border:5px solid var(--ink);height:196px;display:flex;align-items:flex-end;justify-content:center;overflow:hidden;margin-bottom:12px}.tl .pic img{height:178px;width:auto;object-fit:contain;flex:0 1 auto;max-width:none}.tl .pic.n1 img{height:192px}.tl .pic.n4 img,.tl .pic.n3 img{height:142px;margin:0 -5px}.tl .pic.n6{flex-wrap:wrap;align-content:flex-end;padding:0 8%}.tl .pic.n6 img{height:91px;width:33.3%}.tl .pic.prop{align-items:center}.tl .pic.prop img{height:172px}
.tl h4{font:400 clamp(20px,2.4cqw,25px)/1.12 var(--fat);margin:0 0 .25em;text-wrap:balance}.tl p{margin:0 auto;max-width:25em;line-height:1.4;text-wrap:balance}
@container(max-width:700px){.tl:before{left:9px}.tl .yr,.tl .won{margin-left:0}.tl .ev{grid-template-columns:minmax(0,1fr);gap:24px;padding-left:44px}.tl .ev>div,.tl .ev .l,.tl .ev .r{grid-column:1;grid-row:auto}.tl .ev>.l:before,.tl .ev>.r:before{left:-30px;right:auto;width:30px}.tl .pic{height:164px}.tl .pic img,.tl .pic.prop img{height:146px}.tl .pic.n1 img{height:160px}.tl .pic.n4 img{height:104px}.tl .pic.n6 img{height:75px}}'''
BG=['#f7a9b8','#8fd8cf','#f9d648','#c9b8e8','#ffcf8a','#cfe0a4','#fff3d6']
def html_():
    out=''; k=0
    for y in league.YEARS:
        L=[e for e in EVENTS if e[0]==y]; w=CHN.get(y); ev=''
        for i,(_,t,x,pic,why) in enumerate(L):
            side='lr'[i] if len(L)>1 else 'lr'[k%2]
            if isinstance(pic,str): im=f'<img src="img/tl-{pic}.webp" width="660" height="528" loading="lazy" alt="">'; cl='prop'
            else: im=''.join(f'<img src="img/{ID[m]}{"_"+o if o else ""}.webp" width="480" height="600" loading="lazy" alt="{nm(m)}">' for m,o in pic); cl=f'n{len(pic)}'
            ev+=f'<div class="{side}"><div class="pic {cl}" style="--c:{BG[EVENTS.index(L[i])%len(BG)]}">{im}</div><h4>{t.render("timeline")}</h4><p>{re.sub(r'(\d)–(\d)',r'\1–&#8288;\2',x.render('timeline'))}{" "+tip(why.render("timeline")) if why else ""}</p></div>'
        if len(L)==1: k+=1
        out+=f'<li><div class="yr no"><h3>{y}</h3></div>'+(f'<div class="ev">{ev}</div>' if ev else '')+f'<div class="yr won{"" if w else " no"}">'+(f'<img src="img/{ID[w]}{"" if w=="Rob" else "_win"}.webp" width="480" height="600" loading="lazy" alt="">' if w else '')+f'<div>{f"<b>{nm(w)}</b><span>Champion, {y}</span>" if w else f"<b>?</b><span>Champion, {y}</span>"}</div></div></li>'
    finish(); return f'<style>{CSS}</style><section id="timeline"><h2>Timeline</h2><ol class="tl">{out}</ol></section>'
