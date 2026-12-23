"""PIc-FC đợt 8 (thăm dò, dữ liệu dev): baseline QR cùng loại mô hình với PIc-FC, bản tách mẫu, PIc ngưỡng mịn. Giao thức: GIAO_THUC_DOT8_QR_MANH.md.
Chạy: python picfc8.py --graph=highSchool [--smoke]; tổng hợp: python picfc8.py --bao-cao"""
import os, sys, json, time, hashlib, datetime as dt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import picfc6 as P6  # noqa: E402  (đặt sẵn biến môi trường, probs tất định, them_pow)
from sklearn.ensemble import HistGradientBoostingRegressor  # noqa: E402
PC, pix, FC2m = P6.PC, P6.pix, P6.FC2m
K, B, SMOKE, RES, POWS = P6.K, P6.B, P6.SMOKE, P6.RES, P6.POWS
METHS = ("O", "Union", "P_bigX+", "QR_GB", "QR_GBr", "PIc", "PIc_min", "TACH", "TACH_X", "PIc_FC2"); DOI_THU = ("Union", "P_bigX+", "QR_GB", "QR_GBr"); TM = ("TACH", "TACH_X")
bam = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest()[:16]
SHA = {os.path.basename(f): bam(f) for f in (os.path.join(HERE, "fcport2.py"), os.path.join(HERE, "picfc6.py"), os.path.join(HERE, "picfc8.py"), PC.__file__, pix.__file__)}      # khóa chạy tiếp: chỉ gồm code
GT = os.path.join(HERE, "GIAO_THUC_DOT8_QR_MANH.md")
T975 = {2: 12.706, 3: 4.303, 20: 2.093}[B]          # phân vị 97,5% của phân phối t với B - 1 bậc tự do


def hgb_qr(Z, y):
    """Hồi quy phân vị mức 0,90 bằng gradient boosting, cùng siêu tham số với mô hình F của PIc-FC. Tắt dừng sớm để chạy đủ 300 vòng như F."""
    return HistGradientBoostingRegressor(loss="quantile", quantile=0.90, max_iter=300, learning_rate=0.05, random_state=0, early_stopping=False).fit(Z, y)


def dich(g, d, k, ci, ti):
    """Dịch cộng Mondrian: phần dư theo từng k, lấy max phân vị conformal."""
    t = max(pix.conf_q((d[ci] - g[ci])[k[ci] == j]) for j in range(1, K + 1)); return g[ti] + t


def nguong_min(A, S, d, k, buoc=22):
    """Ngưỡng vô hướng nhỏ nhất t để m(x; t·θ) đủ phủ ở mọi nhóm, tìm nhị phân trên [1e-3, 1e3] (họ tập lồng nhau theo t). Trả về inf nếu không đạt."""
    r = {j: int(np.ceil((int((k == j).sum()) + 1) * 0.9 - 1e-12)) for j in range(1, K + 1)}
    if any(r[j] > int((k == j).sum()) for j in r):
        return np.inf
    ok = lambda t: (lambda p: all(int(p[k == j].sum()) >= r[j] for j in r))(d <= pix.argmax_last(t * A - S)); lo, hi = np.log(1e-3), np.log(1e3)
    if not ok(np.exp(hi)):
        return np.inf
    for _ in range(buoc):
        mid = (lo + hi) / 2; lo, hi = (lo, mid) if ok(np.exp(mid)) else (mid, hi)
    return float(np.exp(hi))


def m_theo(A, S, t):
    return pix.argmax_last(t * A - S).astype(float) if np.isfinite(t) else np.full(len(A), np.inf)


def nhan_tu(G, S, d, k, mu):
    """Khớp K nhân tử trên một tập có nhãn bằng đúng bộ giải của PIc-FC2 (không có điểm kiểm tra)."""
    fa = FC2m.FC(FC2m.Tens(G, S, d, k), mu, repair=True); _, gi = fa.advance(0, fa.gi0, -1); return fa.S64[list(gi)]


