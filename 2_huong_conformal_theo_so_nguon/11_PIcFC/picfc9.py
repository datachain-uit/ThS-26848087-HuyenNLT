"""PIc-FC đợt 9 (thăm dò, dữ liệu dev): bước hiệu chỉnh K nhân tử cho mọi hàm điểm, gọi là FC[s]. Giao thức: GIAO_THUC_DOT9_FC_CHO_MOI_DIEM.md.
Chạy: python picfc9.py --graph=highSchool [--smoke]; tổng hợp: python picfc9.py --bao-cao"""
import os, sys, json, time, datetime as dt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import picfc8 as P8  # noqa: E402  (dùng lại nguyên các hàm và đối thủ của đợt 8)
P6, PC, pix, FC2m, bam = P8.P6, P8.PC, P8.pix, P8.FC2m, P8.bam
K, B, SMOKE, RES, POWS, T975 = P8.K, P8.B, P8.SMOKE, P8.RES, P8.POWS, P8.T975
DIEM = ("Union", "QR", "QR_GB", "QR_GBr"); CU = {"Union": "Union", "QR": "P_bigX+", "QR_GB": "QR_GB", "QR_GBr": "QR_GBr"}          # tên trong đợt 8
METHS = tuple(f"{a}[{s}]" for s in DIEM for a in ("MAX", "PL", "FC")); NF = 5
SHA = dict(P8.SHA, **{"picfc9.py": bam(os.path.join(HERE, "picfc9.py"))}); GT = os.path.join(HERE, "GIAO_THUC_DOT9_FC_CHO_MOI_DIEM.md")


def ngoai_mau(Z, y):
    """Dự đoán ngoài mẫu trên X+ bằng 5 phần, để phần dư không lạc quan. Chỉ dùng dữ liệu học, không đụng tới kho hiệu chỉnh/kiểm tra."""
    f = np.random.default_rng(9500).permutation(len(y)) % NF; g = np.empty(len(y))
    for i in range(NF):
        g[f == i] = P8.hgb_qr(Z[f != i], y[f != i]).predict(Z[f == i])
    return g


def F_diem(H, q, c, nI, MM):
    """F_k(m | x) = tỉ lệ (nội suy tuyến tính) điểm học của nhóm k có s ≤ s(x, m), với s(x, m) = m/c(x) − q(x). Quy ước ở m = 0 và m ≥ |I| như F của PIc-FC."""
    m = np.arange(MM + 1)[None, :]; s = m / c[:, None] - q[:, None]; F = np.empty((len(nI), K, MM + 1), np.float32)
    for k in range(K):
        F[:, k] = np.interp(s.ravel(), H[k], (np.arange(len(H[k])) + 0.5) / len(H[k]), left=0.0, right=1.0).reshape(s.shape)
    F[np.broadcast_to((m >= nI[:, None])[:, None, :], F.shape)] = 1.0; F[:, :, 0] = 0.0; return np.maximum.accumulate(F, axis=2)


