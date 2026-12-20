"""QĐ23 mục 7.6 / O2 — tác động của lỗi phân vị khi nhóm nhỏ lên J-K1..J-K4.
Chạy lại nguyên script của từng thí nghiệm (không sửa tệp), thay hàm cpquantile của tác giả bằng bản có ghi log:
  biến thể 'tac_gia': giữ nguyên hành vi (r > n → phần tử lớn nhất), chỉ đếm số lần gọi có r > n và n;
  biến thể 'chuan'  : r > n → +inf (cả vùng), mọi trường hợp khác giữ nguyên chỉ số của tác giả.
Báo cáo của mỗi lượt được ghi vào ket_qua/m6/<tn>_<biến thể>_<tên gốc> (không ghi đè results/ của thí nghiệm).
J-K19, J-K19b dùng jk5.cq (đã là quy ước chuẩn) nên không thuộc phạm vi lỗi này; số nhóm nhỏ của chúng lấy từ bản _cap.
Chạy: python qd23_m6_tac_dong_phan_vi.py jk4 chuan"""
import os, sys, math, json, builtins
os.environ["NO_VENV"] = "1"
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..")); H2 = os.path.join(ROOT, "2_huong_conformal_theo_so_nguon")
TN = {"jk1": ("2_chan_doan_phu_theo_k/JK1_phu_theo_k", "jk"), "jk2": ("2_chan_doan_phu_theo_k/JK2_lap_lai", "jk2"),
      "jk3": ("2_chan_doan_phu_theo_k/JK3_do_ben_theo_pow", "jk3"), "jk4": ("3_KSU_bao_dam_theo_k/JK4_KSU", "jk4")}
tn, bt = sys.argv[1], sys.argv[2]; assert bt in ("tac_gia", "chuan")
OUTD = os.path.join(HERE, "ket_qua", "m6"); os.makedirs(OUTD, exist_ok=True)
_open = builtins.open
def _red(file, mode="r", *a, **k):
    if isinstance(file, str) and any(c in mode for c in "wax") and os.path.abspath(file).startswith(os.path.abspath(H2)):
        file = os.path.join(OUTD, f"{tn}_{bt}_{os.path.basename(file)}")
    return _open(file, mode, *a, **k)
builtins.open = _red
sys.path.insert(0, os.path.join(H2, TN["jk1"][0])); sys.path.insert(0, os.path.join(H2, TN[tn][0]))
import numpy as np
import jk  # nạp utils.functions của tác giả
LOG = []
def cpq(z, tau):
    zs = np.sort(z); n = len(zs); idx = int(np.ceil(tau * n) - 1)
    LOG.append((n, round(1 - tau / (1 + 1 / n), 4) if n else None, idx >= n))
    if idx < n:
        return zs[idx]
    return np.inf if bt == "chuan" else zs[-1]
jk.cpquantile = cpq; sys.modules["utils.functions"].cpquantile = cpq
mod = jk if tn == "jk1" else __import__(TN[tn][1])
mod.main()
small = [x for x in LOG if x[2]]
from collections import Counter
summ = {"thi_nghiem": tn, "bien_the": bt, "so_lan_goi": len(LOG), "so_lan_r_gt_n": len(small),
        "theo_muc_alpha": {str(a): c for a, c in Counter(x[1] for x in small).items()},
        "n_cua_nhom_nho": dict(sorted(Counter(x[0] for x in small).items()))}
json.dump(summ, _open(os.path.join(OUTD, f"{tn}_{bt}_log.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("TOM_TAT", summ, flush=True)
