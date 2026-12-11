from pathlib import Path
import gzip, hashlib, json
run_id = 'gen_qwen_clause_selective_20261205_a917ce'
drive_root = Path('/content/drive/MyDrive')
assert phase in {'dev_base', 'dev_selective', 'holdout_base', 'holdout_selective'}
input_name = phase.split('_', 1)[0]
input_path = drive_root / (run_id + '_' + input_name + '_inputs.json.gz')
raw_input = gzip.decompress(input_path.read_bytes())
input_sha256 = hashlib.sha256(raw_input).hexdigest()
inputs = json.loads(raw_input)
assert set(inputs['rows']) == {input_name}
inputs['rows'][phase] = inputs['rows'].pop(input_name)
use_parent = phase.endswith('_selective')
known_original_test_sha = '858f2ccd8b5441a6a1cee3d2f6b4359492c97a65083994fb211e6b888b51ec90'
from pathlib import Path
from importlib.metadata import version
from collections import Counter
import gc, gzip, hashlib, json, random, re, shutil, time, unicodedata, zipfile
import torch
from huggingface_hub import model_info
from transformers import AutoTokenizer, AutoModelForCausalLM, AutoModelForSequenceClassification, BitsAndBytesConfig

MODEL = 'Qwen/Qwen2.5-7B-Instruct'
NLI = 'MoritzLaurer/mDeBERTa-v3-base-mnli-xnli'
SEED = 42
assert torch.cuda.is_available() and 'T4' in torch.cuda.get_device_name(0), 'Select a Colab T4 GPU.'
drive_root = Path('/content/drive/MyDrive')
assert drive_root.is_dir(), 'Mount Google Drive before running.'
out = drive_root / 'LegalRAG' / 'generation' / run_id
out.mkdir(parents=True, exist_ok=True)
archive_path = out.parent / (run_id + '_' + phase + '.zip')
selected = {phase: inputs['rows'][phase]}
system = 'Bạn là trợ lý đọc tài liệu pháp luật lao động Việt Nam. Chỉ dùng nội dung các nguồn được đưa ra. Không suy đoán tình trạng hiệu lực. Trả về đúng một đối tượng JSON tiếng Việt với khóa claims là một danh sách. Mỗi phần tử có khóa text là một nhận định ngắn trực tiếp trả lời câu hỏi, source là mã nguồn như S1, document_id là đúng mã văn bản của nguồn đó, quote là một câu ngắn trích nguyên văn từ phần nội dung hỗ trợ toàn bộ nhận định. Mỗi nhận định ghi đúng một mã nguồn S1–S5 và chép document_id từ tiêu đề nguồn đó. Trả lời ngay ý được hỏi, gồm đúng thời hạn, mức tiền hoặc đối tượng nếu câu hỏi yêu cầu. Giữ điều kiện, ngoại lệ và đơn vị quyết định câu trả lời. Bỏ nhận định ngoài phạm vi câu hỏi. Không viết tên điều khoản trong text vì hệ thống sẽ gắn trích dẫn. Tối đa ba nhận định. Nếu nguồn thiếu căn cứ, trả về {"claims":[]} và không suy diễn.'
settings_path = out / f'config_{phase}.json'
def digest(blob):
    return hashlib.sha256(blob).hexdigest()

def write_json(path, data, *, replace=False):
    with path.open('w' if replace else 'x', encoding='utf-8') as stream:
        json.dump(data, stream, ensure_ascii=False, indent=2)
        stream.write('\n')

expected_config = dict(
    run_id=run_id, generator=MODEL, verifier=NLI, device=torch.cuda.get_device_name(0),
    retrieval=inputs['retrieval'], top_k=5, seed=SEED, generator_batch_size=4,
    context_policy='prepend_selective_clause_intro' if use_parent else 'point_only',
    max_new_tokens=512, sampling=False, quantization='bitsandbytes NF4 4-bit double quant; FP16 computation',
    prompt=system, input_sha256=input_sha256, semantic_threshold=0.80, nli_max_length=512,
    packages={name:version(name) for name in ('torch','transformers','accelerate','bitsandbytes','sentencepiece')},
)
if settings_path.exists():
    config = json.loads(settings_path.read_text(encoding='utf-8'))
    assert all(config[key]==value for key,value in expected_config.items()), 'Checkpoint configuration differs.'
else:
    config = dict(expected_config, generator_revision='a09a35458c702b33eeacc393d103063234e8bc28', nli_revision='8adb042d524ecd5c26d3e3ba0e3fbcf7e2d0864c')
    write_json(settings_path,config)

assert config['generator_revision']=='a09a35458c702b33eeacc393d103063234e8bc28' and config['nli_revision']=='8adb042d524ecd5c26d3e3ba0e3fbcf7e2d0864c'
if archive_path.exists():
    raise RuntimeError('The requested phase is already complete.')
