"""PIc-FC đợt 11 (thăm dò, dữ liệu dev): bộ giải PIc-FC với lưới nhân tử mịn. Không đổi công thức, chỉ đổi độ mịn của lưới θ. Giao thức: GIAO_THUC_DOT11_LUOI_MIN.md.
Chạy: python picfc11.py --graph=highSchool [--smoke]; tổng hợp: python picfc11.py --bao-cao"""
import os, sys, json, time, datetime as dt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import picfc9 as P9  # noqa: E402  (dùng lại F_diem, ngoai_mau và nguyên quy trình đợt 8, 9)
P8 = P9.P8; P6, PC, pix, FC2m, bam = P8.P6, P8.PC, P8.pix, P8.FC2m, P8.bam
K, B, SMOKE, RES, POWS, T975 = P8.K, P8.B, P8.SMOKE, P8.RES, P8.POWS, P8.T975
MIN = 4                                                             # mỗi bậc lưới cũ chia làm 4: 193 → 769 mức, khoảng cách 8,7% → 2,1%
MOI = ("PIc_FC2m", "FCm[QR_GB]"); DOI_THU = ("Union", "P_bigX+", "QR_GB", "QR_GBr"); CU8 = ("O", "PIc_min", "PIc_FC2") + DOI_THU
SHA = dict(P9.SHA, **{"picfc11.py": bam(os.path.join(HERE, "picfc11.py"))}); GT = os.path.join(HERE, "GIAO_THUC_DOT11_LUOI_MIN.md")


def luoi_min(mu):
    """Cùng khoảng [e^-10, e^6]·max(mu) như fcport2.grid2, chứa mọi mức của lưới cũ. Chỉ phụ thuộc mu (học ngoài tập hiệu chỉnh) nên không ảnh hưởng tính hợp lệ."""
    return np.concatenate([[0.0], float(np.max(mu)) * np.exp(np.linspace(-10.0, 6.0, 192 * MIN + 1))])


