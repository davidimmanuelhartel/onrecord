import json,csv
from pathlib import Path
audit13=json.loads(Path('evidence13.json').read_text())
assert len({r['uid'] for r in audit13})==11
def outcome(r):
 return dict(id={'Sam Altman':'A','Gary Marcus':'G','Elon Musk':'M'}[r['speaker']],name=r['speaker'],made=r['date'][:7],year=int(r['deadline'][:4]),result=r['result'],category=r['category'],forecast=r['forecast'],assessment=r['assessment'],sources=list(filter(None,[r['source'],r['original_link']])),evidence=r['evidence'],candidate=r['uid'],locator=r['date']+' · '+r['excerpt'],batch='Targeted review')
added13=[outcome(r) for r in audit13 if r['result'] in ('Hit','Miss')]
assert len(added13)==6
with open('targeted-review.csv','w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=audit13[0]);w.writeheader()
 for r in audit13:w.writerow(dict(r,evidence=' | '.join(r['evidence'])))
