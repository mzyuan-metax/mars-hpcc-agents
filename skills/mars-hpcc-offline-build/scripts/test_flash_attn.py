import torch
import flash_attn
from flash_attn import flash_attn_func

print("=" * 64)
print(" flash_attn 真卡测试 @ Mars X201 (flash-attention-mars)")
print("=" * 64)
print("torch        :", torch.__version__)
print("flash_attn   :", flash_attn.__version__)
print("cuda avail   :", torch.cuda.is_available())
print("device count :", torch.cuda.device_count())
if torch.cuda.is_available():
    print("device name  :", torch.cuda.get_device_name(0))
    try:
        print("capability   :", torch.cuda.get_device_capability(0))
    except Exception as e:
        print("capability err :", e)

device = "cuda"
dtype = torch.float16
torch.manual_seed(42)
results = {}


def ref_attn(q, k, v, causal):
    """参考注意力: q,k,v [B,S,H,D] -> [B,S,H,D]（显式 softmax(QK^T/sqrt(d))V）"""
    B, S, H, D = q.shape
    qp = q.permute(0, 2, 1, 3).float()          # [B,H,S,D]
    kp = k.permute(0, 2, 1, 3).float()
    vp = v.permute(0, 2, 1, 3).float()
    scores = torch.matmul(qp, kp.transpose(-1, -2)) / (D ** 0.5)   # [B,H,S,S]
    if causal:
        idx = torch.arange(S, device=q.device)
        mask = idx[:, None] >= idx[None, :]      # [S,S] 下三角(含对角)
        scores = scores.masked_fill(~mask[None, None], float("-inf"))
    attn = torch.softmax(scores, dim=-1)
    return torch.matmul(attn, vp).permute(0, 2, 1, 3).to(q.dtype)  # [B,S,H,D]


B, S, H, D = 2, 128, 8, 64

# ---------- Test 1: 前向 non-causal ----------
print("\n[Test 1] forward flash_attn_func (non-causal)")
q = torch.randn(B, S, H, D, dtype=dtype, device=device)
k = torch.randn(B, S, H, D, dtype=dtype, device=device)
v = torch.randn(B, S, H, D, dtype=dtype, device=device)
out = flash_attn_func(q, k, v, causal=False, dropout_p=0.0)
ref = ref_attn(q, k, v, causal=False)
md = (out.float() - ref.float()).abs().max().item()
results["T1_forward"] = torch.allclose(out.float(), ref.float(), atol=2e-2, rtol=2e-2)
print(f"  out {tuple(out.shape)} {out.dtype}; max|diff| vs ref = {md:.3e}  -> {'PASS' if results['T1_forward'] else 'FAIL'}")

# ---------- Test 2: causal ----------
print("\n[Test 2] forward causal=True")
out_c = flash_attn_func(q, k, v, causal=True, dropout_p=0.0)
ref_c = ref_attn(q, k, v, causal=True)
md2 = (out_c.float() - ref_c.float()).abs().max().item()
results["T2_causal"] = torch.allclose(out_c.float(), ref_c.float(), atol=2e-2, rtol=2e-2)
print(f"  max|diff| vs causal-ref = {md2:.3e}  -> {'PASS' if results['T2_causal'] else 'FAIL'}")

# ---------- Test 3: 反向梯度 ----------
print("\n[Test 3] backward gradients")
q.requires_grad_(True); k.requires_grad_(True); v.requires_grad_(True)
ob = flash_attn_func(q, k, v, causal=False, dropout_p=0.0)
ob.float().sum().backward()
gn = [q.grad.float().norm().item(), k.grad.float().norm().item(), v.grad.float().norm().item()]
results["T3_backward"] = all(g == g and g > 0 for g in gn)
print(f"  grad norms q/k/v = {gn[0]:.3e} / {gn[1]:.3e} / {gn[2]:.3e}  -> {'PASS' if results['T3_backward'] else 'FAIL'}")

# ---------- Test 4: bf16 ----------
print("\n[Test 4] bf16 forward")
try:
    qb = torch.randn(B, S, H, D, dtype=torch.bfloat16, device=device)
    kb = torch.randn(B, S, H, D, dtype=torch.bfloat16, device=device)
    vb = torch.randn(B, S, H, D, dtype=torch.bfloat16, device=device)
    obf = flash_attn_func(qb, kb, vb, causal=False, dropout_p=0.0)
    refb = ref_attn(qb, kb, vb, causal=False)
    mdb = (obf.float() - refb.float()).abs().max().item()
    results["T4_bf16"] = torch.allclose(obf.float(), refb.float(), atol=3e-2, rtol=3e-2)
    print(f"  bf16 max|diff| = {mdb:.3e}  -> {'PASS' if results['T4_bf16'] else 'FAIL'}")
except Exception as e:
    results["T4_bf16"] = False
    print("  bf16 error:", repr(e)[:200])

print("\n" + "=" * 64)
for kk, vv in results.items():
    print(f"  {kk}: {'PASS' if vv else 'FAIL'}")
print("  ALL:", "PASS ✅" if all(results.values()) else "有 FAIL ❌")
print("=" * 64)