from math import comb
def additional_report():
    check=read(w/'docx_check.json'); d=Counter(check['counts'])
    P('## Đối chiếu trực tiếp với nguồn Word')
    P(f"Đã xác minh SHA-256 của từng tệp DOCX so với manifest, sau đó đối chiếu nội dung và vị trí đoạn trong bản trích xuất Word. Trong {len(corpus)} chunk có {d['empty']} chunk rỗng, {d['duplicate_id']} ID trùng, {d['missing_anchor']} thiếu mốc Word và {d['missing_paragraph']} có mốc không tìm thấy. {d['literal_match']} chunk khớp chuỗi nguyên văn trong phạm vi đoạn sau chuẩn hóa NFC, khoảng trắng và soft hyphen; {d['unconfirmed_text']} cần đối chiếu chi tiết, {d['cross_part']} trải qua hai phần tệp. Với {check['label_checks']['checkable']} nhãn Khoản hoặc Điểm có thể đọc độc lập ở đầu một đoạn, {d['label_disagreement']} nhãn khác metadata. Phép đối chiếu này không bao phủ mọi nhãn ngầm và không chứng minh mọi đoạn nguồn đều đã được chunk.")
    P(f"Trong {d['word_paragraphs']} đoạn lưu trong bản trích Word, {d['nonempty_source_outside_chunk_span']} đoạn có chữ nằm ngoài mọi khoảng paragraph_start–paragraph_end. Trong số đó {d['outside_heading']} bắt đầu bằng nhãn Chương/Mục/Điều/Phần/Phụ lục, {d['outside_other']} có dạng khác, gồm cả tên chương. Đây là danh sách cần phân loại để kết luận đoạn nào bị mất khi làm sạch. "+link(w/'docx_check.json'))
    P(f"Có {d['dangling_parent']} ID cha trỏ tới chunk không tồn tại và {d['cross_article_parent']} liên kết sang văn bản hoặc Điều khác. Ví dụ: `{check['examples']['cross_article_parent']}`. Chế độ point_only trong lần đánh giá không nối nội dung từ parent_id. "+link(w/'docx_check.json'))
    P("Điều 21 Nghị định 10: đoạn Word 261 mở Khoản 4, đoạn 262 mở Điểm a. ID hiện tại là `nd_10_2024_điều_21_4_a_point`; bản OCR lịch sử gắn cùng nội dung vào Khoản 3. "+link(root/'output/diagnostics/word_all_fde36ea8e2/chunks.jsonl'))
    if retr:
        P('## Kiểm tra tokenizer và so sánh ghép cặp trên dev')
        table(['Tokenizer','p50 token','p95 token','Dài nhất','Vượt giới hạn đầu vào'],[[k]+[f'{v:g}' for v in s['lengths']]+[s['over']] for k,s in retr['stats'].items()])
        P(f"BM25 dùng {retr['tokenizer'][0]} {retr['tokenizer'][1]}, NFC, k1=1,5 và b=0,75. RRF dùng hằng số 60 và tối đa 50 ứng viên từ mỗi nhánh. BGE-M3 mã hóa câu hỏi trên {retr['gpu']}. "+link(w/'retrieval.json'))
        def hit(q,rank): return any((elig[i]['document_id'],str(elig[i]['article']).removeprefix('Điều ')) in {(r['document_id'],str(r['article']).removeprefix('Điều ')) for r in q['relevant']} for i in rank[:5])
        from itertools import combinations
        pairs=[]
        for a,b in combinations(methods,2):
            flags=[(hit(q,i),hit(q,j)) for q,i,j in zip(dev,methods[a],methods[b],strict=True)]
            u,v=flags.count((True,False)),flags.count((False,True));n=u+v
            prob=min(1,2*sum(comb(n,i) for i in range(min(u,v)+1))/2**n)
            pairs.append([a,b,u,v,f'{prob:.5g}'])
        table(['A','B','Chỉ A hit@5','Chỉ B hit@5','McNemar chính xác, p'],pairs)
        P('Các p-value là so sánh mô tả từng cặp, chưa hiệu chỉnh đa kiểm định.')
        qq=[q for q in rows(root/'data/qa/gold_retrieval.jsonl') if q['split']=='test']
        assert [q['id'] for q in dev+qq]==retr['ids']
        P('## Test gốc và generation trên cấu hình khóa')
        table(header,[['BGE-M3, test']+rank_metrics(qq,retr['rankings']['bge'][len(dev):])])
        mentions=sum(bool(re.search(r"Điều\s*\d+",q["question"],re.I)) for q in qq)
        P(f"Trong test, {mentions}/{len(qq)} câu nhắc số Điều ngay trong câu hỏi (cùng biểu thức nhận dạng của loader QA). Dev viết lại và test không trùng ID hay nguyên văn câu hỏi sau chuẩn hóa chữ thường và khoảng trắng. Gold được dùng để chấm sau retrieval.")
    for split in ('dev','test'):
        dir=w/split
        if not (dir/f'metrics_{split}.json').exists(): continue
        pred=rows(dir/f'{split}_predictions.jsonl'); aud=rows(dir/f'{split}_citation_audit.jsonl')
        m=read(dir/f'metrics_{split}.json')['splits'][split]; cfg=read(dir/f'config_{split}.json')
        exp=read(w/'lock.json')['generation']
        for k in ('prompt','generator_revision','nli_revision','semantic_threshold','max_new_tokens','seed','context_policy','top_k'): assert cfg[k]==exp[k]
        n=len(pred);assert [q['query_id'] for q in pred]==[q['query_id'] for q in aud] and n==m['queries']==len(set(q['query_id'] for q in pred))==(95 if split=='dev' else 300)
        counts=Counter(r['outcome'] for r in pred);assert sum(counts.values())==n
        P(f'### {split} · Qwen và kiểm tra trích dẫn')
        table(['Chỉ số theo câu','Số câu, tỷ lệ và IC 95%'],[[label,rate(counts[k],n)] for label,k in [('Tràn ngữ cảnh','context_overflow'),('JSON lỗi','invalid_json'),('Qwen từ chối','abstained'),('Qwen có câu trả lời','answered')]]+[['Còn ít nhất một nhận định có căn cứ',rate(m['with_supported_claim'],n)],['Có nhận định giữ lại dẫn nguồn hết hiệu lực',rate(m['queries_with_supported_repealed_source'],n)],['Đầu ra có cảnh báo hết hiệu lực',rate(sum('văn bản đã hết hiệu lực' in r['screened_answer'] for r in aud),n)]])
        table(['Tập','Đúng mã văn bản','Khớp quote','NLI hỗ trợ','NLI mâu thuẫn','NLI chưa kết luận'],[[split]+claims_table(m)])
        timing=read(dir/f'timing_{split}.json')
        P(f"T4: {timing['seconds']:.1f} giây cho cả split, gồm nạp model, sinh và NLI; bình quân phân bổ {timing['seconds']/n:.2f} giây/câu. VRAM đỉnh do PyTorch cấp phát {timing['peak_allocated_bytes']/2**30:.2f} GiB. "+link(dir/f'{split}_predictions.jsonl')+' · '+link(dir/f'{split}_citation_audit.jsonl')+' · '+link(dir/f'timing_{split}.json'))
