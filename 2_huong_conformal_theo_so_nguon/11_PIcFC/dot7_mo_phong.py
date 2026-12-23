"""Đợt 7A (mô phỏng có kiểm soát): PIc-FC có lợi khi nào và vì sao. Giao thức: GIAO_THUC_DOT7_MO_PHONG.md.
Chạy: python dot7_mo_phong.py [--lo=I/N] [--thu]; gộp: python dot7_mo_phong.py --bao-cao. Ngắt giữa chừng thì chạy lại cùng lệnh."""
import os, sys, json, time, glob, itertools, hashlib
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.append(HERE)
import fcport2 as F  # noqa: E402

RES = os.path.join(HERE, "results"); THU = "--thu" in sys.argv
opt = lambda n, d: next((a.split("=", 1)[1] for a in sys.argv if a.startswith(f"--{n}=")), d)
LO, NLO = (int(v) for v in opt("lo", "0/1").split("/")); ALPHA = 0.10; MM = 41
KS, NKS, SIG, MH = (5, 15), (20, 40, 80, 160), (0.5, 1.5, 4.0), ("dung", "sai")
R, N_TE = (6 if THU else 200), 60                                          # 60 điểm mỗi thế giới, chia đều theo k
N_X = 120                                                                  # số mẫu có nhãn mỗi k của tập học X (như dữ liệu dev), dùng cho TACH_X
SHA = {f: hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest()[:16] for f in ("GIAO_THUC_DOT7_MO_PHONG.md", "fcport2.py", "dot7_mo_phong.py")}
PP = ("O", "Union", "PIc", "TACH", "TACH_X", "PIc_FC2", "LT")


def sinh(r, k, K, sig):
    """z | k ~ N(k, sig²); |I| đều trên 10..40; d | x, k có F_k(m) = (m/|I|)^{a_k(z)}. Trả về mô hình đúng và mô hình sai (F̂, ŵ)."""
    n = len(k); nI = r.integers(10, 41, n); z = r.normal(k, sig); m = np.arange(MM)[None, None, :]; c = (K + 1) / 2
    a = np.exp(np.linspace(-1.8, -0.6, K)[None, :] + 0.6 / (K - 1) * (z[:, None] - c))
    def mh(a, s):
        Fm = np.minimum(m / nI[:, None, None], 1.0) ** a[:, :, None]; Fm[:, :, 0] = 0.0
        l = -0.5 * ((z[:, None] - np.arange(1, K + 1)) / s) ** 2; p = np.exp(l - l.max(1, keepdims=True)); p /= p.sum(1, keepdims=True)
        return Fm, 0.9 * p + 0.01                                            # chưa chia trung bình; chia trong chuan_hoa()
    Fd, _ = mh(a, sig); d = np.maximum(1, np.argmax(Fd[np.arange(n), k - 1] >= r.random(n)[:, None], axis=1)); S = np.minimum(np.arange(MM)[None, :], nI[:, None]).astype(float)
    lech = 0.4 * np.where(np.arange(K) % 2 == 0, 1.0, -1.0)                       # mô hình sai: số mũ lệch xen kẽ theo k, posterior k quá phẳng
    return {"dung": mh(a, sig), "sai": mh(a * np.exp(lech)[None, :], 1.5 * sig)}, S, d, nI


def chuan_hoa(m, pi):
    """w_k(x) = (0,9·p̂_k + 0,01)/π_k như dữ liệu dev; π_k = trung bình của tử số trên tập tổng thể, tính riêng cho từng mô hình. Không chia thì mô hình sai có nhóm không thể đạt mức phủ 0,90 và μ phân kỳ."""
    return {h: (Fm, W / pi[h]) for h, (Fm, W) in m.items()}


def fit_mu(W, Fm, S, K, iters=120, eta=2.0):
    """Như picond.fit_mu: nhân tử để độ phủ theo mô hình bằng 1 − α ở mọi nhóm (không dùng nhãn)."""
    mu = np.full(K, 100.0); n = np.arange(len(W))
    for _ in range(iters):
        mi = F.am(np.einsum("ik,ikm->im", W * mu, Fm) - S); mu = mu * np.exp(eta * ((1 - ALPHA) - (W * Fm[n, :, mi]).mean(0)))
    mi = F.am(np.einsum("ik,ikm->im", W * mu, Fm) - S); phu = (W * Fm[n, :, mi]).mean(0); assert phu.min() >= 1 - ALPHA - 0.005, f"μ chưa hội tụ: phủ theo mô hình thấp nhất {phu.min():.3f}"          # nhóm được phủ thừa thì μ_k tiến về 0, đúng với nghiệm tối ưu
    return mu


