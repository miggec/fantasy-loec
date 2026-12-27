# Week 15 of 2026, the last of the regular season. Written from what was known on Wednesday 16 December 2026.
TITLE=say('Phil v O’Keefe for the last playoff place',"rank_after(2026,14,'Phil')==4==SEASON[2026]['playoff_teams']","rank_after(2026,14,\"O'Keefe\")==5","SEASON[2026]['regular_weeks']==15")
LEAD=[say('The regular season ends this week, and George, the champion, is playing for a place in the toilet bowl.',"SEASON[2026]['regular_weeks']==15","champion(2025)=='George'",
    # the toilet bowl has been fifth to eighth every year since 2021, and George can finish anywhere from eighth down but no higher
    "all({rank(y,m) for g in games(y,'toilet') for m in(g['a'],g['b'])}=={5,6,7,8} for y in range(2021,2026))","rank_after(2026,14,'George')==8","wins_after(2026,14,'George')+1<wins_after(2026,14,'Fiely')","wins_after(2026,14,'Aaron')+1==wins_after(2026,14,'George')==wins_after(2026,14,'Rosen')")]
MAIN=[('Phil',"O'Keefe"),('Miguel','Ben')]
STORY=(say('Beating Phil is not enough',"wins_after(2026,14,\"O'Keefe\")+1==wins_after(2026,14,'Phil')","points_after(2026,14,'Phil')>points_after(2026,14,\"O'Keefe\")"),[[
  say('Nelms, Miguel and Ben are in, and Phil holds the last place in the playoffs.',"[x[0] for x in table_after(2026,14)][:4]==['Nelms','Miguel','Ben','Phil']","SEASON[2026]['playoff_teams']==4",
    "all(wins_after(2026,14,m)>wins_after(2026,14,o)+1 for m in('Nelms','Miguel','Ben') for o in managers(2026) if rank_after(2026,14,o)>4)"),
  say('If O’Keefe beats him, they finish level on wins and the place goes to whoever has scored more points. O’Keefe starts {points_after(2026,14,"Phil")-points_after(2026,14,"O\'Keefe"):.2f} points behind.',
    "{game(2026,15,'Phil')['a'],game(2026,15,'Phil')['b']}=={'Phil',\"O'Keefe\"}","wins_after(2026,14,\"O'Keefe\")+1==wins_after(2026,14,'Phil')","all(table(y)==sorted(table(y),key=lambda r:(-r['wins'],-r['points_for'])) for y in range(2018,2026))"),
  say('He has to win by more than that, which he has done once this season, against Rosen.',"[against(2026,w,\"O'Keefe\") for w in range(1,15) if margin(2026,w,\"O'Keefe\")>points_after(2026,14,'Phil')-points_after(2026,14,\"O'Keefe\")]==['Rosen']")]])
