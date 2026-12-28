# -*- coding: utf-8 -*-
"""Cài lại độc lập PIc-FC theo tài liệu mô tả, tính trực tiếp theo định nghĩa.

Nguyên tắc: với MỖI ứng viên (k~, d~) thêm điểm kiểm tra vào tập hiệu chỉnh rồi
khớp lại theta từ đầu. Không chia nhánh, không nhớ đệm, không tìm nhị phân
(quét hết lưới). Mọi điểm, kể cả điểm kiểm tra, dùng chung hàm do_sau().

Những chỗ tài liệu không nói rõ được để thành tùy chọn trong lớp LuaChon.
"""
from dataclasses import dataclass, replace
import numpy as np


@dataclass(frozen=True)
class LuaChon:
    """Giá trị mặc định = điều đã đoán ở giai đoạn 1 (chưa mở code tác giả).
    Giai đoạn 2 chỉ thêm bit_theta_td, nguyen; bản dùng để so là GD2 ở dưới."""
    m_nho_nhat: int = 0            # miền của m: 0..|I| hay 1..|I|
    tat_dan: str = "chi_so"        # 'chi_so' | 'gia_tri' | 'log'
    lam_tron: str = "chan"         # .5 -> 'chan' (np.round) | 'len' | 'xuong'
    khong_dat: str = "lon_nhat"    # không mức lưới nào đủ r: 'lon_nhat' | 'giu'
    sua: str = "chi_tang"          # 'chi_tang' | 'thay_han' | 'khong'
    thu_tu: str = "tang"           # thứ tự duyệt nhóm: 'tang' | 'giam'
    so_vong: int = 4
    eta: float = 0.5
    muc: str = "N"                 # 'N': ceil(N(1-a)); 'N+1': ceil((N+1)(1-a))
    alpha: tuple = (1, 10)         # alpha viết dạng phân số a/b
    bit_G: int = 20                # G làm tròn về bội 2^-bit_G
    bit_theta: int = 20            # lưới làm tròn về bội 2^-bit_theta
    bit_theta_td: int = 0          # > 0: số bit tính từ mức lớn nhất của lưới (giai đoạn 2)
    nguyen: bool = True            # False: tính bằng float64, không lượng tử hóa (để đo độ nhạy)


GD1 = LuaChon()                    # đoán từ tài liệu
GD2 = LuaChon(bit_theta_td=28)     # sau khi đọc fcport2.py: chỉ đổi cách lượng tử hóa lưới


