"""PI-cond (thăm dò). Giao thức: GIAO_THUC_PIcond.md. Chạy: python picond.py [--smoke] [--graph=highSchool]"""
import os, sys, json, hashlib, datetime as dt
os.environ.setdefault("NO_VENV", "1"); os.environ["SIZE_RULE"] = "I"
import numpy as np
import networkx as nx
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
sys.path.append(os.path.join(ROOT, "2_huong_conformal_theo_so_nguon", "9_PIX_du_lieu_tac_gia"))
import pix  # noqa: E402
jk = pix.jk
SMOKE = "--smoke" in sys.argv
GRAPHS = [a.split("=")[1] for a in sys.argv if a.startswith("--graph=")] or ["highSchool", "sfhh", "bkFratB"]
RZS = ["1-15", "11-25", "21-35"]
RUN_RZ = [a.split("=")[1] for a in sys.argv if a.startswith("--rz=")] or RZS
K, ALPHA, B = 15, 0.10, (3 if SMOKE else 20)
NU = 24
RES = os.path.join(HERE, "results"); os.makedirs(RES, exist_ok=True)


def leiden_labels(G, n):
    import igraph as ig
    import leidenalg as la
    H = ig.Graph(n=n, edges=list(G.edges()))
    ld = np.array(la.find_partition(H, la.RBConfigurationVertexPartition, resolution_parameter=1.0, seed=0).membership, int)
    return ld, ld[np.random.default_rng(0).permutation(n)]


def comm_feats(inf, lab):
    _, c = np.unique(lab[inf], return_counts=True); p = c / c.sum()
    return [len(c), float(-(p * np.log(p)).sum()), float(p.max()), int((c >= 2).sum())]


