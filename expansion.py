import json
from pathlib import Path
claims=json.loads(Path('claims16.json').read_text())
speakers={r['id']:r['name'] for r in claims}
assert len(speakers)==8
added=[r for r in claims if r['result'] in ('Hit','Miss')]
assert all(r['kind']=='Forecast' and r['evidence'] and r['year'] for r in added)
assert len({(r['name'],r['forecast']) for r in claims})==len(claims)