def tran(a, b):
    """ceil(a/b) với số nguyên."""
    return -((-a) // b)


def nguyen_hoa(G, S, luoi, lc):
    """G (n,K,M), S (n,M), lưới (K,L) -> số nguyên cùng thang."""
    if not lc.nguyen:
        return np.asarray(G, float), np.asarray(S, float), np.asarray(luoi, float)
    bt = lc.bit_theta
    if lc.bit_theta_td:
        bt = lc.bit_theta_td - int(np.ceil(np.log2(float(np.max(luoi)))))
    Gz = np.rint(np.asarray(G, float) * 2.0 ** lc.bit_G).astype(np.int64)
    Tz = np.rint(np.asarray(luoi, float) * 2.0 ** bt).astype(np.int64)
    S = np.asarray(S)
    assert np.all(S == np.rint(S)), "S phải nguyên"
    can = (float(np.abs(Tz).max()) * float(np.abs(Gz).max()) * Gz.shape[1]
           + float(np.abs(S).max()) * 2.0 ** (lc.bit_G + bt))
    assert can < 2.0 ** 62, "nguy cơ tràn số"
    assert lc.bit_G + bt >= 0
    return Gz, np.rint(S).astype(np.int64) << (lc.bit_G + bt), Tz


def do_sau(theta, G, S, lc):
    """m(x; theta) = argmax_m [sum_k theta_k G_k(m) - S(m)], hòa lấy m lớn nhất.
    theta (..., K); G (n,K,M); S (n,M) -> (..., n)."""
    v = np.einsum("...k,nkm->...nm", theta, G) - S
    if lc.m_nho_nhat > 0:
        v = v[..., lc.m_nho_nhat:]
    M = v.shape[-1]
    return lc.m_nho_nhat + (M - 1 - np.argmax(v[..., ::-1], axis=-1))


def so_phu(theta, j, D, lc):
    """Số điểm nhóm j có d_i <= m(x_i; theta)."""
    G, S, d, k = D
    o = k == j
    return (d[o] <= do_sau(theta, G[o], S[o], lc)).sum(axis=-1)


def muc_can(N, lc):
    a, b = lc.alpha
    return tran((N if lc.muc == "N" else N + 1) * (b - a), b)


def phan_hoi(chi_so, j, D, luoi, r, lc):
    """Chỉ số lưới nhỏ nhất của nhóm j để nhóm j đủ r điểm, các nhóm khác giữ nguyên."""
    K, L = luoi.shape
    th = np.tile(luoi[np.arange(K), chi_so], (L, 1))
    th[:, j] = luoi[j]
    du = np.flatnonzero(so_phu(th, j, D, lc) >= r)
    if len(du):
        return int(du[0])
    return L - 1 if lc.khong_dat == "lon_nhat" else int(chi_so[j])


def buoc_tat_dan(cu, moi, luoi_j, lc):
    if lc.tat_dan == "chi_so":
        t = (1 - lc.eta) * cu + lc.eta * moi
        if lc.lam_tron == "chan":
            return int(np.round(t))
        return int(np.floor(t + 0.5)) if lc.lam_tron == "len" else int(np.ceil(t - 0.5))
    g = luoi_j.astype(float)
    if lc.tat_dan == "gia_tri":
        return int(np.argmin(np.abs(g - ((1 - lc.eta) * g[cu] + lc.eta * g[moi]))))
    lg = np.log(g + 1.0)
    return int(np.argmin(np.abs(lg - ((1 - lc.eta) * lg[cu] + lc.eta * lg[moi]))))


def bo_giai(D, luoi, bat_dau, nhom, lc):
    """Theta(đa tập D): trả về chỉ số lưới của từng nhóm."""
    k = D[3]
    cs = np.array(bat_dau, int).copy()
    ds = list(range(len(nhom)))
    if lc.thu_tu == "giam":
        ds = ds[::-1]
    r = {j: muc_can(int((k == nhom[j]).sum()), lc) for j in ds}
    D = (D[0], D[1], D[2], np.searchsorted(nhom, k))
    for _ in range(lc.so_vong):
        for j in ds:
            cs[j] = buoc_tat_dan(cs[j], phan_hoi(cs, j, D, luoi, r[j], lc), luoi[j], lc)
    if lc.sua != "khong":
        for j in ds:
            th = luoi[np.arange(len(ds)), cs]
            if lc.sua == "thay_han" or so_phu(th, j, D, lc) < r[j]:
                cs[j] = phan_hoi(cs, j, D, luoi, r[j], lc)
    return cs


def tap_nhan(G, S, d, k, Gx, Sx, nIx, luoi, bat_dau, nhom=None, lc=LuaChon()):
    """Duyệt mọi ứng viên. Trả về (m(x), {k~: [d~ được nhận]}, {(k~,d~): (chỉ số, p tử, p mẫu)})."""
    nhom = np.arange(len(bat_dau)) if nhom is None else np.asarray(nhom)
    Gz, Sz, Tz = nguyen_hoa(np.concatenate([G, Gx[None]]),
                            np.concatenate([S, Sx[None]]), luoi, lc)
    a, b = lc.alpha
    nhan, ct = {int(q): [] for q in nhom}, {}
    for q in nhom:
        kk = np.append(k, q)
        for dt in range(1, int(nIx) + 1):
            dd = np.append(d, dt)
            cs = bo_giai((Gz, Sz, dd, kk), Tz, bat_dau, nhom, lc)
            m = do_sau(Tz[np.arange(len(nhom)), cs], Gz, Sz, lc)
            e = (dd > m).astype(int)              # điểm nhị phân: 1 = không được phủ
            o = kk == q
            tu, mau = int((e[o] >= e[-1]).sum()), int(o.sum())
            ct[int(q), dt] = (tuple(int(c) for c in cs), tu, mau)
            if tu * b > a * mau:                  # p > alpha, so bằng số nguyên
                nhan[int(q)].append(dt)
    m_x = max((v[-1] for v in nhan.values() if v), default=0)
    return m_x, nhan, ct


# ---------------------------------------------------------------- giai đoạn 2: lưới và điểm đầu
def luoi_194(mu):
    """Mức 0 và 193 mức max(mu)*exp(u), u cách đều 1/12 từ -10 đến 6; chung cho mọi nhóm."""
    return np.concatenate([[0.0], np.max(mu) * np.exp(-10.0 + np.arange(193) / 12.0)])


def chi_so_gan_nhat(luoi, v):
    """Mức lưới gần v nhất theo log (hòa lấy mức nhỏ hơn); v = 0 ứng với chỉ số 0."""
    if v <= 0:
        return 0
    kc = [abs(np.log(t) - np.log(v)) if t > 0 else np.inf for t in luoi]
    return int(np.argmin(kc))


# ---------------------------------------------------------------- giai đoạn 3: bài toán giả
def sinh_bai(seed, loai):
    """Bài toán giả hoàn toàn ngẫu nhiên. loai: 'thuong' | 'hoa_2' | 'hoa_le' | 'bien'.
    hoa_2: F bội 1/4 hoặc 1/8, w bội 1/2, lưới nguyên -> hòa đúng tuyệt đối.
    hoa_le: F bội 1/3, 1/5, 1/6, 1/7, w bội 1/3, lưới bội 1/3 -> hòa hoặc gần hòa.
    bien: n_k thuộc {10, 19, 29}; 19 và 29 làm p bằng đúng alpha có thể xảy ra."""
    g = np.random.default_rng([seed, dict(thuong=1, hoa_2=2, hoa_le=3, bien=4)[loai]])
    K, M = int(g.integers(2, 6)), int(g.integers(10, 41))
    nk = g.choice([10, 19, 29], K) if loai == "bien" else g.integers(10, 31, K)
    k = g.permutation(np.repeat(np.arange(K), nk))
    n = len(k)
    kt = np.append(k, g.integers(K))                       # nhóm "thật" của điểm kiểm tra
    nI = g.integers(max(4, M // 3), M + 1, n + 1)
    kieu = g.integers(3)
    nen = np.sort(g.uniform(-3.0, -0.7, K))
    nhon = g.choice([0.5, 1.5, 4.0])
    F = np.ones((n + 1, K, M + 1))
    w = np.empty((n + 1, K))
    d = np.empty(n + 1, int)
    qF = int(g.choice([4, 8]) if loai == "hoa_2" else g.choice([3, 5, 6, 7]))
    len_ = bool(g.integers(2))
    lech = np.exp(g.normal(0, 0.3, K))
    for i in range(n + 1):
        N = nI[i]
        u = np.arange(N + 1) / N
        for q in range(K):
            if kieu == 0:
                f = u ** np.exp(nen[q] + g.normal(0, 0.3))
            else:
                b = g.dirichlet(np.full(N, 0.3))
                if kieu == 1:
                    b = np.sort(b)[::-1]
                f = 0.5 * np.append(0, np.cumsum(b)) + 0.5 * u ** np.exp(nen[q])
            f[0], f[-1] = 0.0, 1.0
            if loai.startswith("hoa"):
                f = (np.ceil(f * qF - 1e-9) if len_ else np.round(f * qF)) / qF
            F[i, q, :N + 1] = np.maximum.accumulate(f)
        p = np.exp(nhon * g.normal(0, 1, K) + nhon * (np.arange(K) == kt[i]))
        w[i] = 0.9 * K * p / p.sum() + 0.1
        t = F[i, kt[i], :N + 1] ** lech[kt[i]]
        d[i] = max(1, int(np.searchsorted(t, g.uniform())))
        d[i] = min(d[i], N)
    if loai == "hoa_2":
        w = np.maximum(np.round(w * 2), 1) / 2
        luoi = np.arange(int(g.integers(12, 60))) * float(g.choice([1, 2, 4]))
    elif loai == "hoa_le":
        w = np.maximum(np.round(w * 3), 1) / 3
        luoi = np.arange(int(g.integers(12, 90))) * float(g.choice([1, 2, 5])) / 3
    else:
        luoi = None
    if luoi is None:
        mu = 0.5 * M * np.exp(g.normal(0, 0.7, K))
    else:
        mu = luoi[g.integers(1, len(luoi), K)]
    S = np.minimum(np.arange(M + 1)[None], nI[:, None])
    return dict(K=K, M=M, n=n, k=k, d=d[:n], G=(w[:, :, None] * F), S=S, nI=nI, mu=mu, luoi=luoi)


def ti_le_hoa(b, theta, Gz, Sz):
    """Tỉ lệ điểm mà giá trị lớn nhất đạt ở >= 2 độ sâu m <= |I|."""
    v = np.einsum("k,nkm->nm", theta, Gz) - Sz
    trong = np.arange(v.shape[1])[None] <= b["nI"][:, None]
    vm = v.max(1, keepdims=True)
    return float((((v == vm) & trong).sum(1) >= 2).mean())


def chay_cai_lai(b, lc=GD2):
    luoi1 = luoi_194(b["mu"]) if b["luoi"] is None else b["luoi"]
    bd = [chi_so_gan_nhat(luoi1, v) for v in b["mu"]]
    n = b["n"]
    luoi = np.tile(luoi1, (b["K"], 1))
    m, nh, ct = tap_nhan(b["G"][:n], b["S"][:n], b["d"], b["k"], b["G"][n], b["S"][n],
                         b["nI"][n], luoi, bd, lc=lc)
    return m, nh, ct, luoi


def chay_tac_gia(fp, b):
    """Gọi fcport2.py: K là hằng số mô-đun, nhóm đánh số từ 1, repair phải bật rõ ràng."""
    fp.K = b["K"]
    n = b["n"]
    cal = fp.Tens(b["G"][:n], b["S"][:n], b["d"], b["k"] + 1)
    te = fp.Tens(b["G"][n:], b["S"][n:], None, np.zeros(1, int))
    fc = fp.FC(cal, b["mu"], S=b["luoi"], repair=True, score="scale")
    m, Mk = fc.predict(te, [0], ks=range(b["K"]))
    nh, cs = {}, {}
    for q in range(b["K"]):
        la = []
        top = fc.one(b["G"][n], b["S"][n], int(b["nI"][n]), q, la=la)
        assert top == int(Mk[0, q]), "one() khi bật và tắt la cho kết quả khác nhau"
        nh[q] = sorted(x for gi, lo, hi, t in la for x in range(lo, t + 1))
        for gi, lo, hi, t in la:
            for x in range(lo, hi + 1):
                assert (q, x) not in cs, "hai lá chồng nhau"
                cs[q, x] = tuple(gi)
    return int(m[0]), nh, cs, fc


def so_sanh(fp, b, lc=GD2):
    m1, nh1, ct, luoi = chay_cai_lai(b, lc)
    m2, nh2, cs2, fc = chay_tac_gia(fp, b)
    Gz, Sz, Tz = nguyen_hoa(b["G"], b["S"], luoi, GD2)
    hoa = [ti_le_hoa(b, Tz[np.arange(b["K"]), list(t)], Gz, Sz) for t in sorted({v[0] for v in ct.values()})]
    return dict(
        lech_m=m1 != m2, lech_tap=nh1 != nh2,
        lech_max=any((nh1[q][-1:] != nh2[q][-1:]) for q in nh1),
        lech_theta=sum(ct[c][0] != cs2.get(c) for c in ct), ung_vien=len(ct),
        nhieu_theta=any(len({ct[c][0] for c in ct if c[0] == q}) > 1 for q in nh1),
        trong=m1 < b["nI"][-1],
        hoa=max(hoa) > 0, ti_le_hoa=float(np.mean(hoa)),
        khong_lien=any(v and v != list(range(1, v[-1] + 1)) for v in nh1.values()),
        p_bang_alpha=sum(v[1] * 10 == v[2] for v in ct.values()),
        m1=m1, m2=m2, nh1=nh1, nh2=nh2)


# ---------------------------------------------------------------- độ nhạy và ví dụ nhỏ nhất
CACH_HIEU_KHAC = {
    "lưới làm tròn 2^-20 (GD1)": GD1,
    "float64, không lượng tử hóa": replace(GD2, nguyen=False),
    "lưới 24 bit": replace(GD2, bit_theta_td=24),
    "miền m từ 1": replace(GD2, m_nho_nhat=1),
    "tắt dần trên giá trị θ": replace(GD2, tat_dan="gia_tri"),
    "tắt dần trên log(1+θ)": replace(GD2, tat_dan="log"),
    ",5 làm tròn lên": replace(GD2, lam_tron="len"),
    ",5 làm tròn xuống": replace(GD2, lam_tron="xuong"),
    "không đủ r thì giữ nguyên": replace(GD2, khong_dat="giu"),
    "bỏ lượt sửa": replace(GD2, sua="khong"),
    "lượt sửa thay hẳn": replace(GD2, sua="thay_han"),
    "duyệt nhóm giảm dần": replace(GD2, thu_tu="giam"),
    "mức ceil((N+1)(1-a))": replace(GD2, muc="N+1"),
}


def vi_du_khong_don_dieu(fp):
    """K = 2, mỗi nhóm một điểm, |I| = 3, lưới {0,2,4,6}, w = 1, alpha = 1/4; F KHÔNG đơn điệu theo m."""
    F = np.array([[[0, 1, .25, 1], [0, .5, 1, 1]],
                  [[0, .75, .75, 1], [0, .25, .25, 1]],
                  [[0, 0, 1, 1], [0, 0, 0, 1]]], float)
    S = np.tile(np.arange(4), (3, 1))
    d, k, luoi = np.array([2, 3]), np.array([0, 1]), np.array([0, 2, 4, 6.])
    _, _, ct = tap_nhan(F[:2], S[:2], d, k, F[2], S[2], 3, np.tile(luoi, (2, 1)), [1, 1],
                        lc=replace(GD2, alpha=(1, 4)))
    fp.K = 2
    la = []
    fp.FC(fp.Tens(F[:2], S[:2], d, k + 1), luoi[[1, 1]], a=.25, S=luoi, repair=True).one(F[2], S[2], 3, 1, la=la)
    return ct[1, 1][0], tuple(la[0][0])


if __name__ == "__main__":
    # python cai_lai_picfc.py <loai> <seed đầu> <số bài>        so với fcport2.py
    # python cai_lai_picfc.py nhay <loai> <seed đầu> <số bài>   mỗi cách hiểu khác làm đổi bao nhiêu bài
    # python cai_lai_picfc.py khong_don_dieu                    ví dụ nhỏ nhất khi F không đơn điệu
    # Chỉ in ra màn hình, không ghi tệp.
    import sys
    import pathlib
    sys.dont_write_bytecode = True
    goc = pathlib.Path(__file__).resolve().parents[2]
    sys.path.insert(0, str(goc / "2_huong_conformal_theo_so_nguon" / "11_PIcFC"))
    if sys.argv[1] == "nhay":
        loai, dau, so = sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
        bai = [sinh_bai(dau + i, loai) for i in range(so)]
        chuan = [chay_cai_lai(b)[:2] for b in bai]
        for ten, lc in CACH_HIEU_KHAC.items():
            kq = [chay_cai_lai(b, lc)[:2] for b in bai]
            print(f"{ten:30s} khác m(x) {sum(x[0] != y[0] for x, y in zip(kq, chuan))}/{so}, "
                  f"khác tập {sum(x[1] != y[1] for x, y in zip(kq, chuan))}/{so}", flush=True)
        sys.exit()
    import fcport2
    if sys.argv[1] == "khong_don_dieu":
        print("chỉ số θ̂ theo định nghĩa và theo fcport2.py:", vi_du_khong_don_dieu(fcport2))
        sys.exit()
    loai, dau, so = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    kq = [so_sanh(fcport2, sinh_bai(dau + i, loai)) for i in range(so)]
    for q in ("lech_m", "lech_tap", "lech_max", "lech_theta", "nhieu_theta", "trong", "hoa", "khong_lien", "p_bang_alpha"):
        print(f"{q:14s} {sum(bool(v[q]) for v in kq)}/{so} bài")
    print("ứng viên:", sum(v["ung_vien"] for v in kq), "| lệch theta:", sum(v["lech_theta"] for v in kq))
