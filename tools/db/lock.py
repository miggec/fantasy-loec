"""Lock the files of finished seasons, so that a change to one cannot pass unnoticed.

    python3 tools/db/lock.py                                  lock any season that finished a week ago and is not locked yet
    python3 tools/db/lock.py --correct <file> --reason "..."  lock a corrected file again, after its line has been added to corrections.csv
"""
import argparse,datetime as dt,os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import store
def lock(correct=None,reason=None):
    L={r['file']:r for r in store.read('locks')}; t=dt.date.today().isoformat(); n=0
    if correct:
        if correct not in L: sys.exit(f'{correct} is not locked.')
        if not any(r['file']==correct for r in store.read('corrections')): sys.exit('Add the change to data/corrections.csv first.')
        L[correct]=dict(file=correct,sha256=store.sha(correct),date=t,reason=reason or sys.exit('Give a --reason.')); n=1
    for s in store.read('seasons'):
        if s['status']!='final' or not store.over(s['season'],7): continue
        for f in store.files(s['season']):
            if f not in L: L[f]=dict(file=f,sha256=store.sha(f),date=t,reason='Season finished.'); n+=1
    store.write('locks',L.values()); return n
if __name__=='__main__':
    a=argparse.ArgumentParser(); a.add_argument('--correct'); a.add_argument('--reason'); a=a.parse_args(); print(lock(a.correct,a.reason),'files locked')
