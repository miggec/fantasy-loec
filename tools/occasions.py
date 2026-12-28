"""What the Gazette should look at in some weeks and not in others: the draft, the trade deadline and the byes.

    python3 tools/occasions.py 2026 10        what week 10's paper should mention, with the facts

The first paper of the season reports the draft, and the one after the trade deadline reports the deadline. `commentary.py write` refuses a paper that leaves them out.
In the playoffs it also refuses one until the season's story on the Season summaries page has been brought up to date.
The byes are a judgement: this shows who was short of players, and it is a story only if somebody had a real problem.
"""
import os,re,sys
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,os.path.join(HERE,'db')]
import league as l
def deadline(y):
    """The week the trade deadline falls at the end of, from Sleeper's settings."""
    return int(l.rule(y,'trade_deadline','league')) or None
def due(y,w): return [k for k,on in(('draft',w==1),('deadline',w==deadline(y))) if on]
WORDS={'draft':(r'\bdraft(?:ed|s|ing)?\b|\bfirst pick\b','This is the first paper of the season, and nothing in it is about the draft'),'deadline':(r'\bdeadline\b','The trade deadline passed at the end of this week, and nothing in the paper says so')}
def missing(y,w,texts):
    """What a paper has left out, given the text of each of its stories and briefs."""
    return [WORDS[k][1]+f'. See python3 tools/occasions.py {y} {w}' for k in due(y,w) if not any(re.search(WORDS[k][0],t,re.I) for t in texts)]
def behind(y,w,told=None):
    """What is wrong with the season's story on the Season summaries page, which has to keep up with the Gazette in the playoffs. A list, empty if it is up to date."""
    import summary
    G=[g for g in l.R('games',y) if g['week']==w and g['stage'] in('semi','final')]
    if not G: return []
    how=f'Update the story of {y} in tools/summary.py. See “The season’s story in the playoffs” in COMMENTARY.md'; t=summary.T.get(y); out=[]
    if (summary.TOLD if told is None else told).get(y,0)<w: out.append(f'The Season summaries page has not been brought up to week {w}. {how}, and set TOLD to {w}')
    words=' '.join(s.text for p in [*t[1],t[2]] for s in p) if t else ''
    out+=[f'The Season summaries page says nothing about {m}, who was in the {g["stage"]}{"-final" if g["stage"]=="semi" else ""} in week {w}. {how}' for g in G for m in(g['a'],g['b']) if m.replace("'",'’') not in words and m not in words]
    return out
def squeeze(y,w):
    """What the byes did to each manager, the worst off first: (manager, regular starters on a bye with their average, starters who had a bye or did not play, empty places, stand-ins with their points)."""
    out=[]
    for m in l.managers(y):
        L=l.lineup(y,w,m); seen={}
        if not L: continue
        for k in range(1,w):
            for r in l.lineup(y,k,m):
                if r['slot']!='BN' and r['player']: seen.setdefault(r['player'],[]).append(r['points'] or 0)
        regular={p for p,v in seen.items() if w>1 and len(v)*2>=w-1}
        off=sorted(((sum(seen[r['player']])/len(seen[r['player']]),l.name(r['player'])) for r in L if r['player'] in regular and l.bye(y,w,l.name(r['player']))),reverse=True)
        inn=[(l.name(r['player']),r['points'] or 0,len(seen.get(r['player'],[]))) for r in L if r['slot']!='BN' and r['player'] and r['player'] not in regular] if w>1 else []
        out.append((m,off,l.idle(y,w,m),sum(r['slot']!='BN' and not r['player'] for r in L),inn))
    return sorted(out,key=lambda x:(-len(x[1])-len(x[2])-x[3],-sum(a for a,_ in x[1])))
def brief(y,w):
    K=due(y,w); res=lambda m:f'{"beat" if l.won(y,w,m) else "lost to"} {l.against(y,w,m)} by {abs(l.margin(y,w,m)):.2f}'
    if 'draft' in K:
        T={(r['player']):(r['manager'],r['points'] or 0,r['slot']) for r in l.R('lineups',y) if r['week']==w and r['player']}
        print(f'THE DRAFT, {l.R("draft",y)[0]["started"][:10]}. This paper must mention it.\n  Look for a first pick that failed, a late one who won a game, a pick who was gone before his first game, a run on a position, and two men who wanted the same player.')
        for r in sorted(l.R('draft_picks',y),key=lambda r:(r['round'],r['pick'] or r['slot'])):
            o,p,s=T.get(r['player'],(None,0,None))
            if r['round']<=2 or r['keeper'] or (s and s!='BN' and p>=20) or (r['round']<=8 and o!=r['manager']): print(f"  {r['round']:2}.{r['slot']:<2} {r['manager']:8} {r['player_name']}{', keeper' if r['keeper'] else ''}: "+(f'{p} points in week {w}{", on the bench" if s=="BN" else ""}' if o else 'on nobody’s team in week 1')+(f', now with {o}' if o and o!=r['manager'] else ''))
        for m in l.managers(y): print(f'  {m}: {res(m)}')
    if 'deadline' in K:
        D=l.player_trades(y); print(f'THE TRADE DEADLINE passed with the last game of week {w}. This paper must mention it.\n  '+(f'{len(D)} trades this season:' if D else f'Nobody traded a player all season. The last season like that: {max((z for z in l.YEARS if 2018<=z<y and not l.player_trades(z)),default="none since 2018")}.'))
        for t in D: print(f'  {l.on_day(t)}, week {t["week"]}: '+', '.join(f'{p} to {o}' for p,o in t['adds']))
        print('  Look for a deal done at the last minute, a man who needed one and did nothing, and what each trade has done since. After this only waivers are left.')
    B=l.off(y,w)
    if B:
        print(f'BYES in week {w}: {", ".join(sorted(B))}. Worth a story only if somebody was in real trouble: a star missed, an empty place, a starter who had no game, or a stand-in who won or lost it.')
        for m,out,idle,empty,inn in squeeze(y,w):
            if out or idle or empty: print(f'  {m} ({res(m)}): '+'; '.join(x for x in(f'without {", ".join(f"{n} ({a:.1f} a start)" for a,n in out)}' if out else '',f'started {", ".join(f"{n}{" (bye)" if l.bye(y,w,n) else ""}" for n in idle)}, who did not play' if idle else '',f'{empty} empty' if empty else '',f'stand-ins: {", ".join(f"{n} {p} ({k} starts before)" for n,p,k in inn)}' if inn else '') if x))
    for x in behind(y,w): print(x+'.')
    if not K and not B: print(f'Nothing special about week {w}. No byes, no deadline.')
if __name__=='__main__': brief(int(sys.argv[1]),int(sys.argv[2]))
