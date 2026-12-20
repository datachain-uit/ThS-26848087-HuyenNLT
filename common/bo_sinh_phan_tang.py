"""Bộ sinh phân tầng theo k (Review 13/12, O3 và Mục 7.5): sinh đủ N_k mẫu cho MỖI k thay vì rút k đều rồi để phép loại bỏ
quyết định phân phối k. Ghi tỉ lệ chấp nhận theo từng k; k nào không đủ mẫu trong giới hạn thử thì báo rỗng (không âm thầm bỏ).
Dùng với các hàm lan truyền có chữ ký f(A, src, rng, target) -> mảng nút nhiễm hoặc None (e0.si_fixed, pk2.ic_fixed, pk2.sir_fixed).
Mỗi mẫu được assert 'nguồn ⊂ vùng nhiễm' (QĐ29)."""
import numpy as np


def sinh_phan_tang(A, n, f, rng, target, n_moi_k, ks=range(1, 16), max_thu_moi_k=None):
    """Trả về (mẫu, thống kê). mẫu: list (vùng nhiễm, nguồn); thống kê: {k: (số chấp nhận, số lần thử)}."""
    max_thu_moi_k = max_thu_moi_k or 200 * n_moi_k
    out, tk = [], {}
    for k in ks:
        ok = thu = 0
        while ok < n_moi_k and thu < max_thu_moi_k:
            thu += 1
            src = rng.choice(n, k, replace=False)
            inf = f(A, src, rng, target)
            if inf is None or len(inf) != target:
                continue
            inf = np.asarray(inf, int)
            assert np.isin(src, inf).all(), "nguồn nằm ngoài vùng nhiễm"
            out.append((inf, np.asarray(src, int))); ok += 1
        tk[k] = (ok, thu)
    return out, tk


def bao_cao(tk):
    """Chuỗi tóm tắt tỉ lệ chấp nhận và nhóm thiếu mẫu."""
    dong = [f"k={k}: {ok} mẫu / {thu} lần thử (chấp nhận {ok / max(thu, 1):.2%})" for k, (ok, thu) in tk.items()]
    thieu = [k for k, (ok, _) in tk.items() if ok == 0]
    if thieu:
        dong.append(f"NHÓM RỖNG (loại khỏi tuyên bố 'mọi k'): {thieu}")
    return "\n".join(dong)


if __name__ == "__main__":
    import scipy.sparse as sp
    rng = np.random.default_rng(0); n = 300
    B = sp.random(n, n, density=0.02, random_state=1, format="csr"); A = ((B + B.T) > 0).astype(float).tocsr()
    def si_toy(A, src, rng, target):  # SI đơn giản để tự kiểm
        inf = set(src.tolist())
        while len(inf) < target:
            fr = [v for u in inf for v in A[u].indices if v not in inf]
            if not fr: return None
            inf.add(int(rng.choice(fr)))
        return np.array(sorted(inf))
    S, tk = sinh_phan_tang(A, n, si_toy, rng, 30, 20)
    print(bao_cao(tk)); assert all(ok == 20 for ok, _ in tk.values())