def run_cfg(C, tgt, cu):
    """cu: tệp picfc8_mau_* cùng cấu hình (kích thước và phủ của mọi phương pháp đợt 8, cùng 20 lần chia)."""
    t0 = time.time(); c = C[tgt]; others = [r for r in C if r != tgt]; Pall = PC.probs(c["rf"], c["Xf"]); xi, pool = c["xi"], c["pool"]
    if SMOKE:
        pool = pool[np.random.default_rng(0).permutation(len(pool))[:600]]
    Poth = {r: PC.probs(c["rf"], C[r]["Xf"]) for r in others}; MM = int(max(c["nI"].max(), *(C[r]["nI"].max() for r in others))) + 1; out = {"N": c["N"], "cells": {}}; luu = {}
    for pw in POWS:
        d = c["D"][pw]; PL = pix.sub(dict(k=c["K"], d=d, nI=c["nI"], P=Pall, ss=c["ss"], n=float(c["n"])), pool)
        Zt = np.vstack([PC.base_feats(c, xi, Pall[xi], None)] + [PC.base_feats(C[r], np.arange(C[r]["N"]), Poth[r], None) for r in others]); Zp = PC.base_feats(c, pool, Pall[pool], None)
        kt = np.concatenate([c["K"][xi]] + [C[r]["K"] for r in others]).astype(int); dt_ = np.concatenate([d[xi]] + [C[r]["D"][pw] for r in others]); nt = np.concatenate([c["nI"][xi]] + [C[r]["nI"] for r in others])
        Pplus = np.vstack([Pall[xi]] + [Poth[r] for r in others]); ssp = np.concatenate([c["ss"][xi]] + [C[r]["ss"] for r in others]); XP = dict(k=kt, d=dt_, nI=nt, P=Pplus, ss=ssp); St = pix.Std(pix.feats_big(XP)); be = pix.qr_fit(St(pix.feats_big(XP)), dt_)
        nI = PL["nI"]; mot = lambda n: np.ones(n); nx = len(xi)
        # với mỗi điểm s: (q trên kho từ mô hình khớp đủ X+, q trên X+ để lấy phần dư, c(x) trên kho, c(x) trên X+)
        qs = {"Union": (np.zeros(len(pool)), np.zeros(len(dt_)), mot(len(pool)), mot(len(dt_))), "QR": (St(pix.feats_big(PL)) @ be, St(pix.feats_big(XP)) @ be, mot(len(pool)), mot(len(dt_))),
              "QR_GB": (P8.hgb_qr(Zt, dt_).predict(Zp), ngoai_mau(Zt, dt_), mot(len(pool)), mot(len(dt_))), "QR_GBr": (P8.hgb_qr(Zt, dt_ / nt).predict(Zp), ngoai_mau(Zt, dt_ / nt), nI, nt)}
        pi = (0.9 * Pall[xi] + 0.01).mean(0); Wx, Sx = PC.WS(Pall[xi], pi, c["nI"][xi], MM); Wp, Sp = PC.WS(Pall[pool], pi, nI, MM); kc, pk, ssum, cnt, tg = {m: np.zeros(B) for m in METHS}, {m: np.zeros((B, K, 2), int) for m in METHS}, {m: np.zeros(len(pool)) for m in METHS}, np.zeros(len(pool)), {}
        chia = [(lambda f: (np.where(f == 1)[0], np.where(f == 0)[0]))(pix.strat_split(PL["k"], np.random.default_rng(9200 + r))) for r in range(B)]
        for s, (qp, qx, cp, cx) in qs.items():
            t1 = time.time(); e = dt_ / cx - qx; H = [np.sort(e[kt == k]) for k in range(1, K + 1)]; mu32 = PC.fit_mu(Wx, F_diem(H, qx[:nx], cx[:nx], c["nI"][xi], MM), Sx); mu = mu32.astype(float)
            G = (Wp[:, :, None] * F_diem(H, qp, cp, nI, MM)).astype(np.float32); A = np.einsum("ikm,k->im", G, mu); ep = PL["d"] / cp - qp
            for r, (ci, ti) in enumerate(chia):
                cal, te = pix.sub(PL, ci), pix.sub(PL, ti); q = max(pix.conf_q(ep[ci][cal["k"] == k]) for k in range(1, K + 1)); fc = FC2m.FC(FC2m.Tens(G[ci], Sp[ci], cal["d"], cal["k"]), mu, repair=True)
                ms = {"MAX": np.floor((qp[ti] + q) * cp[ti] + 1e-9), "PL": P8.m_theo(A[ti], Sp[ti], P8.nguong_min(A[ci], Sp[ci], cal["d"], cal["k"])), "FC": fc.predict(FC2m.Tens(G[ti], Sp[ti], te["d"], te["k"]), np.arange(len(ti)), ks=range(K))[0]}; del fc
                if s == DIEM[0]:
                    cnt[ti] += 1
                for a, mv in ms.items():
                    m = f"{a}[{s}]"; cc, sz = te["d"] <= mv, pix.size_of(mv, te); ssum[m][ti] += sz; kc[m][r] = sz.mean(); pk[m][r] = [[(te["k"] == k).sum(), cc[te["k"] == k].sum()] for k in range(1, K + 1)]
            tg[s] = round(time.time() - t1); del G, A
        if cu is not None:          # ghép kết quả đợt 8 cùng 20 lần chia và kiểm bốn bản lấy max có trùng đợt 8 không
            for m in ("O", "PIc_min", "PIc_FC2"):
                kc[m], pk[m] = cu[f"{pw}|{m}|chia"], cu[f"{pw}|{m}|phu"]
            lech = max(float(np.abs(kc[f"MAX[{s}]"] - cu[f"{pw}|{CU[s]}|chia"]).max()) for s in DIEM)
        else:
            lech = None
        g = cnt > 0; ten = list(kc); lt, lc = len(chia[0][1]), len(chia[0][0])

        def ti_so(a, b):
            v = kc[a] / kc[b]; w = T975 * v.std(ddof=1) * np.sqrt(1 / B + lt / lc); return [float(kc[a].mean() / kc[b].mean()), float(v.mean() - w), float(v.mean() + w)]
        phu = {m: (pk[m].sum(0)[:, 1] / np.maximum(pk[m].sum(0)[:, 0], 1)).tolist() for m in ten}; R = {f"{a}/{b}": ti_so(a, b) for a in ten for b in ten if a != b}
        out["cells"][str(pw)] = {"size": {m: float(kc[m].mean()) for m in ten}, "phu_k": phu, "ratio": R, "lech_dot8": lech, "giay": tg}
        luu.update({f"{pw}|{m}|chia": kc[m] for m in METHS}); luu.update({f"{pw}|{m}|phu": pk[m].astype(np.int32) for m in METHS}); luu.update({f"{pw}|{m}|mau": (ssum[m][g] / cnt[g]).astype(np.float32) for m in METHS})
        f3 = lambda k: f"{R[k][0]:.3f} [{R[k][1]:.3f};{R[k][2]:.3f}]"; print(f"  {tgt} pow {pw}: FC/MAX " + " ".join(f"{s} {f3(f'FC[{s}]/MAX[{s}]')}" for s in DIEM) + " | FC/PL " + " ".join(f"{s} {R[f'FC[{s}]/PL[{s}]'][0]:.3f}" for s in DIEM) + (f" | FC[QR_GB]/PIc_FC2 {f3('FC[QR_GB]/PIc_FC2')}" if cu is not None else "")
              + " | phủ k xấu nhất " + " ".join(f"{m} {min(phu[m]):.3f}" for m in ten) + f" | lệch đợt 8: {lech} | giây {tg} (cộng dồn {time.time() - t0:.0f}s)", flush=True)
    return out, luu