def run_cfg(C, tgt, cu8, cu9):
    t0 = time.time(); c = C[tgt]; others = [r for r in C if r != tgt]; Pall = PC.probs(c["rf"], c["Xf"]); xi, pool = c["xi"], c["pool"]
    if SMOKE:
        pool = pool[np.random.default_rng(0).permutation(len(pool))[:600]]
    Poth = {r: PC.probs(c["rf"], C[r]["Xf"]) for r in others}; MM = int(max(c["nI"].max(), *(C[r]["nI"].max() for r in others))) + 1; out = {"N": c["N"], "cells": {}}; luu = {}
    for pw in POWS:
        d = c["D"][pw]; PL = pix.sub(dict(k=c["K"], d=d, nI=c["nI"], P=Pall, ss=c["ss"], n=float(c["n"])), pool)
        Zt = np.vstack([PC.base_feats(c, xi, Pall[xi], None)] + [PC.base_feats(C[r], np.arange(C[r]["N"]), Poth[r], None) for r in others]); Zp = PC.base_feats(c, pool, Pall[pool], None)
        kt = np.concatenate([c["K"][xi]] + [C[r]["K"] for r in others]).astype(float); dt_ = np.concatenate([d[xi]] + [C[r]["D"][pw] for r in others]); nt = np.concatenate([c["nI"][xi]] + [C[r]["nI"] for r in others])
        pi = (0.9 * Pall[xi] + 0.01).mean(0); Wx, Sx = PC.WS(Pall[xi], pi, c["nI"][xi], MM); Wp, Sp = PC.WS(Pall[pool], pi, c["nI"][pool], MM); chia = []
        for r in range(B):
            f = pix.strat_split(PL["k"], np.random.default_rng(9200 + r)); chia.append((np.where(f == 1)[0], np.where(f == 0)[0]))
        kc = {m: np.zeros(B) for m in MOI + ("PIc_min_lai",)}; pk = {m: np.zeros((B, K, 2), int) for m in kc}; tg = {}
        for m in MOI:
            t1 = time.time()
            if m == "PIc_FC2m":          # đúng F, w và μ của đợt 8
                model = PC.fit_G(Zt, kt, dt_, nt); Fx = PC.F_tensor(model, PC.base_feats(c, xi, Pall[xi], None), c["nI"][xi], MM); mu = PC.fit_mu(Wx, Fx, Sx).astype(float); Fp = PC.F_tensor(model, Zp, c["nI"][pool], MM)
            else:                        # đúng F từ điểm QR_GB của đợt 9
                qp, qx = P8.hgb_qr(Zt, dt_).predict(Zp), P9.ngoai_mau(Zt, dt_); e = dt_ - qx; H = [np.sort(e[kt == k]) for k in range(1, K + 1)]; mot = np.ones
                nx = len(xi); Fx = P9.F_diem(H, qx[:nx], mot(nx), c["nI"][xi], MM); mu = PC.fit_mu(Wx, Fx, Sx).astype(float); Fp = P9.F_diem(H, qp, mot(len(pool)), c["nI"][pool], MM)
            G = (Wp[:, :, None] * Fp).astype(np.float32); del Fx, Fp; A = np.einsum("ikm,k->im", G, mu); S = luoi_min(mu)
            for r, (ci, ti) in enumerate(chia):
                cal, te = pix.sub(PL, ci), pix.sub(PL, ti); fc = FC2m.FC(FC2m.Tens(G[ci], Sp[ci], cal["d"], cal["k"]), mu, S=S, repair=True); ms = {m: fc.predict(FC2m.Tens(G[ti], Sp[ti], te["d"], te["k"]), np.arange(len(ti)), ks=range(K))[0]}; del fc
                if m == "PIc_FC2m":      # chạy lại PIc_min để kiểm F, w, μ trùng đợt 8
                    ms["PIc_min_lai"] = P8.m_theo(A[ti], Sp[ti], P8.nguong_min(A[ci], Sp[ci], cal["d"], cal["k"]))
                for a, mv in ms.items():
                    cc = te["d"] <= mv; kc[a][r] = pix.size_of(mv, te).mean(); pk[a][r] = [[(te["k"] == k).sum(), cc[te["k"] == k].sum()] for k in range(1, K + 1)]
            tg[m] = round(time.time() - t1); del G, A
        if SMOKE:                        # chạy thử: chỉ báo chạy được và thời gian, KHÔNG in kích thước hay tỉ số
            print(f"  chạy thử {tgt} pow {pw}: đủ {len(kc)} phương pháp, không NaN: {all(np.isfinite(v).all() for v in kc.values())}, giây {tg}", flush=True); continue
        lech = float(np.abs(kc.pop("PIc_min_lai") - cu8[f"{pw}|PIc_min|chia"]).max()); pk.pop("PIc_min_lai"); lt, lc = len(chia[0][1]), len(chia[0][0])
        for m in CU8:
            kc[m], pk[m] = cu8[f"{pw}|{m}|chia"], cu8[f"{pw}|{m}|phu"]
        kc["FC[QR_GB]"], pk["FC[QR_GB]"] = cu9[f"{pw}|FC[QR_GB]|chia"], cu9[f"{pw}|FC[QR_GB]|phu"]

        def ti_so(a, b):
            v = kc[a] / kc[b]; w = T975 * v.std(ddof=1) * np.sqrt(1 / B + lt / lc); q = float(kc[a].mean() / kc[b].mean()); return [q, float(v.mean() - w), float(v.mean() + w)]
        tong = {m: pk[m].sum(0) for m in kc}; phu = {m: (tong[m][:, 1] / np.maximum(tong[m][:, 0], 1)).tolist() for m in kc}; R = {f"{a}/{b}": ti_so(a, b) for a in MOI for b in kc if a != b}
        out["cells"][str(pw)] = {"size": {m: float(kc[m].mean()) for m in kc}, "phu_k": phu, "ratio": R, "lech_dot8": lech, "giay": tg}
        luu.update({f"{pw}|{m}|chia": kc[m] for m in MOI}); luu.update({f"{pw}|{m}|phu": pk[m].astype(np.int32) for m in MOI}); f3 = lambda k: f"{R[k][0]:.3f} [{R[k][1]:.3f};{R[k][2]:.3f}]"
        print(f"  {tgt} pow {pw}: FC2m/FC2 {f3('PIc_FC2m/PIc_FC2')} FC2m/QR_GB {f3('PIc_FC2m/QR_GB')} FC2m/PIc_min {f3('PIc_FC2m/PIc_min')} FCm[QR_GB]/QR_GB {f3('FCm[QR_GB]/QR_GB')} | phủ k xấu nhất " + " ".join(f"{m} {min(phu[m]):.3f}" for m in MOI) + f" | lệch đợt 8: {lech:.1e} | giây {tg} (cộng dồn {time.time() - t0:.0f}s)", flush=True)
    return out, luu


