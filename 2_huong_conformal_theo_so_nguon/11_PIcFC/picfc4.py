"""PIc-FC đợt 3 (thăm dò): thêm Kandinsky và Ding. Giao thức: GIAO_THUC_DOT3_BASELINE.md (dựa trên picfc3.py). Chạy: python picfc.py [--smoke] [--graph=highSchool] [--rz=1-15 ...]"""
import os, sys, json, time, hashlib, datetime as dt
os.environ.setdefault("NO_VENV", "1"); os.environ["SIZE_RULE"] = "I"
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
sys.path.append(os.path.join(ROOT, "2_huong_conformal_theo_so_nguon", "10_PIcond"))
sys.path.append(HERE)
import picond as PC  # noqa: E402
import fcport as FCm  # noqa: E402
pix = PC.pix
SMOKE = "--smoke" in sys.argv
GRAPHS = [a.split("=")[1] for a in sys.argv if a.startswith("--graph=")] or ["highSchool", "sfhh", "bkFratB"]
RZS = PC.RZS
RUN_RZ = [a.split("=")[1] for a in sys.argv if a.startswith("--rz=")] or RZS
K, ALPHA, B = 15, 0.10, (2 if SMOKE else 20)
RES = os.path.join(HERE, "results"); os.makedirs(RES, exist_ok=True)


def m_kandinsky(cal, te, Fc, Ft):
    """Kandinsky XY chuyển thể: QR pinball mức 1-α của d trên 1{k=c}⊗[1, feats] (= QR riêng từng k), m = max_k q̂(x,k)."""
    out = np.full(len(te["k"]), -np.inf)
    for k in range(1, K + 1):
        s = cal["k"] == k
        if s.sum() < Fc.shape[1] + 5:
            return np.full(len(te["k"]), np.inf)
        b = pix.qr_fit(Fc[s], cal["d"][s])
        out = np.maximum(out, np.ceil(Ft @ b - 1e-9))
    return out


def m_ding(cal, te, rng, gam=0.3, M=5, nmin=20):
    """Clustered CP (Ding et al.) chuyển thể: gom k theo vectơ phân vị của d/|I|, ngưỡng theo cụm, m = max_k q_cụm(k)."""
    from sklearn.cluster import KMeans
    n = len(cal["k"]); f = rng.random(n) < gam
    v = cal["d"] / np.maximum(cal["nI"], 1); lev = [0.5, 0.6, 0.7, 0.8, 0.9]
    feat, ok = [], []
    for k in range(1, K + 1):
        s = f & (cal["k"] == k)
        ok.append(s.sum() >= nmin); feat.append(np.quantile(v[s], lev) if s.sum() else np.zeros(len(lev)))
    ok = np.array(ok); lab = np.full(K, -1)
    if ok.sum() >= M:
        lab[ok] = KMeans(n_clusters=M, n_init=10, random_state=0).fit_predict(np.array(feat)[ok])
    q = {}
    for c in set(lab.tolist()):
        ks = np.where(lab == c)[0] + 1; s = (~f) & np.isin(cal["k"], ks)
        q[c] = pix.conf_q(cal["d"][s])
    return np.full(len(te["k"]), max(q[lab[k - 1]] for k in range(1, K + 1)))


