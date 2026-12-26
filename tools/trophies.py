"""Every trophy ever won, worked out from the database.

To add an award: draw it in tools/trophies.js, put the pictures in img/trophies/, and add a line to AWARDS here. The Trophy hall and the Managers page do the rest.
"""
import league
# (key, name, what it is for, {year: winner}, what the ? says)
AWARDS=[
 ('cup','The championship','Winning the final',{y:league.champion(y) for y in league.YEARS if league.champion(y)},'ESPN deleted the first three seasons. The champions of 2015, 2016 and 2017 are confirmed by a member.'),
 ('shield','The league shield','Finishing top of the regular season',{y:league.first(y) for y in league.YEARS if league.finished_table(y)},'Awarded as soon as the regular season is over, on wins and then on points.'),
 ('toilet','The toilet bowl','Coming out of the toilet bowl, and getting the first pick',{y:league.toilet(y) for y in league.YEARS if league.toilet(y)},'Until 2020 the losers went through, so it went to whoever kept losing. Since 2021 the winners have gone through. No toilet bowl is known before 2018.'),
]
def order(m): return (-len(league.titles(m)),-len([y for y in league.lost_finals(m) if not league.doubt(y)]),-len(league.playoffs(m)),list(league.MANAGER).index(m))   # titles, then finals, then playoffs
def story(k,y,m):
    """What the trophy was for, in a line."""
    if k=='cup':
        g=league.final(y); show=lambda o:o.replace("'",'’')
        return f'{show(m)} beat {show(league.beaten_finalist(y))} {league.score(y,g["week"],m):.2f}–{league.score(y,g["week"],league.beaten_finalist(y)):.2f} in the final.' if g else 'The score of the final is lost.'
    if k=='shield': return f'Top of the table at {league.record(y,m)}.'
    if k=='toilet': return 'It came with the first pick of the next draft.' if y+1 in league.SEASON and any(r['pick']==1 and r['manager']==m for r in league.R('draft_picks',y+1)) else ''
    return ''
def of(m): return [(k,n,y) for k,n,_,W,_ in AWARDS for y in sorted(W) if W[y]==m]
