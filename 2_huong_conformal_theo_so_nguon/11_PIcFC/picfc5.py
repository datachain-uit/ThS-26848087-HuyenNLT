"""PIc-FC đợt 4 (thăm dò, dữ liệu dev): thêm MDCP dạng tích lũy và pow 0,5. Giao thức: GIAO_THUC_DOT4_MDCP_TICH_LUY.md (dựa trên picfc4.py).
Chạy: python picfc5.py --graph=highSchool [--rz=1-15 ...] [--smoke]"""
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


POWS = (0.3, 0.5)


def m_mdcp_tl(SG, cal, ci, te, ti):
    """MDCP tích lũy: σ(x, m) = Σ_k λ_k(x)·F_k(m | x) không giảm theo m, nên tập nhận là đoạn đầu.
    p_k(x, m) = (1 + #{i ∈ nhóm k: σ_i ≥ σ(x, m)})/(n_k + 1) > α cho ít nhất một k ⇔ σ(x, m) ≤ max_k q_k."""
    sc = SG[ci, cal["d"].astype(int)]; q = max(pix.conf_q(sc[cal["k"] == k]) for k in range(1, K + 1))
    mm = np.arange(SG.shape[1])[None, :]; ok = (SG[ti] <= q) & (mm <= te["nI"][:, None])
    return (ok * mm).max(1).astype(float)


def them_pow(c, graph, rz, pw):
    """Độ sâu ở mức pow mới, tính như picond.prep; kiểm lại bằng D[0.3] đã có."""
    n, A, S = pix.load(graph, rz); D = {pw: [], 0.3: []}
    for i, (inf, pr, gt) in enumerate(S):
        o = inf[np.argsort(-pr[inf], kind="stable")]; pp = np.full(n, np.inf); pp[o] = np.arange(1, len(o) + 1); v = np.sort(pp[np.nonzero(gt)[0]])
        for q in D:
            D[q].append(v[pix.qneed(int(c["K"][i]), q) - 1])
    assert np.array_equal(np.array(D[0.3], float), c["D"][0.3]); c["D"][pw] = np.array(D[pw], float)
    assert (c["D"][pw] >= 1).all() and (c["D"][pw] <= c["nI"]).all()


