"""Đợt 10 (mô phỏng): phủ dư của PIc-FC có bằng giá của việc lấy max trên "số nhóm hiệu dụng" hay không.
Giao thức: GIAO_THUC_DOT10_SO_NHOM_HIEU_DUNG.md. Chạy: python dot10_so_nhom_hieu_dung.py [--lo=I/N] [--thu]; gộp: --bao-cao. Ngắt giữa chừng thì chạy lại cùng lệnh."""
import os, sys, json, time, glob, itertools, hashlib
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np
from scipy.stats import beta

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import dot7_mo_phong as D7  # noqa: E402  (dùng lại fit_mu, chuan_hoa, vo_huong, q_conf; không sửa tệp đợt 7)
F = D7.F

THU = "--thu" in sys.argv; RES = os.path.join(HERE, "results", *(["_ban_chay_thu_may_ao"] if THU else [])); os.makedirs(RES, exist_ok=True)
opt = lambda n, d: next((a.split("=", 1)[1] for a in sys.argv if a.startswith(f"--{n}=")), d)
LO, NLO = (int(v) for v in opt("lo", "0/1").split("/")); ALPHA = 0.10; MM = D7.MM; N_TE = 60; GOC = 2 if THU else 71000
KS, NKS, SIG, MH = (5, 15, 30), (30, 90, 240), (0.3, 1.0, 2.5, 6.0), ("dung", "sai")
CHINH = [(K, n, s, h, 1.0) for K in KS for s in SIG for h in MH for n in NKS]                     # 72 cấu hình chính, độ khác nhau giữa nhóm như đợt 7
PHU = [(15, 90, s, "dung", w) for s in SIG for w in (0.0, 1.5)]                                   # 8 cấu hình phụ: nhóm giống hệt nhau (0) và khác nhau gấp 1,5 lần
KHOI = [(15, n, m, "khoi", 1.0) for m in (1, 3, 5, 15) for n in NKS]                                # 12 cấu hình khối: x cho biết k thuộc khối nào, trong khối thì không phân biệt được
R = lambda K: 4 if THU else {5: 200, 15: 100, 30: 60}[K]
PP = ("O", "PIc", "PIc_FC2", "PIc_FC2m"); DO = ("simpson", "exp_entropy", "nghich_dao_max")
MIN = 4                                                            # PIc_FC2: lưới nhân tử gốc của fcport2; PIc_FC2m: mỗi bậc lưới chia 4, chỉ chạy khi K ≤ 15 vì tốn giờ máy
SHA = {f: hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest()[:16] for f in ("GIAO_THUC_DOT10_SO_NHOM_HIEU_DUNG.md", "fcport2.py", "dot7_mo_phong.py", "dot10_so_nhom_hieu_dung.py")}


def sinh(r, k, K, sig, w):
    """Như dot7_mo_phong.sinh; w = 1 cho đúng bộ sinh đợt 7, w = 0 thì mọi nhóm có cùng phân phối của d, w = 1,5 thì khoảng cách giữa các nhóm gấp 1,5 lần."""
    n = len(k); nI = r.integers(10, 41, n); z = r.normal(k, sig); m = np.arange(MM)[None, None, :]; c = (K + 1) / 2
    a = np.exp(-1.2 + w * np.linspace(-0.6, 0.6, K)[None, :] + w * 0.6 / (K - 1) * (z[:, None] - c))
    def mh(a, s):
        Fm = np.minimum(m / nI[:, None, None], 1.0) ** a[:, :, None]; Fm[:, :, 0] = 0.0
        l = -0.5 * ((z[:, None] - np.arange(1, K + 1)) / s) ** 2; p = np.exp(l - l.max(1, keepdims=True)); p /= p.sum(1, keepdims=True)
        return Fm, 0.9 * p + 0.01
    Fd, _ = mh(a, sig); d = np.maximum(1, np.argmax(Fd[np.arange(n), k - 1] >= r.random(n)[:, None], axis=1)); S = np.minimum(np.arange(MM)[None, :], nI[:, None]).astype(float)
    lech = 0.4 * np.where(np.arange(K) % 2 == 0, 1.0, -1.0)
    return {"dung": mh(a, sig), "sai": mh(a * np.exp(lech)[None, :], 1.5 * sig)}, S, d, nI


