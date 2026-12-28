from pathlib import Path
import json,csv
from register import latest,records, audit as screening
root=Path(__file__).parent
db=json.loads((root/'dataset.json').read_text())
db.update(leads=list(csv.DictReader(open('discovery.csv',encoding='utf-8-sig'))),monitor=json.load(open('monitor.json')),latestIds=[r['uid'] for r in latest],watch=records,screening=[{k:v for k,v in r.items() if k!='context'} for r in screening])
by_name={v['name']:k for k,v in db['views'].items()}
for d in db['data']:
    if d['id']=='S' and d['name']=='Sam Altman': d['id']='A'
    assert d['id']==by_name[d['name']]
# A descriptive statistic over curated records, independent of score filters.
db['verifiability']=[]
for k,v in db['views'].items():
    history=[d['result'] for d in db['data'] if d['id']==k]
    current=[r['status'] for r in records if r['speaker']==v['name']]
    assert set(history)<= {'Hit','Miss','Excluded'}
    assert set(current)<= {'Scheduled','Needs protocol','Source pending'}
    resolved=history.count('Hit')+history.count('Miss')
    scheduled=current.count('Scheduled')
    for group,n,total in [('Combined',resolved+scheduled,len(history)+scheduled+current.count('Needs protocol')),
                          ('Historical',resolved,len(history)),
                          ('Open',scheduled,scheduled+current.count('Needs protocol'))]:
        db['verifiability'].append(dict(speaker=v['name'],group=group,checkable=n,total=total,
            percent=round(100*n/total,1) if total else None))
from population import assess
db['selection']=assess(db)
from population import rows
db['aiReview']=rows('semantic-comparison')
db['recheck']=rows('recheck-rates')
db['testCases']=[{key:r[key] for key in ('speaker','date','excerpt','source','original_link','deadline','basis','expanded')} for r in rows('recheck-tests')]
with (root/'verifiability.csv').open('w',newline='',encoding='utf-8-sig') as f:
    writer=csv.DictWriter(f,fieldnames=db['verifiability'][0])
    writer.writeheader()
    writer.writerows(db['verifiability'])
q=json.loads((root/'queue.json').read_text())
db['audit']=json.loads((root/'audit.json').read_text())
original=json.loads((root/'initial.json').read_text())['entries']
for d in db['data']:
    d['batch']=('Q3 2026' if d['year']==2026 else 'External review') if d.get('candidate') in db.get('round6',[]) else 'Source checks' if d.get('candidate') in db.get('round5',[]) else 'Forecast review' if d.get('candidate') in db.get('round4',[]) else 'Evidence review' if d.get('candidate') in db.get('round3',[]) else 'Pilot' if 'candidate' not in d else 'Original queue' if d['candidate'] in original else 'New sources'
from decisions13 import added13,audit13
assert not {r.get('candidate') for r in db['data']} & {r['candidate'] for r in added13}
db['data']+=added13
from decisions14 import added14
assert added14[0]['candidate'] not in {d.get('candidate') for d in db['data']}
db['data']+=added14
from expansion import added,claims,speakers
db['data']+=added
db.update(claims=claims,speakers=speakers)
db['testCases']=audit13
(root/'ranked-current.json').write_text(json.dumps(db['data'],indent=1,ensure_ascii=False))
db['coverage']={'run':q['run'],'reports':q['reports'],'counts':{k:[sum(v['person']==k and v['signal']==s for v in q['entries'].values()) for s in ['forecast','fact']] for k in db['views']}}
(root/'index.html').write_text((root/'dashboard.html').read_text().replace('__REGISTER_HTML__',(root/'register.html').read_text()).replace('__REGISTER_JS__',(root/'register.js').read_text()).replace('__DATA__',json.dumps(db,ensure_ascii=False).replace('</','<\\/')))
