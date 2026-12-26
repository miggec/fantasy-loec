# Week 15 of 2026, looking back.
TITLE=say('Phil takes the last playoff place',"rank_after(2026,15,'Phil')==SEASON[2026]['playoff_teams']")
LEAD=[say("Nelms and Miguel both won and finished {record_after(2026,15,'Nelms')}.","record_after(2026,15,'Nelms')==record_after(2026,15,'Miguel')","won(2026,15,'Nelms') and won(2026,15,'Miguel')"),
 say("Phil beat O’Keefe to finish {record_after(2026,15,'Phil')} and go through in fourth.","won(2026,15,'Phil') and against(2026,15,'Phil')==\"O'Keefe\"","rank_after(2026,15,'Phil')==4")]
GAMES={
('Phil',"O'Keefe"):(say('Fourth against fifth',"rank_after(2026,14,'Phil')==4 and rank_after(2026,14,\"O'Keefe\")==5"),[
 [say("Phil went into the last week {record_after(2026,14,'Phil')} and fourth, with O’Keefe {record_after(2026,14,\"O'Keefe\")} and fifth.","rank_after(2026,14,'Phil')==4 and rank_after(2026,14,\"O'Keefe\")==5"),
  say("O’Keefe needed to win by more than {points_after(2026,14,'Phil')-points_after(2026,14,\"O'Keefe\"):.2f}, because a tie on wins would have been settled on points.","wins_after(2026,14,'Phil')==wins_after(2026,14,\"O'Keefe\")+1"),
  say("Phil won by {margin(2026,15,'Phil')}, his {nth(run('Phil',2026,15))} win in a row.")],
 [say("Bryce Young scored {pts(2026,15,'Bryce Young')} for him, Jordan Love {pts(2026,15,'Jordan Love')} and Ja’Marr Chase {pts(2026,15,\"Ja'Marr Chase\")}.","all(on_team(2026,15,n)=='Phil' and started(2026,15,n) for n in('Bryce Young','Jordan Love',\"Ja'Marr Chase\"))"),
  say("Sean Tucker had cost him {word(paid(2026,'Phil','Sean Tucker'))} dollars and scored {pts(2026,15,'Sean Tucker')}.","on_team(2026,15,'Sean Tucker')=='Phil' and started(2026,15,'Sean Tucker')")],
 [say("O’Keefe’s best was Josh Jacobs with {pts(2026,15,'Josh Jacobs')}.","max(r['points'] for r in lineup(2026,15,\"O'Keefe\") if r['slot']!='BN')==pts(2026,15,'Josh Jacobs') and on_team(2026,15,'Josh Jacobs')==\"O'Keefe\""),
  say("The best team he could have picked would have scored {best_possible(2026,15,\"O'Keefe\")}, which would not have been enough either.","best_possible(2026,15,\"O'Keefe\")<score(2026,15,'Phil')")]]),
('Nelms','Tommy'):(say("Decided by {margin(2026,15,'Nelms')}","won(2026,15,'Nelms')"),[
 [say("This was the closest game of the week, and Nelms’s {nth(run('Nelms',2026,15))} win in a row.","min(games(2026),key=lambda g:abs(g['a_points']-g['b_points']) if g['week']==15 else 999)==game(2026,15,'Nelms')"),
  say("Tetairoa McMillan scored {pts(2026,15,'Tetairoa McMillan')} and Jahmyr Gibbs {pts(2026,15,'Jahmyr Gibbs')}.","all(on_team(2026,15,n)=='Nelms' and started(2026,15,n) for n in('Tetairoa McMillan','Jahmyr Gibbs'))")],
 [say("Tommy had Jordan Addison’s {pts(2026,15,'Jordan Addison')} on the bench and DK Metcalf’s {pts(2026,15,'DK Metcalf')} in a flex spot.","on_team(2026,15,'Jordan Addison')==on_team(2026,15,'DK Metcalf')=='Tommy' and not started(2026,15,'Jordan Addison')","_row(2026,15,'DK Metcalf')['slot']=='FLEX'"),
  say('Swapping them would have won it.',"pts(2026,15,'Jordan Addison')-pts(2026,15,'DK Metcalf')>-margin(2026,15,'Tommy')"),
  say("He finished {record_after(2026,15,'Tommy')}.")]]),
('Miguel','Ben'):(say('A rehearsal for the semi-final',"game(2026,16,'Miguel')['stage']=='semi' and against(2026,16,'Miguel')=='Ben'"),[
 [say("Miguel won by {margin(2026,15,'Miguel')}, and the two of them play again in the semi-final.","against(2026,15,'Miguel')==against(2026,16,'Miguel')=='Ben' and game(2026,16,'Ben')['stage']=='semi'"),
  say("DJ Moore scored {pts(2026,15,'DJ Moore')} and Kenneth Walker {pts(2026,15,'Kenneth Walker III')}.","all(on_team(2026,15,n)=='Miguel' and started(2026,15,n) for n in('DJ Moore','Kenneth Walker III'))")],
 [say("Ben got {pts(2026,15,'Chuba Hubbard')} from Chuba Hubbard, and {round(pts(2026,15,'Jared Goff')+pts(2026,15,'Baker Mayfield'),2)} between Jared Goff and Baker Mayfield, his two quarterbacks.","all(on_team(2026,15,n)=='Ben' and started(2026,15,n) for n in('Chuba Hubbard','Jared Goff','Baker Mayfield'))","[PLAYER[pid(n)]['position'] for n in('Jared Goff','Baker Mayfield')]==['QB']*2"),
  say("His best possible team would have scored {best_possible(2026,15,'Ben')} and still lost.","best_possible(2026,15,'Ben')<score(2026,15,'Miguel')")]]),
('Rosen','Fiely'):(say("Rosen wins with {word(12-len(did_not_play(2026,15,'Rosen')))} men","won(2026,15,'Rosen')","sum(r['slot']!='BN' for r in lineup(2026,15,'Rosen'))==12"),[
 [say("Colston Loveland did not play, and Rosen started him.","[name(r['player']) for r in did_not_play(2026,15,'Rosen')]==['Colston Loveland']"),
  say("Khalil Shakir’s {pts(2026,15,'Khalil Shakir')} and Blake Corum’s {pts(2026,15,'Blake Corum')} were on his bench.","all(on_team(2026,15,n)=='Rosen' and not started(2026,15,n) for n in('Khalil Shakir','Blake Corum'))"),
  say("He won by {margin(2026,15,'Rosen')} anyway, with {pts(2026,15,'Christian McCaffrey')} from Christian McCaffrey.","on_team(2026,15,'Christian McCaffrey')=='Rosen' and started(2026,15,'Christian McCaffrey')")],
 [say("Josh Allen scored {pts(2026,15,'Josh Allen')} for Fiely, the best of the week by anyone who started.","on_team(2026,15,'Josh Allen')=='Fiely' and started(2026,15,'Josh Allen')","max(r['points'] or 0 for m in managers(2026) for r in lineup(2026,15,m) if r['slot']!='BN')==pts(2026,15,'Josh Allen')"),
  say("Drake London scored {round(pts(2026,15,'Drake London'))}.","on_team(2026,15,'Drake London')=='Fiely' and started(2026,15,'Drake London') and pts(2026,15,'Drake London')==0")]]),
('George','Aaron'):(say('Aaron finishes last',"table_after(2026,15)[-1][0]=='Aaron'"),[
 [say("Aaron had the lowest score of the week and finished {record_after(2026,15,'Aaron')}.","week_scores(2026,15)[-1][1]=='Aaron'","rank_after(2026,15,'Aaron')==10"),
  say("Caleb Williams scored {pts(2026,15,'Caleb Williams')} of his {score(2026,15,'Aaron')}, and only one other starter reached double figures.","on_team(2026,15,'Caleb Williams')=='Aaron' and started(2026,15,'Caleb Williams')","sum((r['points'] or 0)>=10 for r in lineup(2026,15,'Aaron') if r['slot']!='BN')==2")],
 [say("George, the champion, finished {record_after(2026,15,'George')}.","champion(2025)=='George'"),
  say("Joe Milton gave him {pts(2026,15,'Joe Milton')} and Justin Herbert {pts(2026,15,'Justin Herbert')}.","all(on_team(2026,15,n)=='George' and started(2026,15,n) for n in('Joe Milton','Justin Herbert'))")]]),
}
