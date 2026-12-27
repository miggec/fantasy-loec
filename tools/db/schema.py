"""The shape of the database. Every table, column and rule is declared here and nowhere else.

A table is a CSV file. Tables with scope 'season' live in data/seasons/<year>/, 'week' ones in data/nfl/<year>/, and the rest in data/.
Column types: int, num, str, bool, date, time (UTC), manager, player, nfl, season, src. A trailing ? means it may be blank, and a trailing * means it is part of the key.
"""
STAGES=('regular','semi','final','third','toilet','toilet final','toilet third')
GAME_STATUS=('scheduled','provisional','final')
KINDS=('recorded','reconstructed','told')
T={
 # shared
 'managers':('all','manager:str* kind:str current:bool note:str? src:src','Everybody who has run a team, and the two teams that nobody ran.'),
 'owners':('all','owner_key:str* manager:manager* src:src','Which Sleeper account is which manager. The key is scrambled, so it cannot be traced back to an account.'),
 'players':('all','player:str* name:str position:str? positions:str? nfl_team:str? number:int? status:str? birth_date:date? rookie_year:int? years_exp:int? college:str? high_school:str? height:str? weight:int? gsis_id:str? espn_id:str? src:src','Every NFL player and defence that appears anywhere else in the database.'),
 'seasons':('all','season:season* platform:str status:str teams:int regular_weeks:int playoff_start:int? playoff_teams:int last_week:int? toilet_rule:str? src:src','One row for each season. A season is live or final.'),
 'champions':('all','season:season* champion:manager toilet_bowl:manager? src:src','Who won the title and the toilet bowl.'),
 'notes':('all','note:str* season:season? kind:str text:str managers:str? src:src','Facts that no table can hold, such as something a member told us or a piece of NFL history.'),
 'sources':('all','source:str* kind:str description:str','Where each row came from.'),
 'gaps':('all','season:season* table:str* column:str* weeks:str? reason:str','Everything we know to be missing, and why. Never fill one with a guess.'),
 'corrections':('all','date:date* file:str* key:str* column:str* old:str? new:str? reason:str source:src approved_by:str','Every change made to a finished season or a hand-entered record.'),
 'locks':('all','file:str* sha256:str* date:date* reason:str','A fingerprint of every file of every finished season.'),
 # each season
 'settings':('season','section:str* key:str* value:str? src:src','League settings, scoring rules, line-up slots and draft settings.'),
 'teams':('season','manager:manager* rank:int wins:int losses:int ties:int points_for:num? points_against:num? sleeper_points_for:num? sleeper_points_against:num? max_points:num? waiver_position:int? budget_used:num? src:src','The final regular-season table. Points are the sum of the games. Sleeper keeps its own totals, which it does not update when it corrects an old score, so they can differ by a few points.'),
 'games':('season','week:int* a:manager* b:manager* a_points:num? b_points:num? stage:str status:str src:src','Every match-up, with the official score.'),
 'scores':('season','week:int* manager:manager* points:num sleeper_points:num? overridden:bool src:src','What each team scored each week. If the commissioner typed a score in, points has his and sleeper_points has the original.'),
 'results':('season','week:int* manager:manager* won:bool src:src','Wins as marked in the spreadsheet, for years when the fixtures were not written down.'),
 'standings':('season','week:int* manager:manager* division:str place:int wins:int losses:int ties:int points_for:num points_against:num streak:str? src:src','The table part-way through a season, for years when the scores are lost. Place is within the division.'),
 'weekly_ranks':('season','week:int* manager:manager* beaten:int src:src','How many teams each team outscored that week, for years when the scores themselves are lost.'),
 'lineups':('season','week:int* manager:manager* place:int* slot:str player:player? points:num? src:src','Every starter and bench player, every week. BN is the bench. A starting slot with no player was left empty.'),
 'player_teams':('season','week:int* player:player* team:str src:src','The NFL team of every player in a line-up, week by week. A player whose team that week is not certain is left out.'),
 'draft':('season','type:str? status:str? rounds:int? started:time? finished:time? pick_seconds:int? src:src key:int*','When and how the draft was held.'),
 'draft_picks':('season','round:int* slot:int* pick:int? manager:manager player:player? player_name:str keeper:bool src:src','Every pick, credited to the manager who held it. In 2018 Sleeper credited swapped picks to the manager they first belonged to.'),
 'draft_board':('season','overall:int* position_rank:int position:str player_name:str player:player? nfl_team:str bye:int? src:src','The ranking list used at the draft.'),
 'transactions':('season','tx:str* type:str status:str week:int created:time updated:time? started_by:manager? bid:num? order:int? failure:str? src:src','Every trade, waiver claim, free-agent move and commissioner move, including claims that failed.'),
 'transaction_moves':('season','tx:str* action:str* player:player* manager:manager src:src','Players added and dropped in each transaction.'),
 'transaction_picks':('season','tx:str* season:season* round:int* original:manager* from:manager to:manager src:src','Draft picks that changed hands.'),
 'transaction_budget':('season','tx:str* from:manager* to:manager* amount:num src:src','Waiver money that changed hands.'),
 'traded_picks':('season','season:season* round:int* original:manager* from:manager owner:manager src:src','Who ended up holding each traded pick.'),
 'brackets':('season','bracket:str* match:int* round:int place:int? a:manager? b:manager? advances:manager? other:manager? a_from:str? b_from:str? src:src','The playoff and consolation brackets. Advances is who went through, which in the toilet bowl is not always who scored more.'),
 # the NFL
 'nfl_games':('nfl','week:int* home:nfl* away:nfl date:date? status:str? src:src','The NFL schedule.'),
 'stats':('week','player:player* stats:str src:src','What every quarterback, running back, receiver, tight end, kicker and defence did in one NFL week.'),
 'projections':('week','player:player* stats:str src:src','What Sleeper predicted for the same players.'),
}
def cols(t):
    out=[]
    for c in T[t][1].split():
        n,k=c.split(':'); out.append((n,k.rstrip('?*'),k.endswith('?'),k.endswith('*')))
    return out