def q_conf(v, n):
    r = int(np.ceil((n + 1) * (1 - ALPHA) - 1e-12)); return np.inf if r > n else np.sort(v)[r - 1]


def vo_huong(th, G, S, d, k, Gt, St, K, buoc=22):
    """Quy tắc với nhân tử θ cố định: một ngưỡng vô hướng t nhỏ nhất đủ phủ ở mọi nhóm (tương đương lấy max các ngưỡng theo k), tìm nhị phân trên [1e-3, 1e3]. Trả về m của điểm kiểm tra."""
    A, At = np.einsum("ikm,k->im", G, th), np.einsum("ikm,k->im", Gt, th); n = np.bincount(k, minlength=K + 1)[1:]; r = np.ceil((n + 1) * (1 - ALPHA) - 1e-12); inf = np.full(len(At), np.inf)
    ok = lambda t: (np.bincount(k[d <= F.am(t * A - S)], minlength=K + 1)[1:] >= r).all(); lo, hi = np.log(1e-3), np.log(1e3)
    if (r > n).any() or not ok(np.exp(hi)):
        return inf
    for _ in range(buoc):
        mid = (lo + hi) / 2; lo, hi = (lo, mid) if ok(np.exp(mid)) else (mid, hi)
    return F.am(np.exp(hi) * At - St).astype(float)


def nhan_tu(G, S, d, k, mu):
    """Khớp K nhân tử trên một tập có nhãn bằng đúng bộ giải của PIc-FC2 (không có điểm kiểm tra)."""
    fc = F.FC(F.Tens(G, S, d, k), mu, repair=True); _, gi = fc.advance(0, fc.gi0, -1); return fc.S64[list(gi)]


