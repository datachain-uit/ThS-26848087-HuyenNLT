"""Ba baseline bắt buộc còn thiếu của E1 (QĐ24, Mục 7.4 Review 13/12), chuyển thể sang bài toán định vị đa nguồn.

1. Dawkins, Li & Xu (ICML 2021) — tập tin cậy cho NGUỒN DUY NHẤT (k = 1) dưới SI: với mỗi nút ứng viên s trong vùng nhiễm,
   mô phỏng Monte Carlo SI từ s tới đúng |I| nút, tính p-giá trị của thống kê kiểm định, giữ s nếu p > α.
   Thống kê dùng ở đây: tổng khoảng cách đường đi ngắn nhất từ s tới các nút nhiễm (dạng "ADT"); bài gốc có thêm
   ADiT và thủ thuật mượn mẫu — ghi trong DEVIATIONS là bản chuyển thể.
2. Podkopaev & Ramdas (UAI 2021) — conformal dưới lệch phân phối nhãn (ở đây: lệch phân phối k). Ngưỡng theo từng k
   (Mondrian) tự bền với lệch phân phối k (Eq. 10 bài gốc, khi P(X | k) bất biến). Cho phương pháp biên (G) dùng
   phân vị có trọng số w(k) = π_test(k)/π_cal(k), với π_test ước lượng bằng BBSE (ma trận nhầm lẫn của bộ phân loại k).
3. Cauchois, Gupta, Ali & Duchi (JASA 2024) — hiệu chỉnh bền trong quả cầu f-divergence bán kính ρ quanh phân phối điểm:
   dùng mức phân vị điều chỉnh 1 − α_ρ với g_{f,ρ}(1 − α_ρ) = 1 − α (Thm 1/Cor. 2.2 bài gốc); có KL, χ² và TV.

Mọi tập dự đoán đều ở dạng top-m độ sâu; kích thước đếm bằng thu_vien_chung/dem_kich_thuoc.py.
"""
import numpy as np
from scipy.optimize import brentq

# ----------------------------------------------------------------- tiện ích chung
def conf_q(x, a):
    x = np.sort(np.asarray(x, float)); n = len(x)
    if n == 0:
        return np.inf
    r = int(np.ceil((n + 1) * (1 - a) - 1e-12))
    return np.inf if r > n else x[r - 1]


def weighted_conf_q(scores, w_cal, w_test, a):
    """Phân vị conformal có trọng số (Tibshirani et al. 2019): điểm test mang khối lượng w_test tại +∞."""
    s = np.asarray(scores, float); w = np.asarray(w_cal, float)
    o = np.argsort(s); s, w = s[o], w[o]
    p = np.cumsum(w) / (w.sum() + w_test)
    j = np.searchsorted(p, 1 - a - 1e-12)
    return np.inf if j >= len(s) else s[j]


# ----------------------------------------------------------------- 2. Podkopaev & Ramdas
def bbse_prior(P_cal, k_cal, P_test, K):
    """BBSE (Lipton et al. 2018): giải C·π_test = μ̂, C[i,j] = P(k̂ = i | k = j) trên tập hiệu chỉnh; μ̂ = tần suất k̂ trên tập test.
    Trả về π_test ước lượng (chiếu về đơn hình)."""
    kh_cal = P_cal.argmax(1) + 1; kh_te = P_test.argmax(1) + 1
    C = np.zeros((K, K))
    for j in range(1, K + 1):
        s = k_cal == j
        if s.any():
            C[:, j - 1] = np.bincount(kh_cal[s] - 1, minlength=K) / s.sum()
    mu = np.bincount(kh_te - 1, minlength=K) / len(kh_te)
    pi, *_ = np.linalg.lstsq(C, mu, rcond=None)
    pi = np.clip(pi, 0, None)
    return pi / pi.sum() if pi.sum() > 0 else np.full(K, 1 / K)


def m_podkopaev_marginal(d_cal, k_cal, pi_test, a, K):
    """Phương pháp biên (G) có trọng số theo lệch phân phối k. Trả về ngưỡng độ sâu chung."""
    pi_cal = np.bincount(k_cal - 1, minlength=K) / len(k_cal)
    w = np.where(pi_cal[k_cal - 1] > 0, pi_test[k_cal - 1] / np.maximum(pi_cal[k_cal - 1], 1e-12), 0.0)
    return weighted_conf_q(d_cal, w, w.max() if len(w) else 1.0, a)


def m_mondrian_union(d_cal, k_cal, a, K):
    """Ngưỡng Union theo từng k — tự bền với lệch phân phối k (Podkopaev & Ramdas, Eq. 10)."""
    return max(conf_q(d_cal[k_cal == k], a) for k in range(1, K + 1))


# ----------------------------------------------------------------- 3. Cauchois et al.
def _g(f, rho, beta):
    """g_{f,ρ}(β) = inf{ z ∈ [0,1] : D_f(Bern(β) || Bern(z)) ≤ ρ } — độ phủ xấu nhất trong quả cầu."""
    if f == "tv":
        return max(beta - rho, 0.0)
    def div(z):
        z = min(max(z, 1e-12), 1 - 1e-12)
        if f == "kl":
            return beta * np.log(beta / z) + (1 - beta) * np.log((1 - beta) / (1 - z)) if 0 < beta < 1 else -np.log(z if beta == 1 else 1 - z)
        if f == "chi2":
            return (beta - z) ** 2 / z + (beta - z) ** 2 / (1 - z)
        raise ValueError(f)
    if div(1e-12) <= rho:
        return 0.0
    return brentq(lambda z: div(z) - rho, 1e-12, beta)