assert config['packages'] == {'torch': '2.14.1+cu130', 'transformers': '5.23.0', 'accelerate': '1.16.0', 'bitsandbytes': '0.50.2', 'sentencepiece': '0.2.3'}
if input_name == 'holdout':
    gate = json.loads((out / 'frozen_config.json').read_text(encoding='utf-8'))
    assert gate['run_id'] == run_id
    assert gate['holdout_input_sha256'] == input_sha256
    assert gate['original_test_sha256'] == known_original_test_sha
    assert gate['selector_sha256'] == inputs['retrieval']['holdout']['selector_sha256']
    assert gate['repair_sha256'] == inputs['retrieval']['holdout']['repair_sha256']
    for dev_phase in ('dev_base', 'dev_selective'):
        assert gate['dev'][dev_phase]['config_sha256'] == digest((out / f'config_{dev_phase}.json').read_bytes())
        assert gate['dev'][dev_phase]['metrics_sha256'] == digest((out / f'metrics_{dev_phase}.json').read_bytes())
        with zipfile.ZipFile(out.parent / f'{run_id}_{dev_phase}.zip') as complete:
            assert complete.testzip() is None


def rendered_body(chunk_id):
    point = inputs['chunks'][chunk_id]['content']
    parent = inputs['clause_parents'].get(chunk_id) if use_parent else None
    return f"{parent['content']}\n{point}" if parent else point


def log(message):
    with (out/'run.log').open('a',encoding='utf-8') as stream:
        print(message,file=stream)
    print(message,flush=True)

def read_rows(path, expected):
    if not path.exists():
        return []
    rows = [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line.strip()]
    assert [row['query_id'] for row in rows] == expected[:len(rows)]
    return rows

def append_rows(path, rows):
    with path.open('a',encoding='utf-8') as stream:
        for row in rows:
            print(json.dumps(row,ensure_ascii=False),file=stream)

def messages(row):
    sources = []
    for i, chunk_id in enumerate(row['chunk_ids'], 1):
        c = inputs['chunks'][chunk_id]
        fields = [f"S{i}", f"document_id={c['document_id']}", c['document_name'] or '',
                  c['document_number'] or '', c['article'] or '', c['article_title'] or '']
        if c.get('clause'):
            fields.append(f"Khoản {c['clause']}")
        if c.get('point'):
            fields.append(f"Điểm {c['point']}")
        status = c.get('status', 'unknown')
        if status == 'repealed':
            status = f"hết hiệu lực, chỉ dùng cho trường hợp lịch sử; ngày cuối còn hiệu lực: {c['effective_to']}"
        elif c.get('effective_from'):
            status = f"{status}; bắt đầu có hiệu lực: {c['effective_from']}"
        fields.append(f"Hiệu lực: {status}")
        sources.append(' | '.join(fields) + '\n' + rendered_body(chunk_id))
    context = '\n\n'.join(sources)
    return [{'role':'system','content':system},
            {'role':'user','content':f'Câu hỏi: {row["question"]}\n\nNguồn tham chiếu:\n{context}'}]

def prediction(raw, row):
    raw = raw.strip()
    text = re.sub(r'^\s*```(?:json)?\s*|\s*```\s*$', '', raw, flags=re.I)
    result = dict(row, raw_model_output=raw, claims=[], outcome='invalid_json')
    try:
        value = json.loads(text)
    except json.JSONDecodeError:
        return result
    claims = value.get('claims') if isinstance(value, dict) else None
    if not isinstance(claims, list):
        return result
    result['claims']=claims
    result['outcome']='answered' if claims else 'abstained'
    return result

random.seed(SEED)
torch.manual_seed(SEED)
torch.cuda.manual_seed_all(SEED)
log(f"{run_id} | {config['device']} | {MODEL} {config['generator_revision']} | NF4 4-bit")
remaining = {}
for split, questions in selected.items():
    path = out/f'{split}_predictions.jsonl'
    previous = read_rows(path,[q['query_id'] for q in questions])
    remaining[split] = questions[len(previous):]

