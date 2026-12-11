import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
import {Presentation,PresentationFile} from '@oai/artifact-tool';
const w=path.dirname(fileURLToPath(import.meta.url)),root=process.cwd(),rt=process.env.SLIDE_RUNTIME,skill='C:/Users/minhd/.codex/plugins/cache/openai-primary-runtime/presentations/26.1123.11515/skills/presentations';
const runs=['ocr_structure_1795789930032/metrics.json','ocr_legal_labels_1795795082025/after/metrics.json','ocr_sections_verified_1796039221176/after/metrics.json'];
const ms=await Promise.all(runs.map(async n=>JSON.parse(await fs.readFile(path.join(root,'output',n),'utf8'))));
const fmt=n=>(100*n).toFixed(2)+'%';
const p=Presentation.create({slideSize:{width:1280,height:720}});let s=p.slides.add();
s.background.fill='#F8F7F2';
const navy='#143545',green='#08695D',grey='#465C65';
function txt(name,value,x,y,width,height,size,color=navy,bold=false){const a=s.shapes.add({name,geometry:'textbox',position:{left:x,top:y,width,height},fill:'none',line:{fill:'none',width:0}});a.text=value;a.text.style={typeface:'Arial',fontSize:size,bold,color,verticalAlignment:'middle',insets:{left:0,right:0,top:0,bottom:0}};}
function rect(x,y,width,height,color){s.shapes.add({geometry:'rect',position:{left:x,top:y,width,height},fill:color,line:{fill:'none',width:0}});}
const read=async n=>JSON.parse(await fs.readFile(path.join(root,'output',n,'metrics.json'),'utf8'));
const idx=await read('bm25_format_1795668240982'), ranks=await read('compare_rank_1795668346135'), ch=await read('pdf_chunk_rate_b07e2fbc784c'), audit=await read('word_pdf_1795788194670/audit');
const pdfCount=(await fs.readdir(path.join(root,'data/raw/pdf'))).filter(f=>f.endsWith('.pdf')).length;
const wordCount=(await fs.readdir(path.join(root,'data/raw/docx'))).filter(f=>f.endsWith('.docx')).length;
const slides=[s], cream='#F8F7F2', muted='#AAC6BE';
function page(title,sub){s=p.slides.add();slides.push(s);s.background.fill=cream;txt('title',title,64,48,1156,72,43,navy,true);txt('subtitle',sub,66,125,1148,65,24,grey);rect(66,212,1148,2,'#B5C7C0');}
function notes(body,src=''){s.speakerNotes.text=body+(src?'\n\nSources: '+src:'');}
function row(y,label,body){txt('topic'+y,label,66,y,310,87,27,green,true);txt('body'+y,body,394,y,818,87,26,navy); }
function stat(x,y,v,l,width=350){txt('metric'+x+y,String(v),x,y,width,93,68,green,true);txt('caption'+x+y,l,x,y+97,width,104,25,navy);}
function callout(t){rect(66,590,6,66,green);txt('takeaway',t,87,580,1110,88,25,navy,true);}
const pct=(a,b)=>fmt(a/b),num=n=>n.toLocaleString('en-US');
const json=async f=>JSON.parse(await fs.readFile(path.join(root,f),'utf8'));
const ocr='output/ocr_sections_verified_1796039221176/', rr='output/compare_rank_1795668346135/', csrc='output/pdf_chunk_rate_b07e2fbc784c/metrics.json',osrc='tests/cer/runs/9ac7c409f486487b81e77515d7907110/metrics.json';
const engines=await json(osrc),chars=await json(ocr+'characters.json'),short=await json(ocr+'after/article_clause_point.json'),rc=await json(rr+'config.json');
const full=ms[2].overall,ct=ch.totals;
function narrative(title,subtitle,rows,conclusion,speech,source){page(title,subtitle);rows.forEach(([k,v],i)=>row(226+i*108,k,v));if(conclusion)callout(conclusion);notes(speech,source);}
function grid(headers,rows,widths){
 const values=[headers,...rows].map(r=>r.map(String));
 const table=s.tables.add({rows:values.length,columns:headers.length,left:66,top:235,width:1148,height:Math.min(320,values.length*61),columnWidths:widths,values});
 table.borders.assign({style:'solid',fill:'#BECFC9',width:1});
 values.forEach((r,i)=>r.forEach((v,j)=>{const c=table.getCell(i,j);c.fill=i===0?green:(i%2?'#F0F5F1':'#FFFFFF');c.text.style={typeface:'Arial',fontSize:21,bold:i===0||j===0,color:i===0?'#FFFFFF':navy,verticalAlignment:'middle'};}));
}
function chart(categories,series,max,unit){
 const style={typeface:'Arial',fontSize:17,fill:navy};
 s.charts.add('bar',{position:{left:68,top:229,width:1140,height:335},categories,series:series.map(v=>({...v,values:v.values.map(x=>Number(x.toFixed(8)))})),barOptions:{direction:'column',grouping:'clustered',gapWidth:88},hasLegend:series.length>1,legend:{position:'bottom',textStyle:style},xAxis:{textStyle:style},yAxis:{min:0,max,majorUnit:unit,numberFormatCode:'0%',textStyle:style,majorGridlines:{fill:'#CFDCD6',width:1,style:'solid'}},dataLabels:{showValue:true,position:'outEnd',numberFormatCode:'0.00%',numberFormatSourceLinked:false,textStyle:{...style,bold:true,fontSize:16}}});
}
s.background.fill=navy;
txt('name','LegalRAG   /   Project progress report',66,73,1120,48,27,'#9ED9CA',true);
txt('title','Building a question-answering system\nfor Vietnamese labor law',62,171,1160,189,58,'#FFFFFF',true);
rect(66,421,126,5,'#90D5C3');txt('summary','Document collection, legal structure recovery, passage indexing and retrieval experiments',65,449,1120,104,31,'#E8F4EF');txt('date','30 November 2026',66,627,1100,46,22,'#B9D7D0');
notes('The project follows a legal provision from a source file to the passages returned for a question. I will show where errors enter this chain, which interventions we tested, and exactly what the current evidence supports. The strongest evidence concerns document processing and retrieval consistency. End-to-end answer accuracy remains an open evaluation task.');
narrative('Project status at a glance','How far can a user’s question be traced back to a provision in the source document?',[
['Document collection',pdfCount+' PDFs have corresponding Word sources. Both formats can enter the processing pipeline.'],
['Document processing','Two input routes produce passages organized by legal structure. OCR and chunking have separate DOCX-based evaluations.'],
['Search and answers','BM25 indexes and a controlled format comparison are complete. Dense and hybrid retrieval are implemented. Answer generation and citation assessment remain open.']],null,'The report distinguishes capabilities from measured outcomes. An implemented retriever still needs relevance testing. Likewise, extracting a passage with an article identifier does not establish that the passage supports a legal answer. These boundaries determine which conclusions we can report today.','data/raw; '+runs[2]+'; '+rr+'metrics.json; src/legal_rag/cli/generate.py');
page('The LegalRAG pipeline','PDF and Word sources converge at chunking. At query time, the retriever selects passages for a cited answer.');
{
 const edge='#63857E';
 function box(x,y,w,h,title,status,detail,pending=false){
   rect(x,y,w,h,pending?'#F8ECDE':'#E5F0EB');
   txt('stage '+title,title,x+12,y+8,w-24,37,23,navy,true);
   txt('status '+title,status,x+12,y+48,w-24,27,16,pending?'#854B22':green,true);
   txt('detail '+title,detail,x+12,y+79,w-24,h-85,18,grey);
 }
 function arrow(x,y){s.shapes.add({geometry:'rightArrow',position:{left:x,top:y-8,width:22,height:16},fill:edge,line:{fill:'none',width:0}});}
 box(55,235,220,133,'PDF extraction','IMPLEMENTED','Read embedded text or run OCR on scanned pages.');
 box(55,410,220,133,'DOCX extraction','IMPLEMENTED','Read paragraphs and Word list numbering.');
 rect(275,300,16,3,edge);rect(275,475,16,3,edge);rect(289,300,3,178,edge);arrow(291,388);
 box(313,309,191,155,'Chunking','IMPLEMENTED','Split by legal hierarchy and attach source identifiers.');
 arrow(504,388);
 box(526,309,190,155,'Indexing','IMPLEMENTED','Build BM25 and dense vector indexes.');
 arrow(716,388);
 box(738,309,206,155,'Retrieval','IMPLEMENTED','Rank passages with BM25, dense search or RRF.');
 arrow(944,388);
 box(966,309,257,155,'Answer generation','PENDING','Generate a cited answer from retrieved passages and verify its claims.',true);
 txt('question','User question',760,237,170,32,19,navy,true);
 s.shapes.add({geometry:'downArrow',position:{left:817,top:270,width:16,height:37},fill:edge,line:{fill:'none',width:0}});
 callout('BM25 rankings were compared across input formats. Dense and hybrid relevance testing, answer generation and citation checks remain open.');
 notes('Follow the diagram from left to right. Searchable PDF pages use their embedded text. Scanned pages go through Vietnamese OCR and heading recovery. The Word route reads document paragraphs and list labels directly. Both routes feed legal-aware chunking. At indexing time the passages are made searchable. At query time the user question enters retrieval, which supplies candidate passages. Implemented describes a working component. The same-edition comparison measured BM25 ranking agreement on 60 development questions. Gold-label comparison of the retrieval methods and the end-to-end generation and verification of cited answers remain future work.','src/legal_rag/corpus/ocr.py; src/legal_rag/corpus/word.py; src/legal_rag/cli/index.py; src/legal_rag/retrieval/hybrid.py; src/legal_rag/cli/generate.py; output/compare_rank_1795668346135/metrics.json');
}
page('The corpus and its evaluation subsets','The three comparisons use different units and denominators.');
grid(['Scope','Size','Purpose'],[['Source inventory',pdfCount+' PDFs / '+wordCount+' DOCX','Pair published texts and preserve file identity.'],['Chunk comparison',audit.documents+' documents / '+audit.total.pages+' pages','Compare legal boundaries and passage text.'],['OCR structure audit','12 documents / 404 pages','Score headings against Word before chunking.'],['Retrieval comparison','1 legal edition / '+ranks.questions+' questions','Isolate input format in BM25 rankings.']],[290,335,522]);
callout('The extra Word files include multipart publications and a separate Labor Code edition.');
notes('All PDF files have a corresponding Word source. The source collection includes a separate Word version of Labor Code 45/2019/QH14, which supported the same-edition retrieval experiment. Some legal instruments span two Word files. Source-file counts, legal-document counts, physical pages and development questions answer different questions. Each results slide therefore identifies its evaluation scope.','data/raw/pdf; data/raw/docx; output/word_pdf_1795788194670/audit/metrics.json; '+rr+'config.json');
narrative('Source identity and legal references','A useful search result must identify both its document and its place within that document.',[
['Source files','PDF and DOCX files are stored separately. SHA-256 checks verified file contents after the collection was reorganized.'],
['Legal address','The hierarchy runs from chapter to section, article, clause and point. The same clause or point number can recur under different parents.'],
['Edition control','For the format experiment, the PDF was exported from the same Word edition of Labor Code 45/2019/QH14.']],null,'A clause numbered 1 has little meaning without an article and document identifier. A change of edition introduces a second source of variation because the legal text itself may differ. The controlled retrieval experiment removed this source of variation. Published DOCX files are useful references, although pagination, repeated headings and graphical content may differ from their PDF counterparts.','configs/corpus/documents.yaml; output/bm25_format_1795668240982/config.json; output/word_four_1796040393488/sources.json');
narrative('Two routes from source file to passages','Both routes aim to preserve the hierarchy used to cite Vietnamese legislation.',[
['Searchable PDF','Read the embedded text layer. Page boundaries and line breaks can split titles, list markers and cross-references.'],
['Scanned PDF','Render the page and recognize Vietnamese text. Clean visible heading labels and use a second layout pass on candidate pages.'],
['Word document','Read paragraphs and displayed list labels directly. Feed their numbering and text into the legal-aware chunker.']],null,'A Word list number can be supplied by the document’s numbering system rather than typed into the paragraph. Dropping that label changes the legal address even if the sentence itself is intact. In scanned PDFs the corresponding risk is visual: a numeral can be separated from its heading, attached to it, or mistaken for punctuation. Both routes ultimately feed the same legal hierarchy.','src/legal_rag/corpus/ocr.py; src/legal_rag/corpus/word.py; src/legal_rag/cli/corpus.py');
page('Selecting an OCR engine on transcribed pages','After fixing PaddleOCR reading order, both engines were scored against the same three manually transcribed development pages.');
chart(['Decree 145, p. 1','Decree 145, p. 30','Decree 12, p. 5','Pooled CER'],['tesseract','paddle'].map((k,i)=>({name:i?'PaddleOCR':'Tesseract',fill:i?'#B7713E':green,values:[...engines.pages.map(p=>p.cer[k]),engines.micro_cer[k]]})),0.4,0.1);
callout('Tesseract had the lower character error rate on all three pages and was used for the larger audit.');
notes('Character error rate, or CER, divides the minimum number of character insertions, substitutions and deletions by the number of reference characters. Lower is better. The pooled result adds edit counts and reference lengths before division. The experiment used the original development images for PaddleOCR and the same pages from the Tesseract cache. VietOCR was also explored earlier. Three pages provide a diagnostic comparison, with no basis for a general ranking across other document types.',osrc+'; tests/cer/CER_REPORT.md');
narrative('How the OCR structure test works','The scorer examines recognized text before the chunker can repair or introduce a boundary.',[
['Detect the labels','Recognize chapter, section, article, clause and point markers at the start of an OCR line or Word paragraph.'],
['Match in order','Within each document, align the ordered paths. A strict match requires the same label and every ancestor through that level.'],
['Count errors','Recall uses all reference markers as its denominator. Precision uses all detected markers. F1 is their harmonic mean.']],null,'The Word reference uses main-story paragraphs and rendered list labels. The scorer normalizes Unicode to NFC and collapses whitespace. It uses an ordered longest-common-subsequence alignment, so duplicate occurrences cannot be reused. The main-text scoring window ends at a recognized recipients block or standalone appendix heading. A missing section can invalidate many descendant paths even when their printed numbers are legible.','output/ocr_structure_1795789930032/measure.py; '+ocr+'after/config.json');
page('Strict hierarchy recall rose from '+fmt(ms[0].overall.recall)+' to '+fmt(full.recall),'The reference and scoring rule stayed fixed across all three runs.');
chart(['Raw Tesseract','Line-label recovery','Layout-aware recovery'],['recall','precision','f1'].map((k,i)=>({name:['Recall','Precision','F1'][i],fill:[green,'#5B7CA2','#AF703D'][i],values:ms.map(m=>m.overall[k])})),1,0.2);
callout('The layout pass added '+num(full.matched-ms[1].overall.matched)+' strict matches relative to line-label recovery alone.');
notes('The base engine used Vietnamese Tesseract at 300 DPI and page segmentation mode 6. The first improvement cleaned visible heading keywords, delimiters and leading noise. The second applied Tesseract’s automatic page segmentation, mode 3, to 65 candidate pages and transferred a label only where nearby titles agreed. This is a repeated diagnostic on the same 12 documents, which limits conclusions about unseen material.',runs.join('; '));
page('Which levels of the hierarchy are hardest?','A point must retain a longer chain of correct ancestors than a chapter heading.');
grid(['Legal level','DOCX markers','Strict matches','Recall','Precision'],Object.values(ms[2].per_level).map((v,i)=>[['Chapter','Section','Article','Clause','Point'][i],num(v.word),num(v.matched),fmt(v.recall),fmt(v.precision)]),[292,238,225,180,212]);
callout('Points had the lowest strict recall. The audit matched 956 of 1,468 points to their complete paths.');
notes('English labels correspond to Chương, Mục, Điều, Khoản and Điểm. A point with the correct printed letter can still fail if its clause, article, section or chapter is wrong. The final audit recovered 30 of 36 section paths. Evaluating only the article–clause–point part of the path gave '+fmt(short.overall.recall)+' recall. These two definitions answer different questions and retain separate denominators.',ocr+'after/metrics.json; '+ocr+'after/article_clause_point.json');
narrative('Why six section paths still disagree','The section audit followed each of the 23 previously unmatched DOCX sections to its corresponding PDF location.',[
['Three OCR failures','The section keyword or numeral remained unreadable. In Decree 10/2024, chapter III, section 3 appeared as “oi M3” on PDF page 16.'],
['Two parent errors','In Decree 12/2022, sections 2 and 3 were read correctly. A cross-reference at the start of an earlier line reset the scored parent to chapter II.'],
['One repeated heading','The second Word installment of Decree 145/2020 repeats chapter XI, section 2. The continuous PDF proceeds to article 102 without repeating it.']],'The final pass recovered 17 of the 23 previously unmatched section paths.','The six residual errors require different remedies. Low-confidence characters call for better image reading. Cross-references call for a distinction between a displayed heading and a continuation of prose. A repeated publication heading is a reference-alignment issue. The benchmark retained that duplicate so the denominator stayed at 36. The section audit records the original Word paragraph, PDF page, OCR line and post-repair outcome.',ocr+'doi_chieu_23_muc.md');
page('Character fidelity and legal structure measure different errors','Full-document CER was computed against Word after Unicode normalization and whitespace folding.');
const totals=chars.reduce((a,v)=>[a[0]+v.ref_chars,a[1]+v.old_edits,a[2]+v.new_edits],[0,0,0]);stat(66,246,num(totals[0]),'reference characters across the 12 documents',388);stat(500,246,fmt(totals[1]/totals[0]),'raw Tesseract CER',300);stat(865,246,fmt(totals[2]/totals[0]),'final layout-aware CER',300);
callout('Restoring a short heading can reconnect many descendant provisions while changing very few characters.');
notes('Raw OCR required '+num(totals[1])+' edits; the final output required '+num(totals[2])+'. The CER calculation covers entire documents, including appendices. The hierarchy scorer uses a main-text cutoff and matches ordered legal paths. This explains how a modest character-level improvement can coexist with a large change in structural recall. Differences in publication layout and reference transcription can also contribute to the observed edit count.',ocr+'characters.json; output/ocr_raw_docx_1795789670765/config.json');
page('Chunk boundaries and passage text were audited separately','Across 18 paired documents, the strict comparison covered passages inside articles and excluded appendices.');
chart(['Matching structural nodes','Exact passage matches'],[{name:'Share of DOCX reference',fill:green,values:[ct.shared/ct.word,ct.exact/ct.word_chunks]}],1,0.2);
callout(num(ct.shared)+' of '+num(ct.word)+' structural nodes matched, compared with '+num(ct.exact)+' of '+num(ct.word_chunks)+' reference passages.');
notes('A structural node is a distinct legal path and role within a document, including ancestor nodes. The stricter chunk test counts occurrences and also requires identical normalized text and chunk type. Titles were outside this strict text score. One known faulty Word passage was excluded from both sides. The denominators differ, and neither percentage represents the proportion of questions that the system answered correctly.',csrc);
narrative('Search infrastructure','The corpus can be searched by lexical overlap, vector similarity or the combined ranks of both retrievers.',[
['BM25','Ranks passages using query terms, term frequency and document length. The controlled comparison used the underthesea Vietnamese tokenizer.'],
['Dense retrieval','Represents the query and passages as vectors. This route is intended to retrieve semantically related wording.'],
['Reciprocal rank fusion','Combines positions from the lexical and dense result lists. It provides a hybrid candidate ranking for the answer stage.']],null,'The repository contains indexing and retrieval entry points for both sparse and dense methods, as well as rank fusion. The controlled results reported next concern BM25. A comparative effectiveness claim about dense or hybrid retrieval requires the same corpus, relevance labels, query set and cutoff for each method.','src/legal_rag/cli/index.py; src/legal_rag/retrieval/hybrid.py; '+rr+'config.json');
page('A same-edition test isolates the input format','Labor Code 45/2019/QH14 was indexed from its DOCX and from a PDF exported from that exact Word file.');
grid(['Index property','DOCX route','PDF route'],[['Legal-aware passages',num(idx.indexes.docx.documents),num(idx.indexes.pdf.documents)],['Distinct indexed terms',num(idx.indexes.docx.terms),num(idx.indexes.pdf.terms)],['Retriever and tokenizer','BM25 / underthesea '+rc.tokenizer_version,'Same configuration'],['BM25 parameters','k1 = '+rc.k1+', b = '+rc.b,'Same configuration']],[405,386,356]);
callout('Both inputs produced 982 shared structural keys. PDF extraction added an introductory passage at article 152.');
notes('A comparison across separate publications could confuse formatting effects with amendments or other wording differences. Exporting the PDF from the source Word edition controls that variable. The shared passages had one preamble content difference, and three clause records at article 152 had different article-title metadata. The development query filter selected questions referring to this labor code, and the retriever received question text only.',rr+'metrics.json; '+rr+'config.json; output/bm25_format_1795668240982/metrics.json');
page('The top ten BM25 results agreed for every query','For each cutoff, compare passage identities and their order between the two indexes.');
grid(['Cutoff','Identical order','Same set, new order','Different set'],Object.entries(ranks.at_k).map(([k,v])=>['Top '+k,v.same_order+' / '+ranks.questions,v.same_set_reordered,v.different_set]),[247,282,382,236]);
callout('At depth 20, three queries returned the same passages with a different order.');
notes('All 60 development questions explicitly mentioned an article number. For the top five, passage order was identical on every query, although the BM25 scores differed. A score can change when corpus size or vocabulary changes without moving a passage’s rank. The experiment measures agreement between the two indexes. To measure relevance, the retrieved articles or clauses must be compared with independent gold labels.',rr+'metrics.json; '+rr+'config.json');
{
const src='output/article3_case_1796050235893/',e=await json(src+'metrics.json'),cfg=await json(src+'config.json');
page('One OCR mark changed the top-ranked legal citation','Decree 135/2020/NĐ-CP, Article 3, PDF page 1. Diagnostic query: “When do pension benefits start after retirement?”');
for(const [x,tag,caption] of [[66,'pdf','Original PDF scan · page 1'],[650,'word','DOCX rendered in Word · page 1']]){
 txt('caption '+tag,caption,x,222,555,37,23,green,true);
 s.images.add({blob:await fs.readFile(path.join(root,src,tag+'-excerpt.png')),contentType:'image/png',alt:caption+' showing the Article 3 heading and start of clause 1',position:{left:x,top:266,width:556,height:84},fit:'contain'});
}
const raw=e['Raw PDF'].heading; if(raw[0]!=='|')throw Error('Unexpected OCR line');
txt('OCR label','Raw OCR output',66,362,218,50,24,green,true);
txt('inserted mark',raw[0],298,356,18,60,36,'#A33227',true);
txt('actual OCR heading',raw.slice(1).trimStart(),329,357,882,60,27,navy);
s.shapes.add({name:'Circle around the spurious OCR character',geometry:'ellipse',position:{left:286,top:362,width:36,height:48},fill:'none',line:{style:'solid',fill:'#B5382B',width:3.5}});
const values=[['Input','Chunks labeled Article 3','Top BM25 citation'],...['DOCX','Raw PDF','Repaired PDF'].map(k=>{let v=e[k],h=v.hits[0];return [k,String(v.article_chunks.length),'Article '+h.article.split(' ')[1]+', clause '+h.clause]})];
const tbl=s.tables.add({rows:4,columns:3,left:66,top:441,width:1148,height:167,columnWidths:[299,425,424],values});
tbl.borders.assign({style:'solid',fill:'#BECFC9',width:1});
values.forEach((r,i)=>r.forEach((v,j)=>{const c=tbl.getCell(i,j);c.fill=i===0?green:(i%2?'#F0F5F1':'#FFFFFF');c.text.style={typeface:'Arial',fontSize:20,bold:i===0||j===0,color:i===0?'#FFFFFF':navy,verticalAlignment:'middle'};}));
txt('takeaway','Removing the extra mark restored the article boundary and the same top citation as Word.',66,623,1148,51,24,navy,true);
notes('This example compares the same decree and article across three separate indexes. Page 1, line 20 of the original OCR starts with a vertical bar. The legal-aware parser produced no chunks labeled Article 3. The raw PDF’s first hit carried the identifier '+e['Raw PDF'].hits[0].id+' and began with the rule for the retirement date. Once the heading was recognized, the parser produced three clause chunks, as in Word. The top result then carried the identifier '+e['Repaired PDF'].hits[0].id+' and contained the pension-benefit commencement rule. Some OCR spelling noise remained. Actual Vietnamese query: '+cfg.query+' The slide gives its English translation. Both images show original page content: the PDF crop is from the scan and the DOCX crop is from a read-only Word print rendering. The red ellipse identifies the extra character in the saved OCR output. We reused archived OCR pages and DOCX chunks and ran a fresh one-decree BM25 replay with underthesea, k1=1.5, b=0.75 and top k=5. The query was written for this example and was not one of the 60 Labor Code development questions. This is a single observed result, not an average gain.',src+'metrics.json; '+src+'config.json; output/word_pdf_1795788194670/nd_135_2020/word.jsonl');
}
narrative('What the retrieval experiment can establish','The available queries make the format comparison informative but narrow.',[
['Query wording','All 60 questions name an article. Matching an explicit citation is easier than locating an unnamed provision from a natural-language scenario.'],
['Split integrity',idx.split_overlap_groups+' overlapping question groups were found across dataset splits. The initial evaluation stopped before query execution.'],
['Interpretation','The subsequent run compared ranked lists for the same queries. End-to-end relevance, answer accuracy and citation support still require separate evaluation.']],null,'Keep the format-agreement result as a diagnostic. Audit overlap and preserve the frozen test split. Report article-number and citation-free queries separately. Decide in advance whether a hit requires the article alone or the precise clause, then use the same definition for BM25, dense retrieval and fusion. This prevents changes in scoring from being mistaken for improvements in retrieval.','output/bm25_format_1795668240982/metrics.json; '+rr+'metrics.json; AGENTS.md');
narrative('Reproducibility and engineering checks','The project retains the inputs and scoring rules needed to explain a change in results.',[
['Data provenance','Registered PDF paths, document identifiers, source hashes and separate run directories support repeat comparisons.'],
['OCR verification','The layout benchmark reused the same 404 first-pass pages. A direct image run on a checked page matched the replayed pipeline output.'],
['Regression checks','The latest recorded unit suite had 174 passing tests and five skips. Coverage includes OCR, parsing, chunking, retrieval and evaluation.']],null,'OCR cache parameters distinguish raw Tesseract from the legal-label engine and include the layout recovery version. Replaying original pages is therefore a controlled way to measure the new processing step without silently altering the first pass. Hashes verify file identity. They do not establish correctness of a third-party Word transcription, which is why discrepancy audits remain important.',ocr+'config.json; '+ocr+'versions.json; commits 63f5124 and 4cb888e');
narrative('Remaining work before end-to-end evaluation','The next milestone is an answer whose legal basis can be checked by a reader.',[
['Prepare the benchmark','Review split overlap, protect the frozen test set and add or identify citation-free development questions. Lock the hit definition and evaluation cutoffs.'],
['Compare retrievers','Measure article- and clause-level relevance for BM25, dense and hybrid search using the same inputs. Inspect missing provisions and expired-law retrieval.'],
['Evaluate answers','Complete the answer-generation workflow. Check each legal claim against its cited passage, record unsupported claims and flag provisions that are no longer effective.']],null,'These are next steps rather than completed experiments. The generation CLI still exposes a placeholder for the end-to-end answer path. A gold-standard evaluation should assess whether a retrieved passage actually supports a claim, whether a citation points to the right provision, and whether an expired provision is clearly identified. The system is a research tool and does not replace professional legal advice.','src/legal_rag/cli/generate.py; AGENTS.md');
page('What the project has demonstrated','LegalRAG now has a paired source corpus, two ingestion routes and reproducible processing and retrieval experiments.');
stat(68,246,pdfCount+' / '+pdfCount,'source PDFs have a corresponding Word version');stat(461,246,fmt(full.recall),'strict hierarchy recall after layout-aware recovery');stat(856,246,ranks.at_k['5'].same_order+' / '+ranks.questions,'same-edition queries with identical top-five rankings');
callout('The next decision depends on gold-label relevance and citation support for real user questions.');
notes('The main data engineering result is a paired corpus with traceable inputs. The strongest OCR result is the gain in strict parent-aware recall. The retrieval result shows that a one-passage difference in the same edition had little effect on the leading BM25 rankings for the evaluated questions. The next evaluation must connect those engineering results to answerable questions and verifiable legal claims.',runs[2]+'; '+rr+'metrics.json; data/raw');
const draft=path.join(w,'article-images-draft.pptx'),final=path.join(root,'output','baocao_legalrag','LegalRAG-Progress-Report-EN-Article-Case-Illustrated.pptx');
await (await PresentationFile.exportPptx(p)).save(draft);
for (const [i,slide] of slides.entries()) await fs.writeFile(path.join(w,'article-images-'+i+'.png'),new Uint8Array(await (await p.export({slide,format:'png',scale:0.6})).arrayBuffer()));
const {finalizePresentation}=await import(pathToFileURL(path.join(skill,'container_tools/artifact_tool_utils.mjs')));
await finalizePresentation({workspaceDir:root,candidatePath:draft,finalPath:final,explicitTotalSlideCount:slides.length,pythonExecutable:path.join(rt,'python/python.exe'),integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-heading-fit',...[4,10,15,16,17].flatMap(i=>['--require-native-table-slide',String(i)])],requiredNativeTableOwnerSlides:[4,10,15,16,17],requiredNativeChartOwnerSlides:[7,9,13],materializeLiteralChartWorkbooks:true,verifyArtifactToolImport:true,receiptPath:path.join(w,'article-images-validation.json')});console.log(w,final);