def bao_cao():
    vn = lambda v: f"{v:.3f}".replace(".", ","); ci = lambda t: f"{vn(t[0])} [{vn(t[1])}; {vn(t[2])}]"; rows = []
    for g in P6.GRAPHS:
        f = os.path.join(RES, f"picfc9_{g}.json")
        if os.path.exists(f):
            a = json.load(open(f, encoding="utf-8")); assert a["sha"] == SHA, f"{g}: kết quả chạy bằng bản code khác"; rows += [(cfg, pw, y) for cfg, x in a.items() if cfg not in ("sha", "giao_thuc") for pw, y in x["cells"].items()]
    rows.sort(key=lambda q: (q[1], q[0])); n = len(rows); lech = max(y["lech_dot8"] for *_, y in rows); hl = min(min(y["phu_k"][f"FC[{s}]"]) for *_, y in rows for s in DIEM); DT = [f"MAX[{s}]" for s in DIEM] + ["PIc_min"]
    L = ["# Kết quả đợt 9: bước hiệu chỉnh K nhân tử cho mọi hàm điểm (dữ liệu dev)", "", f"Sinh tự động bởi `picfc9.py --bao-cao` từ {n}/18 ô. SHA code: {SHA}. SHA giao thức: {bam(GT)}. Bốn bản lấy max lệch đợt 8 nhiều nhất {lech:.1e}. Phủ k xấu nhất của các bản FC: {vn(hl)}.", "", "Số trong ngoặc là CI95 với SD hiệu chỉnh Nadeau–Bengio qua 20 lần chia, chưa gồm biến thiên do khớp lại mô hình.", "",
         "| Cấu hình | pow | " + " | ".join(f"FC/MAX, điểm {s}" for s in DIEM) + " | FC[QR_GB]/đối thủ nhỏ nhất | Đối thủ nhỏ nhất | FC[QR_GB]/PIc-FC2 | FC[QR_GB]/PL[QR_GB] | FC[QR_GB]/O |", "|" + "---|" * 11]; V = {k: [] for k in ("V1", "V2", "V4", "V5", *DIEM)}; tren = {k: 0 for k in V}
    for cfg, pw, y in rows:
        r = y["ratio"]; b = min(DT, key=lambda m: y["size"][m]); f = lambda m: r[f"FC[QR_GB]/{m}"]; L.append(f"| {cfg} | {pw.replace('.', ',')} | " + " | ".join(ci(r[f"FC[{s}]/MAX[{s}]"]) for s in DIEM) + f" | {ci(f(b))} | {b} | {ci(f('PIc_FC2'))} | {ci(f('PL[QR_GB]'))} | {vn(f('O')[0])} |")
        for k, v, muc in [("V1", f("MAX[QR_GB]"), 1.0), ("V4", f("PIc_FC2"), 1.0), ("V5", f("PL[QR_GB]"), 1.0)] + ([("V2", f(b), 0.95)] if pw == "0.3" else []) + [(s, r[f"FC[{s}]/MAX[{s}]"], 1.0) for s in DIEM]:
            V[k].append(v[0] < muc - 0.015); tren[k] += v[2] < muc
    ten = [f"{a}[{s}]" for s in DIEM for a in ("MAX", "PL", "FC")]; L += ["", "| Cấu hình | pow | " + " | ".join(ten) + " |", "|" + "---|" * (len(ten) + 2)] + [f"| {cfg} | {pw.replace('.', ',')} | " + " | ".join(vn(min(y["phu_k"][m])) for m in ten) + " |" for cfg, pw, y in rows] + ["", "Bảng trên: phủ ở k xấu nhất.", "", "## Kết luận theo quy tắc đã khóa", ""]
    if n < 18 or lech > 1e-6 or hl < 0.88:
        L.append(f"**Không kết luận:** {'chưa đủ 18 ô' if n < 18 else 'không tái lập được đợt 8 trong mức 1e-6' if lech > 1e-6 else 'có bản FC phủ dưới 0,88, phải tìm nguyên nhân trước'}.")
    else:
        for k, t, can, m, c95 in (("V1", "nhỏ hơn chính QR_GB", 12, "0,985", "1,00"), ("V2", "H3: nhỏ hơn hẳn đối thủ mạnh nhất, pow 0,3", 6, "0,935", "0,95"), ("V4", "nhỏ hơn bản đóng băng PIc-FC2", 12, "0,985", "1,00"), ("V5", "lợi ích đến từ bước full conformal, không phải từ hình dạng", 12, "0,985", "1,00")):
            L.append(f"- **{k} ({t}):** {sum(V[k])}/{len(V[k])} ô có tỉ số < {m} (cần ≥ {can}) → {'đạt' if sum(V[k]) >= can else 'không đạt'}. {tren[k]} ô có cận trên CI95 dưới {c95}.")
        dat = [s for s in DIEM if sum(V[s]) >= 12]; L.append(f"- **V3 (dùng được cho mọi điểm):** " + "; ".join(f"{s} {sum(V[s])}/18" for s in DIEM) + f". Đạt ở {len(dat)}/4 loại điểm (cần 4/4) → {'đạt' if len(dat) == 4 else 'không đạt'}.")
    open(os.path.join(HERE, "KET_QUA_DOT9.md"), "w", encoding="utf-8").write("\n".join(L) + "\n"); print("\n".join(L))