additional_report()


P('## Hai rủi ro khi dùng câu trả lời')
overflow=[r for r in pred if r['outcome']=='context_overflow']
longest=Counter(max(r['chunk_ids'],key=lambda cid:len(elig[cid]['content'])) for r in overflow)
for cid,count in longest.most_common():
    P(f"Trong {count}/{len(overflow)} câu tràn, chunk dài nhất trong top 5 là `{cid}`, có {len(elig[cid]['content'])} ký tự. Các câu: "+', '.join(r['query_id'] for r in overflow if max(r['chunk_ids'],key=lambda id:len(elig[id]['content']))==cid)+'. Embedding đã tách passage, nhưng lúc dựng prompt pipeline lấy lại toàn văn chunk. '+link(rr/'scope_predictions.jsonl'))
status=Counter(c['status'] for c in elig.values())
P('Phân bố trạng thái hiệu lực của chunk đủ điều kiện: '+', '.join(f'{k} {v}/{len(elig)}' for k,v in status.items())+'. Khi nguồn mang nhãn unknown, hệ thống không thể suy ra văn bản còn hiệu lực. Số cảnh báo bằng 0 trên tập này chưa đo được khả năng phát hiện văn bản thật sự hết hiệu lực.')
if retr:
    P('## Khi retrieval đúng, bao nhiêu câu còn căn cứ đúng Điều?')
    P('Bảng này đối chiếu thêm nguồn NLI đã giữ với các Điều trong gold. Với câu nhiều nguồn đúng, chỉ cần một Điều trùng để tính hit. Cột cuối dùng mẫu số là số câu đã hit@5.')
    funnel=[]
    for split,qs,ranking in [('dev',dev,retr['rankings']['bge'][:len(dev)]),('test',[q for q in rows(root/'data/qa/gold_retrieval.jsonl') if q['split']=='test'],retr['rankings']['bge'][len(dev):])]:
        path=w/split/f'{split}_citation_audit.jsonl'
        if not path.exists():continue
        audits=rows(path)
        counts=Counter();example=None
        for q,rank,a in zip(qs,ranking,audits,strict=True):
            assert q['id']==a['query_id']
            expected={(s['document_id'],str(s['article']).removeprefix('Điều ')) for s in q['relevant']}
            hit=any((elig[i]['document_id'],str(elig[i]['article']).removeprefix('Điều ')) in expected for i in rank[:5])
            supported=[v for v in a['claims'] if v['status']=='automated_support']
            gold=any((v['actual_document_id'],str(v['article']).removeprefix('Điều ')) in expected for v in supported)
            counts.update({'hit':int(hit),'supported':bool(supported),'gold':int(gold),'matching_count':sum((v['actual_document_id'],str(v['article']).removeprefix('Điều ')) in expected for v in supported)})
            assert not gold or hit
            if hit and not supported and example is None: example=a['query_id']
        n=len(qs)
        funnel.append([split,rate(counts['hit'],n),rate(counts['supported'],n),rate(counts['gold'],n),rate(counts['gold'],counts['hit'])])
        if example:P(f"Ví dụ {split}: `{example}` có đúng văn bản và Điều trong top 5 nhưng không còn nhận định qua kiểm tra. "+link(path))
    if funnel:table(['Tập','Hit@5','Còn claim hỗ trợ','Còn claim hỗ trợ từ Điều gold','Trong các câu hit@5'],funnel)
