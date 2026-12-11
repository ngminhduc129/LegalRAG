import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';
import {Presentation,PresentationFile} from '@oai/artifact-tool';
const w=path.dirname(fileURLToPath(import.meta.url)),root=process.cwd(),rt=process.env.SLIDE_RUNTIME,skill='C:/Users/minhd/.codex/plugins/cache/openai-primary-runtime/presentations/26.1123.11515/skills/presentations';
const runs=['ocr_structure_1795789930032/metrics.json','ocr_legal_labels_1795795082025/after/metrics.json','ocr_sections_verified_1796039221176/after/metrics.json'];
const ms=await Promise.all(runs.map(async n=>JSON.parse(await fs.readFile(path.join(root,'output',n),'utf8'))));
const fmt=n=>(100*n).toFixed(2).replace('.',',')+'%';
const p=Presentation.create({slideSize:{width:1280,height:720}}),s=p.slides.add();
s.background.fill='#F8F7F2';
const navy='#143545',green='#08695D',grey='#465C65';
function txt(name,value,x,y,width,height,size,color=navy,bold=false){const a=s.shapes.add({name,geometry:'textbox',position:{left:x,top:y,width,height},fill:'none',line:{fill:'none',width:0}});a.text=value;a.text.style={typeface:'Arial',fontSize:size,bold,color,verticalAlignment:'middle',insets:{left:0,right:0,top:0,bottom:0}};}
function rect(x,y,width,height,color){s.shapes.add({geometry:'rect',position:{left:x,top:y,width,height},fill:color,line:{fill:'none',width:0}});}
const read=async n=>JSON.parse(await fs.readFile(path.join(root,'output',n,'metrics.json'),'utf8'));
const idx=await read('bm25_format_1795668240982'), ranks=await read('compare_rank_1795668346135'), ch=await read('pdf_chunk_rate_b07e2fbc784c'), audit=await read('word_pdf_1795788194670/audit');
const pdfCount=(await fs.readdir(path.join(root,'data/raw/pdf'))).filter(f=>f.endsWith('.pdf')).length;
const wordCount=(await fs.readdir(path.join(root,'data/raw/docx'))).filter(f=>f.endsWith('.docx')).length;
txt('title','Tiến độ xây dựng hệ thống hỏi đáp luật lao động',58,34,1180,57,43,navy,true);
txt('subtitle','LegalRAG  /  Báo cáo đến ngày 30.11.2026',60,101,1170,32,23,green);
const rows=[
['Kho văn bản',pdfCount+' PDF đã có bản Word tương ứng. Kho dữ liệu gồm '+wordCount+' tệp DOCX.'],
['Đọc văn bản','Đọc trực tiếp DOCX và dùng OCR cho PDF quét. Trên 12 văn bản (404 trang), tỷ lệ mốc khớp cấu trúc tăng từ '+fmt(ms[0].overall.recall)+' lên '+fmt(ms[2].overall.recall)+'.'],
['Tách đoạn','Tách theo Điều, Khoản, Điểm. Khi đối chiếu '+audit.documents+' văn bản, '+fmt(ch.totals.exact/ch.totals.word_chunks)+' số đoạn chuẩn DOCX khớp cả vị trí pháp lý và nội dung với bản PDF.'],
['Lập chỉ mục và truy hồi','Đã xây dựng BM25, tìm kiếm vector và kết hợp bằng RRF. Với Bộ luật 45/2019/QH14, BM25 xếp 5 kết quả đầu giống nhau cho cả '+ranks.questions+' câu hỏi dev khi đổi DOCX sang PDF cùng bản.'],
['Phần việc còn lại','Xử lý câu hỏi trùng giữa các tập, đánh giá truy hồi trên câu hỏi không nêu số Điều, rồi hoàn thiện sinh câu trả lời và kiểm tra trích dẫn.']];
const starts=[165,241,335,429,547], heights=[69,88,88,110,108];
rows.forEach(([key,value],i)=>{rect(60,starts[i]-9,1155,1,'#C3CEC9');txt('label'+i,key,60,starts[i],285,heights[i]-6,25,i===4?green:navy,true);txt('detail'+i,value,355,starts[i],856,heights[i]-5,23,navy);});
s.speakerNotes.text='Dự án bắt đầu bằng tập hợp văn bản và tổ chức nguồn để truy ngược theo văn bản, trang và cấp pháp lý. Hai luồng đầu vào là PDF (OCR khi cần) và Word trực tiếp. Khi chấm OCR, mốc phải khớp nhãn, thứ tự và cấp cha. Lần sửa cuối khôi phục 17 Mục. Phép chấm chunking dùng 2.710/5.253 đoạn chuẩn thuộc Điều, loại phụ lục và bỏ một đoạn có lỗi DOCX. Đây là phép đo độc lập với OCR. Với Bộ luật 45/2019/QH14, đã lập chỉ mục BM25 cho '+idx.indexes.docx.documents+' đoạn DOCX và '+idx.indexes.pdf.documents+' đoạn PDF. Kết quả top 5 đo độ giống nhau giữa hai bảng xếp hạng. Cả 60 câu hỏi đều nêu số Điều. Phát hiện 5 nhóm câu hỏi trùng giữa các split nên chưa kết luận về độ chính xác tổng quát. Khâu sinh trả lời tự động qua CLI và đánh giá trích dẫn còn dang dở. Bộ unit test gần nhất có 174 test đạt, 5 bỏ qua. Nguồn: '+runs.join('; ')+'; output/word_pdf_1795788194670/audit/metrics.json; output/pdf_chunk_rate_b07e2fbc784c/metrics.json; output/bm25_format_1795668240982/metrics.json; output/compare_rank_1795668346135/metrics.json; src/legal_rag/cli/generate.py.';
const draft=path.join(w,'overview-draft.pptx'),final=path.join(root,'output','baocao_legalrag','Tong-quan-tien-do-LegalRAG.pptx');
await (await PresentationFile.exportPptx(p)).save(draft);
await fs.writeFile(path.join(w,'overview.png'),new Uint8Array(await (await p.export({slide:s,format:'png',scale:0.8})).arrayBuffer()));
const {finalizePresentation}=await import(pathToFileURL(path.join(skill,'container_tools/artifact_tool_utils.mjs')));
await finalizePresentation({workspaceDir:root,candidatePath:draft,finalPath:final,explicitTotalSlideCount:1,pythonExecutable:path.join(rt,'python/python.exe'),integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-heading-fit'],requiredNativeTableOwnerSlides:[],requiredNativeChartOwnerSlides:[],verifyArtifactToolImport:true,receiptPath:path.join(w,'overview-validation.json')});console.log(w,final);

