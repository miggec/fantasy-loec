"""The History page: the timeline. The records are pages of their own (p_data.py)."""
from base import *
import timeline
page('history.html','History',f'The story of the redraft league from {league.YEARS[0]} to {NOW}, and every game, draft, move and player on record.','<h1>History</h1><span id="standings"></span>'+timeline.html_(),"<script>if(location.hash==='#standings')location.replace('standings.html')</script>")   # the standings were here once
