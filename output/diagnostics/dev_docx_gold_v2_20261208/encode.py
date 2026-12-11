from pathlib import Path
import json,torch,hashlib,numpy as np,gc
from sentence_transformers import SentenceTransformer
assert torch.cuda.is_available() and "T4" in torch.cuda.get_device_name()
queries={"28": "Điều lệ của tổ chức của người lao động tại doanh nghiệp phải quy định những gì về phí thành viên và quản lý tài chính?", "39": "Khi hỗ trợ hai bên giải quyết tranh chấp lao động, cơ quan quản lý nhà nước về lao động phải phối hợp với những tổ chức nào?", "52": "Trong thương lượng tập thể, Ủy ban nhân dân cấp tỉnh hỗ trợ các bên đạt thỏa thuận khi nào? Nếu các bên chưa yêu cầu thì cần điều kiện gì?", "65": "Doanh nghiệp hoạt động dịch vụ việc làm khi giấy phép đã hết hạn phải xử lý khoản tiền đã thu của người sử dụng dịch vụ và tiền lãi như thế nào theo Nghị định 12/2022/NĐ-CP?", "66": "Theo Nghị định 12/2022/NĐ-CP, mức phạt tiền đối với doanh nghiệp trúng thầu công trình ở nước ngoài lừa người lao động Việt Nam ở lại nước ngoài trái phép là bao nhiêu, nếu hành vi chưa đến mức truy cứu trách nhiệm hình sự?", "75": "Theo Nghị định 283/2026/NĐ-CP, doanh nghiệp tạm chuyển người lao động sang công việc khác mà không báo trước ba ngày làm việc thì hành vi này thuộc khung phạt tiền nào trước khi áp dụng quy tắc về mức phạt cho tổ chức?", "76": "Trưởng đoàn kiểm tra do Bộ trưởng Bộ Nội vụ thành lập có quyền phạt cảnh cáo trong lĩnh vực lao động theo Nghị định 283/2026/NĐ-CP không?", "79": "Theo Nghị định 283/2026/NĐ-CP, một cá nhân bên ngoài doanh nghiệp, không thuộc các nhóm đơn vị đưa lao động đi làm việc hay đào tạo ở nước ngoài, dụ người lao động Việt Nam ở lại nước ngoài trái phép thì thuộc khung phạt tiền nào nếu không bị truy cứu trách nhiệm hình sự?", "86": "Khi kết nối hệ thống thông tin hoặc cơ sở dữ liệu khác của cơ quan nhà nước với Nền tảng hợp đồng lao động điện tử, hệ thống phải tuân theo khung kiến trúc và các tiêu chuẩn kỹ thuật nào?"}
torch.manual_seed(42)
arrays={}
for key,model,rev,limit in [
 ("mini","sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2","e8f8c211226b894fcb81acc59f3b34ba3efd5f42",256),
 ("bge","BAAI/bge-m3","5617a9f61b028005a4858fdac845db406aefb181",512)]:
    encoder=SentenceTransformer(model,revision=rev,device="cuda")
    encoder.max_seq_length=limit
    arrays[key]=encoder.encode(list(queries.values()),normalize_embeddings=True,convert_to_numpy=True,batch_size=4,show_progress_bar=False)
    del encoder
    gc.collect()
    torch.cuda.empty_cache()
    print(key,arrays[key].shape,flush=True)
path=Path("/content/dev_docx_v2_vectors.npz")
np.savez(path,ids=list(queries),device=torch.cuda.get_device_name(),**arrays)
print("SHA256",hashlib.sha256(path.read_bytes()).hexdigest(),flush=True)
