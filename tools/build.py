import p_index,p_lore,p_league,p_rules,p_managers,p_trophies,p_commentary,p_history,p_standings,p_seasons,p_data,p_yard,p_ghost,p_trades,p_money,p_drafts,p_records,p_rivals,p_belt
import readme; readme.write()
import commentary
E=commentary.problems()
if E: raise SystemExit(f'{len(E)} broken links or lost articles:\n - '+'\n - '.join(E))
