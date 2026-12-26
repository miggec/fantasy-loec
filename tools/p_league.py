from base import *
C={p:x for p,_,x in PAGES}
card=lambda p,t,d,w='':f'<a{w} href="{p}" style="--t:{C[p]}"><b>{t}</b><span>{d}</span></a>'
body=f'''<h1>League</h1><section><div class="on2">{card('rules.html','Rules','The Cuntstitution, with a changelog.')}{card('managers.html','Managers','Who they are, what they have won and what they are like.')}{card('trophies.html','Trophy hall','Every trophy since 2015, and who has it.',' class="wide"').replace('2015',str(league.YEARS[0]))}</div></section>'''
page('league.html','League','The rules, the managers and the trophies of the redraft league.',body)
