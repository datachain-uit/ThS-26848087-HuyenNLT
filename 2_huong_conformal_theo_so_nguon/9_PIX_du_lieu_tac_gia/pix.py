"""PI_X trên dữ liệu tác giả (thăm dò). Giao thức: GIAO_THUC_PIX.md. Chạy: python pix.py [--smoke] [--only=graph_R]"""
import os, sys, json, pickle, hashlib, datetime as dt
os.environ.setdefault("NO_VENV", "1")
import numpy as np
import networkx as nx
import scipy.sparse as sp
from scipy.optimize import linprog
from scipy.sparse import csr_matrix, hstack, identity
from sklearn.ensemble import RandomForestClassifier

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
for p in ("2_huong_conformal_theo_so_nguon/2_chan_doan_phu_theo_k/JK1_phu_theo_k", "1_huong_cong_dong/5_E0_ho_so_cong_dong_da_thang"):
    sys.path.append(os.path.join(ROOT, p))
import jk  # noqa: E402

SMOKE = "--smoke" in sys.argv
ONLY = [a.split("=")[1] for a in sys.argv if a.startswith("--only=")]
K, ALPHA, B = 15, 0.10, (3 if SMOKE else 20)
POWS = (0.3, 1.0)
N_X = 1800
AK_GRID = [0.0, 0.005, 0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.07, 0.08]
T_GRID = np.geomspace(1e-3, 1e3, 160)
CFGS = [(g, r) for g in ("highSchool", "sfhh", "bkFratB") for r in ("1-15", "11-25", "21-35")]
RES = os.path.join(HERE, "results"); os.makedirs(RES, exist_ok=True)


def conf_q(x, a=ALPHA):
    x = np.sort(np.asarray(x, float)); n = len(x)
    if n == 0:
        return np.inf
    r = int(np.ceil((n + 1) * (1 - a) - 1e-12))
    return np.inf if r > n else x[r - 1]


def qneed(k, pw):
    return next(q for q in range(1, k + 1) if q / k >= pw)


def mq(v, ks, a=ALPHA):
    return np.array([conf_q(v[ks == k], a) for k in range(1, K + 1)])


def sub(D, idx):
    return {key: (v[idx] if isinstance(v, np.ndarray) and v.ndim >= 1 and len(v) == len(D["k"]) else v) for key, v in D.items()}


RULE = os.environ.get("SIZE_RULE", "I")   # "I": min(m,|I|) (chính, QĐ29); "V": m>|I| -> n (phụ)


def size_of(m, D):
    """Kích thước tập. RULE I: min(m, |I|). RULE V: top-m trong I nếu m <= |I|, toàn đồ thị nếu m > |I|."""
    m = np.maximum(np.asarray(m, float), 0)
    return np.minimum(m, D["nI"]) if RULE == "I" else np.where(m <= D["nI"], m, D["n"])