def run_cfg(C, tgt):
    t0 = dt.datetime.now(); c = C[tgt]; others = [r for r in C if r != tgt]
    rf = c["rf"]; Pall = PC.probs(rf, c["Xf"]); xi, pool = c["xi"], c["pool"]
    if SMOKE:
        pool = pool[np.random.default_rng(0).permutation(len(pool))[:600]]
    Poth = {r: PC.probs(rf, C[r]["Xf"]) for r in others}
    MM = int(max(c["nI"].max(), *(C[r]["nI"].max() for r in others))) + 1
    out = {"N": c["N"], "cells": {}}
    for pw in (0.3, 1.0):
        d = c["D"][pw]
        ALL = dict(k=c["K"], d=d, nI=c["nI"], P=Pall, ss=c["ss"], n=float(c["n"]))
        X = pix.sub(ALL, xi); PL = pix.sub(ALL, pool)
        Zt = np.vstack([PC.base_feats(c, xi, Pall[xi], None)] + [PC.base_feats(C[r], np.arange(C[r]["N"]), Poth[r], None) for r in others])
        kt = np.concatenate([c["K"][xi]] + [C[r]["K"] for r in others]).astype(float)
        dt_ = np.concatenate([d[xi]] + [C[r]["D"][pw] for r in others]); nt = np.concatenate([c["nI"][xi]] + [C[r]["nI"] for r in others])
        model = PC.fit_G(Zt, kt, dt_, nt)
        pi = (0.9 * Pall[xi] + 0.01).mean(0)
        Wx, Sx = PC.WS(Pall[xi], pi, c["nI"][xi], MM); Wp, Sp = PC.WS(Pall[pool], pi, c["nI"][pool], MM)
        Fx = PC.F_tensor(model, PC.base_feats(c, xi, Pall[xi], None), c["nI"][xi], MM)
        mu = PC.fit_mu(Wx, Fx, Sx)
        Fp = PC.F_tensor(model, PC.base_feats(c, pool, Pall[pool], None), c["nI"][pool], MM)
        Mpath = PC.path(Wp, Fp, Sp, mu)
        Gp = (Wp[:, :, None] * Fp).astype(np.float32)
        # QR trên X+
        Pplus = np.vstack([Pall[xi]] + [Poth[r] for r in others]); ssp = np.concatenate([c["ss"][xi]] + [C[r]["ss"] for r in others])
        XP = dict(k=kt.astype(int), d=dt_, nI=nt, P=Pplus, ss=ssp)
        St2 = pix.Std(pix.feats_big(XP)); beta2 = pix.qr_fit(St2(pix.feats_big(XP)), XP["d"]); gP2 = St2(pix.feats_big(PL)) @ beta2
        aKx = pix.naps_best_choose(X, np.random.default_rng(9101))
        meths = ("O", "Union", "NAPS_bestX", "P_bigX+", "PIc", "PIc_FC", "MDCP_M1", "MDCP_M1b", "Kandinsky", "Ding")
        FB = St2(pix.feats_big(PL))
        pmf = np.diff(Fp, axis=2, prepend=0.0)
        SIG = np.einsum("ik,ikm->im", (Wp * mu[None, :]).astype(np.float32), pmf)   # sigma(x_i, m)
        SIGb = np.einsum("ik,ikm->im", Pall[pool].astype(np.float32), pmf)          # MDCP-M1 theo định nghĩa: sum_k p(k|x) g_k(d|x)
        ssum = {m: np.zeros(len(pool)) for m in meths}; cnt = np.zeros(len(pool)); cov = {m: np.zeros((K, 2)) for m in meths}; tfc = []
        for r in range(B):
            f = pix.strat_split(PL["k"], np.random.default_rng(9200 + r)); ci, ti = np.where(f == 1)[0], np.where(f == 0)[0]
            cal, te = pix.sub(PL, ci), pix.sub(PL, ti)
            ms = {"O": pix.m_O(cal, te), "Union": pix.m_union(cal, te), "NAPS_bestX": pix.m_naps(cal, te, aKx, ALPHA - aKx)}
            tq = max(pix.conf_q((cal["d"] - gP2[ci])[cal["k"] == k]) for k in range(1, K + 1))
            ms["P_bigX+"] = np.floor(gP2[ti] + tq + 1e-9) if np.isfinite(tq) else np.full(len(ti), np.inf)
            ms["Kandinsky"] = m_kandinsky(cal, te, FB[ci], FB[ti]); ms["Ding"] = m_ding(cal, te, np.random.default_rng(9400 + r))
            j, _ = pix.path_cal(Mpath[ci], cal["d"], cal["k"]); ms["PIc"] = Mpath[ti, j]
            for nm_, SG in (("MDCP_M1", SIG), ("MDCP_M1b", SIGb)):
                sc = SG[ci, cal["d"].astype(int)]
                acc = np.zeros((len(ti), SG.shape[1]), bool)
                for k in range(1, K + 1):
                    sk = np.sort(sc[cal["k"] == k]); nk = len(sk)
                    pk = (1 + np.searchsorted(sk, SG[ti], side="right")) / (nk + 1)
                    acc |= pk > ALPHA
                mm = np.arange(SG.shape[1])[None, :]
                acc &= (mm >= 1) & (mm <= PL["nI"][ti][:, None])
                ms[nm_] = np.where(acc.any(1), (acc * mm).max(1), 0).astype(float)
            tb = time.time()
            Tc = FCm.Tens(Gp[ci], Sp[ci], cal["d"], cal["k"]); Tt = FCm.Tens(Gp[ti], Sp[ti], te["d"], te["k"])
            fc = FCm.FC(Tc, mu.astype(float), score="scale", repair=True, CS=np.array([1.0], np.float32))
            mfc, _ = fc.predict(Tt, np.arange(len(ti)))
            ms["PIc_FC"] = mfc; tfc.append((time.time() - tb) / len(ti)); del fc
            cnt[ti] += 1
            for m, mv in ms.items():
                sz = pix.size_of(mv, te); cc = te["d"] <= mv; ssum[m][ti] += sz
                for k in range(1, K + 1):
                    s_ = te["k"] == k; cov[m][k - 1] += [s_.sum(), cc[s_].sum()]
        keep = cnt > 0; msz = {m: ssum[m][keep] / cnt[keep] for m in meths}
        idx = np.random.default_rng(9300).integers(0, keep.sum(), size=(2000, keep.sum()))
        def ratio(a, b):
            bs = msz[a][idx].mean(1) / msz[b][idx].mean(1)
            return [float(msz[a].mean() / msz[b].mean()), float(np.quantile(bs, 0.025)), float(np.quantile(bs, 0.975))]
        wk = {m: float((cov[m][:, 1] / np.maximum(cov[m][:, 0], 1)).min()) for m in meths}
        mk = {m: float((cov[m][:, 1] / np.maximum(cov[m][:, 0], 1)).mean()) for m in meths}
        R = {f"PIc_FC/{b}": ratio("PIc_FC", b) for b in ("O", "Union", "NAPS_bestX", "P_bigX+", "PIc", "MDCP_M1", "MDCP_M1b", "Kandinsky", "Ding")}
        R["MDCP_M1b/Union"] = ratio("MDCP_M1b", "Union")
        R["MDCP_M1/Union"] = ratio("MDCP_M1", "Union"); R["MDCP_M1/PIc"] = ratio("MDCP_M1", "PIc")
        R["PIc/Union"] = ratio("PIc", "Union")
        ok = wk["PIc_FC"] >= 0.88 and R["PIc_FC/Union"][2] < 0.90 and R["PIc_FC/NAPS_bestX"][2] < 0.90 and R["PIc_FC/P_bigX+"][2] < 1.0
        out["cells"][str(pw)] = {"aKx": aKx, "worst_k": wk, "mean_k": mk, "size": {m: float(msz[m].mean()) for m in meths}, "ratio": R,
                                 "pass": bool(ok), "pass_bosung": bool(ok and R["PIc_FC/MDCP_M1"][2] < 0.90), "pass_bosung2": bool(ok and R["PIc_FC/MDCP_M1b"][2] < 0.90), "pass_dot3": bool(wk["PIc_FC"] >= 0.88 and R["PIc_FC/Kandinsky"][2] < 0.90 and R["PIc_FC/Ding"][2] < 0.90), "sec_per_pt_FC": float(np.mean(tfc))}
        print(f"  {tgt} pow {pw}: FC wk {wk['PIc_FC']:.3f} meanK {mk['PIc_FC']:.3f} (PIc {mk['PIc']:.3f}) | FC/Union {R['PIc_FC/Union'][0]:.3f} [{R['PIc_FC/Union'][2]:.3f}] "
              f"FC/QR+ {R['PIc_FC/P_bigX+'][0]:.3f} [{R['PIc_FC/P_bigX+'][2]:.3f}] FC/PIc {R['PIc_FC/PIc'][0]:.3f} [{R['PIc_FC/PIc'][2]:.3f}] FC/O {R['PIc_FC/O'][0]:.2f} "
              f"FC/MDCP {R['PIc_FC/MDCP_M1'][0]:.3f} [{R['PIc_FC/MDCP_M1'][2]:.3f}] MDCP wk {wk['MDCP_M1']:.3f} MDCP/Union {R['MDCP_M1/Union'][0]:.3f} FC/M1b {R['PIc_FC/MDCP_M1b'][0]:.3f} [{R['PIc_FC/MDCP_M1b'][2]:.3f}] M1b/Union {R['MDCP_M1b/Union'][0]:.3f} wkM1b {wk['MDCP_M1b']:.3f} | Kand wk {wk['Kandinsky']:.3f} FC/Kand {R['PIc_FC/Kandinsky'][0]:.3f} [{R['PIc_FC/Kandinsky'][2]:.3f}] Ding wk {wk['Ding']:.3f} FC/Ding {R['PIc_FC/Ding'][0]:.3f} [{R['PIc_FC/Ding'][2]:.3f}] -> {'ĐẠT' if ok else 'không'}/{'ĐẠT+' if (ok and R['PIc_FC/MDCP_M1'][2] < 0.90) else '-'} ({(dt.datetime.now()-t0).total_seconds():.0f}s, {np.mean(tfc)*1000:.1f} ms/điểm)", flush=True)
    return out


if __name__ == "__main__":
    sha = {f: hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest()[:16] for f in ("GIAO_THUC_PIcFC.md", "GIAO_THUC_BOSUNG_MDCP.md", "GIAO_THUC_DOT2.md", "GIAO_THUC_DOT3_BASELINE.md", "fcport.py", "picfc4.py")}
    print(f"PIc-FC bắt đầu {dt.datetime.now():%Y-%m-%d %H:%M:%S} SHA {sha}", flush=True)
    R = {"sha": sha}
    for g in (GRAPHS[:1] if SMOKE else GRAPHS):
        C = {rz: PC.prep(g, rz) for rz in RZS}
        for rz in (RUN_RZ[:1] if SMOKE else RUN_RZ):
            R[f"{g}_R{rz}"] = run_cfg(C, rz)
            json.dump(R, open(os.path.join(RES, ("picfc4_smoke" if SMOKE else "picfc4_" + "_".join(GRAPHS) + "_R" + "_".join(RUN_RZ)) + ".json"), "w"))
    print("xong", flush=True)
