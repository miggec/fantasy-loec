from base import *
C={p:x for p,_,x in PAGES}
card=lambda p,t,d,w='':f'<a{w} href="{p}" style="--t:{C[p]}"><b>{t}</b><span>{d}</span></a>'
body=f'''<h1>League</h1><section><div class="on2">{card('standings.html','Overall standings',f'Who has won the most since {league.YEARS[0]}, and who has lost it.',' class="wide"')}{card('seasons.html','Season summaries','What happened every year, with playoff brackets and final tables.')}{card('managers.html','Manager profiles','Who they are, what they have won and what they are like.')}{card('trophies.html','Trophy hall',f'Every trophy since {league.YEARS[0]}, and who has it.')}{card('rules.html','Rules','The Cuntstitution, with a changelog.')}</div></section>'''
page('league.html','League','The standings, the seasons, the managers, the trophies and the rules of the redraft league.',body)