def phan_quyet(rows):
    """rows = [(cấu hình, pow, ô)]. Trả về [(mã, câu, đạt?)] theo quy tắc khóa trong giao thức."""
    n = len(rows); lech = max(y["lech_dot8"] for *_, y in rows); xau = min(min(y["phu_k"][m]) for *_, y in rows for m in MOI)
    if n < 18 or lech > 1e-6 or xau < 0.88:
        return [("DUNG", "chưa đủ 18 ô" if n < 18 else "không tái lập được đợt 8 trong mức 1e-6" if lech > 1e-6 else "có bản lưới mịn phủ dưới 0,88 ở một k, phải tìm nguyên nhân trước", False)]
    nho = lambda y: min(DOI_THU, key=lambda m: y["size"][m]); g = [y["ratio"]["PIc_FC2m/PIc_FC2"][0] for *_, y in rows]; q1 = [y["ratio"][f"PIc_FC2m/{nho(y)}"] for _, pw, y in rows if pw == "0.3"]; q2 = [y["ratio"][f"PIc_FC2m/{nho(y)}"] for *_, y in rows]; h2 = [y["ratio"]["PIc_FC2m/PIc_min"] for *_, y in rows]; v1 = [y["ratio"]["FCm[QR_GB]/QR_GB"] for *_, y in rows]
    d = lambda L, m: sum(v[0] < m for v in L); tr = lambda L, m: sum(v[2] < m for v in L); vn = lambda v: f"{v:.3f}".replace(".", ",")
    return [("M1", f"lưới mịn cho tập nhỏ hơn lưới cũ: trung bình tỉ số {vn(float(np.mean(g)))} (cần ≤ 0,990), nhỏ hơn 1 ở {sum(v < 1 for v in g)}/18 ô (cần ≥ 16)", np.mean(g) <= 0.990 and sum(v < 1 for v in g) >= 16),
            ("M2", f"H3 với đối thủ mạnh nhất, pow 0,3: {d(q1, 0.935)}/9 ô có tỉ số < 0,935 (cần ≥ 6); {tr(q1, 0.95)} ô có cận trên CI95 < 0,95", d(q1, 0.935) >= 6),
            ("M3", f"nhỏ hơn mọi đối thủ: {d(q2, 0.985)}/18 ô có tỉ số < 0,985 (cần ≥ 12); {tr(q2, 1.0)} ô có cận trên CI95 < 1", d(q2, 0.985) >= 12),
            ("M4", f"H2 với PIc ngưỡng chính xác: {d(h2, 0.985)}/18 ô có tỉ số < 0,985 (cần ≥ 12); {tr(h2, 1.0)} ô có cận trên CI95 < 1", d(h2, 0.985) >= 12),
            ("M5", f"bước hiệu chỉnh cho QR_GB, lưới mịn: {d(v1, 0.985)}/18 ô có FCm[QR_GB]/QR_GB < 0,985 (cần ≥ 12); {tr(v1, 1.0)} ô có cận trên CI95 < 1", d(v1, 0.985) >= 12)]