if __name__ == "__main__":
    if "--bao-cao" in sys.argv:
        bao_cao(); sys.exit()
    print(f"Đợt 9 bắt đầu {dt.datetime.now():%Y-%m-%d %H:%M:%S} SHA {SHA} giao thức {bam(GT) if os.path.exists(GT) else None}", flush=True)
    for g in (P6.GRAPHS[:1] if SMOKE else P6.GRAPHS):
        ten = "picfc9_smoke" if SMOKE else f"picfc9_{g}"; f = os.path.join(RES, ten + ".json"); R = {"sha": SHA, "giao_thuc": bam(GT) if os.path.exists(GT) else None}
        if os.path.exists(f) and not SMOKE:
            cu = json.load(open(f)); assert cu.get("sha") == SHA, f"{ten}.json chạy bằng bản code khác: chuyển tệp đó đi nơi khác trước khi chạy lại"; R = cu
        can = [rz for rz in (P6.RUN_RZ[:1] if SMOKE else P6.RUN_RZ) if f"{g}_R{rz}" not in R]
        if can:
            C = {rz: PC.prep(g, rz) for rz in P6.RZS}
            for rz in P6.RZS:
                P6.them_pow(C[rz], g, rz, 0.5)
            for rz in can:
                R[f"{g}_R{rz}"], luu = run_cfg(C, rz, None if SMOKE else np.load(os.path.join(RES, f"picfc8_mau_{g}_R{rz}.npz")))
                if not SMOKE:
                    np.savez_compressed(os.path.join(RES, f"picfc9_mau_{g}_R{rz}.npz"), **luu)
                json.dump(R, open(f + ".tmp", "w")); os.replace(f + ".tmp", f)
    print("xong", flush=True)