if any(remaining.values()):
    if globals().get('generator') is None:
        tokenizer = AutoTokenizer.from_pretrained(MODEL, revision=config['generator_revision'], padding_side='left')
        if tokenizer.pad_token is None:
            tokenizer.pad_token = tokenizer.eos_token
        quantization = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type='nf4',
            bnb_4bit_compute_dtype=torch.float16, bnb_4bit_use_double_quant=True)
        generator = AutoModelForCausalLM.from_pretrained(MODEL, revision=config['generator_revision'],
            quantization_config=quantization, device_map={'':0}, torch_dtype=torch.float16).eval()
        assert generator.is_loaded_in_4bit and generator.device.type=='cuda'
        log('Loaded Qwen in 4-bit on CUDA.')

    def generate_batch(batch):
        prompts=[tokenizer.apply_chat_template(messages(row), tokenize=False, add_generation_prompt=True) for row in batch]
        tokens=tokenizer(prompts, padding=True, return_tensors='pt', add_special_tokens=False).to('cuda')
        assert tokens['input_ids'].shape[1] + config['max_new_tokens'] < generator.config.max_position_embeddings
        with torch.inference_mode():
            generated = generator.generate(**tokens, do_sample=False, max_new_tokens=config['max_new_tokens'],
                                           pad_token_id=tokenizer.pad_token_id)
        continuations = generated[:,tokens['input_ids'].shape[1]:]
        return [prediction(raw,row) for raw,row in zip(tokenizer.batch_decode(continuations,skip_special_tokens=True),batch)]

    for split, pending in remaining.items():
        done = len(inputs['rows'][split])-len(pending)
        batch_size = config['generator_batch_size']
        path = out/f'{split}_predictions.jsonl'
        log(f'{split} generation {done}/{len(inputs["rows"][split])}')
        while pending:
            oom = False
            try:
                batch_results = generate_batch(pending[:batch_size])
            except torch.cuda.OutOfMemoryError:
                if batch_size==1:
                    raise
                oom = True
            if oom:
                batch_size //= 2
                gc.collect()
                torch.cuda.empty_cache()
                log(f'CUDA memory recovery, batch size {batch_size}')
                continue
            append_rows(path,batch_results)
            done += len(batch_results)
            pending=pending[len(batch_results):]
            if not pending or done % 20 < batch_size:
                log(f'{split} generation {done}/{len(inputs["rows"][split])}')
    gc.collect()
    torch.cuda.empty_cache()

def normalized(text):
    return ' '.join(unicodedata.normalize('NFC',text).split())

def citation_audit(row):
    result = dict(query_id=row['query_id'], outcome=row['outcome'], claims=[])
    rendered = []
    for c in row['claims']:
        fields = (c.get('text'),c.get('source'),c.get('document_id'),c.get('quote')) if isinstance(c,dict) else (None,)*4
        claim, source, doc, quote = fields
        if not all(isinstance(x,str) and x.strip() for x in fields):
            result['claims'].append(dict(status='invalid_claim',raw=c))
            continue
        source = source.strip()
        match = re.fullmatch(r'S([1-9][0-9]*)',source)
        data = dict(text=claim, source=source, cited_document_id=doc, quote=quote)
        index = int(match.group(1))-1 if match else -1
        if not 0 <= index < len(row['chunk_ids']):
            result['claims'].append(dict(data,status='source_outside_context'))
            continue
        chunk_id = row['chunk_ids'][index]
        ch = inputs['chunks'][chunk_id]
        data.update(chunk_id=chunk_id, actual_document_id=ch['document_id'], document_name=ch['document_name'],
                    document_number=ch['document_number'], article=ch['article'], clause=ch['clause'], point=ch['point'],
                    page_start=ch['page_start'],page_end=ch['page_end'], source_status=ch['status'])
        parent = inputs['clause_parents'].get(chunk_id) if use_parent else None
        quote_origin = None
        quote_location = normalized(quote)
        if doc.strip()!=ch['document_id']:
            data['status']='wrong_document'
        elif len(quote_location.split()) < 6 or quote_location not in normalized(rendered_body(chunk_id)):
            data['status']='quote_unverified'
        else:
            data['status']='awaiting_nli'
            if quote_location in normalized(ch['content']):
                quote_origin = 'point_or_original_chunk'
            elif quote_location in normalized(parent['content']):
                quote_origin = 'clause_intro'
            else:
                quote_origin = 'clause_intro_and_point'
        data['quote_origin'] = quote_origin
        if parent:
            data['clause_intro_reasons'] = parent['reasons']
            data['clause_intro_chunk_id'] = parent['chunk_id']
            data['clause_intro_page_start'] = parent['page_start']
            data['clause_intro_page_end'] = parent['page_end']
        result['claims'].append(data)
    return result

log('Starting citation and evidence checks.')
nli_tokenizer = AutoTokenizer.from_pretrained(NLI,revision=config['nli_revision'])
nli = AutoModelForSequenceClassification.from_pretrained(NLI,revision=config['nli_revision']).to('cuda').eval()
labels={int(i):name.lower() for i,name in nli.config.id2label.items()}
assert set(labels.values())=={'entailment','neutral','contradiction'}, labels