hist=root/'output/generation/gen_qwen_prompt_20261204_065106_6573b0/test/config.json'
P('Test gốc từng được dùng ở lượt chạy lịch sử với index khác. “Test chính thức” trong báo cáo chỉ lượt chạy duy nhất của cấu hình DOCX đã khóa; lịch sử dự án đã có tiếp xúc với tập này. '+link(hist))
labor_questions=[q for q in read(bench/'questions.json') if q['group']=='labor']
P('Trong bộ 50+50, 50 câu lao động có gold thuộc '+str(len({q['document_id'] for q in labor_questions}))+' văn bản. Điểm tách phạm vi của bộ này phụ thuộc vào cách đặt câu hỏi. '+link(bench/'questions.json'))
P('## Cấu hình và dấu vết tái lập')
lock=read(w/'lock.json'); cfg=lock['generation']
table(['Thành phần','Giá trị đã kiểm tra'],[
    ['Git trước lượt chạy',lock['git']],
    ['Corpus DOCX · SHA-256',lock['files']['corpus.jsonl']],
    ['Dev viết lại · SHA-256',lock['files']['dev.jsonl']],
    ['Tệp gold gốc chứa split=test · SHA-256',lock['files']['qa.jsonl']],
    ['Index MiniLM / BGE-M3 · SHA-256',lock['files']['mini.pkl']+' / '+lock['files']['bge.pkl']],
    ['Revision MiniLM / BGE-M3',E['models']['minilm']['revision']+' / '+E['models']['bge_m3']['revision']],
    ['Revision Qwen / NLI',cfg['generator_revision']+' / '+cfg['nli_revision']],
    ['Prompt · SHA-256',lock['prompt_sha256']],
    ['Generation','NF4 double quant, FP16, greedy, seed 42, batch 4, tối đa 512 token sinh'],
    ['Ngữ cảnh','Top 5 theo điểm dense, point_only; input + 512 < 32.768 token'],
    ['Kiểm tra','Đúng source và document_id; quote ≥6 từ; NLI max_length 512, ngưỡng 0,80']])
P('Các lượt đo mô hình mới dùng GPU Tesla T4 trên Colab. Tệp DOCX gốc, bản trích Word, checksum và các kết quả tải về được đối chiếu trong workspace. Các liên kết artifact tương đối mở từ bản sao dự án có thư mục output của lượt chạy.')
if (w/'verified.json').is_file():
    v=read(w/'verified.json')
    P('Đã đối soát ID và top 5 từng câu giữa retrieval, dự đoán thô và audit; kiểm tra CRC và SHA-256 của hai gói ZIP. '+link(w/'verified.json')+' · '+link(w/'dev.zip')+' · '+link(w/'test.zip'))
