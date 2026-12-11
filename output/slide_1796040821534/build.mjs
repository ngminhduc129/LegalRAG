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
txt('project','LegalRAG  /  Báo cáo tiến độ',64,39,1152,34,22,green,true);
txt('heading','OCR giữ đúng cấu trúc pháp lý ở '+fmt(ms[2].overall.recall)+' số mốc',64,87,1160,62,45,navy,true);
txt('corpus','Đã ghép bản Word cho 22 PDF và xây dựng luồng tách đoạn trực tiếp từ DOCX.',64,169,1152,42,26);
txt('method','Đối chiếu OCR trước khi tách đoạn trên cùng 12 văn bản, 404 trang, lấy DOCX làm chuẩn.',64,221,1160,40,23,grey);
rect(64,294,1152,2,'#BDCBC6');
const labels=['Tesseract gốc','Sau khi sửa nhãn đầu dòng','Sau khi đọc lại bố cục'];
for(let i=0;i<3;i++){let x=64+390*i;txt('stage'+i,labels[i],x,326,378,40,22,grey);txt('result'+i,fmt(ms[i].overall.recall),x,379,370,86,68,i===2?green:navy,true);}
txt('def','Một mốc được tính đúng khi khớp nhãn, các cấp cha và thứ tự xuất hiện trong DOCX.',64,478,1150,44,22,grey);
rect(64,569,5,81,green);
txt('impact','Lượt đọc lại bố cục khôi phục thêm 17 Mục và giúp 450 mốc khớp đúng vị trí.',84,570,1125,36,25,navy,true);
txt('limit','Còn 6/36 Mục lệch do lỗi đọc nhãn, gán nhầm Chương cha hoặc tiêu đề lặp trong DOCX.',84,616,1125,40,22,grey);
s.speakerNotes.text='Kho dữ liệu có 22 PDF và 25 DOCX. Luồng Word có thể tách đoạn mà không cần OCR. Trên tập 12 văn bản dùng để chẩn đoán, số mốc khớp đủ đường dẫn Chương/Mục/Điều/Khoản/Điểm lần lượt là 1.049, 1.770 và 2.220 trên 3.217. Số Mục đúng Chương cha tăng từ 13 lên 30 trên 36 khi thêm lượt đọc lại bố cục. Các số liệu này đánh giá OCR trước chunking. Nguồn nội bộ: '+runs.join('; ');
const draft=path.join(w,'draft.pptx'),final=path.join(root,'output','baocao_legalrag','Bao-cao-tien-do-LegalRAG.pptx');
await (await PresentationFile.exportPptx(p)).save(draft);
await fs.writeFile(path.join(w,'preview.png'),new Uint8Array(await (await p.export({slide:s,format:'png',scale:0.8})).arrayBuffer()));
const {finalizePresentation}=await import(pathToFileURL(path.join(skill,'container_tools/artifact_tool_utils.mjs')));
await finalizePresentation({workspaceDir:root,candidatePath:draft,finalPath:final,explicitTotalSlideCount:1,pythonExecutable:path.join(rt,'python/python.exe'),integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-heading-fit'],requiredNativeTableOwnerSlides:[],requiredNativeChartOwnerSlides:[],verifyArtifactToolImport:true,receiptPath:path.join(w,'validation.json')});console.log(w,final);

