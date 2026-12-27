"""Ba kiểm tra tính đúng của PIc-FC với lưới nhân tử mịn (bộ giải fcport2.py không đổi, lưới 770 mức). Giao thức: GIAO_THUC_KT_LUOI_MIN.md.
Nội dung từng kiểm tra giống kiem_tra_picfc2.py; chỉ khác lưới θ, seed và tên tệp kết quả.

Chạy chính thức (chỉ sau khi giao thức và script đã push):
    python kiem_tra_picfc3.py --kt=1        lối tắt so với tính trực tiếp
    python kiem_tra_picfc3.py --kt=2        đối xứng (có ô dữ liệu dev, cần scikit-learn)
    python kiem_tra_picfc3.py --kt=3        hợp lệ trên mô hình đã biết
    python kiem_tra_picfc3.py --kt=4        chi phí tính toán
Chạy thử (seed 1–99, không tính kết quả): thêm --thu. Ngắt giữa chừng thì chạy lại cùng lệnh, script làm tiếp phần còn thiếu.
Tùy chọn: --lo=I/N chạy phần thứ I trong N phần (chạy song song); --giay=S dừng sau S giây; --bao-cao gộp kết quả.
"""
import os, sys, json, time, glob, hashlib, subprocess
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.append(HERE)
import fcport2 as F  # noqa: E402

MIN = 4                                                             # như picfc11.py: mỗi bậc lưới chia 4
F.grid2 = lambda th0: np.concatenate([[0.0], float(np.max(th0)) * np.exp(np.linspace(-10.0, 6.0, 192 * MIN + 1))])          # FC gọi grid2 lúc chạy nên mọi chỗ dưới đây dùng lưới mịn

RES = os.path.join(HERE, "results"); os.makedirs(RES, exist_ok=True)
THU = "--thu" in sys.argv


def opt(name, default):
    return next((a.split("=", 1)[1] for a in sys.argv if a.startswith(f"--{name}=")), default)


GIAY = float(opt("giay", "1e18")); LO, NLO = (int(v) for v in opt("lo", "0/1").split("/")); T0 = time.time()
sha = lambda f: hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest()[:16]


def dat_K(K):
    F.K = K            # K là hằng số mô-đun trong fcport.py; mọi hàm của FC đọc F.K lúc chạy


# ===================================================================== bản tham chiếu: không gọi hàm nào của lớp FC
def tc_m(G, S, th):
    """m(x; θ) cho mọi điểm bằng MỘT biểu thức; hòa thì lấy m lớn nhất."""
    V = np.zeros(S.shape, np.int64)
    for l in range(G.shape[1]):
        V = V + th[l] * G[:, l, :]
    V = V - S
    return V.shape[1] - 1 - np.argmax(V[:, ::-1], axis=1)