if retr:
    P('## Độ phủ các Điều cần tìm')
    P('Với câu hỏi có nhiều căn cứ, Hit@5 chỉ yêu cầu một căn cứ xuất hiện. Bảng dưới đếm thêm số câu có đủ mọi cặp (văn bản, Điều) trong top 5 của BGE-M3. Mỗi cặp trùng trong cùng câu được đếm một lần.')
    coverage=[]
    universe={(c['document_id'],str(c['article']).removeprefix('Điều ')) for c in elig.values()}
    for split,qs,ranks in [('Dev viết lại',dev,retr['rankings']['bge'][:len(dev)]),('Test gốc',[q for q in rows(root/'data/qa/gold_retrieval.jsonl') if q['split']=='test'],retr['rankings']['bge'][len(dev):])]:
        multi=complete=total=found=available=0
        for q,rank in zip(qs,ranks,strict=True):
            gold={(r['document_id'],str(r['article']).removeprefix('Điều ')) for r in q['relevant']}
            top={(elig[cid]['document_id'],str(elig[cid]['article']).removeprefix('Điều ')) for cid in rank[:5]}
            total+=len(gold);found+=len(gold&top);available+=len(gold&universe)
            multi+=len(gold)>1;complete+=gold<=top
        coverage.append([split,multi,f'{available}/{total}',f'{found}/{total}',rate(complete,len(qs))])
    table(['Tập','Câu nhiều cặp đúng','Cặp có trong corpus','Cặp xuất hiện @5','Câu đủ mọi cặp @5'],coverage)
    missing_refs=[]
    for q in rows(root/'data/qa/gold_retrieval.jsonl'):
        if q['split']!='test':continue
        for g in q['relevant']:
            if (g['document_id'],str(g['article']).removeprefix('Điều ')) not in universe:
                missing_refs.append(f"{q['id']} → {g['document_id']}, Điều {g['article']}")
    if missing_refs:P('Căn cứ gold chưa có chunk đủ điều kiện trong index: '+'; '.join(missing_refs)+'. Câu hỏi vẫn nằm trong mẫu số cố định của test.')
import ast
history_path=w/'colab_history.jsonl'
events=rows(history_path)
log=''.join(o.get('text','') for e in events for o in e.get('outputs',[]) if isinstance(o.get('text'),str))
result=re.search(r"test audited (\d+): (\{[^\n]+\})",log)
archive=re.search(r"COMPLETE test ([\w.]+) ([a-f0-9]{64}) (\d+)",log)
assert result and archive and int(result[1])==300 and 'test generation 300/300' in log
stats=Counter(ast.literal_eval(result[2]));total=sum(stats.values())
document_ok=total-sum(stats[k] for k in ('wrong_document','invalid_claim','source_outside_context'))
literal=document_ok-stats['quote_unverified']
n_over=len(set(re.findall(r'Context overflow: (\S+)',log.split('COMPLETE dev')[-1])))
P('## Test chính thức · Kết quả khôi phục từ log T4')
P(f"Qwen đã xử lý đủ {result[1]}/300 câu và NLI đã kiểm tra {total} phần tử nhận định. Log ghi {n_over} câu tràn ngữ cảnh. Các tỷ lệ bên dưới dùng mẫu số {total}, kể cả phần tử sai cấu trúc. "+link(history_path))
table(['Kiểm tra trên test','Số nhận định','Tỷ lệ'],[[k,f'{v}/{total}',f'{100*v/total:.1f}%'] for k,v in [('Đúng mã văn bản của nguồn trong top 5',document_ok),('Quote khớp nguyên văn',literal),('NLI hỗ trợ',stats['automated_support']),('NLI chưa kết luận',stats['needs_review']),('NLI mâu thuẫn',stats['automated_contradiction'])]])
P('Lỗi trước NLI: '+', '.join(f"{label} {stats[k]}" for k,label in [('invalid_claim','sai cấu trúc nhận định'),('source_outside_context','mã nguồn ngoài top 5'),('wrong_document','sai mã văn bản'),('quote_unverified','quote không khớp')])+'.')
P(f"Colab ghi đã tạo `{archive[1]}` ({archive[3]} byte; SHA-256 phía T4 `{archive[2]}`). Phiên T4 đã kết thúc trước khi tải ZIP test về máy. Chỉ các số liệu xuất hiện trong lịch sử CLI được báo cáo. Tỷ lệ từ chối, JSON lỗi, số câu còn căn cứ, mức hỗ trợ đúng Điều theo câu, thời gian và VRAM của test: TBD. Hai bộ đếm theo nhận định và theo câu dùng mẫu số khác nhau.")