def cauchois_level(a, rho, f="kl"):
    """Mức phủ danh định cần dùng: β* sao cho g_{f,ρ}(β*) = 1 − α (∞ nếu không đạt được)."""
    target = 1 - a
    if _g(f, rho, 1.0 - 1e-12) < target:
        return 1.0
    return brentq(lambda b: _g(f, rho, b) - target, target, 1.0 - 1e-12)


def m_cauchois(d_cal, k_cal, a, K, rho, f="kl", per_k=True):
    """Ngưỡng bền: phân vị conformal ở mức 1 − α_ρ; per_k=True áp theo từng k rồi lấy max (bản Union bền)."""
    beta = cauchois_level(a, rho, f)
    aa = 1 - beta
    if per_k:
        return max(conf_q(d_cal[k_cal == k], aa) for k in range(1, K + 1))
    return conf_q(d_cal, aa)


# ----------------------------------------------------------------- 1. Dawkins et al.
def _bfs_dist(A, s):
    """Khoảng cách đường đi ngắn nhất từ s (đồ thị không trọng số, A dạng CSR)."""
    n = A.shape[0]; dist = np.full(n, -1, int); dist[s] = 0; fr = [s]
    while fr:
        nx = []
        for u in fr:
            for v in A.indices[A.indptr[u]:A.indptr[u + 1]]:
                if dist[v] < 0:
                    dist[v] = dist[u] + 1; nx.append(v)
        fr = nx
    return dist


def si_to_size(A, s, T, rng):
    """SI rời rạc: mỗi bước lây ngẫu nhiên một nút biên (đều theo cạnh biên), dừng khi đủ T nút."""
    inf = {s}; frontier = list(A.indices[A.indptr[s]:A.indptr[s + 1]])
    while len(inf) < T:
        frontier = [v for v in frontier if v not in inf]
        if not frontier:
            return None
        v = frontier[rng.integers(len(frontier))]
        inf.add(v); frontier.extend(A.indices[A.indptr[v]:A.indptr[v + 1]])
    return np.fromiter(inf, int)


def dawkins_set(A, I, a, rng, m=500, cand=None):
    """Tập tin cậy nguồn (k = 1, SI). Thống kê: tổng khoảng cách từ ứng viên s tới các nút nhiễm (càng nhỏ càng 'giống nguồn').
    p(s) = (1 + #{mô phỏng từ s có thống kê ≥ thống kê quan sát}) / (m + 1); giữ s nếu p(s) > α. Trả về (tập, p-giá trị)."""
    I = np.asarray(I, int); T = len(I); cand = I if cand is None else np.asarray(cand, int)
    keep, pv = [], {}
    for s in cand:
        d = _bfs_dist(A, s); obs = d[I].sum()
        sims = []
        for _ in range(m):
            J = si_to_size(A, s, T, rng)
            if J is not None:
                sims.append(d[J].sum())
        sims = np.asarray(sims)
        p = (1 + (sims >= obs).sum()) / (len(sims) + 1)
        pv[int(s)] = float(p)
        if p > a:
            keep.append(int(s))
    return np.asarray(keep, int), pv


# ----------------------------------------------------------------- tự kiểm
if __name__ == "__main__":
    import scipy.sparse as sp
    rng = np.random.default_rng(0)
    # Podkopaev: BBSE khôi phục prior khi bộ phân loại hoàn hảo
    K = 3; k_cal = rng.integers(1, K + 1, 3000); P_cal = np.eye(K)[k_cal - 1]
    k_te = rng.choice(np.arange(1, K + 1), 3000, p=[0.6, 0.3, 0.1]); P_te = np.eye(K)[k_te - 1]
    pi = bbse_prior(P_cal, k_cal, P_te, K); assert np.allclose(pi, [0.6, 0.3, 0.1], atol=0.03), pi
    # Cauchois: ρ = 0 thì không điều chỉnh; ρ > 0 thì mức tăng
    assert abs(cauchois_level(0.1, 0.0, "kl") - 0.9) < 1e-6 and cauchois_level(0.1, 0.05, "kl") > 0.9
    assert abs(cauchois_level(0.1, 0.02, "tv") - 0.92) < 1e-6
    # Dawkins: phủ nguồn thật ≈ ≥ 1 − α trên đồ thị nhỏ
    n = 120; B = sp.random(n, n, density=0.05, random_state=2, format="csr"); A = ((B + B.T) > 0).astype(float).tocsr()
    hit = tot = 0
    for t in range(30):
        s = int(rng.integers(n)); I = si_to_size(A, s, 15, rng)
        if I is None:
            continue
        S, _ = dawkins_set(A, I, 0.1, rng, m=100); tot += 1; hit += s in S
    print(f"Dawkins: phủ nguồn {hit}/{tot}"); assert hit / max(tot, 1) >= 0.75
    print("kiểm tra ok")
