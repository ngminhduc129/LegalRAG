import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
import {Presentation,PresentationFile} from '@oai/artifact-tool';
const w=path.dirname(fileURLToPath(import.meta.url)),root=process.cwd(),rt=process.env.SLIDE_RUNTIME,skill='C:/Users/minhd/.codex/plugins/cache/openai-primary-runtime/presentations/26.1123.11515/skills/presentations';
const runs=['ocr_structure_1795789930032/metrics.json','ocr_legal_labels_1795795082025/after/metrics.json','ocr_sections_verified_1796039221176/after/metrics.json'];
const ms=await Promise.all(runs.map(async n=>JSON.parse(await fs.readFile(path.join(root,'output',n),'utf8'))));
const fmt=n=>(100*n).toFixed(2).replace('.',',')+'%';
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
function notes(body,src=''){s.speakerNotes.text=body+(src?'\n\nNguồn: '+src:'');}
function row(y,label,body){txt('topic'+y,label,66,y,310,87,27,green,true);txt('body'+y,body,394,y,818,87,26,navy); }
function stat(x,y,v,l,width=350){txt('metric'+x+y,String(v),x,y,width,93,68,green,true);txt('caption'+x+y,l,x,y+97,width,104,25,navy);}
function callout(t){rect(66,590,6,66,green);txt('takeaway',t,87,580,1110,88,25,navy,true);}
const pct=(a,b)=>fmt(a/b),num=n=>n.toLocaleString('vi-VN');
s.background.fill=navy;
txt('project','LegalRAG   /   Báo cáo tiến độ',66,70,1090,53,28,'#9ED9CA',true);
txt('title','Xây dựng hệ thống hỏi đáp\npháp luật lao động Việt Nam',62,182,1170,200,62,'#FFFFFF',true);
rect(66,435,124,5,'#90D5C3');txt('scope','Thu thập văn bản, khôi phục cấu trúc pháp lý và thử nghiệm truy hồi điều khoản',65,464,1090,103,32,'#E8F4EF');txt('date','30 tháng 11 năm 2026',66,631,900,40,22,'#B9D7D0');
notes('Bài trình bày đi theo đường đi của một câu hỏi pháp luật. Để trả lời có căn cứ, hệ thống phải đọc đúng văn bản, giữ được địa chỉ pháp lý của từng đoạn, rồi tìm đúng đoạn để dẫn. Hiện dự án đã có kết quả thực nghiệm đến bước truy hồi.');
page('Một câu hỏi pháp luật cần truy được về đúng điều khoản','Mục tiêu của LegalRAG là tìm đoạn luật liên quan và dùng đoạn đó làm căn cứ cho câu trả lời.');
row(236,'Văn bản nguồn','PDF và DOCX được đọc thành văn bản có cấu trúc để nhận biết Chương, Mục, Điều, Khoản và Điểm.');
row(345,'Đoạn có thể truy vết','Mỗi đoạn cần giữ địa chỉ pháp lý và thông tin nguồn để người đọc đối chiếu với văn bản.');
row(454,'Câu trả lời có căn cứ','Bước sinh câu trả lời sẽ dùng các đoạn đã truy hồi và cần kiểm tra cả trích dẫn lẫn hiệu lực văn bản.');
notes('Ví dụ, nếu người dùng hỏi về một khoản cụ thể, việc tìm được các từ khóa liên quan mới là bước đầu. Còn phải xác định đúng điều khoản cha và nội dung thực sự hỗ trợ câu trả lời. Bước sinh và kiểm chứng câu trả lời vẫn thuộc phần đang hoàn thiện.','AGENTS.md; src/legal_rag/cli/generate.py');
page('Kho văn bản và phạm vi các phép đo','Mỗi PDF trong kho đã có bản Word tương ứng để đối chiếu độc lập.');
stat(66,255,pdfCount,'PDF trong kho nguồn');stat(457,255,wordCount,'tệp DOCX, gồm cả các văn bản tách thành hai phần');stat(850,255,audit.documents,'văn bản đã so sánh kết quả tách đoạn');
callout('Riêng phép đo OCR dùng 12 văn bản, tổng cộng 404 trang, với DOCX làm chuẩn.');
notes('Các nguồn đã được đưa vào hai thư mục PDF và DOCX và kiểm tra mã băm sau khi di chuyển. Số tệp Word khác số PDF vì có tài liệu nhiều phần và một bản Bộ luật Lao động riêng. Không gộp phạm vi 22 văn bản trong kho với hai tập con dùng cho phép đo.','data/raw/pdf; data/raw/docx; output/word_pdf_1795788194670/audit/metrics.json; '+runs[2]);
page('Hai cách đọc văn bản trước khi tách đoạn','Cả hai luồng đều cần giữ nguyên số hiệu và mối quan hệ giữa các cấp pháp lý.');
txt('pdf','PDF',66,244,535,66,45,green,true);txt('pdfdesc','Trích lớp chữ khi có sẵn. Với trang quét, dùng OCR tiếng Việt, sửa nhãn bị nhiễu và đọc lại bố cục ở trang có dấu hiệu tiêu đề.',66,324,516,188,29);
rect(625,246,2,268,'#CAD5D0');txt('docx','DOCX',675,244,530,66,45,green,true);txt('docxdesc','Đọc trực tiếp đoạn văn và nhãn đánh số danh sách của Word. Tách nội dung theo Điều, Khoản, Điểm mà không cần OCR.',675,324,513,188,29);
callout('Ví dụ lỗi ở PDF quét: “Chương JI” có thể làm các Mục phía sau bị gắn sai Chương II.');
notes('PDF có lớp chữ và PDF quét cần xử lý khác nhau. Với DOCX, việc lấy cả nhãn đánh số do Word hiển thị đặc biệt quan trọng vì số Khoản hay ký hiệu Điểm có thể nằm ngoài chuỗi văn bản của đoạn.','src/legal_rag/corpus/word.py; src/legal_rag/corpus/ocr.py; output/ocr_sections_verified_1796039221176/doi_chieu_23_muc.md');
page('OCR khớp đúng cấu trúc ở '+fmt(ms[2].overall.recall)+' số mốc','Cùng 12 văn bản, 404 trang. Mốc chỉ được tính đúng khi khớp nhãn, cấp cha và thứ tự trong DOCX.');
for(const [i,m] of ms.entries()){let yy=253+i*94;txt('method'+i,['Tesseract gốc','Sửa nhãn đầu dòng','Đọc lại bố cục'][i],66,yy,312,60,26,navy,i===2);rect(383,yy+14,632,29,'#DFE7E1');rect(383,yy+14,632*m.overall.recall,29,i===2?green:'#85A99F');txt('v'+i,fmt(m.overall.recall),1040,yy,165,60,35,navy,true);}
callout('Lượt đọc lại bố cục khôi phục thêm 17 Mục. Số mốc khớp đủ đường dẫn tăng thêm 450.');
notes('Ba lần đo lần lượt khớp 1.049, 1.770 và 2.220 trên 3.217 mốc chuẩn. Đúng số Khoản nhưng sai Chương cha vẫn tính là sai. Sau sửa, 30 trong 36 Mục khớp. Sáu trường hợp còn lệch gồm ba nhãn OCR chưa đọc được, hai nhãn đúng số nhưng bộ chấm gán sai Chương và một tiêu đề lặp trong DOCX. Đây là kết quả trên tập đã dùng để chẩn đoán.',runs.join('; '));
page('Tách đoạn theo Điều, Khoản và Điểm','Đối chiếu 18 văn bản với DOCX cho thấy giữ đúng vị trí pháp lý và giữ nguyên nội dung là hai mức yêu cầu khác nhau.');
stat(78,247,pct(ch.totals.shared,ch.totals.word),'mốc cấu trúc DOCX có mốc tương ứng trong kết quả PDF',510);
stat(674,247,pct(ch.totals.exact,ch.totals.word_chunks),'đoạn chuẩn DOCX khớp cả vị trí, vai trò và nội dung với PDF',510);
callout('Phép chấm nghiêm ngặt ghi nhận '+num(ch.totals.exact)+' đoạn khớp trong '+num(ch.totals.word_chunks)+' đoạn chuẩn.');
notes('Các tỷ lệ có mẫu số khác nhau. Mốc cấu trúc là đường dẫn phân cấp kèm vai trò, có tính cả cấp cha. Với đoạn khớp nghiêm ngặt, so cả loại đoạn và nội dung sau khi chuẩn hóa Unicode và khoảng trắng. Phép đo xét các đoạn thuộc Điều, ngoài phụ lục, và đã loại ở cả hai phía một đoạn chuẩn DOCX có lỗi. Không suy ra một tỷ lệ chính xác ký tự từ hai số này.','output/pdf_chunk_rate_b07e2fbc784c/metrics.json');
page('Lập chỉ mục cho các đoạn luật','Hệ thống có ba cách tìm đoạn liên quan. Thử nghiệm so sánh hai định dạng đầu vào dùng BM25.');
row(240,'BM25','Xếp hạng theo từ xuất hiện trong câu hỏi và trong đoạn luật. Bộ tách từ tiếng Việt dùng trong phép so sánh là underthesea.');
row(352,'Tìm kiếm vector','Biểu diễn đoạn luật và câu hỏi bằng vector để tìm các đoạn gần nhau về ngữ nghĩa.');
row(464,'Truy hồi kết hợp','Hợp nhất thứ hạng của BM25 và tìm kiếm vector bằng RRF, sau đó lấy các đoạn đứng đầu.');
notes('Các thành phần BM25, dense retrieval và hợp nhất thứ hạng đã có trong dự án. Các kết quả định lượng ở trang tiếp theo chỉ áp dụng cho BM25. Thử nghiệm dùng k1 bằng 1,5, b bằng 0,75, tokenizer underthesea 9.5.0 và cùng cấu hình ở cả hai phía.','src/legal_rag/cli/index.py; src/legal_rag/retrieval/hybrid.py; output/compare_rank_1795668346135/config.json');
page('BM25 cho cùng thứ tự ở 5 kết quả đầu','So sánh Bộ luật Lao động 45/2019/QH14 ở định dạng DOCX và PDF xuất từ chính bản Word đó.');
stat(66,247,idx.indexes.docx.documents,'đoạn trong chỉ mục DOCX');stat(448,247,idx.indexes.pdf.documents,'đoạn trong chỉ mục PDF');stat(821,247,ranks.at_k['5'].same_order+'/'+ranks.questions,'câu hỏi dev có cùng 5 kết quả đầu theo đúng thứ tự');
callout('Cả 60 câu hỏi đều nêu số Điều. Kết quả đo mức đồng nhất của hai bảng xếp hạng.');
notes('Hai bản có 982 khóa cấu trúc chung. PDF có thêm một đoạn mở đầu ở Điều 152. Tại top 20, ba câu hỏi có cùng tập kết quả nhưng thứ tự khác nhau. Top 5 trùng nhau không chứng minh cả hai hệ thống đều tìm đúng đáp án. Phát hiện năm nhóm câu hỏi trùng giữa các split, nên chưa dùng kết quả này để kết luận độ chính xác tổng quát.','output/bm25_format_1795668240982/metrics.json; output/compare_rank_1795668346135/metrics.json');
page('Ưu tiên tiếp theo là kiểm chứng câu trả lời đầu cuối','Dữ liệu, luồng tách đoạn và các bộ truy hồi đã sẵn sàng cho bước đánh giá tiếp theo.');
row(238,'Bộ câu hỏi','Rà soát 5 nhóm câu hỏi trùng giữa các tập. Tách riêng câu hỏi có và không nêu số Điều khi báo cáo kết quả.');
row(345,'Chất lượng truy hồi','Đối chiếu kết quả với điều khoản chuẩn. So sánh BM25, vector và RRF trên cùng kho văn bản và cấu hình đánh giá.');
row(452,'Sinh câu trả lời','Hoàn thiện bước sinh câu trả lời từ các đoạn truy hồi. Kiểm tra trích dẫn có hỗ trợ từng nhận định và văn bản còn hiệu lực.');
callout('Mục tiêu cuối cùng là trả lời đúng và chỉ ra căn cứ pháp lý để người dùng tự đối chiếu.');
notes('Phần đã có kết quả là xử lý dữ liệu, OCR, tách đoạn và phép so sánh thứ hạng BM25. Trước khi báo cáo chất lượng hỏi đáp đầu cuối, cần xử lý rò rỉ câu hỏi theo quy trình bảo toàn tập test đóng băng, chọn tham số trên dev, rồi đánh giá truy hồi và tính có căn cứ của câu trả lời. Hệ thống không thay thế tư vấn pháp lý.','output/bm25_format_1795668240982/metrics.json; src/legal_rag/cli/generate.py; AGENTS.md');
const draft=path.join(w,'full-draft.pptx'),final=path.join(root,'output','baocao_legalrag','Bai-thuyet-trinh-LegalRAG.pptx');
await (await PresentationFile.exportPptx(p)).save(draft);
for (const [i,slide] of slides.entries()) await fs.writeFile(path.join(w,'full-'+i+'.png'),new Uint8Array(await (await p.export({slide,format:'png',scale:0.6})).arrayBuffer()));
const {finalizePresentation}=await import(pathToFileURL(path.join(skill,'container_tools/artifact_tool_utils.mjs')));
await finalizePresentation({workspaceDir:root,candidatePath:draft,finalPath:final,explicitTotalSlideCount:9,pythonExecutable:path.join(rt,'python/python.exe'),integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-heading-fit'],requiredNativeTableOwnerSlides:[],requiredNativeChartOwnerSlides:[],verifyArtifactToolImport:true,receiptPath:path.join(w,'full-validation.json')});console.log(w,final);