def strat_split(ks, rng):
    f = np.zeros(len(ks), int)
    for k in range(1, K + 1):
        ids = rng.permutation(np.where(ks == k)[0]); f[ids[: len(ids) // 2]] = 1
    return f


# ---------------- baselines ----------------
def m_union(cal, te):
    return np.full(len(te["k"]), mq(cal["d"], cal["k"]).max())


def m_O(cal, te):
    return mq(cal["d"], cal["k"])[te["k"] - 1]


def m_union_norm(cal, te):
    q = mq(cal["d"] / cal["nI"], cal["k"]).max()
    return np.floor(te["nI"] * q + 1e-9) if np.isfinite(q) else np.full(len(te["k"]), np.inf)


def m_naps(cal, te, aK, aT):
    sK = 1 - cal["P"][np.arange(len(cal["k"])), cal["k"] - 1]
    t = mq(sK, cal["k"], aK) if aK > 0 else np.full(K, np.inf)
    q = mq(cal["d"], cal["k"], aT)
    S = (1 - te["P"]) <= t[None, :]; S[~S.any(1)] = True
    return np.where(S, q[None, :], -np.inf).max(1)


def naps_best_choose(X, rng):
    f = strat_split(X["k"], rng); best, bs = None, np.inf
    for aK in AK_GRID:
        tot = sum(size_of(m_naps(sub(X, f == h), sub(X, f != h), aK, ALPHA - aK), sub(X, f != h)).mean() for h in (0, 1))
        if tot < bs:
            bs, best = tot, aK
    return best


def feats_big(D):
    Ek = D["P"] @ np.arange(1, K + 1)
    return np.column_stack([D["nI"], D["ss"], D["P"][:, :K - 1], D["nI"] * Ek])


class Std:
    def __init__(self, Z):
        self.mu = Z.mean(0); self.sd = Z.std(0) + 1e-9
    def __call__(self, Z):
        return np.column_stack([np.ones(len(Z)), (Z - self.mu) / self.sd])


def qr_fit(Xm, y, tau=1 - ALPHA):
    n, p = Xm.shape
    c = np.concatenate([np.zeros(p), tau * np.ones(n), (1 - tau) * np.ones(n)])
    A = hstack([csr_matrix(Xm), identity(n, format="csr"), -identity(n, format="csr")], format="csr")
    r = linprog(c, A_eq=A, b_eq=y, bounds=[(None, None)] * p + [(0, None)] * (2 * n), method="highs")
    if r.status != 0:
        raise RuntimeError(r.message)
    return r.x[:p]


# ---------------- PI_X ----------------
def pi_shape(X):
    Pt = 0.9 * X["P"] + 0.01
    ref = [np.sort((X["d"] / X["nI"])[X["k"] == k]) for k in range(1, K + 1)]
    return dict(pi=Pt.mean(0), ref=ref, mu=None)


def pi_tensors(sh, D, MM):
    n = len(D["k"]); m = np.arange(MM + 1, dtype=float)
    W = ((0.9 * D["P"] + 0.01) / sh["pi"][None, :]).astype(np.float32)
    F = np.empty((n, K, MM + 1), np.float32)
    u = m[None, :] / D["nI"][:, None]
    for k in range(K):
        r = sh["ref"][k]
        F[:, k, :] = 0.0 if len(r) == 0 else (np.searchsorted(r, u.ravel(), side="right").reshape(u.shape) / len(r))
    beyond = m[None, :] > D["nI"][:, None]          # m > |I| -> toàn đồ thị -> phủ chắc chắn
    F[np.broadcast_to(beyond[:, None, :], F.shape)] = 1.0
    F[:, :, 0] = 0.0
    S = (np.minimum(m[None, :], D["nI"][:, None]) if RULE == "I" else np.where(m[None, :] <= D["nI"][:, None], m[None, :], D["n"])).astype(np.float32)
    return W, F, S


def argmax_last(V):
    return V.shape[-1] - 1 - np.argmax(V[..., ::-1], axis=-1)


def pi_fit_mu(sh, X, MM, iters=120, eta=2.0):
    W, F, S = pi_tensors(sh, X, MM); n = len(X["k"]); mu = np.full(K, 100.0, np.float32)
    for _ in range(iters):
        Aq = np.einsum("ik,ikm->im", W * mu[None, :], F)
        mi = argmax_last(Aq - S)
        cov = (W * F[np.arange(n), :, mi]).mean(0)
        mu = (mu * np.exp(eta * ((1 - ALPHA) - cov))).astype(np.float32)
    sh = dict(sh); sh["mu"] = mu; sh["cov_in"] = cov.tolist(); return sh


def pi_path(sh, D, MM, chunk=600):
    out = np.empty((len(D["k"]), len(T_GRID) + 1))
    for s in range(0, len(D["k"]), chunk):
        Dc = sub(D, np.arange(s, min(s + chunk, len(D["k"]))))
        W, F, S = pi_tensors(sh, Dc, MM)
        Aq = np.einsum("ik,ikm->im", W * sh["mu"][None, :], F)
        for j, t in enumerate(T_GRID):
            out[s:s + len(Dc["k"]), j] = argmax_last(t * Aq - S)
    out[:, -1] = np.inf
    assert (out[:, 1:] >= out[:, :-1]).all(), "họ PI không lồng nhau"
    return out


def path_cal(Mc, dc, kc):
    e = (dc[:, None] <= Mc).argmax(1)
    lam = np.array([conf_q(e[kc == k]) for k in range(1, K + 1)])
    ls = lam.max()
    return (Mc.shape[1] - 1 if not np.isfinite(ls) else int(ls)), lam


# ---------------- chạy một cấu hình ----------------
def load(graph, rz):
    exp = f"SIR_nsrc1-15_Rzero{rz}_gamma0.1-0.4_ls8000_nf16"
    d = pickle.load(open(os.path.join(jk.CN, "SD-STGCN", "output", "test_res", graph, exp, "res.pickle"), "rb"))
    n = np.asarray(d["predictions"][0][0]).shape[0]
    G = nx.read_edgelist(os.path.join(jk.CN, "SD-STGCN", "dataset", graph, "data", "graph", graph + ".edgelist"), nodetype=int)
    G.add_nodes_from(range(n))
    A = sp.csr_matrix(nx.to_scipy_sparse_array(G, nodelist=range(n), format="csr", dtype=float))
    S = [(np.nonzero(np.asarray(d["inputs"][b][j]))[0], np.asarray(d["predictions"][b][j])[:, 1], np.asarray(d["ground_truth"][b][j]))
         for b in range(len(d["inputs"])) for j in range(len(d["inputs"][b]))]
    if SMOKE:
        S = S[:4000]
    return n, A, S


def run(graph, rz):
    t0 = dt.datetime.now()
    n, A, S = load(graph, rz); N = len(S)
    Kk = np.array([int(s[2].sum()) for s in S]); SRC = [np.nonzero(s[2])[0] for s in S]
    nI = np.array([len(s[0]) for s in S], float)
    outside = np.array([not np.isin(SRC[i], S[i][0]).all() for i in range(N)])
    if RULE == "I":
        assert not outside.any(), "có nguồn nằm ngoài tập nhiễm: không dùng được cách đếm min(m, |I|)"
    Xf = np.array([jk.feats(A, s[0]) for s in S])
    perm = np.random.default_rng(20261118).permutation(N)
    ktr, rest = perm[:jk.N_KTR], perm[jk.N_KTR:]
    rf = RandomForestClassifier(n_estimators=300, min_samples_leaf=5, random_state=0, n_jobs=-1).fit(Xf[ktr], Kk[ktr])
    P = np.zeros((N, K)); P[:, [c - 1 for c in rf.classes_]] = rf.predict_proba(Xf)
    ss = np.array([s[1][s[0]].sum() for s in S])
    # thứ tự trong I theo xác suất nguồn của SD-STGCN
    pos = []
    for inf, pr, gt in S:
        o = inf[np.argsort(-pr[inf], kind="stable")]
        pp = np.full(n, np.inf); pp[o] = np.arange(1, len(o) + 1); pos.append(pp)
    rng_x = np.random.default_rng(9100)
    rk = Kk[rest]
    xi = np.concatenate([rng_x.permutation(rest[rk == k])[: N_X // K] for k in range(1, K + 1)])
    pool = np.setdiff1d(rest, xi)
    out = {"N": N, "n": n, "outside_frac": float(outside.mean()), "outside_frac_by_k": [float(outside[Kk == k].mean()) for k in range(1, K + 1)],
           "kacc_pool": float((P[pool].argmax(1) + 1 == Kk[pool]).mean()), "cells": {}}
    for pw in POWS:
        dd = np.empty(N)
        for i in range(N):
            r = np.sort(pos[i][SRC[i]])[qneed(Kk[i], pw) - 1]
            dd[i] = r if np.isfinite(r) else nI[i] + 1
        assert (dd >= 1).all() and (dd <= nI + 1).all()
        ALL = dict(k=Kk, d=dd, nI=nI, P=P, ss=ss, n=float(n))
        X = sub(ALL, xi); PL = sub(ALL, pool)
        MM = int(nI.max()) + 1
        sh = pi_fit_mu(pi_shape(X), X, MM)
        Mpath = pi_path(sh, PL, MM)
        St = Std(feats_big(X)); beta = qr_fit(St(feats_big(X)), X["d"])
        gP = St(feats_big(PL)) @ beta
        aKx = naps_best_choose(X, np.random.default_rng(9101))
        meths = ("O", "Union", "Union_norm", "NAPS", "NAPS_bestX", "P_bigX", "PI_X")
        ssum = {m: np.zeros(len(pool)) for m in meths}; cnt = np.zeros(len(pool))
        cov = {m: np.zeros((K, 2)) for m in meths}; bind = []
        for r in range(B):
            f = strat_split(PL["k"], np.random.default_rng(9200 + r))
            ci, ti = np.where(f == 1)[0], np.where(f == 0)[0]
            cal, te = sub(PL, ci), sub(PL, ti)
            ms = {"O": m_O(cal, te), "Union": m_union(cal, te), "Union_norm": m_union_norm(cal, te),
                  "NAPS": m_naps(cal, te, 0.02, 0.08), "NAPS_bestX": m_naps(cal, te, aKx, ALPHA - aKx)}
            res = cal["d"] - gP[ci]
            tq = max(conf_q(res[cal["k"] == k]) for k in range(1, K + 1))
            ms["P_bigX"] = np.floor(gP[ti] + tq + 1e-9) if np.isfinite(tq) else np.full(len(ti), np.inf)
            j, lam = path_cal(Mpath[ci], cal["d"], cal["k"])
            ms["PI_X"] = Mpath[ti, j]
            bind.append(int(np.where(np.isfinite(lam), lam, 1e9).argmax()) + 1)
            cnt[ti] += 1
            for m, mv in ms.items():
                sz = size_of(mv, te); c = te["d"] <= mv
                assert (sz >= 0).all() and (sz <= n).all()
                ssum[m][ti] += sz
                for k in range(1, K + 1):
                    s_ = te["k"] == k; cov[m][k - 1] += [s_.sum(), c[s_].sum()]
        keep = cnt > 0; msz = {m: ssum[m][keep] / cnt[keep] for m in meths}
        brng = np.random.default_rng(9300)
        idx = brng.integers(0, keep.sum(), size=(2000, keep.sum()))
        def ratio(a, b):
            pt = msz[a].mean() / msz[b].mean()
            bs = msz[a][idx].mean(1) / msz[b][idx].mean(1)
            return [float(pt), float(np.quantile(bs, 0.025)), float(np.quantile(bs, 0.975))]
        cell = {"aKx": aKx, "bind_PI_X": int(np.bincount(bind).argmax()),
                "cov_k": {m: (cov[m][:, 1] / np.maximum(cov[m][:, 0], 1)).tolist() for m in meths},
                "worst_k": {m: float((cov[m][:, 1] / np.maximum(cov[m][:, 0], 1)).min()) for m in meths},
                "size": {m: float(msz[m].mean()) for m in meths}, "size_over_nI": {m: float((msz[m] / PL["nI"][keep]).mean()) for m in meths},
                "ratio": {f"PI_X/{b}": ratio("PI_X", b) for b in meths if b != "PI_X"}}
        cell["ratio"]["NAPS_bestX/Union"] = ratio("NAPS_bestX", "Union")
        v = cell["worst_k"]["PI_X"] >= 0.88; e = cell["ratio"]["PI_X/NAPS_bestX"][2] < 0.90 and cell["ratio"]["PI_X/Union"][2] < 0.90
        cell["valid"], cell["eff"], cell["pass"] = bool(v), bool(e), bool(v and e)
        out["cells"][str(pw)] = cell
        print(f"  {graph} R{rz} pow {pw}: PI_X worst-k {cell['worst_k']['PI_X']:.3f}, PI_X/NAPS_bestX {cell['ratio']['PI_X/NAPS_bestX']}, "
              f"PI_X/Union {cell['ratio']['PI_X/Union']} -> {'ĐẠT' if cell['pass'] else 'không'} ({(dt.datetime.now()-t0).total_seconds():.0f}s)", flush=True)
    return out


if __name__ == "__main__":
    sha = {f: hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest()[:16] for f in ("GIAO_THUC_PIX.md", "SUA_DOI_GIAO_THUC_PIX.md", "pix.py")}
    print(f"PI_X tác giả bắt đầu {dt.datetime.now():%Y-%m-%d %H:%M:%S} SHA {sha}", flush=True)
    cfgs = CFGS[:1] if SMOKE else CFGS
    if ONLY:
        cfgs = [c for c in cfgs if f"{c[0]}_R{c[1]}" in ONLY]
    R = {"sha": sha, "size_rule": RULE}
    tag = ("smoke" if SMOKE else ("_".join(ONLY) if ONLY else "all")) + f"_rule{RULE}"
    for g, rz in cfgs:
        R[f"{g}_R{rz}"] = run(g, rz)
        json.dump(R, open(os.path.join(RES, f"pix_{tag}.json"), "w"))
    print("xong", flush=True)
