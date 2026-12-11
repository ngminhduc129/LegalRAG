from pathlib import Path
import json,hashlib,gc
root=Path('/content/audit_data')
for phase in ('dev','test'):
    raw_input=(root/(phase+'_inputs.json')).read_bytes()
    state=dict(run_id='docx_full_9f23cb',phase=phase,input_name=phase,inputs=json.loads(raw_input),input_sha256=hashlib.sha256(raw_input).hexdigest(),use_parent=False)
    source=(root/'generate.py').read_text(encoding='utf-8')
    exec(compile(source,'generate.py','exec'),state)
    state.clear()
    gc.collect()
    import torch
    torch.cuda.empty_cache()