def chay(cfg):
    K, nk, sig, mh = cfg; F.K = K; i0 = KS.index(K) * 1000 + SIG.index(sig) * 100          # cùng dữ liệu cho hai mô hình và cho mọi n_k (tập nhỏ nằm trong tập lớn)
    rp = np.random.default_rng([1 if THU else 41000, i0]); kp = np.repeat(np.arange(1, K + 1), 6000 // K); mp, Sp, _, _ = sinh(rp, kp, K, sig); pi = {h: W.mean(0) for h, (_, W) in mp.items()}; mp = chuan_hoa(mp, pi)
    mu = {h: fit_mu(mp[h][1], mp[h][0], Sp, K) for h in ("dung", mh)}
    out = {p: np.zeros(R) for p in PP}; cov = {p: np.zeros((R, K), int) for p in PP}; tg = 0.0; pp = 0.0
    for w in range(R):
        r = np.random.default_rng([1 if THU else 41000, i0, w + 1]); kc = np.repeat(np.arange(1, K + 1), max(NKS)); mc, Sc, dc, _ = sinh(r, kc, K, sig); mc = chuan_hoa(mc, pi)
        kt = r.permutation(np.resize(np.arange(1, K + 1), N_TE)); mt, St, dt, nI = sinh(r, kt, K, sig); mt = chuan_hoa(mt, pi); kx = np.repeat(np.arange(1, K + 1), N_X); mx, Sx, dx, _ = sinh(r, kx, K, sig); mx = chuan_hoa(mx, pi)
        giu = np.concatenate([np.nonzero(kc == k)[0][:nk] for k in range(1, K + 1)]); kc, Sc, dc = kc[giu], Sc[giu], dc[giu]
        Fc, Wc = mc[mh][0][giu], mc[mh][1][giu]; Ft, Wt = mt[mh]; G, Gt = Wc[:, :, None] * Fc, Wt[:, :, None] * Ft; m_ = {}
        q = np.array([q_conf(dc[kc == k], nk) for k in range(1, K + 1)]); m_["O"] = q[kt - 1]; m_["Union"] = np.full(N_TE, q.max())
        m_["PIc"] = vo_huong(mu[mh], G, Sc, dc, kc, Gt, St, K)
        # tách đôi: khớp K nhân tử trên nửa đầu, một ngưỡng vô hướng + max theo nhóm trên nửa sau
        nua = np.concatenate([np.nonzero(kc == k)[0][: nk // 2] for k in range(1, K + 1)]); b = np.zeros(len(kc), bool); b[nua] = True
        m_["TACH"] = vo_huong(nhan_tu(G[b], Sc[b], dc[b], kc[b], mu[mh]), G[~b], Sc[~b], dc[~b], kc[~b], Gt, St, K)
        # khớp K nhân tử trên tập học X (120 mẫu mỗi k, độc lập với tập hiệu chỉnh), dành cả tập hiệu chỉnh cho ngưỡng vô hướng
        m_["TACH_X"] = vo_huong(nhan_tu(mx[mh][1][:, :, None] * mx[mh][0], Sx, dx, kx, mu[mh]), G, Sc, dc, kc, Gt, St, K)
        t = time.time(); fc = F.FC(F.Tens(G, Sc, dc, kc), mu[mh], repair=True); m_["PIc_FC2"], _ = fc.predict(F.Tens(Gt, St, dt, kt), np.arange(N_TE), ks=range(K)); tg += time.time() - t
        Fd, Wd = mt["dung"]; m_["LT"] = F.am(np.einsum("ikm,k->im", Wd[:, :, None] * Fd, mu["dung"]) - St).astype(float)      # quy tắc lý tưởng: mô hình và nhân tử tổng thể đúng
        for p, v in m_.items():
            out[p][w] = np.minimum(v, nI).mean(); cov[p][w] = np.bincount(kt[dt <= v] - 1, minlength=K)
        pr = Wt * pi[mh]; pr = pr / pr.sum(1, keepdims=True); pp += float(np.exp(-(pr * np.log(pr)).sum(1)).mean()) / R                       # số nhóm hiệu dụng exp(entropy) theo mô hình
    return dict(id=str(cfg), K=K, nk=nk, sig=sig, mh=mh, sha=SHA, size={p: out[p].tolist() for p in PP}, cov={p: cov[p].tolist() for p in PP}, nhom_hd=pp, ms=1000 * tg / (R * N_TE))


def tep(i="*"):
    return os.path.join(RES, f"dot7_{'thu_' if THU else ''}lo{i}.jsonl")


def doc():
    """Chỉ nhận dòng đọc được và chạy bằng đúng bản code, giao thức hiện tại (dòng cụt do bị ngắt giữa chừng thì bỏ, cấu hình đó sẽ chạy lại)."""
    A = []
    for f in sorted(glob.glob(tep())):
        for l in open(f, encoding="utf-8"):
            try:
                x = json.loads(l)
            except json.JSONDecodeError:
                continue
            A += [x] if x["sha"] == SHA else []
    return A


def bao_cao():
    A = {(x["K"], x["nk"], x["sig"], x["mh"]): x for x in doc()}; vn = lambda v, n=3: f"{v:.{n}f}".replace(".", ","); idx = np.random.default_rng(43000).integers(0, R, (4000, R))
    bt = {c: {p: np.array(x["size"][p])[idx].mean(1) for p in PP} for c, x in A.items()}; tb = {c: {p: float(np.mean(x["size"][p])) for p in PP} for c, x in A.items()}
    ts = lambda c, a, b: (tb[c][a] / tb[c][b], *np.quantile(bt[c][a] / bt[c][b], [0.025, 0.975])); ci = lambda v: f"{vn(v[0])} [{vn(v[1])}; {vn(v[2])}]"
    def hieu(c1, c2):                               # hiệu tỉ số FC2/PIc giữa hai ô; cùng thế giới khi chỉ khác n_k hoặc mô hình
        return tb[c1]["PIc_FC2"] / tb[c1]["PIc"] - tb[c2]["PIc_FC2"] / tb[c2]["PIc"], *np.quantile(bt[c1]["PIc_FC2"] / bt[c1]["PIc"] - bt[c2]["PIc_FC2"] / bt[c2]["PIc"], [0.025, 0.975])
    ck = {c: {p: np.array(x["cov"][p]) * x["K"] / N_TE for p in PP} for c, x in A.items()}                 # độ phủ từng thế giới × từng k
    wk = lambda c, p: float(ck[c][p].mean(0).min())
    L = [f"# Kết quả đợt 7A: mô phỏng có kiểm soát{' — CHẠY THỬ, không tính kết quả' if THU else ''}", "", f"Sinh tự động từ {len(A)}/48 cấu hình, {R} thế giới mỗi cấu hình. SHA: {SHA}.", "",
         "| K | σ | Nhóm hiệu dụng | Mô hình | n_k | FC2/PIc [CI95] | FC2/TACH [CI95] | FC2/TACH_X [CI95] | FC2/Union | PIc/LT | FC2/LT | O/LT | Phủ k xấu nhất FC2 | PIc | TACH | TACH_X | ms/điểm |", "|" + "---|" * 17]
    for c in sorted(A, key=lambda c: (c[0], c[2], c[3], c[1])):
        K, nk, s, mh = c; x = A[c]; L.append(f"| {K} | {vn(s, 1)} | {vn(x['nhom_hd'], 1)} | {mh} | {nk} | {ci(ts(c, 'PIc_FC2', 'PIc'))} | {ci(ts(c, 'PIc_FC2', 'TACH'))} | {ci(ts(c, 'PIc_FC2', 'TACH_X'))} | {vn(ts(c, 'PIc_FC2', 'Union')[0])} | " + " | ".join(vn(ts(c, p, "LT")[0]) for p in ("PIc", "PIc_FC2", "O")) + f" | {vn(wk(c, 'PIc_FC2'))} | {vn(wk(c, 'PIc'))} | {vn(wk(c, 'TACH'))} | {vn(wk(c, 'TACH_X'))} | {vn(x['ms'], 1)} |")
    def dem(ten, cap, can):
        co = [(a, b) for a, b in cap if a in A and b in A]; v = [hieu(a, b) for a, b in co]; d = sum(x[2] < 0 for x in v); L.append(f"- **{ten}:** {d}/{len(co)} so sánh có cận trên CI95 < 0 (cần ≥ {can}/{len(cap)}) → {'ủng hộ' if d >= can and len(co) == len(cap) else 'chưa đủ ô' if len(co) < len(cap) else 'không ủng hộ'}. Trung vị hiệu {vn(float(np.median([x[0] for x in v])) if v else float('nan'))}.")
    L += ["", "## Kết luận theo quy tắc đã khóa", ""]
    dem("G1 (lợi ích tăng khi n_k giảm: n_k = 20 so với 160)", [((K, 20, s, h), (K, 160, s, h)) for K in KS for s in SIG for h in MH], 8)
    dem("G2 (lợi ích tăng theo số nhóm: K = 15 so với 5)", [((15, n, s, h), (5, n, s, h)) for n in (20, 40) for s in SIG for h in MH], 8)
    dem("G3 (lợi ích lớn hơn khi k dễ đoán: σ = 0,5 so với 4)", [((K, n, 0.5, h), (K, n, 4.0, h)) for K in KS for n in NKS for h in MH], 11)
    dem("G4 (lợi ích lớn hơn khi mô hình sai, n_k = 160)", [((K, 160, s, "sai"), (K, 160, s, "dung")) for K in KS for s in SIG], 4)
    g5 = [ts(c, "PIc_FC2", min(("TACH", "TACH_X"), key=lambda p: tb[c][p])) for c in A]; d = sum(v[2] < 1 for v in g5); L.append(f"- **G5 (nhỏ hơn bản khớp nhân tử trên dữ liệu riêng, lấy bản nhỏ hơn trong TACH và TACH_X):** {d}/{len(g5)} cấu hình có cận trên CI95 < 1 (cần ≥ 32/48) → {'ủng hộ' if d >= 32 and len(g5) == 48 else 'chưa đủ ô' if len(g5) < 48 else 'không ủng hộ'}.")
    for p in ("PIc_FC2", "PIc", "TACH", "TACH_X"):
        kd = sum(int((ck[c][p].mean(0) + 3 * ck[c][p].std(0, ddof=1) / np.sqrt(R) < 0.90).sum()) for c in A); L += [""] * (p == "PIc_FC2") + [f"- Phủ của {p}: {kd}/{sum(c[0] for c in A)} cặp (cấu hình, k) có trung bình + 3 sai số chuẩn < 0,90 (0 là đạt)."]
    f = os.path.join(RES if THU else HERE, "KET_QUA_DOT7A_thu.md" if THU else "KET_QUA_DOT7A.md"); open(f, "w", encoding="utf-8").write("\n".join(L) + "\n"); print("\n".join(L))


if __name__ == "__main__":
    if "--bao-cao" in sys.argv:
        bao_cao(); sys.exit()
    CF = list(itertools.product(KS, NKS, SIG, MH)); co = {x["id"] for x in doc()}; ds = [c for i, c in enumerate(CF) if i % NLO == LO and str(c) not in co]; t0 = time.time(); print(f"còn {len(ds)} cấu hình, SHA {SHA}", flush=True)
    for c in ds:
        x = chay(c)
        with open(tep(LO), "a", encoding="utf-8") as f:
            f.write("\n" * (f.tell() > 0) + json.dumps(x))           # xuống dòng trước: dòng cụt của lần bị ngắt không dính vào dòng mới
        s = {p: np.mean(v) for p, v in x["size"].items()}; print(f"  {c}: FC2/PIc {s['PIc_FC2'] / s['PIc']:.3f} FC2/TACH {s['PIc_FC2'] / s['TACH']:.3f} FC2/TACH_X {s['PIc_FC2'] / s['TACH_X']:.3f} PIc/LT {s['PIc'] / s['LT']:.3f} FC2/LT {s['PIc_FC2'] / s['LT']:.3f} wk {np.mean(x['cov']['PIc_FC2'], 0).min() * x['K'] / N_TE:.3f} nhóm hd {x['nhom_hd']:.1f} {x['ms']:.0f} ms ({time.time() - t0:.0f}s)", flush=True)
    print("xong", flush=True)
