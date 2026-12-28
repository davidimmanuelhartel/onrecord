import csv,json,re,collections
from pathlib import Path
rows={int(r['index']):r for r in csv.DictReader(open('external-review.csv',encoding='utf-8-sig')) if r['status']=='Open'}
assert len(rows)==1154
import sqlite3,datetime
asof='2026-12-28'
plans={}
def add(i,y,title,test,proof,benchmark=False):
 r=rows[i]
 plans[i]=dict(uid=r['uid'],speaker=r['speaker'],made=r['date'],status='Needs protocol' if benchmark else 'Scheduled',deadline=f'{y}-12-31',review=f'{y+1}-01-01',title=title,test=test,proof=proof,excerpt=r['excerpt'],source=r['source'],origin=r['archive_origin'],locator=r['locator'])
add(5569,2026,'Tesla supplies Optimus robots to outside customers','Look for a physical handover to at least one external customer in 2026. Exclude demonstrations and Tesla’s own factories.','Delivery disclosure and customer confirmation')
add(1043,2026,'Dojo 2 operates at scale','The next sentence specifies about 100,000 H100 equivalents. Verify operational Dojo 2 capacity in 2026. Do not substitute Cortex or planned capacity.','Tesla compute disclosures and technical reporting')
add(6238,2026,'Unsupervised FSD becomes available across North America','Check the US, Canada and Mexico for public availability without driver supervision by year-end. A limited pilot cannot satisfy nationwide coverage. Confirm geographic scope in the original call before grading.','Market availability lists, operating restrictions and permits')
add(6702,2026,'Millions of Teslas operate fully autonomously','Check for at least two million distinct Teslas operating without active supervision in July–December 2026. Count vehicles, not trips, miles or hardware installations.','Fleet disclosures and independent operating data')
add(7012,2026,'US owners can earn money by adding their Tesla to the fleet','Verify that a private US owner can enroll a car and earn fares on the Tesla network in 2026. A Tesla-owned fleet alone does not qualify.','Enrollment terms and a documented owner payout')
add(1212,2027,'AI completes fewer than eight of ten tasks in the Brundage bet','Use the original panel’s ruling on all ten tasks. Eight or more is a miss for Marcus. If the panel has not ruled, leave pending.','Original bet, task list and published panel decision')
add(1638,2029,'Private cars will not double as autonomous taxis this decade','A documented private owner earning fares from driverless taxi service by the end of 2029 would refute this. Exclude conventional ridesharing and company fleets.','Service terms and verified owner operation')
add(1958,2032,'AI will not fully replace radiologists before 2033','Check whether human radiologists still practice diagnostic radiology at the end of 2032. Continued practice supports the forecast even if AI assists them.','Professional workforce registries and clinical employment data')
for i,title,test in [
(2039,'AI cannot reliably write over 10,000 bug-free lines of code','Define projects, hidden tests, line counting, allowed interaction and repeated success criteria.'),
(2042,'AI cannot reliably answer questions about a novel','Select unseen novels and define accuracy on plot, motivation and character questions.'),
(2045,'AI cannot generally formalize mathematical proofs','Define a representative sample, permitted human assistance and machine verification criteria.'),
(2048,'AI cannot cook competently in an arbitrary kitchen','Define unfamiliar kitchens, recipes, safety criteria and permitted intervention.'),
(2052,'AI cannot accurately explain a movie','Select unseen films and define a comprehension rubric with independent judges.')]:
 add(i,2029,title,test,'Agree on a protocol before examining outcomes.',True)
dup={6198:5569,1056:7012,6279:7012,1055:7012,6280:7012,6997:7012,6701:6702}
flags={2174:'Conditional revenue claim. Enterprise growth and the baseline need definitions.',2282:'No fixed counterexample set or ease threshold.',6192:'Production version two is not clearly mapped to the later model names.',5630:'Production scale is undefined and the original wording describes a target.',1911:'No defined population of historians or consensus threshold.',2435:'Reference to an earlier claim needs verification.',6735:'A few years gives no fixed closing date.',1089:'No definition of a large project or required role.',1865:'No threshold for a substantial fraction of research.',2316:'No operational measure of continued usefulness.',4372:'No definition of how exclusive the focus on injuries must be.'}
audit=[]
for i,r in rows.items():
 s=r['excerpt']; p=plans.get(i)
 if p: status=p['status'];note=p['test']
 elif i in dup:status='Related excerpt';note='See '+plans[dup[i]]['title']
 elif i in flags:status='Undefined test';note=flags[i]
 elif r['prior_flag']=='Scope flag':status='Scope review';note=r['assessment']
 elif re.search(r'\b(202[6-9]|20[3-9]\d|decade)\b',s) or (r['date'][:4]=='2025' and 'next year' in s.lower()):status='Undefined test';note='No finite, clear and unconditional AI outcome established from this wording.'
 elif re.search('202[0-5]|this year|this quarter|next year|next month|next week|within (a|the next) (few months|year)',s,re.I):status='Earlier date signal';note='Check past dates and context before any retrospective decision.'
 elif r['prior_flag']=='Context needed':status='Context needed';note=r['assessment']
 else:status='No confirmed deadline';note='No independently testable future deadline confirmed. '+r['assessment']
 audit.append(dict(index=i,uid=r['uid'],speaker=r['speaker'],made=r['date'],status=status,reason=note,linked_uid=plans[dup[i]]['uid'] if i in dup else '',excerpt=s,source=r['source'],locator=r['locator'],origin=r['archive_origin'],context=r['context']))
