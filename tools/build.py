import p_index,p_lore,p_rules,p_commentary,p_cast,p_history,p_seasons,p_data,p_ghost,p_trades,p_money,p_drafts,p_records,p_rivals
import readme; readme.write()
import commentary
E=commentary.problems()
if E: raise SystemExit(f'{len(E)} broken links or lost articles:\n - '+'\n - '.join(E))
