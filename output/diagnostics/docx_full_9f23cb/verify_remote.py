from pathlib import Path
import hashlib,json,zipfile
from collections import Counter
root=Path('/content/audit_data')
lock=json.loads((root/'lock.json').read_text())
retr=json.loads((root/'retrieval.json').read_text())
checks={}
for split,n,start in [('dev',95,0),('test',300,95)]:
    archive=Path('/content')/(lock['run']+'_'+split+'.zip')
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        pred=list(map(json.loads,z.read(split+'_predictions.jsonl').splitlines()))
        audit=list(map(json.loads,z.read(split+'_citation_audit.jsonl').splitlines()))
        m=json.loads(z.read('metrics_'+split+'.json'))['splits'][split]
        c=json.loads(z.read('config_'+split+'.json'))
        assert c['input_sha256']==hashlib.sha256((root/(split+'_inputs.json')).read_bytes()).hexdigest()
        assert len(pred)==len(audit)==m['queries']==n
        assert [r['query_id'] for r in pred]==[r['query_id'] for r in audit]==retr['ids'][start:start+n]
        assert [r['chunk_ids'] for r in pred]==[r[:5] for r in retr['rankings']['bge'][start:start+n]]
        assert dict(Counter(r['outcome'] for r in pred))==m['output_counts']
        assert sum(len(r['claims']) for r in audit)==m['claim_count']
        assert all(not any(x in r for x in ('relevant','reference_answer','gold_article')) for r in pred)
        for r,a in zip(pred,audit):
            for claim in a['claims']:
                if claim['status']=='automated_support':
                    assert claim['nli']['entailment']>=c['semantic_threshold']
                    source=int(claim['source'][1:])-1
                    assert claim['chunk_id']==r['chunk_ids'][source] and claim['cited_document_id']==claim['actual_document_id']
        checks[split]=dict(zip_sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),rows=n)
checks['retrieval_sha256']=hashlib.sha256((root/'retrieval.json').read_bytes()).hexdigest()
print(json.dumps(checks))
(root/'verified.json').write_text(json.dumps(checks,indent=2))