GAMES={
 ('Phil',"O'Keefe"):bout(say('Eight all, one place left',"[m[2] for m in series('Phil',\"O'Keefe\")].count('Phil')==8==[m[2] for m in series('Phil',\"O'Keefe\")].count(\"O'Keefe\")"),
   say('They have won {word(8)} each. O’Keefe won the biggest, the {2023} semi-final, and went on to take the title.',"h2h('Phil',\"O'Keefe\")=='8–8'","[(m[0],m[2]) for m in series('Phil',\"O'Keefe\") if m[3]!='regular']==[(2023,\"O'Keefe\")]","semi_winner(2023,'Phil',\"O'Keefe\")==\"O'Keefe\"==champion(2023)"),
   say('He has also won the last two.',"[m[2] for m in series('Phil',\"O'Keefe\")][-3:]==['Phil',\"O'Keefe\",\"O'Keefe\"]"),
   say('But his quarterback Sam Darnold throws to Phil’s Jaxon Smith-Njigba, and every touchdown between them is worth more to Phil.',"on_team(2026,14,'Sam Darnold')==\"O'Keefe\"","on_team(2026,14,'Jaxon Smith-Njigba')=='Phil'","PLAYER[pid('Sam Darnold')]['position']=='QB'",
     "PLAYER[pid('Sam Darnold')]['nfl_team']==PLAYER[pid('Jaxon Smith-Njigba')]['nfl_team']=='SEA'","rule(2026,'rec_td','scoring')+rule(2026,'rec','scoring')>rule(2026,'pass_td','scoring')>0","rule(2026,'rec_yd','scoring')>rule(2026,'pass_yd','scoring')"),
   stake=say('If O’Keefe wins by enough, Phil is out and O’Keefe plays Nelms or Miguel, who have beaten him {word(4)} times out of {word(4)} this season. If Phil gets through, he plays one of them too, and he has beaten both. He would be {word(SEASON[2026]["last_week"]-15)} wins from a {nth(3)} title, which nobody has.',
     "[won(2026,w,\"O'Keefe\") for w in range(1,15) if against(2026,w,\"O'Keefe\") in('Nelms','Miguel')]==[False]*4","{against(2026,w,'Phil') for w in range(1,15) if won(2026,w,'Phil')}>={'Nelms','Miguel'}","all(won(2026,w,'Phil') for w in range(1,15) if against(2026,w,'Phil') in('Nelms','Miguel'))",
     # Nelms and Miguel fill the top two whatever happens, and the semi-finals are first v fourth and second v third
     "min(wins_after(2026,14,m) for m in('Nelms','Miguel'))>wins_after(2026,14,'Ben')+1","all({frozenset((rank(y,g['a']),rank(y,g['b']))) for g in games(y,'semi')}=={frozenset((1,4)),frozenset((2,3))} for y in range(2018,2026))",
     "len(titles('Phil'))==2==max(len(titles(m)) for m in MANAGER)")),
 ('Miguel','Ben'):bout(say('Ben’s Miguel problem',"sum(m[2]=='Miguel' for m in series('Ben','Miguel'))>sum(m[2]=='Ben' for m in series('Ben','Miguel'))"),
   say('Miguel ended Ben’s last two playoff runs, in the {2021} final and the {2022} semi-final.',"[y for y in range(2018,2026) if any('Ben' in(g['a'],g['b']) for g in games(y,'semi'))]==[2020,2021,2022]","champion(2021)=='Miguel'","beaten_finalist(2021)=='Ben'","semi_winner(2022,'Ben','Miguel')=='Miguel'"),
   say('He beat him again in week {6}, during a run of {word(losing_run("Ben",2026,8))} defeats.',"won(2026,6,'Miguel')","against(2026,6,'Miguel')=='Ben'","losing_run('Ben',2026,8)==4","losing_run('Ben',2026,5)==1"),
   say('Ben has won all {word(run("Ben",2026,14))} games since, with Chuba Hubbard averaging {per_start(2026,"Ben","Chuba Hubbard",9,14):.1f} points a start, and is in the playoffs for the first time since {2022}.',"run('Ben',2026,14)==6","not won(2026,8,'Ben')","all(on_team(2026,w,'Chuba Hubbard')=='Ben' and started(2026,w,'Chuba Hubbard') for w in range(9,15))",
     "wins_after(2026,14,'Ben')>wins_after(2026,14,\"O'Keefe\")+1","max(y for y in range(2018,2026) if any('Ben' in(g['a'],g['b']) for g in games(y,'semi')))==2022"),
   stake=say('As the table stands, they meet again in the semi-final next week. If Ben wins, he goes there with his first win over Miguel since {2024}. If Miguel wins, he has beaten Ben {word(4)} times in a row, and he finishes first if Nelms loses.',
     "rank_after(2026,14,'Miguel')==2","rank_after(2026,14,'Ben')==3","SEASON[2026]['playoff_start']==16","all(any({rank(y,g['a']),rank(y,g['b'])}=={2,3} for g in games(y,'semi')) for y in range(2018,2026))",
     "[(m[0],m[2]) for m in series('Ben','Miguel')][-4:]==[(2024,'Ben'),(2024,'Miguel'),(2025,'Miguel'),(2026,'Miguel')]","wins_after(2026,14,'Miguel')==wins_after(2026,14,'Nelms')==max(x[1] for x in table_after(2026,14))")),
 ('Nelms','Tommy'):bout(say('Miguel needs a favour',"rank_after(2026,14,'Miguel')==2","rank_after(2026,14,'Nelms')==1"),
   say('Tommy is sixth, but nobody else outside the top three has beaten all three of them this season.',"rank_after(2026,14,'Tommy')==6","[x[0] for x in table_after(2026,14)][:3]==['Nelms','Miguel','Ben']","[m for m in managers(2026) if {against(2026,w,m) for w in range(1,15) if won(2026,w,m)}>={'Nelms','Miguel','Ben'}]==['Tommy']"),
   say('Nelms has won {word(run("Nelms",2026,14))} in a row and is first.',"run('Nelms',2026,14)==5","rank_after(2026,14,'Nelms')==1"),
   say('If Tommy beats him again, Miguel can take first place by beating Ben.',"against(2026,6,'Tommy')=='Nelms' and won(2026,6,'Tommy')","wins_after(2026,14,'Miguel')==wins_after(2026,14,'Nelms')","{game(2026,15,'Miguel')['a'],game(2026,15,'Miguel')['b']}=={'Miguel','Ben'}")),
 ('George','Aaron'):bout(say('The champion in the toilet',"champion(2025)=='George'"),
   say('George won the title last year. Now he is eighth, the last place that goes into the toilet bowl, where the prize is the first pick of the next draft.',"champion(2025)=='George'","rank_after(2026,14,'George')==8","all(max(rank(y,m) for g in games(y,'toilet') for m in(g['a'],g['b']))==8 for y in range(2021,2026))",
     "all(next(r['manager'] for r in R('draft_picks',y+1) if r['pick']==1)==toilet(y) for y in range(2021,2026))"),
   say('Aaron has lost {word(losing_run("Aaron",2026,14))} in a row, and if he loses again he finishes last, as he did in {2021}.',"losing_run('Aaron',2026,14)==5","last(2021)=='Aaron'","all(wins_after(2026,14,m)>wins_after(2026,14,'Aaron') for m in managers(2026) if m!='Aaron')")),
 ('Fiely','Rosen'):bout(say('Fiely, back in the toilet',"toilet(2024)==toilet(2025)=='Fiely'"),
   say('Fiely won the last two toilet bowls, and spent this year’s first pick on Josh Allen.',"toilet(2024)==toilet(2025)=='Fiely'","next((r['manager'],r['player_name']) for r in R('draft_picks',2026) if r['pick']==1)==('Fiely','Josh Allen')"),
   say('Only Jahmyr Gibbs has scored more this season than Allen and Joe Burrow, Fiely has them both, and he is going back.',
     "(lambda C:[C.update({n:p}) for p,y,w,m,n in all_starts() if y==2026 and w<15] and [n for n,_ in C.most_common(3)]==['Jahmyr Gibbs','Josh Allen','Joe Burrow'])(Counter())","on_team(2026,14,'Josh Allen')==on_team(2026,14,'Joe Burrow')=='Fiely'",
     "wins_after(2026,14,'Fiely')+1<wins_after(2026,14,'Phil')","wins_after(2026,14,'Fiely')>wins_after(2026,14,'George')+1"),
   say('Rosen joins him if he wins and George loses.',"wins_after(2026,14,'Rosen')==wins_after(2026,14,'George')==wins_after(2026,14,'Aaron')+1","rank_after(2026,14,'George')==8","{game(2026,15,'George')['a'],game(2026,15,'George')['b']}=={'George','Aaron'}")),
}
MORE=[
 (say('Tommy’s way in',"rank_after(2026,14,'Tommy')==6"),[[
   say('If Phil loses and Tommy beats Nelms, Tommy is level with Phil on wins too.',"wins_after(2026,14,'Tommy')+1==wins_after(2026,14,'Phil')","{game(2026,15,'Tommy')['a'],game(2026,15,'Tommy')['b']}=={'Tommy','Nelms'}"),
   say('He is {points_after(2026,14,"Phil")-points_after(2026,14,"Tommy"):.2f} points behind. The biggest gap between any two teams in a week this season is {max(week_scores(2026,w)[0][0]-week_scores(2026,w)[-1][0] for w in range(1,15)):.2f} points.',
     "points_after(2026,14,'Phil')-points_after(2026,14,'Tommy')>max(week_scores(2026,w)[0][0]-week_scores(2026,w)[-1][0] for w in range(1,15))","rank_after(2026,14,'Phil')==4")]]),
 (say('What first place is worth',"[y for y in range(2018,2026) if champion(y)==first(y)]==[2020,2025]"),[[
   say('First plays fourth in the semi-final.',"all(any({rank(y,g['a']),rank(y,g['b'])}=={1,4} for g in games(y,'semi')) for y in range(2018,2026))"),
   say('It has won the title only twice since {2018}, for Ben in {2020} and George last year. Nelms won his from second.',"[y for y in range(2018,2026) if champion(y)==first(y)]==[2020,2025]","first(2020)=='Ben'","first(2025)=='George'","titles('Nelms')==[2024]","rank(2024,'Nelms')==2")]]),
]
