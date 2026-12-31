from transformers.models.qwen3_vl import modeling_qwen3_vl as q
import inspect
print(inspect.getsource(q.Qwen3VLVisionModel.forward)[-1000:])
for cls in (q.Qwen3VLVisionPatchMerger,q.Qwen3VLVisionAttention):
 print([r.strip() for r in inspect.getsource(cls).splitlines() if 'Linear' in r])