def run_cfg(C, tgt):
    t0 = time.time(); c = C[tgt]; others = [r for r in C if r != tgt]; Pall = PC.probs(c["rf"], c["Xf"]); xi, pool = c["xi"], c["pool"]
    if SMOKE:
        pool = pool[np.random.default_rng(0).permutation(len(pool))[:600]]
    Poth = {r: PC.probs(c["rf"], C[r]["Xf"]) for r in others}; MM = int(max(c["nI"].max(), *(C[r]["nI"].max() for r in others))) + 1; out = {"N": c["N"], "cells": {}}; luu = {}
    for pw in POWS:
        d = c["D"][pw]; PL = pix.sub(dict(k=c["K"], d=d, nI=c["nI"], P=Pall, ss=c["ss"], n=float(c["n"])), pool)
        Zt = np.vstack([PC.base_feats(c, xi, Pall[xi], None)] + [PC.base_feats(C[r], np.arange(C[r]["N"]), Poth[r], None) for r in others])
        kt = np.concatenate([c["K"][xi]] + [C[r]["K"] for r in others]).astype(float); dt_ = np.concatenate([d[xi]] + [C[r]["D"][pw] for r in others]); nt = np.concatenate([c["nI"][xi]] + [C[r]["nI"] for r in others])
        model = PC.fit_G(Zt, kt, dt_, nt); pi = (0.9 * Pall[xi] + 0.01).mean(0); Zp = PC.base_feats(c, pool, Pall[pool], None)
        Wx, Sx = PC.WS(Pall[xi], pi, c["nI"][xi], MM); Wp, Sp = PC.WS(Pall[pool], pi, c["nI"][pool], MM); Fx = PC.F_tensor(model, PC.base_feats(c, xi, Pall[xi], None), c["nI"][xi], MM)
        mu32 = PC.fit_mu(Wx, Fx, Sx); mu = mu32.astype(float); Fp = PC.F_tensor(model, Zp, c["nI"][pool], MM); Mpath = PC.path(Wp, Fp, Sp, mu32); Gp = (Wp[:, :, None] * Fp).astype(np.float32)          # mu32: giữ đúng phép tính của đợt 5
        thX = nhan_tu((Wx[:, :, None] * Fx).astype(np.float32), Sx, d[xi], c["K"][xi], mu); A = {"PIc_min": np.einsum("ikm,k->im", Gp, mu), "TACH_X": np.einsum("ikm,k->im", Gp, thX)}; del Fx
        Pplus = np.vstack([Pall[xi]] + [Poth[r] for r in others]); ssp = np.concatenate([c["ss"][xi]] + [C[r]["ss"] for r in others]); XP = dict(k=kt.astype(int), d=dt_, nI=nt, P=Pplus, ss=ssp)
        St = pix.Std(pix.feats_big(XP)); gL = St(pix.feats_big(PL)) @ pix.qr_fit(St(pix.feats_big(XP)), dt_); hB, hR = hgb_qr(Zt, dt_), hgb_qr(Zt, dt_ / nt); gB, gR, nI = hB.predict(Zp), hR.predict(Zp), PL["nI"]
        ssum = {m: np.zeros(len(pool)) for m in METHS}; cnt = np.zeros(len(pool)); kc = {m: np.zeros(B) for m in METHS}; pk = {m: np.zeros((B, K, 2), int) for m in METHS}
        for r in range(B):
            f = pix.strat_split(PL["k"], np.random.default_rng(9200 + r)); ci, ti = np.where(f == 1)[0], np.where(f == 0)[0]; cal, te = pix.sub(PL, ci), pix.sub(PL, ti)
            ms = {"O": pix.m_O(cal, te), "Union": pix.m_union(cal, te), "P_bigX+": np.floor(dich(gL, PL["d"], PL["k"], ci, ti) + 1e-9), "QR_GB": np.floor(dich(gB, PL["d"], PL["k"], ci, ti) + 1e-9), "QR_GBr": np.floor(dich(gR, PL["d"] / nI, PL["k"], ci, ti) * nI[ti] + 1e-9)}
            j, _ = pix.path_cal(Mpath[ci], cal["d"], cal["k"]); ms["PIc"] = Mpath[ti, j]
            for m, a in A.items():          # PIc_min: PIc với ngưỡng mịn; TACH_X: nhân tử khớp trên X, cả tập hiệu chỉnh dành cho ngưỡng
                ms[m] = m_theo(a[ti], Sp[ti], nguong_min(a[ci], Sp[ci], cal["d"], cal["k"]))
            h = pix.strat_split(cal["k"], np.random.default_rng(9700 + r)) == 1; th = nhan_tu(Gp[ci][h], Sp[ci][h], cal["d"][h], cal["k"][h], mu); a = np.einsum("ikm,k->im", Gp, th)          # TACH: nhân tử trên nửa đầu, ngưỡng trên nửa sau
            ms["TACH"] = m_theo(a[ti], Sp[ti], nguong_min(a[ci][~h], Sp[ci][~h], cal["d"][~h], cal["k"][~h]))
            fc = FC2m.FC(FC2m.Tens(Gp[ci], Sp[ci], cal["d"], cal["k"]), mu, repair=True); ms["PIc_FC2"], _ = fc.predict(FC2m.Tens(Gp[ti], Sp[ti], te["d"], te["k"]), np.arange(len(ti)), ks=range(K)); del fc
            cnt[ti] += 1
            for m, mv in ms.items():
                cc, sz = te["d"] <= mv, pix.size_of(mv, te); ssum[m][ti] += sz; kc[m][r] = sz.mean()
                for k in range(1, K + 1):
                    s = te["k"] == k; pk[m][r, k - 1] = [s.sum(), cc[s].sum()]
        g = cnt > 0; msz = {m: ssum[m][g] / cnt[g] for m in METHS}; idx = np.random.default_rng(9300).integers(0, g.sum(), size=(2000, g.sum())); bs = {m: msz[m][idx].mean(1) for m in METHS}

        def ti_so(a, b):
            """[tỉ số, cận dưới, cận trên] với SD hiệu chỉnh Nadeau–Bengio qua các lần chia, kèm CI cũ có điều kiện trên kho."""
            v = kc[a] / kc[b]; w = T975 * v.std(ddof=1) * np.sqrt(1 / B + len(ti) / len(ci)); q = float(msz[a].mean() / msz[b].mean()); return [q, q - w, q + w, *map(float, np.quantile(bs[a] / bs[b], [0.025, 0.975]))]
        cv = {m: pk[m].sum(0) for m in METHS}; R = {f"{a}/{b}": ti_so(a, b) for a in METHS for b in METHS if a != b}
        out["cells"][str(pw)] = {"size": {m: float(msz[m].mean()) for m in METHS}, "phu_k": {m: (cv[m][:, 1] / np.maximum(cv[m][:, 0], 1)).tolist() for m in METHS}, "ratio": R, "n_iter": {"F": int(model.n_iter_), "QR_GB": int(hB.n_iter_), "QR_GBr": int(hR.n_iter_)}, "theta_X": thX.tolist()}
        luu.update({f"{pw}|{m}|mau": msz[m].astype(np.float32) for m in METHS}); luu.update({f"{pw}|{m}|chia": kc[m] for m in METHS}); luu.update({f"{pw}|{m}|phu": pk[m].astype(np.int32) for m in METHS}); s = lambda b: f"{R['PIc_FC2/' + b][0]:.3f} [{R['PIc_FC2/' + b][1]:.3f};{R['PIc_FC2/' + b][2]:.3f}]"
        print(f"  {tgt} pow {pw}: FC2/ QR {s('P_bigX+')} QR_GB {s('QR_GB')} QR_GBr {s('QR_GBr')} PIc {s('PIc')} PIc_min {s('PIc_min')} TACH {s('TACH')} TACH_X {s('TACH_X')} | phủ k xấu nhất " + " ".join(f"{m} {min(out['cells'][str(pw)]['phu_k'][m]):.3f}" for m in METHS) + f" | vòng {out['cells'][str(pw)]['n_iter']} (cộng dồn {time.time() - t0:.0f}s)", flush=True)
    return out, luu


