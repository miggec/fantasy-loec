"""Is it worth refreshing now? The game-day timer runs every 15 minutes in the season, and this lets it through only while NFL games are on.
It goes by the schedule in data/, so it knows about Saturdays, Christmas and London. A game day runs from 9am in New York until 3am the next morning."""
import datetime as dt,os,sys
from zoneinfo import ZoneInfo
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'db'))
import store
def due(now):
    t=now.astimezone(ZoneInfo('America/New_York'))-dt.timedelta(hours=3); y=t.year-(t.month<3)
    return t.hour>=6 and t.date().isoformat() in {g['date'] for g in store.read('nfl_games',y)}
if __name__=='__main__': print('yes' if due(dt.datetime.now(dt.timezone.utc)) else 'no')