def annotated_answer(audit):
    kept=[]
    for c in audit['claims']:
        if c['status']!='automated_support':
            continue
        ref=[c['document_name'] or c['actual_document_id'], c['article']]
        if c['clause']:
            ref.append(f"Khoản {c['clause']}")
        if c['point'] and c.get('quote_origin')!='clause_intro':
            ref.append(f"Điểm {c['point']}")
        if c.get('source_status') == 'repealed':
            ref.append('văn bản đã hết hiệu lực; chỉ là căn cứ lịch sử')
        kept.append(c['text'].rstrip('.') + ' [' + ', '.join(x for x in ref if x) + '].')
    if not kept:
        return 'Chưa đủ căn cứ trong các đoạn được truy xuất để trả lời.'
    return '\n'.join(kept) + '\nCần đối chiếu thời điểm áp dụng nếu dùng kết quả để xử lý một vụ việc cụ thể.'

metrics = {'run_id':run_id,'splits':{},'support_method':{
 'correct_document':'source is in retrieved top 5 and cited document_id equals its canonical document_id',
 'quote':'NFC and whitespace-normalized literal match in source content, at least 6 words',
 'support':'multilingual NLI on quote as premise and claim as hypothesis; confidence >= 0.80 for top entailment or contradiction label',
 'scope':'automatic screening with human review needed for legal conclusions; invalid and abstained answers counted separately',
}}
for split,qs in selected.items():
    predictions = read_rows(out/f'{split}_predictions.jsonl',[q['query_id'] for q in qs])
    assert len(predictions)==len(qs)
    audit=[citation_audit(row) for row in predictions]
    pending=[claim for row in audit for claim in row['claims'] if claim['status']=='awaiting_nli']
    for i in range(0,len(pending),16):
        batch = pending[i:i+16]
        tokens = nli_tokenizer([row['quote'] for row in batch],[row['text'] for row in batch],
            padding=True,truncation='only_first',max_length=config['nli_max_length'],return_tensors='pt').to('cuda')
        with torch.inference_mode():
            prob = nli(**tokens).logits.float().softmax(-1).cpu().tolist()
        for claim, scores in zip(batch,prob):
            claim['nli']={labels[key]:score for key,score in enumerate(scores)}
            best=max(claim['nli'],key=claim['nli'].get)
            high=claim['nli'][best]>=config['semantic_threshold']
            if high and best=='entailment':
                claim['status']='automated_support'
            elif high and best=='contradiction':
                claim['status']='automated_contradiction'
            else:
                claim['status']='needs_review'
    counts = Counter(c['status'] for a in audit for c in a['claims'])
    outcomes=Counter(a['outcome'] for a in audit)
    refs=sum(counts.values())-counts['invalid_claim']
    correct=refs-counts['source_outside_context']-counts['wrong_document']
    verified_quotes=correct-counts['quote_unverified']
    for row in audit:
        row['screened_answer']=annotated_answer(row)
    passed=sum(any(c['status']=='automated_support' for c in a['claims']) for a in audit)
    metrics['splits'][split]=dict(queries=len(qs),output_counts=outcomes,claim_status=counts,
        claim_count=sum(counts.values()),citations_with_doc_id=refs,correct_document=correct,
        verified_quotes=verified_quotes,with_supported_claim=passed,
        queries_with_supported_repealed_source=sum(
            any(c['status']=='automated_support' and c.get('source_status')=='repealed'
                for c in row['claims']) for row in audit),
        supported_claims_using_clause_intro=sum(
            c['status']=='automated_support' and c.get('quote_origin') in {'clause_intro','clause_intro_and_point'}
            for row in audit for c in row['claims']))
    audit_path=out/f'{split}_citation_audit.jsonl'
    if audit_path.exists():
        previous=read_rows(audit_path,[q['query_id'] for q in qs])
        assert len(previous)==len(qs), 'Incomplete existing audit artifact.'
    else:
        append_rows(audit_path,audit)
    log(f'{split} audited {len(qs)}: {dict(counts)}')
write_json(out/f'metrics_{phase}.json',metrics,replace=True)
del nli,nli_tokenizer
gc.collect()
torch.cuda.empty_cache()
assert not archive_path.exists()
local_archive=Path('/content')/(run_id+'_'+phase+'.zip')
with zipfile.ZipFile(local_archive,'w',zipfile.ZIP_DEFLATED) as bundle:
    members=[f'config_{phase}.json','run.log',f'{phase}_predictions.jsonl',f'{phase}_citation_audit.jsonl',f'metrics_{phase}.json']
    if input_name == 'holdout':
        members.append('frozen_config.json')
    for member in members:
        bundle.write(out/member,arcname=member)
with local_archive.open('rb') as src, archive_path.open('xb') as dst:
    shutil.copyfileobj(src,dst)
with zipfile.ZipFile(archive_path) as check:
    assert check.testzip() is None
log(f'COMPLETE {phase} {archive_path.name} {digest(archive_path.read_bytes())} {archive_path.stat().st_size}')
