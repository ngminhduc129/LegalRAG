from pathlib import Path
from collections import Counter
import hashlib,json,re,unicodedata
w=Path(__file__).resolve().parent
corpus=Path('data/chunks/docx_legal_v1')
meta=json.loads((corpus/'run_manifest.json').read_text(encoding='utf-8'))
records=list(map(json.loads,(corpus/'all_legal_aware.jsonl').read_text(encoding='utf-8').splitlines()))
ids={r['chunk_id']:r for r in records}
res=Counter();examples={}; special=[]; kinds=Counter()
def norm(s): return ' '.join(unicodedata.normalize('NFC',s).replace('\xad','').split())
def flag(k,id):
    res[k]+=1
    if k not in examples:examples[k]=id
parts={}
for doc,d in meta['documents'].items():
    for i,part in enumerate(d['parts'],1):
        path=Path('data/raw/docx')/part['file']
        assert hashlib.sha256(path.read_bytes()).hexdigest()==part['sha256']
        cache=Path('output/docx_layout_migration_20261207')/(part['sha256']+'.json')
        records_p=json.loads(cache.read_text(encoding='utf-8-sig'))['paragraphs']
        parts[(doc,i)]={x['paragraph']:x for x in records_p}
        res['word_paragraphs']+=len(records_p)
for r in records:
    cid=r['chunk_id']; a=r.get('word_start');b=r.get('word_end')
    if not r['content'].strip():flag('empty',cid)
    if not a or not b:flag('missing_anchor',cid);continue
    if r.get('parent_id'):
        par=ids.get(r['parent_id'])
        if not par:flag('dangling_parent',cid)
        elif par['document_id']!=r['document_id'] or (par.get('article') and r.get('article') and par['article']!=r['article']):flag('cross_article_parent',cid)
    if a['part']!=b['part']:flag('cross_part',cid);continue
    source=parts[(r['document_id'],a['part'])]
    if a['paragraph'] not in source or b['paragraph'] not in source:flag('missing_paragraph',cid);continue
    segment=[source[n] for n in range(a['paragraph'],b['paragraph']+1) if n in source]
    text=norm(' '.join(x['text'] for x in segment))
    if norm(r['content']) in text:res['literal_match']+=1
    else:flag('unconfirmed_text',cid)
    if cid=='nd_10_2024_điều_21_4_a_point':
        special=[{k:x.get(k) for k in ('paragraph','text','list_label')} for x in source.values() if a['paragraph']-2<=x['paragraph']<=a['paragraph']]
    if r['chunk_type'] in ('clause','clause_intro','point') and a['paragraph']==b['paragraph']:
        raw=norm((segment[0].get('list_label') or '')+' '+segment[0]['text'])
        m=re.match(r'^([0-9]+)[.)]\s+' if r['chunk_type']!='point' else r'^([a-zđ])[)]\s+',raw,re.I)
        if m:
            kinds['checkable']+=1
            if m[1]!=str(r['point'] if r['chunk_type']=='point' else r['clause']):flag('label_disagreement',cid)
res['duplicate_id']=len(records)-len(ids)
(w/'docx_check.json').write_text(json.dumps(dict(counts=res,examples=examples,label_checks=kinds,article21=special),ensure_ascii=False,indent=2),encoding='utf-8')
print(res,kinds)
coverage={k:set() for k in parts}
for r in records:
    a,b=r['word_start'],r['word_end']
    if not a or not b:continue
    for i in range(a['part'],b['part']+1):
        k=(r['document_id'],i)
        coverage[k].update(n for n in parts[k] if (i!=a['part'] or n>=a['paragraph']) and (i!=b['part'] or n<=b['paragraph']))
missing=[(k,n,s['text'][:130]) for k,paragraphs in parts.items() for n,s in paragraphs.items() if n not in coverage[k] and norm(s['text'])]
bykind=Counter()
for _,_,text in missing:
    category='heading' if re.match(r'^(Chương|Mục|Điều|Tiểu mục|Phần|Phụ lục)\s+',norm(text),re.I) else 'other'
    bykind[category]+=1
for metric,value in [('nonempty_source_outside_chunk_span',len(missing)),('outside_heading',bykind['heading']),('outside_other',bykind['other'])]:res[metric]=value
out=dict(counts=res,examples=examples,label_checks=kinds,article21=special,outside_span_examples=missing[:15])
(w/'docx_check.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8')