def tc_theta(G, S, d, k, luoi, g0, K, sweeps=4):
    """Θ trên đa tập {(G_i, S_i, d_i, k_i)}: 4 vòng Gauss–Seidel tắt dần (η = 1/2) rồi một lượt sửa khả thi."""
    g = list(g0); NG = len(luoi)
    nhom = [np.nonzero(k == j + 1)[0] for j in range(K)]
    can = [-((-9 * len(ix)) // 10) for ix in nhom]                            # ⌈0,9n⌉ bằng số nguyên
    dt = [(G[ix], S[ix], d[ix]) for ix in nhom]

    def dem(j, gj):
        th = luoi[[gj if l == j else g[l] for l in range(K)]]
        return int((dt[j][2] <= tc_m(dt[j][0], dt[j][1], th)).sum())

    def phan_hoi(j):
        if can[j] > len(nhom[j]) or dem(j, NG - 1) < can[j]:
            return NG - 1
        if dem(j, 0) >= can[j]:
            return 0
        lo, hi = 0, NG - 1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            lo, hi = (lo, mid) if dem(j, mid) >= can[j] else (mid, hi)
        return hi

    for _ in range(sweeps):
        for j in range(K):
            g[j] = int(np.round(0.5 * g[j] + 0.5 * phan_hoi(j)))
    for j in range(K):
        if dem(j, g[j]) < can[j]:
            g[j] = phan_hoi(j)
    return g


def tc_tap(bt, kt):
    """Tập d̃ được nhận cho ứng viên k̃ = kt + 1, khớp lại θ̂ cho từng d̃. Tính bằng int64 trên các giá trị đã lượng tử hóa."""
    G, S, luoi = F.luong_tu(np.concatenate([bt["G"], bt["Gx"][None]]), np.concatenate([bt["S"], bt["Sx"][None]]), bt["luoi"])
    k = np.append(bt["k"], kt + 1); tg = k == kt + 1; nhan = []
    for dd in range(1, bt["nIx"] + 1):
        d = np.append(bt["d"], dd)
        g = tc_theta(G, S, d, k, luoi, bt["g0"], bt["K"])
        e = d[tg] > tc_m(G[tg], S[tg], luoi[g])
        if 10 * int((e >= e[-1]).sum()) > int(tg.sum()):
            nhan.append(dd)
    return nhan


# ===================================================================== bài toán ngẫu nhiên
def bai(seed, loai):
    r = np.random.default_rng(seed); K = int(r.integers(3, 6))
    nk = r.integers(5, 13, K) if loai == "bien" else r.integers(20, 41, K)
    k = r.permutation(np.repeat(np.arange(1, K + 1), nk)); n = len(k)
    nI = r.integers(5, 31, n + 1); M = int(nI.max()) + 1; m = np.arange(M)[None, None, :]
    a = np.exp(r.normal(-1.2, 0.35, (n + 1, K)) + np.linspace(-0.5, 0.5, K)[None, :])      # F lõm để tập nằm giữa vùng nhiễm
    Fm = np.minimum(m / nI[:, None, None], 1.0) ** a[:, :, None]
    w = np.exp(r.normal(0, 0.5, (n + 1, K)))
    mau = 4 if seed % 2 == 0 else 3                     # bài nhiều hòa: seed chẵn dùng bội 1/4 (hòa đúng), seed lẻ dùng bội 1/3 (gần hòa, dễ lệch do làm tròn)
    if loai == "hoa":
        q = int(r.choice([2, 4, 8] if mau == 4 else [3, 5, 6, 7])); Fm = np.round(Fm * q) / q; w = np.maximum(np.round(w * mau), 1) / mau
    Fm[np.broadcast_to(m >= nI[:, None, None], Fm.shape)] = 1.0; Fm[:, :, 0] = 0.0
    u = r.random(n)
    d = np.array([max(1, int(np.argmax(Fm[i, k[i] - 1] >= u[i]))) for i in range(n)])
    G = (w[:, :, None] * Fm).astype(np.float32); S = np.minimum(np.arange(M)[None, :], nI[:, None]).astype(np.float32)
    if loai == "hoa":
        luoi = np.arange(192 * MIN + 1) / (mau * MIN); g0 = tuple(int(v) for v in r.integers(20 * MIN, 120 * MIN, K))          # bội của 1/16 hoặc 1/12: vẫn nhiều hòa
    else:
        th0 = float(nI.mean()) * r.uniform(0.3, 3.0, K); luoi = F.grid2(th0); g0 = tuple(F._idx_of(luoi, v) for v in th0)
    return dict(K=K, G=G[:-1], S=S[:-1], d=d, k=k, Gx=G[-1], Sx=S[-1], nIx=int(nI[-1]), luoi=luoi, g0=g0, loai=loai)


def tao_fc(bt, thu_tu=None, mod=F):
    mod.K = bt["K"]; o = np.arange(len(bt["k"])) if thu_tu is None else thu_tu
    fc = mod.FC(mod.Tens(bt["G"][o], bt["S"][o], bt["d"][o], bt["k"][o]), np.ones(bt["K"]), S=bt["luoi"], repair=True, score="scale", CS=np.array([1.0], np.float32))
    fc.gi0 = tuple(bt["g0"]); return fc


def chay_fc(bt, thu_tu=None):
    """Theo từng k̃: (tập d̃ nhận, giá trị trả về khi la=None, danh sách lá)."""
    fc = tao_fc(bt, thu_tu); out = []
    for kt in range(bt["K"]):
        la = []; b1 = fc.one(bt["Gx"], bt["Sx"], bt["nIx"], kt, la); b0 = fc.one(bt["Gx"], bt["Sx"], bt["nIx"], kt)
        assert b0 == b1, "tùy chọn la làm đổi đầu ra"
        out.append((sorted(x for _, lo, hi, t in la for x in range(lo, t + 1)), b0, sorted((lo, hi, t, tuple(gi)) for gi, lo, hi, t in la)))
    return out


def seeds_kt1():
    if THU:
        return [(s, ("thuong", "hoa", "bien")[s % 3]) for s in range(1, 1 + int(opt("so", "60")))]
    g = int(opt("seed", "34001")) * 10000
    return [(g + i, "thuong" if i < 600 else "hoa" if i < 1000 else "bien") for i in range(1100)]


# ===================================================================== ghi/đọc từng dòng để chạy tiếp được
def tep(kt):
    return os.path.join(RES, f"kiem_tra3_{'thu_' if THU else ''}kt{kt}_lo{LO}.jsonl")


def da_co(kt):
    return {json.loads(l)["id"] for f in glob.glob(os.path.join(RES, f"kiem_tra3_{'thu_' if THU else ''}kt{kt}_lo*.jsonl")) for l in open(f, encoding="utf-8")}


def lap(kt, ds, ham):
    co = da_co(kt); ds = [x for i, x in enumerate(ds) if i % NLO == LO and str(x) not in co]
    print(f"KT{kt}{' (thử)' if THU else ''}: còn {len(ds)} mục", flush=True)
    with open(tep(kt), "a", encoding="utf-8") as fo:
        for i, x in enumerate(ds):
            if time.time() - T0 > GIAY:
                print("dừng theo --giay, chạy lại cùng lệnh để tiếp tục"); return
            t = time.time(); r = ham(x); r.update(id=str(x), giay=round(time.time() - t, 3)); fo.write(json.dumps(r) + "\n"); fo.flush()
            if (i + 1) % 20 == 0:
                print(f"  {i + 1}/{len(ds)} ({time.time() - T0:.0f}s)", flush=True)
    print("xong phần này", flush=True)


def so_hoa(bt):
    """Số điểm hiệu chỉnh có ≥ 2 độ sâu cùng đạt cực đại tại θ khởi đầu (đo mức độ hòa của bài)."""
    G, S, luoi = F.luong_tu(bt["G"], bt["S"], bt["luoi"]); V = np.einsum("ikm,k->im", G, luoi[list(bt["g0"])]) - S
    V[np.arange(V.shape[1])[None, :] > bt["S"][:, -1:]] = np.iinfo(np.int64).min          # chỉ xét m ≤ |I| (m > |I| cho cùng một tập)
    return int(((V == V.max(1, keepdims=True)).sum(1) > 1).sum())


def kt1(x):
    s, loai = x; bt = bai(s, loai); fc = chay_fc(bt); r = dict(loai=loai, K=bt["K"], la_max=max(len(v[2]) for v in fc), m_x=int(max(v[1] for v in fc)), nIx=bt["nIx"], thung=sum(v[0] != list(range(1, v[1] + 1)) for v in fc))
    tc = [tc_tap(bt, kt) for kt in range(bt["K"])]
    r["lech_tap"] = sum(a[0] != b for a, b in zip(fc, tc)); r["lech_max"] = sum(a[1] != max(b, default=0) for a, b in zip(fc, tc))
    r["lech_m"] = int(max(a[1] for a in fc) != max(max(b, default=0) for b in tc)); r["hoa"] = so_hoa(bt)
    return r


def kt2(x):
    s, loai = x; goc = chay_fc(b := bai(s, loai)); base = 1 if THU else 34100
    return dict(loai=loai, lech=sum(chay_fc(b, np.random.default_rng(base + i).permutation(len(b["k"]))) != goc for i in range(10)))


def kt2_dev():
    """Một ô dữ liệu dev: highSchool R1-15, pow 0,3, lần chia r = 0, 200 điểm kiểm tra đầu."""
    dat_K(15); sys.path.append(os.path.join(HERE, "..", "10_PIcond")); argv, sys.argv = sys.argv, sys.argv[:1]
    import picond as PC
    sys.argv = argv; pix = PC.pix; C = {r: PC.prep("highSchool", r) for r in PC.RZS}; c = C["1-15"]; khac = [r for r in C if r != "1-15"]
    Pa = PC.probs(c["rf"], c["Xf"]); Po = {r: PC.probs(c["rf"], C[r]["Xf"]) for r in khac}; xi, pool = c["xi"], c["pool"]; d = c["D"][0.3]
    MM = int(max(C[r]["nI"].max() for r in C)) + 1
    Z = np.vstack([PC.base_feats(c, xi, Pa[xi], None)] + [PC.base_feats(C[r], np.arange(C[r]["N"]), Po[r], None) for r in khac])
    model = PC.fit_G(Z, np.concatenate([c["K"][xi]] + [C[r]["K"] for r in khac]).astype(float), np.concatenate([d[xi]] + [C[r]["D"][0.3] for r in khac]),
                     np.concatenate([c["nI"][xi]] + [C[r]["nI"] for r in khac]))
    pi = (0.9 * Pa[xi] + 0.01).mean(0); Wx, Sx = PC.WS(Pa[xi], pi, c["nI"][xi], MM)
    mu = PC.fit_mu(Wx, PC.F_tensor(model, PC.base_feats(c, xi, Pa[xi], None), c["nI"][xi], MM), Sx).astype(float)
    Wp, Sp = PC.WS(Pa[pool], pi, c["nI"][pool], MM); Gp = (Wp[:, :, None] * PC.F_tensor(model, PC.base_feats(c, pool, Pa[pool], None), c["nI"][pool], MM)).astype(np.float32)
    f = pix.strat_split(c["K"][pool], np.random.default_rng(1 if THU else 9200)); ci, ti = np.nonzero(f == 1)[0], np.nonzero(f == 0)[0][:10 if THU else 200]
    dp, kp = d[pool], c["K"][pool]

    def chay(o):
        fc = F.FC(F.Tens(Gp[o], Sp[o], dp[o], kp[o]), mu, repair=True, score="scale", CS=np.array([1.0], np.float32)); ra = []
        for t in ti:
            for kt in range(15):
                la = []; b = fc.one(Gp[t], Sp[t], int(Sp[t, -1]), kt, la); ra.append((b, sorted((lo, hi, u, tuple(gi)) for gi, lo, hi, u in la)))
        return ra
    goc = chay(ci); lech = 0
    for i in range(10):
        r = chay(ci[np.random.default_rng((50 if THU else 34100) + i).permutation(len(ci))]); lech += r != goc; print(f"  hoán vị {i}: {'trùng' if r == goc else 'LỆCH'} ({time.time() - T0:.0f}s)", flush=True)
    json.dump(dict(lech=lech, so_diem=len(ti)), open(os.path.join(RES, f"kiem_tra3_{'thu_' if THU else ''}kt2_dev.json"), "w"))


# ===================================================================== KT3: mô hình đã biết, K = 5
def sinh(r, k):
    """z | k ~ N(k; 1,5²), |I| đều trên 10..40, d | x, k có F(m) = (m/|I|)^{a_k(z)}. Trả về G đúng, G sai, S, d."""
    K = 5; n = len(k); nI = r.integers(10, 41, n); z = r.normal(k, 1.5); m = np.arange(42)[None, None, :]
    a = np.exp(np.linspace(-1.8, -0.6, K)[None, :] + 0.15 * (z[:, None] - 3)); Fm = np.minimum(m / nI[:, None, None], 1.0) ** a[:, :, None]; Fm[:, :, 0] = 0
    p = np.exp(-0.5 * ((z[:, None] - np.arange(1, K + 1)) / 1.5) ** 2); w = 5 * p / p.sum(1, keepdims=True)
    d = np.maximum(1, np.argmax(Fm[np.arange(n), k - 1] >= r.random(n)[:, None], axis=1)); S = np.minimum(np.arange(42)[None, :], nI[:, None]).astype(np.float32)
    dung = (w[:, :, None] * Fm).astype(np.float32); sai = (w[:, ::-1, None] * Fm[:, ::-1]).astype(np.float32)
    return {"dung": dung, "sai": sai}, S, d


KB3 = (("dung", 0.10), ("sai", 0.10), ("dung", 0.20))        # (kịch bản, α); α = 0,20 là đối chứng độ nhạy


def kt3(s):
    dat_K(5); r = np.random.default_rng(s); kc = np.repeat(np.arange(1, 6), 58); kt = np.repeat(np.arange(1, 6), 20)
    Gc, Sc, dc = sinh(r, kc); Gt, St, dt = sinh(r, kt); ra = {}
    for kb, al in KB3:
        fc = F.FC(F.Tens(Gc[kb], Sc, dc, kc), np.full(5, 25.0), a=al, repair=True, score="scale", CS=np.array([1.0], np.float32))
        m = np.zeros(len(kt)); nhan = np.zeros(len(kt), bool)
        for i in range(len(kt)):
            for j in range(5):
                la = [] if j == kt[i] - 1 else None                       # ứng viên k̃ = k thật: ghi tập d̃ được nhận
                m[i] = max(m[i], fc.one(Gt[kb][i], St[i], int(St[i, -1]), j, la))
                if la is not None:
                    nhan[i] = any(lo <= dt[i] <= t for _, lo, _, t in la)
        ra[f"phu_{kb}_{al}"] = [int((dt[kt == j] <= m[kt == j]).sum()) for j in range(1, 6)]
        ra[f"nhan_{kb}_{al}"] = [int(nhan[kt == j].sum()) for j in range(1, 6)]
    return ra


def kt4(x):
    K, I, nk, s = x; dat_K(K); r = np.random.default_rng(s); k = np.repeat(np.arange(1, K + 1), nk); n = len(k) + 50; m = np.arange(I + 1)[None, None, :]
    Fm = (m / I) ** np.exp(r.normal(-1.2, 0.35, (n, K)))[:, :, None]; w = np.exp(r.normal(0, 0.7, (n, K))); G = (w[:, :, None] * Fm).astype(np.float32); S = np.repeat(np.arange(I + 1.0, dtype=np.float32)[None], n, 0)
    d = np.maximum(1, np.argmax(Fm[np.arange(len(k)), k - 1] >= r.random(len(k))[:, None], axis=1)); fc = F.FC(F.Tens(G[:len(k)], S[:len(k)], d, k), np.full(K, float(I)), repair=True); t = []
    for i in range(len(k), n):
        t0 = time.time(); [fc.one(G[i], S[i], I, j) for j in range(K)]; t.append(1000 * (time.time() - t0))
    return dict(K=K, I=I, nk=nk, ms_trung_vi=float(np.median(t)), ms_p95=float(np.quantile(t, 0.95)), la_tb=float(np.mean(fc.nleaf)), la_max=int(max(fc.nleaf)))


def doc(kt):
    return [json.loads(l) for f in sorted(glob.glob(os.path.join(RES, f"kiem_tra3_{'thu_' if THU else ''}kt{kt}_lo*.jsonl"))) for l in open(f, encoding="utf-8")]


def bao_cao():
    vn = lambda v, n=4: f"{v:.{n}f}".replace(".", ",")
    try:
        cm = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=HERE, capture_output=True, text=True, timeout=60).stdout.strip() or "không rõ"
    except Exception:
        cm = "không rõ"
    L = [f"# Kết quả ba kiểm tra PIc-FC, lưới nhân tử mịn{' — CHẠY THỬ, không tính kết quả' if THU else ''}", "", f"Sinh tự động bởi `kiem_tra_picfc3.py --bao-cao`, commit {cm}. SHA: giao thức {sha('GIAO_THUC_KT_LUOI_MIN.md')}; script {sha('kiem_tra_picfc3.py')}; fcport2.py {sha('fcport2.py')}.", ""]
    a = doc(1)
    if a:
        L += ["## KT1. Lối tắt so với tính trực tiếp", "", "| Loại bài | Số bài | Bài lệch tập | Bài lệch max | Bài lệch m(x) | Bài có điểm hòa | Bài có > 1 lá | Bài có m(x) < \\|I\\| | Bài có tập nhận không liền khối |", "|---|---|---|---|---|---|---|---|---|"]
        for lo in ("thuong", "hoa", "bien"):
            q = [x for x in a if x["loai"] == lo]; L.append(f"| {lo} | {len(q)} | " + " | ".join(str(sum(x[c] > 0 for x in q)) for c in ("lech_tap", "lech_max", "lech_m", "hoa")) + f" | {sum(x['la_max'] > 1 for x in q)} | {sum(x['m_x'] < x['nIx'] for x in q)} | {sum(x['thung'] > 0 for x in q)} |")
        ok = all(x["lech_tap"] + x["lech_max"] + x["lech_m"] == 0 for x in a); du = THU or (len(a) == 1100 and all(sum(x['la_max'] > 1 for x in a if x['loai'] == lo) >= mn for lo, mn in (("thuong", 100), ("hoa", 100))))
        L += ["", f"**KT1: {'ĐẠT' if ok and du else 'chưa đủ bài hoặc chưa đủ bài có > 1 lá' if ok else 'KHÔNG ĐẠT'}** ({len(a)} bài).", ""]
    a = doc(2); dv = os.path.join(RES, f"kiem_tra3_{'thu_' if THU else ''}kt2_dev.json")
    if a:
        dev = json.load(open(dv)) if os.path.exists(dv) else None; ld = sum(x["lech"] for x in a)
        L += ["## KT2. Đối xứng", "", f"- Bài ngẫu nhiên: {len(a)} bài × 10 hoán vị, {ld} lần lệch.", f"- Ô dữ liệu dev: {'chưa chạy' if dev is None else str(dev['so_diem']) + ' điểm × 10 hoán vị, ' + str(dev['lech']) + ' lần lệch'}.", "",
              f"**KT2: {'KHÔNG ĐẠT' if ld or (dev and dev['lech']) else 'chưa đủ' if dev is None else 'ĐẠT'}**.", ""]
    a = doc(3)
    if a:
        L += ["## KT3. Hợp lệ theo từng k trên mô hình đã biết", "", f"{len(a)} tập hiệu chỉnh độc lập, 20 điểm kiểm tra mỗi k mỗi tập. Ô: tỉ lệ (sai số chuẩn theo tập).", "",
              "| Đại lượng | Kịch bản | α | k=1 | k=2 | k=3 | k=4 | k=5 | Số k phát hiện < 0,90 |", "|---|---|---|---|---|---|---|---|---|"]; ok = True; nhay = 0
        for dl, ten in (("nhan", "cặp (k, d) thật được nhận"), ("phu", "phủ d ≤ m(x)")):
            for kb, al in KB3:
                v = np.array([x[f"{dl}_{kb}_{al}"] for x in a]) / 20; p = v.mean(0); se = v.std(0, ddof=1) / np.sqrt(len(v)); ph = int((p + 2.326 * se < 0.90).sum())
                L.append(f"| {ten} | {kb} | {vn(al, 2)} | " + " | ".join(f"{vn(x)} ({vn(y)})" for x, y in zip(p, se)) + f" | {ph} |")
                if al == 0.10:
                    ok &= ph == 0
                elif dl == "nhan" and kb == "dung":
                    nhay = ph
        L += ["", f"Hàng α = 0,20 là đối chứng độ nhạy; cần phát hiện thiếu phủ ở ≥ 4/5 k (dòng cặp thật, kịch bản dung): {nhay}/5.", "",
              f"**KT3: {'KHÔNG ĐẠT' if not ok else 'chưa đủ tập' if not THU and len(a) < 2000 else 'không đủ nhạy, chưa kết luận' if nhay < 4 else 'ĐẠT'}**.", ""]
    a = doc(4)
    if a:
        L += ["## Chi phí", "", "| K | \\|I\\| | n_k | ms/điểm (trung vị) | ms/điểm (p95) | Số lá trung bình | Số lá lớn nhất |", "|---|---|---|---|---|---|---|"] + [f"| {x['K']} | {x['I']} | {x['nk']} | {vn(x['ms_trung_vi'], 1)} | {vn(x['ms_p95'], 1)} | {vn(x['la_tb'], 2)} | {x['la_max']} |" for x in sorted(a, key=lambda x: (x["K"], x["I"], x["nk"]))]
    out = os.path.join(RES if THU else HERE, "KIEM_TRA_LUOI_MIN_thu.md" if THU else "KIEM_TRA_LUOI_MIN.md"); open(out, "w", encoding="utf-8").write("\n".join(L) + "\n"); print("\n".join(L))


if __name__ == "__main__":
    kt = opt("kt", "")
    if kt == "1":
        lap(1, seeds_kt1(), kt1)
    elif kt == "2":
        ds = seeds_kt1(); lap(2, ds[:9] if THU else ds[:50] + ds[600:650], kt2)
        if "--bo-dev" not in sys.argv and LO == 0:
            kt2_dev()
    elif kt == "3":
        lap(3, list(range(1, 100)) if THU else list(range(35000, 37000)), kt3)
    elif kt == "4":
        lap(4, [(K, I, n, 1 if THU else 38000) for K in (5, 10, 15) for I in (20, 50, 100) for n in (30, 60, 120)], kt4)
    if "--bao-cao" in sys.argv:
        bao_cao()
