CHAT=[
 (say('Miguel and Phil race to be the first to win three titles',"max(len(titles(m)) for m in MANAGER)==2","{m for m in MANAGER if len(titles(m))==2 and game(2026,16,m) and game(2026,16,m)['stage']=='semi'}=={'Miguel','Phil'}"),
  say('Both are in the semi-finals, and they could meet in the final.',"all(game(2026,16,m)['stage']=='semi' for m in('Miguel','Phil')) and against(2026,16,'Miguel')!='Phil'")),
 (say('Nelms has not lost since Phil beat him in week {9}',"won(2026,9,'Phil') and against(2026,9,'Phil')=='Nelms' and all(won(2026,w,'Nelms') for w in range(10,16))"),
  say('Now they meet again in the semi-final.',"against(2026,16,'Nelms')=='Phil' and game(2026,16,'Nelms')['stage']=='semi'")),
 (say('Ben gets another go at Miguel, who ended his winning run',"run('Ben',2026,14)==6 and won(2026,15,'Miguel') and against(2026,15,'Miguel')=='Ben' and against(2026,16,'Ben')=='Miguel'"),
  say('Miguel stopped him at {word(run("Ben",2026,14))} in a row last week, and this time the loser is out.',"run('Ben',2026,14)==6 and won(2026,15,'Miguel') and against(2026,15,'Miguel')=='Ben'","game(2026,16,'Ben')['stage']=='semi'")),
]
