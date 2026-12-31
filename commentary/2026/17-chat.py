CHAT=[
 (say('Miguel and Phil meet in the final, and the winner is the first to three titles',"max(len(titles(m)) for m in MANAGER)==2 and len(titles('Miguel'))==len(titles('Phil'))==2","game(2026,17,'Miguel')['stage']=='final' and against(2026,17,'Miguel')=='Phil'"),
  say('They have never played each other in a final before.',"not any({a,b}=={'Miguel','Phil'} and place==1 and y<2026 for y in YEARS for a,b,_,place in playoff(y))")),
 (say('Miguel has not beaten Phil since {2022}',"[m for m in meetings('Phil','Miguel') if m[2]=='Miguel'][-1][0]==2022"),
  say('Phil has won all {word(run_over("Phil","Miguel"))} of their games since, and took the championship belt off him in week {7}.',"run_over('Phil','Miguel')==6","('Phil',2026,7,'Miguel') in belt((2026,16))")),
 (say('Fiely is one win from a {nth(3)} toilet bowl in a row',"toilet(2024)==toilet(2025)=='Fiely' and game(2026,17,'Fiely')['stage']=='toilet final'"),
  say('Only O’Keefe can stop him getting the first pick in the draft again.',"against(2026,17,'Fiely')==\"O'Keefe\"","next(p for p in R('draft_picks',2026) if p['pick']==1)['manager']=='Fiely'")),
]