def run_cfg(C, tgt):
    t0 = dt.datetime.now(); c = C[tgt]; others = [r for r in C if r != tgt]
    rf = c["rf"]; Pall = PC.probs(rf, c["Xf"]); xi, pool = c["xi"], c["pool"]
    if SMOKE:
        pool = pool[np.random.default_rng(0).permutation(len(pool))[:600]]
    Poth = {r: PC.probs(rf, C[r]["Xf"]) for r in others}
    MM = int(max(c["nI"].max(), *(C[r]["nI"].max() for r in others))) + 1
    out = {"N": c["N"], "cells": {}}
    for pw in POWS:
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
        meths = ("O", "Union", "NAPS_bestX", "P_bigX+", "PIc", "PIc_FC", "MDCP_TL", "MDCP_TLmu")
        lam_mu = Wp * mu[None, :]; lam_mu = lam_mu / lam_mu.sum(1, keepdims=True)
        SG = {"MDCP_TL": np.einsum("ik,ikm->im", Pall[pool].astype(float), Fp.astype(float)).round(9),      # λ = p̂(k | x)
              "MDCP_TLmu": np.einsum("ik,ikm->im", lam_mu.astype(float), Fp.astype(float)).round(9)}        # λ ∝ w_k μ_k (hình dạng của PIc)
        assert all((np.diff(v, axis=1) >= 0).all() for v in SG.values()), "σ phải không giảm theo m"
        ssum = {m: np.zeros(len(pool)) for m in meths}; cnt = np.zeros(len(pool)); cov = {m: np.zeros((K, 2)) for m in meths}; tfc = []
        for r in range(B):
            f = pix.strat_split(PL["k"], np.random.default_rng(9200 + r)); ci, ti = np.where(f == 1)[0], np.where(f == 0)[0]
            cal, te = pix.sub(PL, ci), pix.sub(PL, ti)
            ms = {"O": pix.m_O(cal, te), "Union": pix.m_union(cal, te), "NAPS_bestX": pix.m_naps(cal, te, aKx, ALPHA - aKx)}
            tq = max(pix.conf_q((cal["d"] - gP2[ci])[cal["k"] == k]) for k in range(1, K + 1))
            ms["P_bigX+"] = np.floor(gP2[ti] + tq + 1e-9) if np.isfinite(tq) else np.full(len(ti), np.inf)
            j, _ = pix.path_cal(Mpath[ci], cal["d"], cal["k"]); ms["PIc"] = Mpath[ti, j]
            for nm_, v in SG.items():
                ms[nm_] = m_mdcp_tl(v, cal, ci, te, ti)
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
        R = {f"PIc_FC/{b}": ratio("PIc_FC", b) for b in meths if b != "PIc_FC"}
        R.update({"MDCP_TL/Union": ratio("MDCP_TL", "Union"), "MDCP_TLmu/Union": ratio("MDCP_TLmu", "Union"), "PIc/Union": ratio("PIc", "Union"), "MDCP_TL/PIc": ratio("MDCP_TL", "PIc")})
        bl = min(("Union", "NAPS_bestX", "P_bigX+", "MDCP_TL"), key=lambda m: msz[m].mean())
        out["cells"][str(pw)] = {"aKx": aKx, "worst_k": wk, "mean_k": mk, "size": {m: float(msz[m].mean()) for m in meths}, "ratio": R, "bl_tot_nhat": bl,
                                 "hop_le": bool(wk["PIc_FC"] >= 0.88), "H2": bool(R["PIc_FC/PIc"][2] < 1.0), "H3": bool(R["PIc_FC/" + bl][2] < 0.95), "sec_per_pt_FC": float(np.mean(tfc))}
        g = lambda b: f"{R['PIc_FC/' + b][0]:.3f} [{R['PIc_FC/' + b][2]:.3f}]"
        print(f"  {tgt} pow {pw}: FC wk {wk['PIc_FC']:.3f} | FC/PIc {g('PIc')} FC/QR {g('P_bigX+')} FC/Union {g('Union')} FC/TL {g('MDCP_TL')} (wk {wk['MDCP_TL']:.3f}) FC/TLmu {g('MDCP_TLmu')} (wk {wk['MDCP_TLmu']:.3f}) FC/O {R['PIc_FC/O'][0]:.2f}"
              f" | tốt nhất {bl} | H2 {out['cells'][str(pw)]['H2']} H3 {out['cells'][str(pw)]['H3']} ({(dt.datetime.now()-t0).total_seconds():.0f}s)", flush=True)
    return out


if __name__ == "__main__":
    sha = {f: hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest()[:16] for f in ("GIAO_THUC_DOT4_MDCP_TICH_LUY.md", "fcport.py", "picfc5.py")}
    print(f"PIc-FC bắt đầu {dt.datetime.now():%Y-%m-%d %H:%M:%S} SHA {sha}", flush=True)
    R = {"sha": sha}
    for g in (GRAPHS[:1] if SMOKE else GRAPHS):
        C = {rz: PC.prep(g, rz) for rz in RZS}
        for rz in RZS:
            them_pow(C[rz], g, rz, 0.5)
        for rz in (RUN_RZ[:1] if SMOKE else RUN_RZ):
            R[f"{g}_R{rz}"] = run_cfg(C, rz)
            json.dump(R, open(os.path.join(RES, ("picfc5_smoke" if SMOKE else "picfc5_" + "_".join(GRAPHS) + "_R" + "_".join(RUN_RZ)) + ".json"), "w"))
    print("xong", flush=True)