def bao_cao():
    vn = lambda v: f"{v:.3f}".replace(".", ","); ci = lambda t: f"{vn(t[0])} [{vn(t[1])}; {vn(t[2])}]"; rows, lech = [], []
    for g in P6.GRAPHS:
        a, b = (json.load(open(os.path.join(RES, f"picfc{i}_{g}.json"), encoding="utf-8")) for i in (8, 6)); assert a["sha"] == SHA, f"{g}: kết quả chạy bằng bản code khác"
        for cfg, x in a.items():
            if cfg not in ("sha", "giao_thuc"):
                for pw, y in x["cells"].items():
                    rows.append((cfg, pw, y)); lech += [abs(y["size"][m] - b[cfg]["cells"][pw]["size"][m]) for m in ("PIc_FC2", "PIc", "P_bigX+")]
    n = len(rows); L = ["# Kết quả đợt 8: baseline QR mạnh, bản tách mẫu, PIc ngưỡng mịn (dữ liệu dev)", "", f"Sinh tự động bởi `picfc8.py --bao-cao` từ {n}/18 ô. SHA code: {SHA}. SHA giao thức: {bam(GT)}. Tái lập đợt 5: lệch lớn nhất của kích thước trung bình PIc-FC2, PIc, QR là {max(lech):.1e}.", "",
         "Số trong ngoặc là CI95 với SD hiệu chỉnh Nadeau–Bengio qua 20 lần chia. CI này chưa gồm biến thiên do khớp lại mô hình.", "", "| Cấu hình | pow | FC2/QR tuyến tính | FC2/QR_GB | FC2/QR_GBr | Đối thủ nhỏ nhất | FC2/PIc | FC2/PIc_min | FC2/TACH | FC2/TACH_X |", "|" + "---|" * 10]; P = [[], [], [], []]; ch = [0, 0, 0, 0]
    for cfg, pw, y in sorted(rows, key=lambda q: (q[1], q[0])):
        r, sz = y["ratio"], y["size"]; b = min(DOI_THU, key=lambda m: sz[m]); t = min(TM, key=lambda m: sz[m]); f = lambda m: r[f"PIc_FC2/{m}"]
        for i, (dung, v, muc) in enumerate(((pw == "0.3", f(b), 0.95), (True, f(b), 1.0), (True, f(t), 1.0), (True, f("PIc_min"), 1.0))):
            if dung:
                P[i].append(v[0] < muc - 0.015); ch[i] += v[2] < muc
        L.append(f"| {cfg} | {pw.replace('.', ',')} | {ci(f('P_bigX+'))} | {ci(f('QR_GB'))} | {ci(f('QR_GBr'))} | {b.replace('P_bigX+', 'QR tuyến tính')} | {ci(f('PIc'))} | {ci(f('PIc_min'))} | {ci(f('TACH'))} | {ci(f('TACH_X'))} |")
    L += ["", "| Cấu hình | pow | " + " | ".join(f"Phủ k xấu nhất {m.replace('P_bigX+', 'QR tuyến tính')}" for m in METHS) + " | Số vòng F / QR_GB / QR_GBr |", "|" + "---|" * (len(METHS) + 3)] + [f"| {cfg} | {pw.replace('.', ',')} | " + " | ".join(vn(min(y["phu_k"][m])) for m in METHS) + " | " + " / ".join(str(v) for v in y["n_iter"].values()) + " |" for cfg, pw, y in sorted(rows, key=lambda q: (q[1], q[0]))]
    L += ["", "## Kết luận theo quy tắc đã khóa", ""]
    if n < 18 or max(lech) > 1e-6:
        L.append(f"**Không kết luận:** {'chưa đủ 18 ô' if n < 18 else 'không tái lập được đợt 5 trong mức 1e-6, phải tìm nguyên nhân trước'}.")
    else:
        for i, (ten, can, muc) in enumerate((("Q1 (H3 với đối thủ mạnh, pow 0,3)", 6, "0,935"), ("Q2 (nhỏ hơn mọi đối thủ)", 12, "0,985"), ("Q3 (không cần tách mẫu)", 12, "0,985"), ("Q4 (H2 với PIc ngưỡng mịn)", 12, "0,985"))):
            L.append(f"- **{ten}:** {sum(P[i])}/{len(P[i])} ô có tỉ số < {muc} (cần ≥ {can}) → {'đạt' if sum(P[i]) >= can else 'không đạt'}. Trong đó {ch[i]} ô có cận trên CI95 dưới mức {'0,95' if i == 0 else '1,00'}.")
    open(os.path.join(HERE, "KET_QUA_DOT8.md"), "w", encoding="utf-8").write("\n".join(L) + "\n"); print("\n".join(L))


