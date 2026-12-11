from source import *
from collections import Counter
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
dest=root/'reports/audits/dev_gold_docx_20261208';dest.mkdir(exist_ok=True)
L='labor_code_2019'; A='nd_145_2020'; N='nd_12_2022'; B='nd_283_2026'; T='tt_10_2020'; U='tt_19_2021'
# Paragraph anchors selected from Word source review; never evaluated on test.
extras={
3:[(L,1074),(L,1075)],6:[(A,202)],7:[(A,155)],9:[(L,484)],10:[(T,1,'5. Mức lương theo công việc','Điều 3 khoản 5')],12:[(L,1287)],13:[(N,658),(B,456)],14:[(L,818)],17:[(A,558),(A,569)],21:[(A,142)],23:[(A,751)],24:[('tt_09_2020',45)],25:[(L,245)],38:[(L,111)],41:[(A,134),(A,135),(L,250)],44:[(L,259)],45:[(N,268),(B,242)],51:[(T,1,'Điều 3. Nội dung chủ yếu','Điều 3')],52:[(T,1,'Điều 8. Nhiệm vụ','Điều 8 khoản 2–4'),(L,520)],53:[(L,1276)],54:[(L,499)],55:[('tt_09_2020',47)],60:[(A,695)],63:[(L,1122),(B,654)],64:[(N,626),(B,435),(B,441)],65:[(N,196)],66:[(N,809),(N,898),(N,923),(N,930)],67:[(N,146)],69:[(L,354)],71:[(A,723)],75:[(B,231),(B,239),(B,76)],78:[(N,839)],79:[(B,873),(B,923),(B,954),(B,981)],82:[(B,76)],84:[(B,76)],87:[('nd_337_2025',41)]}
notes={
3:'Hai khoản tách quyền công đoàn và quyền tham gia tổ chức của người lao động tại doanh nghiệp.',
9:'Điều 68 bổ sung điều kiện để tổ chức có quyền yêu cầu thương lượng; khác với quyền chung tại Điều 178.',
12:'Điều 198 xác định tổ chức lãnh đạo phải có quyền thương lượng và là một bên tranh chấp.',
13:'Các nghị định mô tả hành vi bị xử phạt. Chọn văn bản theo thời điểm vụ việc nếu dùng ngoài bộ chấm.',
14:'Điều 126 làm rõ thời điểm xóa kỷ luật, bổ trợ khi xác định tái phạm.',
19:'Phải đọc các điểm sau câu dẫn để đủ nghĩa vụ.',20:'Đọc các điểm a–c; một câu dẫn không trả lời hết việc ký mới và hậu quả quá hạn.',
28:'Điều 174 điều chỉnh điều lệ tổ chức của người lao động tại doanh nghiệp; câu hỏi dùng khái niệm tổ chức đại diện tại cơ sở rộng hơn. Cần thu hẹp chủ thể.',
34:'Điều 141 nêu chăm con dưới 07 tuổi và chế độ bảo hiểm xã hội.',
38:'Điều 13 khoản 1 quy định cách nhận diện hợp đồng theo bản chất dù có tên gọi khác; bổ trợ định nghĩa người lao động.',
39:'Điều 181 khoản 1 nói về phối hợp hỗ trợ GIẢI QUYẾT TRANH CHẤP. Câu hỏi đổi thành đối thoại và thương lượng tập thể. Chưa xác định được căn cứ đầy đủ cho nguyên văn câu hỏi; đề nghị viết lại theo tình huống tranh chấp.',
41:'Khoản 1 nêu các thời hạn thông thường. Điều 35 khoản 2 có trường hợp không cần báo trước; Điều 7 NĐ 145 quy định thời hạn riêng của nghề, công việc đặc thù.',
44:'Điều 36 khoản 1 bổ trợ về các trường hợp người sử dụng lao động có quyền đơn phương.',
45:'Các nghị định bổ trợ qua chế tài đối với hành vi không thông báo; căn cứ chính có ngoại lệ.',
51:'Đọc đủ các điểm của khoản 1; Điều 3 TT 10 hướng dẫn các nội dung này.',
52:'Điều 74 khoản 3 quy định trách nhiệm của UBND cấp tỉnh. Câu hỏi lại hỏi Hội đồng. Giữ chủ thể Hội đồng thì dùng Điều 7–8 TT 10/2020 cùng Điều 73 BLLĐ; nếu giữ nhãn cũ, đổi câu hỏi thành UBND.',
54:'Khoản 2 Điều 70 nêu thời hạn và khả năng các bên có thỏa thuận khác.',
63:'BLLĐ quy định nghĩa vụ gia hạn; NĐ 283 cũng có biện pháp khắc phục. Đối chiếu thời điểm trước khi áp dụng.',
64:'Khoản 2 điểm a nói về không thông báo việc sử dụng giúp việc. Giữ giấy tờ thuộc khoản 3 điểm a; khoản 5 điểm c quy định trả lại giấy tờ.',
65:'Khoản 8 điểm a gắn việc trả tiền và lãi với vi phạm khoản 4 (hoạt động không đủ điều kiện/giấy phép). “Thu tiền trái quy định” rộng hơn điều kiện này.',
66:'Hành vi lặp ở nhiều Điều của chính nghị định; cần xác định loại chủ thể và phân biệt mức phạt, chế tài bổ sung nếu hỏi toàn bộ cách xử phạt.',
68:'Trong Word, khoản 4 quy định trực tiếp tỷ lệ, cơ sở tính và mức trần. Chunk_id lịch sử không tồn tại nguyên dạng trong index DOCX nhưng nhãn Điều/Khoản vẫn đúng.',
69:'Điều 51 BLLĐ nêu nguyên tắc; khoản 2 Điều 9 của nghị định trực tiếp quy định giai đoạn trước khi sửa hợp đồng.',
71:'Khoản 2 quy đổi tháng làm chưa đủ; cần khoản 1 nếu hỏi cả công thức tính số ngày nghỉ năm.',
75:'Khoản 1 áp dụng cho lỗi báo trước/thông báo/bố trí sức khỏe. Chuyển sai lý do, thời hạn hoặc thiếu đồng ý thuộc điểm c khoản 2; xem khoản 5 về khắc phục và Điều 7 về mức phạt tổ chức.',
76:'Khoản 3 chỉ liệt kê các Bộ trưởng cụ thể; không khái quát cho mọi đoàn do Bộ trưởng bất kỳ thành lập.',
78:'Điểm b là tiền doanh nghiệp phải đóng; phân biệt với tiền người lao động đã đóng qua doanh nghiệp ở điểm c. NĐ 12 ghi quy tắc song song; cần xác định kỳ áp dụng.',
79:'Câu hỏi không chỉ rõ chủ thể. Các Điều 49–52 có cùng hành vi cho các nhóm chủ thể khác; khoản 3 Điều 53 chỉ là một trường hợp.',
82:'Cần đọc cả câu dẫn khoản 4 để xác định mức phạt. Điều 7 khoản 1 xác định Điều 9 dùng mức đối với tổ chức.',
84:'Mức đối với tổ chức được nêu ở câu dẫn và quy tắc ngoại lệ của Điều 7 khoản 1. Không nhân đôi thêm.',
86:'Điều 13 nói về kết nối các hệ thống/cơ sở dữ liệu khác của cơ quan nhà nước với Nền tảng. Câu hỏi cần giữ phạm vi này.',
87:'Khoản 2 Điều 3 định nghĩa quyền truy cập. Khoản 7 dẫn sang khoản 4 Điều 3 NĐ 337, nơi định nghĩa trực tiếp nhà cung cấp eContract.'}
special={39:'Lệch phạm vi/chủ thể',52:'Lệch phạm vi/chủ thể',28:'Lệch phạm vi/chủ thể',65:'Lệch phạm vi/chủ thể',76:'Lệch phạm vi/chủ thể',86:'Lệch phạm vi/chủ thể',64:'Sai Khoản',87:'Sai Khoản',**{i:'Nhầm Phụ lục với Điều' for i in range(91,95)}}
# Attribution by class: conditional or complementary evidence must not become an interchangeable gold.
conditional={9,12,14,38,41,44,45,53,54,55,63,64,65,66,69,71,75,78,79,82,84,87}
special.update({i:'Nhãn chỉ bao phủ một trường hợp' for i in (66,75,79)})
extras.update({1:[(L,984)],40:[(L,1201)],69:[(L,355)],80:[(N,753)],83:[(B,429)],85:[(B,430)]})
conditional.update([1,40,80,83,85])
notes[1]='Điều 151 đã nêu nghĩa vụ và dẫn chiếu Điều 154 về các trường hợp được miễn.'
notes[80]='So sánh quy định cùng hành vi tại NĐ 12; việc sử dụng phụ thuộc thời điểm, điều kiện và phạm vi của từng văn bản.'
fixed={64:[619,620],68:[783],87:[45],91:[124,125],92:[165,166],93:[399,400],94:[292,293]}
include={17:[633,634],19:list(range(55,59)),20:list(range(149,153)),37:[1315,1317],41:list(range(245,250)),51:list(range(154,165)),61:[441,445],63:[675,676],65:[207,208],77:list(range(1071,1077)),82:[123,125],84:[287,289],85:[438,440],89:[61,63]}
def strong(s):return re.sub(r'[^a-z0-9]','',bare(s))
original={k:strong(v) for k,v in orig.items()}
def evidence(doc,part,num,fragment=None,loc=None):
 r=P[doc,part,num]; text=r['text'];clip=text
 if fragment:
  j=text.casefold().index(fragment.casefold());clip=text[j:j+650]
 # Verify the quoted wording against the independent document.xml text, allowing font/spacing differences.
 words=strong(clip)
 if words not in original[doc,part]:
  words=strong(re.sub(r'^\s*(?:[\wđ]+[.)])\s*','',clip))
 assert words in original[doc,part],(doc,num,clip[:150])
 return dict(doc=doc,file=r['file'],part=part,paragraph=num,page=r['page'],locator=loc or ('Điều '+str(r['art'])+(', Khoản '+str(r['cl']) if r['cl'] else '')),quote=clip[:700],sha256=docs[doc]['parts'][part-1]['sha256'])