def prep(graph, rz):
    n, A, S = pix.load(graph, rz); N = len(S)
    Kk = np.array([int(s[2].sum()) for s in S]); SRC = [np.nonzero(s[2])[0] for s in S]
    nI = np.array([len(s[0]) for s in S], float)
    assert all(np.isin(SRC[i], S[i][0]).all() for i in range(N)), "nguồn phải thuộc I"
    Xf = np.array([jk.feats(A, s[0]) for s in S])
    ss = np.array([s[1][s[0]].sum() for s in S]); pmax = np.array([s[1][s[0]].max() for s in S])
    perm = np.random.default_rng(20261118).permutation(N); ktr, rest = perm[:jk.N_KTR], perm[jk.N_KTR:]
    rf = RandomForestClassifier(n_estimators=300, min_samples_leaf=5, random_state=0, n_jobs=-1).fit(Xf[ktr], Kk[ktr])
    rk = Kk[rest]; rx = np.random.default_rng(9100)
    xi = np.concatenate([rx.permutation(rest[rk == k])[: 1800 // K] for k in range(1, K + 1)])
    pool = np.setdiff1d(rest, xi)
    G = nx.from_scipy_sparse_array(A); lab, rlab = leiden_labels(G, n)
    CF = np.array([comm_feats(s[0], lab) for s in S], float); RCF = np.array([comm_feats(s[0], rlab) for s in S], float)
    pos = []
    for inf, pr, gt in S:
        o = inf[np.argsort(-pr[inf], kind="stable")]; pp = np.full(n, np.inf); pp[o] = np.arange(1, len(o) + 1); pos.append(pp)
    D = {}
    for pw in (0.3, 1.0):
        D[pw] = np.array([np.sort(pos[i][SRC[i]])[pix.qneed(Kk[i], pw) - 1] for i in range(N)], float)
        assert (D[pw] >= 1).all() and (D[pw] <= nI).all()
    return dict(n=n, N=N, K=Kk, nI=nI, Xf=Xf, ss=ss, pmax=pmax, rf=rf, ktr=ktr, xi=xi, pool=pool, CF=CF, RCF=RCF, D=D)


def probs(rf, Xf):
    P = np.zeros((len(Xf), K)); P[:, [c - 1 for c in rf.classes_]] = rf.predict_proba(Xf); return P


def base_feats(c, idx, P, comm):
    Z = [c["Xf"][idx], c["nI"][idx, None], c["ss"][idx, None], c["pmax"][idx, None], P]
    if comm == "real":
        Z.append(c["CF"][idx])
    elif comm == "rand":
        Z.append(c["RCF"][idx])
    return np.hstack(Z)


def fit_G(Zb, k, d, nI):
    u = np.arange(1, NU + 1) / NU
    m = np.ceil(u[None, :] * nI[:, None])                         # n x NU, 1..nI
    rows = np.repeat(np.arange(len(k)), NU)
    X = np.hstack([Zb[rows], k[rows, None], np.tile(u, len(k))[:, None], m.ravel()[:, None]])
    y = (d[rows] <= m.ravel()).astype(int)
    mc = [0] * (Zb.shape[1] + 1) + [1, 1]
    return HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, random_state=0, monotonic_cst=mc).fit(X, y)


def F_tensor(model, Zb, nI, MM):
    """F (n x K x (MM+1)): F[:, k, m] = Ĝ(m | x, k) với 1 <= m < |I|; 0 tại m = 0; 1 khi m >= |I|."""
    n = len(nI); F = np.zeros((n, K, MM + 1), np.float32)
    ii, mm = [], []
    for i in range(n):
        ms = np.arange(1, int(nI[i])); ii.append(np.full(len(ms), i)); mm.append(ms)
    ii = np.concatenate(ii).astype(int); mm = np.concatenate(mm).astype(float)
    for k in range(1, K + 1):
        if len(ii):
            X = np.hstack([Zb[ii], np.full((len(ii), 1), k), (mm / nI[ii])[:, None], mm[:, None]])
            F[ii, k - 1, mm.astype(int)] = model.predict_proba(X)[:, 1]
    full = np.arange(MM + 1)[None, :] >= nI[:, None]
    F[np.broadcast_to(full[:, None, :], F.shape)] = 1.0
    F[:, :, 0] = 0.0
    return np.maximum.accumulate(F, axis=2)


def WS(P, pi, nI, MM):
    W = ((0.9 * P + 0.01) / pi[None, :]).astype(np.float32)
    S = np.minimum(np.arange(MM + 1)[None, :], nI[:, None]).astype(np.float32)
    return W, S


def fit_mu(W, F, S, iters=120, eta=2.0):
    n = len(W); mu = np.full(K, 100.0, np.float32)
    for _ in range(iters):
        mi = pix.argmax_last(np.einsum("ik,ikm->im", W * mu[None, :], F) - S)
        cov = (W * F[np.arange(n), :, mi]).mean(0)
        mu = (mu * np.exp(eta * ((1 - ALPHA) - cov))).astype(np.float32)
    return mu


def path(W, F, S, mu):
    Aq = np.einsum("ik,ikm->im", W * mu[None, :], F)
    M = np.empty((len(W), len(pix.T_GRID) + 1))
    for j, t in enumerate(pix.T_GRID):
        M[:, j] = pix.argmax_last(t * Aq - S)
    M[:, -1] = np.inf
    assert (M[:, 1:] >= M[:, :-1]).all(), "họ không lồng nhau"
    return M


def run_cfg(C, tgt):
    t0 = dt.datetime.now(); c = C[tgt]; others = [r for r in C if r != tgt]
    rf = c["rf"]; Pall = probs(rf, c["Xf"]); xi, pool = c["xi"], c["pool"]
    Poth = {r: probs(rf, C[r]["Xf"]) for r in others}
    MM = int(max(c["nI"].max(), *(C[r]["nI"].max() for r in others))) + 1
    out = {"N": c["N"], "kacc_pool": float((Pall[pool].argmax(1) + 1 == c["K"][pool]).mean()), "cells": {}}
    for pw in (0.3, 1.0):
        d = c["D"][pw]
        ALL = dict(k=c["K"], d=d, nI=c["nI"], P=Pall, ss=c["ss"], n=float(c["n"]))
        X = pix.sub(ALL, xi); PL = pix.sub(ALL, pool)
        # X+
        def plus(comm):
            Zb = [base_feats(c, xi, Pall[xi], comm)] + [base_feats(C[r], np.arange(C[r]["N"]), Poth[r], comm) for r in others]
            return (np.vstack(Zb), np.concatenate([c["K"][xi]] + [C[r]["K"] for r in others]),
                    np.concatenate([d[xi]] + [C[r]["D"][pw] for r in others]), np.concatenate([c["nI"][xi]] + [C[r]["nI"] for r in others]))
        pi = (0.9 * Pall[xi] + 0.01).mean(0)
        Wx, Sx = WS(Pall[xi], pi, c["nI"][xi], MM); Wp, Sp = WS(Pall[pool], pi, c["nI"][pool], MM)
        paths = {}
        for name, comm, use_plus in (("PIc", None, True), ("PIc_own", None, False), ("PIc_comm", "real", True), ("PIc_rcomm", "rand", True)):
            if use_plus:
                Zt, kt, dt_, nt = plus(comm)
            else:
                Zt, kt, dt_, nt = base_feats(c, xi, Pall[xi], comm), c["K"][xi], d[xi], c["nI"][xi]
            model = fit_G(Zt, kt.astype(float), dt_, nt)
            Fx = F_tensor(model, base_feats(c, xi, Pall[xi], comm), c["nI"][xi], MM)
            mu = fit_mu(Wx, Fx, Sx)
            Fp = F_tensor(model, base_feats(c, pool, Pall[pool], comm), c["nI"][pool], MM)
            paths[name] = path(Wp, Fp, Sp, mu)
            print(f"    {name} sẵn sàng ({(dt.datetime.now()-t0).total_seconds():.0f}s)", flush=True)
        # baselines
        shx = pix.pi_fit_mu(pix.pi_shape(X), X, MM); paths["PI_X"] = pix.pi_path(shx, PL, MM)
        St = pix.Std(pix.feats_big(X)); beta = pix.qr_fit(St(pix.feats_big(X)), X["d"]); gP = St(pix.feats_big(PL)) @ beta
        Zp, kp, dp, nIp = plus(None)
        Pplus = np.vstack([Pall[xi]] + [Poth[r] for r in others]); ssp = np.concatenate([c["ss"][xi]] + [C[r]["ss"] for r in others])
        XP = dict(k=kp, d=dp, nI=nIp, P=Pplus, ss=ssp)
        St2 = pix.Std(pix.feats_big(XP)); beta2 = pix.qr_fit(St2(pix.feats_big(XP)), XP["d"]); gP2 = St2(pix.feats_big(PL)) @ beta2
        aKx = pix.naps_best_choose(X, np.random.default_rng(9101))
        meths = ("O", "Union", "NAPS_bestX", "P_bigX", "P_bigX+", "PI_X", "PIc", "PIc_own", "PIc_comm", "PIc_rcomm")
        ssum = {m: np.zeros(len(pool)) for m in meths}; cnt = np.zeros(len(pool)); cov = {m: np.zeros((K, 2)) for m in meths}; bind = []
        for r in range(B):
            f = pix.strat_split(PL["k"], np.random.default_rng(9200 + r)); ci, ti = np.where(f == 1)[0], np.where(f == 0)[0]
            cal, te = pix.sub(PL, ci), pix.sub(PL, ti)
            ms = {"O": pix.m_O(cal, te), "Union": pix.m_union(cal, te), "NAPS_bestX": pix.m_naps(cal, te, aKx, ALPHA - aKx)}
            for nm, g in (("P_bigX", gP), ("P_bigX+", gP2)):
                tq = max(pix.conf_q((cal["d"] - g[ci])[cal["k"] == k]) for k in range(1, K + 1))
                ms[nm] = np.floor(g[ti] + tq + 1e-9) if np.isfinite(tq) else np.full(len(ti), np.inf)
            for nm in ("PI_X", "PIc", "PIc_own", "PIc_comm", "PIc_rcomm"):
                j, lam = pix.path_cal(paths[nm][ci], cal["d"], cal["k"]); ms[nm] = paths[nm][ti, j]
                if nm == "PIc":
                    bind.append(int(np.where(np.isfinite(lam), lam, 1e9).argmax()) + 1)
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
        R = {f"PIc/{b}": ratio("PIc", b) for b in ("O", "Union", "NAPS_bestX", "P_bigX", "P_bigX+", "PI_X")}
        R.update({"PIc_own/PIc": ratio("PIc_own", "PIc"), "PIc_comm/PIc": ratio("PIc_comm", "PIc"), "PIc_rcomm/PIc": ratio("PIc_rcomm", "PIc"),
                  "P_bigX+/Union": ratio("P_bigX+", "Union")})
        passA = wk["PIc"] >= 0.88 and R["PIc/Union"][2] < 0.90 and R["PIc/NAPS_bestX"][2] < 0.90 and R["PIc/P_bigX+"][2] < 1.0
        out["cells"][str(pw)] = {"aKx": aKx, "bind": int(np.bincount(bind).argmax()), "worst_k": wk, "size": {m: float(msz[m].mean()) for m in meths},
                                 "ratio": R, "passA": bool(passA), "B_real": bool(R["PIc_comm/PIc"][2] < 0.97), "B_rand": bool(R["PIc_rcomm/PIc"][2] < 0.97)}
        print(f"  {tgt} pow {pw}: PIc wk {wk['PIc']:.3f} | /Union {R['PIc/Union'][0]:.3f} [{R['PIc/Union'][2]:.3f}] /P_bigX+ {R['PIc/P_bigX+'][0]:.3f} [{R['PIc/P_bigX+'][2]:.3f}] "
              f"/O {R['PIc/O'][0]:.2f} | comm/PIc {R['PIc_comm/PIc'][0]:.3f} [{R['PIc_comm/PIc'][2]:.3f}] rcomm/PIc {R['PIc_rcomm/PIc'][0]:.3f} -> A {'ĐẠT' if passA else 'không'} "
              f"({(dt.datetime.now()-t0).total_seconds():.0f}s)", flush=True)
    return out


if __name__ == "__main__":
    sha = {f: hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest()[:16] for f in ("GIAO_THUC_PIcond.md", "picond.py")}
    print(f"PI-cond bắt đầu {dt.datetime.now():%Y-%m-%d %H:%M:%S} SHA {sha}", flush=True)
    R = {"sha": sha}
    for g in GRAPHS[:1] if SMOKE else GRAPHS:
        C = {rz: prep(g, rz) for rz in RZS}
        print(f" {g}: đã chuẩn bị 3 cấu hình", flush=True)
        for rz in (RZS[:1] if SMOKE else RUN_RZ):
            R[f"{g}_R{rz}"] = run_cfg(C, rz)
            json.dump(R, open(os.path.join(RES, ("picond_smoke" if SMOKE else "picond_" + "_".join(GRAPHS) + ("" if RUN_RZ == RZS else "_R" + "_".join(RUN_RZ))) + ".json"), "w"))
    print("xong", flush=True)
