"""QĐ23 Mục 5: phân phối độ phủ ở k xấu nhất của một phương pháp HỢP LỆ CHÍNH XÁC
dưới hai thiết kế đánh giá.

Mô hình: với split conformal hợp lệ chính xác (điểm liên tục), phủ có điều kiện theo tập hiệu
chỉnh C ~ Beta(r, n+1-r), r = ceil((1-a)(n+1)). Độ phủ quan sát trên m điểm kiểm tra ~ Binomial(m, C)/m.

Thiết kế J-K19 (kho hiệu chỉnh gần cố định, kho kiểm tra cố định): mỗi nhóm rút C MỘT lần,
phủ quan sát trên m điểm kiểm tra (gộp qua các lần lặp, kiểm tra lấy từ kho cố định), rồi min qua G nhóm.
Thiết kế J-K19b (xoay vòng): mỗi lần lặp rút C mới và m_iter điểm kiểm tra mới; lấy trung bình qua
B lần lặp rồi min qua G nhóm.

Tham số mặc định theo số của Review (n ≈ 373 hiệu chỉnh, m ≈ 267 kiểm tra mỗi k, 15 nhóm, a = 0.10).
Tự quyết định và ghi rõ trong báo cáo: giả định nào khớp với code jk19.py / jk19b.py.
"""
import argparse, math
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("--n", type=int, default=373)       # mẫu hiệu chỉnh mỗi nhóm
ap.add_argument("--m", type=int, default=267)       # mẫu kiểm tra mỗi nhóm (J-K19)
ap.add_argument("--groups", type=int, default=15)
ap.add_argument("--alpha", type=float, default=0.10)
ap.add_argument("--iters", type=int, default=50)    # số lần lặp B (J-K19b)
ap.add_argument("--m_iter", type=int, default=27)   # điểm kiểm tra mỗi nhóm mỗi lần lặp (J-K19b, ~400/15)
ap.add_argument("--reps", type=int, default=20000)
ap.add_argument("--thr", type=float, default=0.88)
ap.add_argument("--seed", type=int, default=0)
A = ap.parse_args()

rng = np.random.default_rng(A.seed)
r = math.ceil((1 - A.alpha) * (A.n + 1) - 1e-12)
a_, b_ = r, A.n + 1 - r

def summary(name, w):
    q5, q50, q95 = np.quantile(w, [0.05, 0.5, 0.95])
    print(f"{name}: trung bình {w.mean():.3f} | 5–95%: {q5:.3f}–{q95:.3f} | trung vị {q50:.3f} | "
          f"tỉ lệ ≥ {A.thr}: {(w >= A.thr).mean():.1%}")

# J-K19: C rút một lần mỗi nhóm
C = rng.beta(a_, b_, size=(A.reps, A.groups))
obs = rng.binomial(A.m, C) / A.m
summary("Thiết kế J-K19 (C cố định) ", obs.min(axis=1))

# J-K19b: C rút mới mỗi lần lặp, trung bình qua B lần lặp
cov = np.zeros((A.reps, A.groups))
for _ in range(A.iters):
    Ci = rng.beta(a_, b_, size=(A.reps, A.groups))
    cov += rng.binomial(A.m_iter, Ci) / A.m_iter
cov /= A.iters
summary("Thiết kế J-K19b (xoay vòng)", cov.min(axis=1))
print(f"\n(r = {r}, n = {A.n}, E[C] = {r/(A.n+1):.4f}, sd(C) ≈ {math.sqrt(a_*b_/((a_+b_)**2*(a_+b_+1))):.4f})")