latest=json.loads(Path('intake15.json').read_text())
incoming=json.loads(Path('intake7.json').read_text())+json.loads(Path('intake8.json').read_text())+latest
for r in plans.values():r.update(registered=asof,version='1')
for r in incoming:
 assert r['test'] and r['proof'] and (r['deadline']>r['registered'] or (r['status']=='Needs protocol' and not r['deadline'] and not r['review']))
assert len({r['uid'] for r in list(plans.values())+incoming})==len(plans)+len(incoming)
records=sorted(list(plans.values())+incoming,key=lambda d:(d['deadline'],d['made']))
def export(name,records):
 with open(name+'.csv','w',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=records[0]);w.writeheader();w.writerows(records)

with sqlite3.connect('forecast-register.sqlite') as con:
 con.execute('CREATE TABLE IF NOT EXISTS protocols (uid TEXT, version TEXT, registered TEXT, rules TEXT, PRIMARY KEY(uid,version))')
 for r in records:
  rules=json.dumps({k:r[k] for k in ('title','deadline','test','proof','status','source')},sort_keys=True)
  con.execute('INSERT OR IGNORE INTO protocols VALUES (?,?,?,?)',(r['uid'],r['version'],r['registered'],rules))
  if con.execute('SELECT rules,registered FROM protocols WHERE uid=? AND version=?',(r['uid'],r['version'])).fetchone()!=(rules,r["registered"]):raise ValueError('Increment the protocol version before changing a rule')
 for table,rs in [('candidates',audit),('watchlist',records)]:
  cols=','.join('"'+k+'" TEXT'+(' PRIMARY KEY' if k=='uid' else '') for k in rs[0])
  con.execute(f'CREATE TABLE IF NOT EXISTS {table} ({cols})')
  existing={r[1] for r in con.execute(f'PRAGMA table_info({table})')}
  for col in rs[0].keys()-existing:con.execute(f'ALTER TABLE {table} ADD COLUMN "{col}" TEXT')
  con.execute(f'DELETE FROM {table}')
  con.executemany(f'INSERT INTO {table} ('+','.join(chr(34)+c+chr(34) for c in rs[0])+') VALUES ('+','.join('?'*len(rs[0]))+')',[tuple(r.values()) for r in rs])
 con.execute('CREATE INDEX IF NOT EXISTS deadlines ON watchlist(status, deadline)')
print(collections.Counter(r['status'] for r in audit))
from decisions13 import added13,audit13
from decisions14 import added14
from expansion import added,claims
history13=json.load(open('dataset.json'))['data']+added13+added14+added
with sqlite3.connect('forecast-register.sqlite') as con:
 con.execute('CREATE TABLE IF NOT EXISTS expanded_claims(speaker TEXT,kind TEXT,status TEXT,record TEXT)')
 con.execute('DELETE FROM expanded_claims')
 con.executemany('INSERT INTO expanded_claims VALUES(?,?,?,?)',[(r['name'],r['kind'],r['result'],json.dumps(r)) for r in claims])
 con.execute('CREATE TABLE IF NOT EXISTS targeted_review (uid TEXT PRIMARY KEY,decision TEXT,deadline TEXT,record TEXT)')
 con.executemany('INSERT OR REPLACE INTO targeted_review VALUES(?,?,?,?)',[(r['uid'],r['result'],r['deadline'],json.dumps(r)) for r in audit13])
 con.execute('CREATE TABLE IF NOT EXISTS history (speaker TEXT, made TEXT, outcome_year INTEGER, status TEXT, title TEXT, assessment TEXT, sources TEXT, evidence TEXT)')
 con.execute('DELETE FROM history')
 con.executemany('INSERT INTO history VALUES (?,?,?,?,?,?,?,?)',[(d['name'],d['made'],d['year'],d['result'],d['forecast'],d['assessment'],json.dumps(d['sources']),json.dumps(d['evidence'])) for d in history13])
 assert con.execute("SELECT COUNT(*) FROM history WHERE status IN ('Hit','Miss')").fetchone()[0]==sum(d['result'] in ('Hit','Miss') for d in history13)

export('new-forecasts',latest);export('watchlist',records);export('watchlist-audit',audit)