def sinh_khoi(r, k, K, m):
    """Mô hình khối: K nhóm chia thành K/m khối liên tiếp, x cho biết đúng khối; trong khối mọi nhóm có cùng F và cùng trọng số 1/m. u là tín hiệu liên tục của x, chỉ để tránh hòa điểm."""
    n = len(k); nI = r.integers(10, 41, n); b = (k - 1) // m; u = r.normal(size=n); lb = np.linspace(-0.6, 0.6, K // m) if m < K else np.zeros(1)
    a = np.exp(-1.2 + lb[b] + 0.3 * u); f = np.minimum(np.arange(MM)[None, :] / nI[:, None], 1.0) ** a[:, None]; f[:, 0] = 0.0
    d = np.maximum(1, np.argmax(f >= r.random(n)[:, None], axis=1)); S = np.minimum(np.arange(MM)[None, :], nI[:, None]).astype(float)
    Fm = np.repeat(f[:, None, :], K, axis=1); W = (np.arange(K)[None, :] // m == b[:, None]) / m
    return {"khoi": (Fm, W)}, S, d, nI


def so_nhom(W):
    """Ba cách đo số nhóm hiệu dụng từ trọng số của mô hình (chưa chia π), trung bình trên tập tổng thể. Không dùng tập hiệu chỉnh, không dùng kết quả phủ."""
    p = W / W.sum(1, keepdims=True); H = -(p * np.log(np.where(p > 0, p, 1.0))).sum(1)
    return dict(simpson=float((1 / (p ** 2).sum(1)).mean()), exp_entropy=float(np.exp(H).mean()), nghich_dao_max=float((1 / p.max(1)).mean()))


def khop_mu(W, Fm, S, K):
    """Nhân tử tổng thể như đợt 7 (120 vòng); chưa hội tụ thì tăng số vòng."""
    for v in (120, 500, 2000):
        try:
            return D7.fit_mu(W, Fm, S, K, iters=v)
        except AssertionError as e:
            loi = e
    raise loi


def luoi_min(mu):
    """Cùng khoảng với fcport2.grid2 và chứa mọi mức của lưới gốc, mỗi bậc chia MIN phần (8,7% → 2,1%)."""
    return np.concatenate([[0.0], float(np.max(mu)) * np.exp(np.linspace(-10.0, 6.0, 192 * MIN + 1))])


_U = np.linspace(0.3, 1.0, 14001)
def gia_max(n, K):
    """E[max của K biến Beta(r, n+1−r)], r = ⌈(n+1)(1−α)⌉; K thực ≥ 1."""
    r = int(np.ceil((n + 1) * (1 - ALPHA) - 1e-12)); return float(1 - np.trapezoid(beta(r, n + 1 - r).cdf(_U) ** K, _U))


def tuong_duong(n, phu):
    """Số nhóm K* sao cho gia_max(n, K*) = phu (tìm nhị phân theo log K, chặn trong [1; 1000])."""
    lo, hi = 0.0, np.log(1000.0)
    if phu <= gia_max(n, 1.0): return 1.0
    if phu >= gia_max(n, 1000.0): return 1000.0
    for _ in range(40):
        mid = (lo + hi) / 2; lo, hi = (mid, hi) if gia_max(n, np.exp(mid)) < phu else (lo, mid)
    return float(np.exp((lo + hi) / 2))


def chay(cfg):
    K, nk, sig, mh, w = cfg; F.K = K; i0 = 9000 + sig if mh == "khoi" else KS.index(K) * 1000 + SIG.index(sig) * 100 + int(10 * w)          # cùng dữ liệu cho hai mô hình và cho mọi n_k
    tao = (lambda r, k: sinh_khoi(r, k, K, sig)) if mh == "khoi" else (lambda r, k: sinh(r, k, K, sig, w))
    rp = np.random.default_rng([GOC, i0]); kp = np.repeat(np.arange(1, K + 1), 6000 // K); mp, Sp, _, _ = tao(rp, kp); pi = {h: W.mean(0) for h, (_, W) in mp.items()}
    nh = so_nhom(mp[mh][1]); mp = D7.chuan_hoa(mp, pi); mu = khop_mu(mp[mh][1], mp[mh][0], Sp, K)
    size = {p: [] for p in PP}; cov = {p: [] for p in PP}; t0 = time.time()
    for t in range(R(K)):
        r = np.random.default_rng([GOC, i0, t + 1]); kc = np.repeat(np.arange(1, K + 1), max(NKS)); mc, Sc, dc, _ = tao(r, kc); mc = D7.chuan_hoa(mc, pi)
        kt = r.permutation(np.resize(np.arange(1, K + 1), N_TE)); mt, St, dt, nI = tao(r, kt); mt = D7.chuan_hoa(mt, pi)
        giu = np.concatenate([np.nonzero(kc == k)[0][:nk] for k in range(1, K + 1)]); kc, Sc, dc = kc[giu], Sc[giu], dc[giu]
        G, Gt = mc[mh][1][giu][:, :, None] * mc[mh][0][giu], mt[mh][1][:, :, None] * mt[mh][0]; q = np.array([D7.q_conf(dc[kc == k], nk) for k in range(1, K + 1)])
        m_ = {"O": q[kt - 1], "PIc": D7.vo_huong(mu, G, Sc, dc, kc, Gt, St, K)}
        for v, S in (("PIc_FC2", None), ("PIc_FC2m", luoi_min(mu)))[:2 if K <= 15 else 1]:
            m_[v] = F.FC(F.Tens(G, Sc, dc, kc), mu, S=S, repair=True).predict(F.Tens(Gt, St, dt, kt), np.arange(N_TE), ks=range(K))[0]
        for p, v in m_.items():
            size[p].append(float(np.minimum(v, nI).mean())); cov[p].append(float((dt <= v).mean()))
    return dict(id=str(cfg), K=K, nk=nk, sig=sig, mh=mh, w=w, sha=SHA, nhom=nh, size=size, cov=cov, giay=time.time() - t0)


def tep(i="*"):
    return os.path.join(RES, f"dot10_{'thu_' if THU else ''}lo{i}.jsonl")


def doc():
    A = {}
    for f in sorted(glob.glob(tep())):
        for l in open(f, encoding="utf-8"):
            try:
                x = json.loads(l)
            except json.JSONDecodeError:
                continue
            if x["sha"] == SHA: A[(x["K"], x["nk"], x["sig"], x["mh"], x["w"])] = x
    return A


def danh_gia(A, v):
    """L1–L3 cho một bản PIc-FC (v = PIc_FC2: 72 cấu hình; v = PIc_FC2m: 48 cấu hình K ≤ 15)."""
    KV = KS if v == "PIc_FC2" else KS[:2]; day_du = [c for c in CHINH if c[0] in KV]; c1 = [c for c in day_du if c in A]; N, TT = len(c1), len(day_du); can, can3 = (65, 18) if v == "PIc_FC2" else (43, 12); du = N == TT
    phu = {c: float(np.mean(A[c]["cov"][v])) for c in A if A[c]["cov"][v]}; E = {d: np.array([phu[c] - gia_max(c[1], A[c]["nhom"][d]) for c in c1]) for d in DO}; E["K that"] = np.array([phu[c] - gia_max(c[1], c[0]) for c in c1])
    luoi = np.exp(np.linspace(0, np.log(60), 60)); bang = np.array([[phu[c] - gia_max(c[1], g) for c in c1] for g in luoi]); jb = int(np.abs(bang).mean(1).argmin()); E["hang so tot nhat"] = bang[jb]
    idx = np.random.default_rng(72000).integers(0, N, (4000, N)); e0 = np.abs(E["simpson"]); hieu = {k: (float((e0 - np.abs(E[k])).mean()), *np.quantile((e0 - np.abs(E[k]))[idx].mean(1), [0.025, 0.975])) for k in ("K that", "hang so tot nhat")}
    td = {(K, s, h): {n: tuong_duong(n, phu[(K, n, s, h, 1.0)]) for n in NKS if (K, n, s, h, 1.0) in c1} for K in KV for s in SIG for h in MH}; ts = [b[240] / b[30] for b in td.values() if 240 in b and 30 in b]
    pq = lambda ok: "chưa đủ cấu hình" if not du else "ĐẠT" if ok else "KHÔNG đạt"; trong = int((e0 <= 0.015).sum()); on = sum(2 / 3 <= x <= 1.5 for x in ts)
    L = {"L1": (f"sai số tuyệt đối trung bình {100 * e0.mean():.2f} điểm phần trăm (cần ≤ 0,60); {trong}/{N} cấu hình lệch ≤ 1,5 điểm (cần ≥ {can}/{TT})", pq(e0.mean() <= 0.006 and trong >= can)),
         "L2": ("; ".join(f"so với {'K thật' if k == 'K that' else 'hằng số tốt nhất'}: hiệu sai số {100 * x[0]:+.2f} [{100 * x[1]:+.2f}; {100 * x[2]:+.2f}]" for k, x in hieu.items()) + " (cần cả hai cận trên < 0)", pq(all(x[2] < 0 for x in hieu.values()))),
         "L3": (f"{on}/{len(ts)} bộ (K, σ, mô hình) có K*(240)/K*(30) trong [0,67; 1,50] (cần ≥ {can3})", pq(on >= can3))}
    return dict(c1=c1, phu=phu, E=E, hs=float(luoi[jb]), L=L)


def tong_hop(A):
    """L1–L3 cho từng bản; L4 cho PIc (72 cấu hình chính); L5 cho mô hình khối, đọc trên bản lưới mịn."""
    T = {v: danh_gia(A, v) for v in ("PIc_FC2m", "PIc_FC2")}; pic = {c: float(np.mean(A[c]["cov"]["PIc"])) for c in A}; c1 = T["PIc_FC2"]["c1"]; ep = np.array([pic[c] - gia_max(c[1], c[0]) for c in c1]); t4 = int(((ep >= -0.005) & (ep <= 0.02)).sum())
    L4 = (f"{t4}/{len(c1)} cấu hình có phủ của PIc trừ công thức với K thật trong [−0,5; +2,0] điểm (cần ≥ 65/72); trung bình {100 * ep.mean():+.2f}", "chưa đủ cấu hình" if len(c1) < 72 else "ĐẠT" if t4 >= 65 else "KHÔNG đạt")
    ck = [c for c in KHOI if c in A]; ek = np.array([T["PIc_FC2m"]["phu"][c] - gia_max(c[1], c[2]) for c in ck]) if ck else np.array([9.0]); t5 = int((np.abs(ek) <= 0.015).sum())
    L5 = (f"mô hình khối: sai số tuyệt đối trung bình {100 * np.abs(ek).mean():.2f} điểm (cần ≤ 1,00); {t5}/{len(ck)} cấu hình lệch ≤ 1,5 điểm (cần ≥ 11/12)", "chưa đủ cấu hình" if len(ck) < len(KHOI) else "ĐẠT" if np.abs(ek).mean() <= 0.010 and t5 >= 11 else "KHÔNG đạt")
    return dict(T, pic=pic, L4=L4, L5=L5)


def bao_cao():
    A = doc(); T = tong_hop(A); vn = lambda v, n=3: f"{v:.{n}f}".replace(".", ","); o = lambda c, p: f"{vn(float(np.mean(A[c]['cov'][p])))} ±{vn(float(np.std(A[c]['cov'][p], ddof=1) / np.sqrt(len(A[c]['cov'][p]))))}" if A[c]["cov"][p] else "–"; TB = {"PIc_FC2m": "bản lưới mịn", "PIc_FC2": "bản lưới gốc"}; ti = lambda c, p: vn(np.mean(A[c]["size"][p]) / np.mean(A[c]["size"]["PIc"])) if A[c]["size"][p] else "–"
    B = [f"# Kết quả đợt 10: phủ dư và số nhóm hiệu dụng{' — CHẠY THỬ, không tính kết quả' if THU else ''}", "", f"Sinh tự động từ {len(T['PIc_FC2']['c1'])}/72 cấu hình chính, {sum(c in A for c in KHOI)}/12 cấu hình khối và {sum(c in A for c in PHU)}/8 cấu hình phụ. SHA: {SHA}.", "", "## Kết luận theo quy tắc đã khóa", ""]
    B += [f"- **{k}, {TB[v]}: {x[1]}.** {x[0].replace('.', ',')}." for v in TB for k, x in T[v]["L"].items()] + [f"- **{k}: {T[k][1]}.** {T[k][0].replace('.', ',')}." for k in ("L4", "L5")]
    for v in TB:
        TEN = {"simpson": "K_hd = 1/Σp² (đã khóa)", "exp_entropy": "exp(entropy)", "nghich_dao_max": "1/max p", "K that": "K thật", "hang so tot nhat": f"hằng số {vn(T[v]['hs'], 1)} nhóm, chọn sau khi xem kết quả"}
        B += ["", f"## Sai số dự báo phủ của PIc-FC, {TB[v]} (điểm phần trăm)", "", "| Dự báo | Trung bình | Trung bình tuyệt đối | Lớn nhất |", "|---|---|---|---|"] + [f"| {TEN[k]} | {vn(100 * x.mean(), 2)} | {vn(100 * np.abs(x).mean(), 2)} | {vn(100 * np.abs(x).max(), 2)} |" for k, x in T[v]["E"].items()]
    B += ["", "## Từng cấu hình", "", "| K | σ | Mô hình | Khác nhóm | n_k | 1/Σp² | Dự báo D(n_k, 1/Σp²) | Phủ lưới mịn (±SE) | Phủ lưới gốc (±SE) | Phủ PIc (±SE) | D(n_k, K) | Phủ O | Kích thước lưới mịn/PIc | Lưới gốc/PIc |", "|" + "---|" * 14]
    B += [f"| {c[0]} | {vn(c[2], 1)} | {c[3]} | {vn(c[4], 1)} | {c[1]} | {vn(A[c]['nhom']['simpson'], 2)} | {vn(gia_max(c[1], A[c]['nhom']['simpson']))} | {o(c, 'PIc_FC2m')} | {o(c, 'PIc_FC2')} | {o(c, 'PIc')} | {vn(gia_max(c[1], c[0]))} | {vn(float(np.mean(A[c]['cov']['O'])))} | {ti(c, 'PIc_FC2m')} | {ti(c, 'PIc_FC2')} |" for c in CHINH + PHU if c in A]
    B += ["", "## Mô hình khối (K = 15, x cho biết khối có m nhóm)", "", "| m | n_k | D(n_k, m) | Phủ lưới mịn (±SE) | Phủ lưới gốc (±SE) | Phủ PIc (±SE) | D(n_k, 15) | Phủ O | Kích thước lưới mịn/PIc | Lưới gốc/PIc |", "|" + "---|" * 10]
    B += [f"| {c[2]} | {c[1]} | {vn(gia_max(c[1], c[2]))} | {o(c, 'PIc_FC2m')} | {o(c, 'PIc_FC2')} | {o(c, 'PIc')} | {vn(gia_max(c[1], 15))} | {vn(float(np.mean(A[c]['cov']['O'])))} | {ti(c, 'PIc_FC2m')} | {ti(c, 'PIc_FC2')} |" for c in KHOI if c in A]
    f = os.path.join(RES if THU else HERE, "KET_QUA_DOT10_thu.md" if THU else "KET_QUA_DOT10.md"); open(f, "w", encoding="utf-8").write("\n".join(B) + "\n"); print("\n".join(B[:16]))


if __name__ == "__main__":
    if "--bao-cao" in sys.argv:
        bao_cao(); sys.exit()
    co = set(doc()); ds = [c for i, c in enumerate(CHINH + KHOI + PHU) if i % NLO == LO and c not in co]; t0 = time.time(); print(f"còn {len(ds)} cấu hình, SHA {SHA}", flush=True)
    for c in ds:
        x = chay(c)
        with open(tep(LO), "a", encoding="utf-8") as f:
            f.write("\n" * (f.tell() > 0) + json.dumps(x))
        print(f"  {c}: nhóm hiệu dụng {x['nhom']['simpson']:.2f} phủ PIc-FC {np.mean(x['cov']['PIc_FC2']):.3f} PIc {np.mean(x['cov']['PIc']):.3f} ({x['giay']:.0f}s, tổng {time.time() - t0:.0f}s)", flush=True)
    print("xong", flush=True)