result=[]
for i,q in enumerate(Q,1):
 g=q['relevant'][0];doc=g['document_id'];cid=q['notes'].split()[3];c=byid.get(cid)
 a=c['word_start'] if c else {'paragraph':fixed[i][0],'part':1}
 nums=fixed.get(i) or include.get(i) or [a['paragraph']];ref=[]
 for n in nums:
  ref.append(evidence(doc,a['part'],n,loc='Phụ lục · '+P[doc,1,nums[0]]['text'] if i in range(91,95) else None))
 if i in range(91,95):
  ref.insert(0,evidence(doc,1,25));notes[i]='Điều 3 ban hành Phụ lục. Số trước tên huyện là số thứ tự trong danh mục, không phải Khoản của Điều 5.'
 if i in (64,87):old=[evidence(doc,1,n) for n in ([616,617] if i==64 else [40])]
 elif i in range(91,95):old=[evidence(doc,1,30)]
 else:old=[]
 alternatives=[]
 for item in extras.get(i,[]):
  doc2,n,*args=item;alternatives.append(evidence(doc2,1,n,*args))
 status=special.get(i,'Nhãn phù hợp')
 result.append(dict(id=q['id'],code=f'D{i:03}',question=q['question'],original_gold=g,old_source_chunk=cid,status=status,
   gold_evidence=ref,old_label_counterevidence=old,additional_evidence=alternatives,
   additional_role=('Thay thế cho chủ thể/thuật ngữ đã sửa' if i in (52,87) else 'Bổ trợ hoặc chỉ áp dụng có điều kiện' if i in conditional else 'Căn cứ song song/trực tiếp') if alternatives else 'Chưa ghi nhận thêm',
   note=notes.get(i,'')))
assert len(result)==95==len({r['id'] for r in result})
(dest/'evidence.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf8')
print(Counter(r['status'] for r in result),Counter(r['additional_role'] for r in result))

