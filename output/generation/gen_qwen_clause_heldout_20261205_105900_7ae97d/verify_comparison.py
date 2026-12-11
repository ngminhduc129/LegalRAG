
from pathlib import Path
from collections import Counter
from zipfile import ZipFile
import gzip, hashlib, json, sys, re

phase,archive_sha,bytes_expected=sys.argv[1:]
run=Path('output/generation/gen_qwen_clause_heldout_20261205_105900_7ae97d')
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rows=lambda p:[json.loads(l) for l in p.read_text(encoding='utf-8').splitlines()]
plan=read(run/'study_plan.json')
base=run.parent/plan['baseline_run_id']/'dev'
arc=run/f'{plan["run_id"]}_{phase}.zip'
assert sha(arc)==archive_sha and arc.stat().st_size==int(bytes_expected)
expected={f'config_{phase}.json','run.log',f'metrics_{phase}.json',f'{phase}_predictions.jsonl',f'{phase}_citation_audit.jsonl'}
if phase!='dev':
    expected.add('frozen_config.json')
dst=run/phase
dst.mkdir(exist_ok=True)
with ZipFile(arc) as z:
 assert set(z.namelist())==expected and len(z.namelist())==len(expected) and z.testzip() is None
 for name in z.namelist():
    target=dst/name
    blob=z.read(name)
    if target.exists():
       assert target.read_bytes()==blob
    else:
       with target.open('xb') as f: f.write(blob)
control='dev' if phase=='dev' else 'holdout_base'
key='dev' if phase=='dev' else 'holdout'
raw=gzip.decompress((run/f'{plan["run_id"]}_{key}_inputs.json.gz').read_bytes())
inputs=json.loads(raw)
target_config=read(dst/f'config_{phase}.json')
assert target_config['input_sha256']==hashlib.sha256(raw).hexdigest()
if phase=='dev':
 old_config=read(base/'config.json')
 assert old_config['retrieval']['dev']==target_config['retrieval']['dev']
 assert target_config['retrieval']=={'dev':old_config['retrieval']['dev']}
 omit={'run_id','retrieval','input_sha256','context_policy'}
else:
 assert (dst/'frozen_config.json').read_bytes()==(run/'frozen_config.json').read_bytes()
 assert read(dst/'frozen_config.json')['holdout_input_sha256']==target_config['input_sha256']
 if phase=='holdout_base':
    print('Baseline validation passed',dst)
    raise SystemExit
 base=run/control
 old_config=read(base/f'config_{control}.json')
 omit={'context_policy'}
assert {k:v for k,v in old_config.items() if k not in omit}=={k:v for k,v in target_config.items() if k not in omit}
assert sha(Path('data/qa/gold_retrieval.jsonl'))==plan['original_test_sha256']
def support(row):
 return any(c['status']=='automated_support' for c in row['claims'])
def aggregate(p,a):
    outcomes=Counter(x['outcome'] for x in p)
    counts=Counter(c['status'] for x in a for c in x['claims'])
    claims=[c for x in a for c in x['claims']]
    return {'questions':len(p),'outcomes':dict(outcomes),'parsed_claims':len(claims),
            'claims_with_automated_support':counts['automated_support'],'claims_need_review':counts['needs_review'],
            'claim_status':dict(counts),'questions_with_automated_support':sum(map(support,a)),
            'claims_with_verified_quote':sum(c['status'] in {'automated_support','automated_contradiction','needs_review'} for c in claims),
            'verified_quotes_using_clause_intro':sum(c['status'] in {'automated_support','automated_contradiction','needs_review'} and c.get('quote_origin') in {'clause_intro','clause_intro_and_point'} for c in claims),
            'automatically_supported_claims_using_clause_intro':sum(c['status']=='automated_support' and c.get('quote_origin') in {'clause_intro','clause_intro_and_point'} for c in claims)}
p1,p2=rows(base/f'{control}_predictions.jsonl'),rows(dst/f'{phase}_predictions.jsonl')
a1,a2=rows(base/f'{control}_citation_audit.jsonl'),rows(dst/f'{phase}_citation_audit.jsonl')
total=inputs['rows'][key]
assert len(p1)==len(p2)==len(a1)==len(a2)==len(total)
for earlier,later,ea,la,expected_row in zip(p1,p2,a1,a2,total):
 assert all(earlier[k]==later[k]==v for k,v in expected_row.items())
 assert ea['query_id']==la['query_id']==expected_row['query_id']
