# Week 15 of 2026, looking back.
TITLE=say('Colonel Blunder',"on_team(2026,15,'Raheim Sanders')==\"O'Keefe\" and not won(2026,15,\"O'Keefe\")")
STORIES=[
story(TITLE,size='main',kicker=say('Exclusive'),pair=('Phil',"O'Keefe"),photo='sanders',
 deck=say("O’Keefe pays ${int(paid(2026,\"O'Keefe\",'Raheim Sanders'))} for Sanders a day after Phil dumps him. Then Phil beats O’Keefe","on_day(dropped(2026,'Phil','Raheim Sanders')[-1])=='Thursday 17 December' and on_day(got(2026,\"O'Keefe\",'Raheim Sanders')[0])=='Friday 18 December'","won(2026,15,'Phil') and against(2026,15,'Phil')==\"O'Keefe\""),
 alt=say('O’Keefe hurries through a dark street beside a player hiding under a coat with a price tag on it, while Phil laughs from a lit window.',"on_team(2026,15,'Raheim Sanders')==\"O'Keefe\" and on_team(2026,14,'Raheim Sanders')=='Phil'"),
 caption=say('Caught: O’Keefe takes his new signing home. Above, the previous owner.',"on_team(2026,15,'Raheim Sanders')==\"O'Keefe\" and on_team(2026,14,'Raheim Sanders')=='Phil'"),
 text=[
 [say("O’Keefe paid ${int(paid(2026,\"O'Keefe\",'Raheim Sanders'))} on Friday for {intro('Raheim Sanders')}, whom Phil had thrown out on Thursday.","on_day(got(2026,\"O'Keefe\",'Raheim Sanders')[0]).startswith('Friday') and on_day(dropped(2026,'Phil','Raheim Sanders')[-1]).startswith('Thursday')"),
  say('Two days later the two managers played each other.',"weekday(2026,15,'Raheim Sanders')=='Sunday' and against(2026,15,'Phil')==\"O'Keefe\"")],
 [say('There was not much of an auction. The only other bid came from George, who offered nothing.',"losing_bids(2026,15,'Raheim Sanders')==[0] and [t['started_by'] for t in failed(2026,15,'Raheim Sanders')]==['George']")],
 [say('Sanders had been with Phil for {word(4)} days and never got a game.',"on_day(got(2026,'Phil','Raheim Sanders')[-1])=='Sunday 13 December' and on_day(dropped(2026,'Phil','Raheim Sanders')[-1])=='Thursday 17 December'","held(2026,'Phil','Raheim Sanders')==[14] and not started(2026,14,'Raheim Sanders')"),
  say("He did his best to make his point. He ran for {stat(2026,15,'Raheim Sanders','rush_yd')} yards and a touchdown, and scored {pts(2026,15,'Raheim Sanders')} points.","stat(2026,15,'Raheim Sanders','rush_td')==1")],
 [say("It was no use. On the morning he let Sanders go, Phil had spent ${int(paid(2026,'Phil','Sean Tucker'))} on {intro('Sean Tucker')}, the biggest bid of the season.","on_day(got(2026,'Phil','Sean Tucker')[0])==on_day(dropped(2026,'Phil','Raheim Sanders')[-1])","paid(2026,'Phil','Sean Tucker')==max(t['bid'] or 0 for t in moves(2026))"),
  say("Tucker scored twice, and Phil won by {margin(2026,15,'Phil')} points.","stat(2026,15,'Sean Tucker','rush_td')==2 and started(2026,15,'Sean Tucker') and won(2026,15,'Phil')")],
 [say('Phil goes into the playoffs. O’Keefe does not.',"rank_after(2026,15,'Phil')==4 and rank_after(2026,15,\"O'Keefe\")==5 and SEASON[2026]['playoff_teams']==4"),
  say('He was not asked for comment.')]]),
story(say('Bench pressed',"on_team(2026,15,'Jordan Addison')=='Tommy' and not started(2026,15,'Jordan Addison') and swap(2026,15,'Tommy','DK Metcalf','Jordan Addison')>0"),size='second',kicker=say('Bench scandal'),pair=('Nelms','Tommy'),photo='addison',
 deck=say("Tommy loses by {margin(2026,15,'Nelms')} points with the winner sitting next to him","swap(2026,15,'Tommy','DK Metcalf','Jordan Addison')>0 and against(2026,15,'Tommy')=='Nelms' and won(2026,15,'Nelms')"),
 alt=say('A long-lens picture of Tommy on a bench beside a player in a number {PLAYER[pid("Jordan Addison")]["number"]} shirt, taken through leaves.',"on_team(2026,15,'Jordan Addison')=='Tommy'"),
 caption=say('Tommy and Addison on Sunday. Neither had anything to do.',"on_team(2026,15,'Jordan Addison')=='Tommy' and not started(2026,15,'Jordan Addison') and weekday(2026,15,'Jordan Addison')=='Sunday'"),
 text=[
 [say("Tommy lost to Nelms by {margin(2026,15,'Nelms')} points on Sunday while {intro('Jordan Addison')}, who scored {pts(2026,15,'Jordan Addison')} points, watched from his bench.","won(2026,15,'Nelms') and against(2026,15,'Tommy')=='Nelms' and not started(2026,15,'Jordan Addison') and weekday(2026,15,'Jordan Addison')=='Sunday'")],
 [say("{intro('DK Metcalf')} had the place in the team and made {pts(2026,15,'DK Metcalf')} points. A straight swap would have won it by {swap(2026,15,'Tommy','DK Metcalf','Jordan Addison')} points.","_row(2026,15,'DK Metcalf')['slot']=='FLEX' and on_team(2026,15,'DK Metcalf')=='Tommy'")],
 [say('Addison had not reached {word(10)} points in any of the {word(4)} weeks before.',"all(pts(2026,w,'Jordan Addison')<10 for w in(11,12,13,14))")],
 [say("Nelms is in no position to gloat. He started {intro('Kirk Cousins')} and left out Dak Prescott of the Cowboys, who ran for {word(stat(2026,15,'Dak Prescott','rush_td'))} touchdowns.","started(2026,15,'Kirk Cousins') and on_team(2026,15,'Kirk Cousins')=='Nelms' and not started(2026,15,'Dak Prescott') and intro('Dak Prescott').startswith('Cowboys') and pts(2026,15,'Dak Prescott')>pts(2026,15,'Kirk Cousins')")]]),
story(say('In, out, shake it all about',"len([t for t in got(2026,'Fiely','Keenan Allen') if '2026-12-08'<=t['created']<'2026-12-23'])==2"),size='second',kicker=say('Employment news'),pair=('Fiely','Rosen'),photo='allen',
 deck=say('Fiely hires, fires and rehires Keenan Allen. A defence is shown the door',"on_day(got(2026,'Fiely','Keenan Allen')[-1])==on_day(dropped(2026,'Fiely','Green Bay Packers')[-1])"),
 alt=say('Fiely stands by a door marked Way out, next to a player carrying a cardboard box with Allen written on it.',"dropped(2026,'Fiely','Keenan Allen')"),
 caption=say('Allen collects his things on Thursday. He was back by Tuesday.',"[on_day(dropped(2026,'Fiely','Keenan Allen')[-1]),on_day(got(2026,'Fiely','Keenan Allen')[-1])]==['Thursday 17 December','Tuesday 22 December']"),
 text=[
 [say('{intro("Keenan Allen")} is back at work with Fiely, {word(5)} days after Fiely let him go.',"[on_day(dropped(2026,'Fiely','Keenan Allen')[-1]),on_day(got(2026,'Fiely','Keenan Allen')[-1])]==['Thursday 17 December','Tuesday 22 December']"),
  say('It is his {nth(len(got(2026,"Fiely","Keenan Allen")))} spell in the team since the start of November.',"got(2026,'Fiely','Keenan Allen')[0]['created'][:10]=='2026-11-01'")],
 [say("The Green Bay defence was less lucky. It scored {pts(2026,15,'Green Bay Packers')} points for Fiely on Sunday and was sacked on Tuesday, for the second time this month.","weekday(2026,15,'Aaron Jones Sr.')=='Sunday' and started(2026,15,'Green Bay Packers') and on_team(2026,15,'Green Bay Packers')=='Fiely'","[on_day(t) for t in dropped(2026,'Fiely','Green Bay Packers')]==['Thursday 10 December','Tuesday 22 December']")],
 [say("Fiely lost to Rosen by {-margin(2026,15,'Fiely')} points. {intro('Drake London')} was thrown one pass all day and did not catch it.","against(2026,15,'Fiely')=='Rosen' and stat(2026,15,'Drake London','rec_tgt')==1 and stat(2026,15,'Drake London','rec')==0 and started(2026,15,'Drake London') and on_team(2026,15,'Drake London')=='Fiely'"),
  say("{intro('Konata Mumpfield')}, unused, had {pts(2026,15,'Konata Mumpfield')} points, which would have covered it.","swap(2026,15,'Fiely','Drake London','Konata Mumpfield')>0 and not started(2026,15,'Konata Mumpfield') and on_team(2026,15,'Konata Mumpfield')=='Fiely'")]]),
story(say('Milton gains',"started(2026,15,'Joe Milton') and on_team(2026,15,'Joe Milton')=='George' and won(2026,15,'George')"),pair=('Aaron','George'),photo='milton',
 deck=say('George’s free quarterback beats Mahomes',"not paid(2026,'George','Joe Milton') and pts(2026,15,'Joe Milton')>pts(2026,15,'Patrick Mahomes')"),
 alt=say('George celebrates at a restaurant table with a player in a number {PLAYER[pid("Joe Milton")]["number"]} shirt, seen through the window.',"on_team(2026,15,'Joe Milton')=='George'"),
 caption=say('George and Milton, photographed through the window.',"on_team(2026,15,'Joe Milton')=='George'"),
 text=[
 [say("{intro('Joe Milton')}, whom George picked up for nothing in {month(got(2026,'George','Joe Milton')[0])}, outscored Patrick Mahomes of the Chiefs by {round(pts(2026,15,'Joe Milton')-pts(2026,15,'Patrick Mahomes'),2)} points.","not paid(2026,'George','Joe Milton') and got(2026,'George','Joe Milton')[0]['type']=='free agent' and intro('Patrick Mahomes').startswith('Chiefs')")],
 [say("Milton threw for one touchdown and ran for another. Mahomes, who was Aaron’s, did neither and made {pts(2026,15,'Patrick Mahomes')} points.","stat(2026,15,'Joe Milton','pass_td')==stat(2026,15,'Joe Milton','rush_td')==1 and stat(2026,15,'Patrick Mahomes','pass_td')==stat(2026,15,'Patrick Mahomes','rush_td')==0 and on_team(2026,15,'Patrick Mahomes')=='Aaron' and started(2026,15,'Patrick Mahomes')")],
 [say("A week earlier Milton had scored {pts(2026,14,'Joe Milton')} points.")]]),
story(say('Pat on the back',"dropped(2026,'Miguel','Pat Bryant')[0]['created']<got(2026,'Miguel','Pat Bryant')[-1]['created'] and got(2026,'Miguel','Pat Bryant')[-1]['bid']==20"),pair=('Ben','Miguel'),
 deck=say("Miguel pays ${int(got(2026,'Miguel','Pat Bryant')[-1]['bid'])} for a man he threw away"),
 text=[
 [say("Miguel let {intro('Pat Bryant')} go in {month(dropped(2026,'Miguel','Pat Bryant')[0])}. This month he paid ${int(got(2026,'Miguel','Pat Bryant')[-1]['bid'])} to have him back.","got(2026,'Miguel','Pat Bryant')[-1]['created'][:7]=='2026-12'")],
 [say("On Sunday Bryant caught {word(stat(2026,15,'Pat Bryant','rec'))} passes and a touchdown, and scored more than any of Ben’s receivers.","weekday(2026,15,'Pat Bryant')=='Sunday' and stat(2026,15,'Pat Bryant','rec_td')==1 and started(2026,15,'Pat Bryant') and pts(2026,15,'Pat Bryant')>max(r['points'] for r in lineup(2026,15,'Ben') if r['slot']!='BN' and PLAYER[r['player']]['position']=='WR')")],
 [say("{intro('Jonathan Taylor')}, Ben’s first-round pick, carried the ball {stat(2026,15,'Jonathan Taylor','rush_att')} times and travelled {stat(2026,15,'Jonathan Taylor','rush_yd')} yards. Miguel won by {margin(2026,15,'Miguel')} points.","draft_round(2026,'Jonathan Taylor')==1 and drafted_by(2026,'Jonathan Taylor')=='Ben' and started(2026,15,'Jonathan Taylor') and against(2026,15,'Ben')=='Miguel'")]]),
story(say('No love lost',"all('Colston Loveland' in idle(2026,w,'Rosen') for w in(13,14,15)) and PLAYER[pid('Colston Loveland')]['position']=='TE'"),
 deck=say('Rosen’s tight end fails to turn up again',"'Colston Loveland' in idle(2026,15,'Rosen') and 'Colston Loveland' in idle(2026,14,'Rosen')"),
 text=[
 [say('For the third week running Rosen put {intro("Colston Loveland")} in his team, and for the third week running Loveland did not play.',"all('Colston Loveland' in idle(2026,w,'Rosen') for w in(13,14,15)) and 'Colston Loveland' not in idle(2026,12,'Rosen')")],
 [say("{intro('Khalil Shakir')}, who had turned up, scored {pts(2026,15,'Khalil Shakir')} points on the bench.","on_team(2026,15,'Khalil Shakir')=='Rosen' and not started(2026,15,'Khalil Shakir')"),say('Rosen won without either of them.',"won(2026,15,'Rosen')")]]),
]
BRIEFS=[
 (say('Rattled'),say("{intro('Spencer Rattler')} caught one pass for Tommy and lost {word(-stat(2026,15,'Spencer Rattler','rec_yd'))} yards.","stat(2026,15,'Spencer Rattler','rec')==1 and stat(2026,15,'Spencer Rattler','rec_yd')<0 and on_team(2026,15,'Spencer Rattler')=='Tommy' and started(2026,15,'Spencer Rattler')")),
 (say('Foot fault'),say('Aaron’s kicker and George’s kicker each tried one field goal. Both missed.',"all(stat(2026,15,n,'fga')==1 and stat(2026,15,n,'fgm')==0 and started(2026,15,n) and on_team(2026,15,n)==m for n,m in(('Cairo Santos','Aaron'),('Drew Stevens','George')))")),
 (say('Ben there, done that',"score(2026,15,'Ben')<score(2026,14,'Ben')"),say("Ben scored {score(2026,15,'Ben')} points, {word(3)} weeks after scoring {score(2026,12,'Ben')} points, the best of the season.","max(p for p,_,_ in season_scores(2026,True))==score(2026,12,'Ben')")),
]
ADS=[
 (say('Lost',"started(2026,15,'CeeDee Lamb')"),say("Two receivers, Lamb and St. Brown. Last seen on Sunday with {word(stat(2026,15,'CeeDee Lamb','rec')+stat(2026,15,'Amon-Ra St. Brown','rec'))} catches between them. Please return to Aaron.","all(on_team(2026,15,n)=='Aaron' and started(2026,15,n) and weekday(2026,15,n)=='Sunday' for n in('CeeDee Lamb','Amon-Ra St. Brown'))")),
 (say('Free to a good home'),say('Defence, Green Bay. House-trained. One previous owner, twice. Apply to Fiely.',"len(dropped(2026,'Fiely','Green Bay Packers'))==2")),
 (say('Situations vacant'),say('Tight end wanted by Rosen. Must turn up.',"'Colston Loveland' in idle(2026,15,'Rosen')")),
]