def bao_cao():
    vn = lambda v: f"{v:.3f}".replace(".", ","); ci = lambda t: f"{vn(t[0])} [{vn(t[1])}; {vn(t[2])}]"; rows = []
    for g in P6.GRAPHS:
        f = os.path.join(RES, f"picfc11_{g}.json")
        if os.path.exists(f):
            a = json.load(open(f, encoding="utf-8")); assert a["sha"] == SHA, f"{g}: kết quả chạy bằng bản code khác"; rows += [(cfg, pw, y) for cfg, x in a.items() if cfg not in ("sha", "giao_thuc") for pw, y in x["cells"].items()]
    rows.sort(key=lambda q: (q[1], q[0])); PQ = phan_quyet(rows); L = ["# Kết quả đợt 11: PIc-FC với lưới nhân tử mịn (dữ liệu dev)", "", f"Sinh tự động bởi `picfc11.py --bao-cao` từ {len(rows)}/18 ô. SHA code: {SHA}. SHA giao thức: {bam(GT)}. PIc_min chạy lại lệch đợt 8 nhiều nhất {max(y['lech_dot8'] for *_, y in rows):.1e}.", "",
         "Số trong ngoặc là CI95 với SD hiệu chỉnh Nadeau–Bengio qua 20 lần chia, chưa gồm biến thiên do khớp lại mô hình.", "", "## Kết luận theo quy tắc đã khóa", ""]
    L += [f"**Không kết luận:** {PQ[0][1]}."] if PQ[0][0] == "DUNG" else [f"- **{a}** ({t}) → {'đạt' if ok else 'không đạt'}." for a, t, ok in PQ]
    L += ["", "| Cấu hình | pow | Lưới mịn/lưới cũ | Lưới mịn/đối thủ nhỏ nhất | Đối thủ nhỏ nhất | Lưới mịn/QR_GB | Lưới mịn/PIc_min | FCm[QR_GB]/QR_GB | Phủ k xấu nhất | Phủ trung bình (mịn; cũ) |", "|" + "---|" * 10]
    for cfg, pw, y in rows:
        r = y["ratio"]; b = min(DOI_THU, key=lambda m: y["size"][m]); L.append(f"| {cfg} | {pw.replace('.', ',')} | {ci(r['PIc_FC2m/PIc_FC2'])} | {ci(r[f'PIc_FC2m/{b}'])} | {b.replace('P_bigX+', 'QR tuyến tính')} | {ci(r['PIc_FC2m/QR_GB'])} | {ci(r['PIc_FC2m/PIc_min'])} | {ci(r['FCm[QR_GB]/QR_GB'])} | {vn(min(y['phu_k']['PIc_FC2m']))} | {vn(np.mean(y['phu_k']['PIc_FC2m']))}; {vn(np.mean(y['phu_k']['PIc_FC2']))} |")
    open(os.path.join(HERE, "KET_QUA_DOT11.md"), "w", encoding="utf-8").write("\n".join(L) + "\n"); print("\n".join(L))


if __name__ == "__main__":
    if "--bao-cao" in sys.argv:
        bao_cao(); sys.exit()
    print(f"Đợt 11 bắt đầu {dt.datetime.now():%Y-%m-%d %H:%M:%S} SHA {SHA} giao thức {bam(GT) if os.path.exists(GT) else None}", flush=True)
    for g in (P6.GRAPHS[:1] if SMOKE else P6.GRAPHS):
        f = os.path.join(RES, f"picfc11_{g}.json"); R = {"sha": SHA, "giao_thuc": bam(GT) if os.path.exists(GT) else None}
        if os.path.exists(f) and not SMOKE:
            cu = json.load(open(f)); assert cu.get("sha") == SHA, f"picfc11_{g}.json chạy bằng bản code khác: chuyển tệp đó đi nơi khác trước khi chạy lại"; R = cu
        can = [rz for rz in (P6.RUN_RZ[:1] if SMOKE else P6.RUN_RZ) if f"{g}_R{rz}" not in R]
        if can:
            C = {rz: PC.prep(g, rz) for rz in P6.RZS}
            for rz in P6.RZS:
                P6.them_pow(C[rz], g, rz, 0.5)
            for rz in can:
                R[f"{g}_R{rz}"], luu = run_cfg(C, rz, *(np.load(os.path.join(RES, f"picfc{i}_mau_{g}_R{rz}.npz")) for i in (8, 9)))
                if not SMOKE:
                    np.savez_compressed(os.path.join(RES, f"picfc11_mau_{g}_R{rz}.npz"), **luu); json.dump(R, open(f + ".tmp", "w")); os.replace(f + ".tmp", f)
    print("xong", flush=True)