if __name__ == "__main__":
    if "--bao-cao" in sys.argv:
        bao_cao(); sys.exit()
    print(f"Đợt 8 bắt đầu {dt.datetime.now():%Y-%m-%d %H:%M:%S} SHA {SHA} giao thức {bam(GT)}", flush=True)
    for g in (P6.GRAPHS[:1] if SMOKE else P6.GRAPHS):
        ten = "picfc8_smoke" if SMOKE else f"picfc8_{g}"; f = os.path.join(RES, ten + ".json"); R = {"sha": SHA, "giao_thuc": bam(GT)}
        if os.path.exists(f) and not SMOKE:
            cu = json.load(open(f)); assert cu.get("sha") == SHA, f"{ten}.json chạy bằng bản code khác: chuyển tệp đó đi nơi khác trước khi chạy lại"; R = cu
        can = [rz for rz in (P6.RUN_RZ[:1] if SMOKE else P6.RUN_RZ) if f"{g}_R{rz}" not in R]
        if can:
            C = {rz: PC.prep(g, rz) for rz in P6.RZS}
            for rz in P6.RZS:
                P6.them_pow(C[rz], g, rz, 0.5)
            for rz in can:
                R[f"{g}_R{rz}"], luu = run_cfg(C, rz)
                if not SMOKE:
                    np.savez_compressed(os.path.join(RES, f"picfc8_mau_{g}_R{rz}.npz"), **luu)          # kích thước từng mẫu, kích thước và phủ từng lần chia; ghi trước tệp JSON
                json.dump(R, open(f + ".tmp", "w")); os.replace(f + ".tmp", f)
    print("xong", flush=True)
