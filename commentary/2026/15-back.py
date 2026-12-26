# Week 15 of 2026, looking back.
TITLE=say('Three points decide the semi-finals',"margin(2026,15,'Nelms')<4 and won(2026,15,'Nelms')")
LEAD=[say('The regular season is over.',"SEASON[2026]['regular_weeks']==15"),
 say("O’Keefe led the league after a week and is out, Rosen won with a team he has not touched since August, and Ben has to play Miguel again.","rank_after(2026,1,\"O'Keefe\")==1 and rank_after(2026,15,\"O'Keefe\")==5","moves(2026,'Rosen')==[] and won(2026,15,'Rosen')","against(2026,15,'Ben')==against(2026,16,'Ben')=='Miguel'")]
STORIES=[
(say('Tommy’s bench picks the semi-finals',"not started(2026,15,'Jordan Addison') and on_team(2026,15,'Jordan Addison')=='Tommy'"),[('Tommy','sad')],('Nelms','Tommy'),[
 [say('Tommy had little to play for and still settled who meets whom in the playoffs.',"rank_after(2026,14,'Tommy')==6 and wins_after(2026,14,'Phil')==wins_after(2026,14,'Tommy')+1"),
  say("He lost to Nelms by {margin(2026,15,'Nelms')} with Jordan Addison on his bench.","not started(2026,15,'Jordan Addison')"),
  say('Addison for DK Metcalf would have won it.',"pts(2026,15,'Jordan Addison')-pts(2026,15,'DK Metcalf')>-margin(2026,15,'Tommy')","_row(2026,15,'DK Metcalf')['slot']=='FLEX' and on_team(2026,15,'DK Metcalf')=='Tommy'")],
 [say('Nelms and Miguel finished level on wins and Nelms went first on points.',"wins(2026,'Nelms')==wins(2026,'Miguel') and points_for(2026,'Nelms')>points_for(2026,'Miguel')"),
  say('Had Nelms lost, Miguel would be first and playing Phil, and Nelms would have Ben.',"wins(2026,'Nelms')-1<wins(2026,'Miguel') and wins(2026,'Nelms')-1>wins(2026,'Ben')","[t['manager'] for t in table(2026)][:4]==['Nelms','Miguel','Ben','Phil']"),
  say('Instead it is Nelms against Phil and Miguel against Ben.',"against(2026,16,'Nelms')=='Phil' and against(2026,16,'Miguel')=='Ben'")],
 [say("Tommy’s best player was Fernando Mendoza, whom Fiely drafted in the {nth(draft_round(2026,'Fernando Mendoza'))} round and dropped after two games without starting him.","drafted_by(2026,'Fernando Mendoza')=='Fiely' and len(dropped(2026,'Fiely','Fernando Mendoza'))==1","[on_team(2026,w,'Fernando Mendoza') for w in(1,2,3)]==['Fiely','Fiely',None] and not any(started(2026,w,'Fernando Mendoza') for w in(1,2))","max(r['points'] or 0 for r in lineup(2026,15,'Tommy'))==pts(2026,15,'Fernando Mendoza')"),
  say("Tommy paid {word(paid(2026,'Tommy','Fernando Mendoza'))} dollars for him."),
  say("Fiely has been through {word(len(position_used(2026,'Fiely','QB')))} quarterbacks this season.")]]),
(say('Rosen has not touched his team since the draft',"moves(2026,'Rosen')==[] and trades(2026)==[]"),[('Rosen','win')],('Rosen','Fiely'),[
 [say('Rosen has not picked up, dropped or traded a player all season.',"moves(2026,'Rosen')==[] and trades(2026)==[]"),
  say('No manager has done that before in the years we have records for.',"not [(y,m) for y in YEARS if 2018<=y<2026 for m in managers(y) if m!='Ghost' and not moves(y,m)]"),
  say("He made {len(moves(2020,'Rosen'))} moves in {2020} and {word(len(moves(2025,'Rosen')))} last year.")],
 [say('For the third week running he started Colston Loveland, and for the third week running Loveland did not play.',"all('Colston Loveland' in idle(2026,w,'Rosen') for w in(13,14,15)) and 'Colston Loveland' not in idle(2026,12,'Rosen')"),
  say('Rosen beat Fiely anyway.',"won(2026,15,'Rosen') and against(2026,15,'Rosen')=='Fiely'")],
 [say("He left {bench_waste(2026,'Rosen')} points on the bench over the season, the most on record.","bench_waste(2026,'Rosen')==max(bench_waste(y,m) for y in YEARS if y>=2018 for m in managers(y) if lineup(y,1,m))"),
  say("With the right line-up every week he would have won {word(perfect_wins(2026,'Rosen'))} games. He won {word(wins(2026,'Rosen'))}.","wins(2026,'Rosen')<perfect_wins(2026,'Rosen')")]]),
(say("O’Keefe runs out of road","rank_after(2026,15,\"O'Keefe\")==5 and losing_run(\"O'Keefe\",2026,15)==3"),[("O'Keefe",'sad'),('Phil','win')],('Phil',"O'Keefe"),[
 [say('After week {12} O’Keefe was fourth and Phil was fifth.',"rank_after(2026,12,\"O'Keefe\")==4 and rank_after(2026,12,'Phil')==5"),
  say("Phil had lost three in a row, the second of them by {round(margin(2026,11,'Rosen'))} points to Rosen.","losing_run('Phil',2026,12)==3 and against(2026,11,'Phil')=='Rosen'"),
  say('Then Phil won his last three and O’Keefe lost his.',"all(won(2026,w,'Phil') and not won(2026,w,\"O'Keefe\") for w in(13,14,15))")],
 [say('O’Keefe’s three were against Nelms, Ben and finally Phil, all of whom are in the playoffs.',"[against(2026,w,\"O'Keefe\") for w in(13,14,15)]==['Nelms','Ben','Phil'] and all(rank(2026,m)<=4 for m in('Nelms','Ben','Phil'))"),
  say('He was top after the first week and second after the sixth.',"rank_after(2026,1,\"O'Keefe\")==1 and rank_after(2026,6,\"O'Keefe\")==2")],
 [say("For the last of them Phil had put {word(paid(2026,'Phil','Sean Tucker'))} dollars on Sean Tucker, the biggest bid anyone has made this year.","paid(2026,'Phil','Sean Tucker')==max(t['bid'] or 0 for t in moves(2026))","on_team(2026,14,'Sean Tucker') is None and started(2026,15,'Sean Tucker')"),
  say('He would have won without him.',"margin(2026,15,'Phil')>pts(2026,15,'Sean Tucker')")]]),
(say('Ben has to play Miguel again',"against(2026,16,'Ben')=='Miguel'","against(2026,15,'Ben')=='Miguel'"),[('Ben','sad'),('Miguel','win')],('Ben','Miguel'),[
 [say("Ben had won {word(run('Ben',2026,14))} in a row, including {score(2026,12,'Ben')} against Fiely, the highest score of the season.","against(2026,12,'Ben')=='Fiely' and max(p for p,_,_ in season_scores(2026,True))==score(2026,12,'Ben')"),
  say('Miguel ended it.',"won(2026,15,'Miguel') and against(2026,15,'Miguel')=='Ben'")],
 [say('Ben’s two lowest scores of the season both came against Miguel.',"{w for p,w in sorted((score(2026,w,'Ben'),w) for w in range(1,16))[:2]}=={w for w in range(1,16) if against(2026,w,'Ben')=='Miguel'}"),
  say('He has not beaten him since the second week of {2024}, and they play again in the semi-final.',"[m[:3] for m in meetings('Ben','Miguel') if m[2]=='Ben'][-1]==(2024,2,'Ben')","against(2026,16,'Ben')=='Miguel'")],
 [say('They have met in two semi-finals before. Ben won the first, in {2020}, and then the title. Miguel won the second, in {2022}.',"[(m[0],m[2]) for m in meetings('Ben','Miguel') if m[3]=='semi' and m[0]<2026]==[(2020,'Ben'),(2022,'Miguel')]","champion(2020)=='Ben'")]]),
(say('Aaron was never going to win this',"rank(2026,'Aaron')==10"),[('Aaron','sad')],('Aaron','George'),[
 [say("Aaron finished last, with {word(losing_run('Aaron',2026,15))} defeats in a row at the end.","last(2026)=='Aaron'"),
  say("Had he picked the perfect line-up every single week, he would have won {word(perfect_wins(2026,'Aaron'))} games instead of {word(wins(2026,'Aaron'))}."),
  say('The only team on record with less to work with is the ghost of {2021}, which was made of players who were not playing.',"[(y,m) for y in YEARS if y>=2018 for m in managers(y) if lineup(y,1,m) and perfect_wins(y,m)<=perfect_wins(2026,'Aaron')]==[(2021,'Ghost'),(2026,'Aaron')]","note('ghost-2021')")],
 [say('Some of that is luck, because more points were scored against him than against anyone else.',"max(managers(2026),key=lambda m:sum(score(2026,w,against(2026,w,m)) for w in range(1,16)))=='Aaron'"),
  say('Most of it is not, because nobody scored fewer.',"scoring_rank(2026,'Aaron')==10")]]),
]
