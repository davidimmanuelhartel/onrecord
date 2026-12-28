from population import rows
audit14=rows('source-review')
assert len({r['uid'] for r in audit14})==460
r,=[r for r in audit14 if r['decision']=='Miss']
assert r['case']=='506' and r['quote_hash'].startswith('3b211a')
added14=[dict(id='G',name=r['speaker'],made='2023-11',year=2024,result='Miss',category='Markets',forecast='OpenAI’s proposed secondary share sale at an $86B valuation led by Thrive was unlikely to close.',assessment=r['note'],sources=[r['original_link'],r['source'],r['receipt']],evidence=r['evidence'].split(' | '),candidate=r['uid'],locator='2023-11-20 · paragraph 4 via PunditClaims · '+r['excerpt'],batch='Original source review')]