ref_qa={} if phase=='dev' else {r['id']:r for r in rows(run/'holdout/questions_locked.jsonl')}
def section(ids):
    indices=[i for i,q in enumerate(total) if q['query_id'] in ids]
    before=[a1[i] for i in indices]; after=[a2[i] for i in indices]
    b=aggregate([p1[i] for i in indices],before); a=aggregate([p2[i] for i in indices],after)
    return {'baseline':b,'parent':a,'gained_support_ids':[y['query_id'] for x,y in zip(before,after) if not support(x) and support(y)],
            'lost_support_ids':[y['query_id'] for x,y in zip(before,after) if support(x) and not support(y)],
            'same_raw_text_count': sum(p1[i]['raw_model_output']==p2[i]['raw_model_output'] for i in indices)}
changed={r['query_id'] for r in total if set(r['chunk_ids'])&inputs['clause_parents'].keys()}
if phase=='dev':
 assert changed==set(plan['dev_affected_query_ids'])
all_ids={q['query_id'] for q in total}
comparison={'split':key,'control':section(all_ids),'expanded_context':section(changed),'identical_context':section(all_ids-changed),
            'archive_sha256':archive_sha,'same_ranking_confirmed':True,'same_prompt_and_model_confirmed':True}
if ref_qa:
 comparison['questions_probing_clause_intro']=section({k for k,v in ref_qa.items() if v['probes_clause_intro']})
 comparison['retrieval']=read(run/'holdout/retrieval_report.json')['summary']
oldm=read(base/f'metrics_{control}.json')['splits'][control]
newm=read(dst/f'metrics_{phase}.json')['splits'][phase]
for calculated,logged in zip([comparison['control']['baseline'],comparison['control']['parent']],[oldm,newm]):
 assert calculated['questions']==logged['queries']
 assert calculated['claim_status']==logged['claim_status']
 assert calculated['questions_with_automated_support']==logged['with_supported_claim']
 assert calculated['claims_with_verified_quote']==logged['verified_quotes']
with (dst/'comparison.json').open('x',encoding='utf-8') as f:
 json.dump(comparison,f,ensure_ascii=False,indent=2)
review=[]
for i,q in enumerate(total):
    if phase=='dev' and q['query_id'] not in {'gold_labor_code_2019_0019','gold_labor_code_2019_0020','gold_labor_code_2019_0037','gold_labor_code_2019_0053','gold_nd_283_2026_0244','gold_nd_283_2026_0247','gold_nd_283_2026_0254','gold_nd_283_2026_0263','gold_tt_11_2020_0346'}:
       continue
    review.append({'query_id':q['query_id'],'question':q['question'],'gold':ref_qa.get(q['query_id']),
                   'sources':{f'S{idx}':{**inputs['chunks'][k],'chunk_id':k,'added_clause_intro':inputs['clause_parents'].get(k)} for idx,k in enumerate(q['chunk_ids'],1)},
                   'baseline_prediction':p1[i],'expanded_prediction':p2[i],'baseline_audit':a1[i],'expanded_audit':a2[i]})
with (dst/'paired_review.json').open('x',encoding='utf-8') as f:
 json.dump(review,f,ensure_ascii=False,indent=2)
for k,v in comparison.items():
 if isinstance(v,dict) and 'baseline' in v:
    a=v['baseline']; b=v['parent']
    print(k,'N',a['questions'],'support_Q',a['questions_with_automated_support'],b['questions_with_automated_support'],
          'support_claims',f"{a['claims_with_automated_support']}/{a['parsed_claims']}",f"{b['claims_with_automated_support']}/{b['parsed_claims']}",
          'JSON',a['outcomes'].get('invalid_json',0),b['outcomes'].get('invalid_json',0),
          'gained_lost',len(v['gained_support_ids']),len(v['lost_support_ids']),
          'parent_supported',b['automatically_supported_claims_using_clause_intro'])
 else:
    print(k,v)

