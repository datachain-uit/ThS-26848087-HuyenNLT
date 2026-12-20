"""B-b thăm dò: thứ tự nút có cấu trúc cộng đồng. Giao thức: GIAO_THUC_Bb.md. Chạy: python bb.py [--smoke]"""
import os, sys, json, hashlib, datetime as dt
os.environ.setdefault("NO_VENV", "1"); os.environ["SIZE_RULE"] = "I"
import numpy as np
import networkx as nx
from sklearn.ensemble import RandomForestClassifier

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
sys.path.append(os.path.join(ROOT, "2_huong_conformal_theo_so_nguon", "9_PIX_du_lieu_tac_gia"))
import pix  # noqa: E402  (load, conf_q, qneed, mq, sub, strat_split, m_naps, jk)
jk = pix.jk

SMOKE = "--smoke" in sys.argv
K, ALPHA, B = 15, 0.10, (3 if SMOKE else 20)
BETAS = [0.0, 0.25, 0.5, 0.75, 1.0]
POWS = (0.3, 1.0)
RES = os.path.join(HERE, "results"); os.makedirs(RES, exist_ok=True)


def partitions(G, n):
    import igraph as ig
    import leidenalg as la
    comms = nx.community.louvain_communities(G, resolution=1.0, seed=0)
    lv = np.zeros(n, int)
    for i, c in enumerate(comms):
        lv[list(c)] = i
    H = ig.Graph(n=n, edges=list(G.edges()))
    ld = np.array(la.find_partition(H, la.RBConfigurationVertexPartition, resolution_parameter=1.0, seed=0).membership, int)
    rd = ld[np.random.default_rng(0).permutation(n)]
    return {"louvain_g1": lv, "leiden_g1": ld, "rand_leiden_g1": rd}


def pct_rank(x):
    r = np.empty(len(x)); r[np.argsort(x, kind="stable")] = np.arange(len(x))
    return r / max(len(x) - 1, 1)


def order_beta(inf, s, lab, beta):
    sv = s[inf]
    if beta == 0:
        return inf[np.argsort(-sv, kind="stable")]
    cl = lab[inf]; uc, inv = np.unique(cl, return_inverse=True)
    csum = np.bincount(inv, weights=sv)
    z = (1 - beta) * pct_rank(sv) + beta * pct_rank(csum)[inv]
    return inf[np.lexsort((-sv, -z))]


def prefix_stats(order, lab, adj):
    """ncomm[m], ncc[m] cho m = 0..len(order) (union-find tăng dần)."""
    L = len(order); ncomm = np.zeros(L + 1, int); ncc = np.zeros(L + 1, int)
    par = {}
    def find(a):
        while par[a] != a:
            par[a] = par[par[a]]; a = par[a]
        return a
    seen = set(); comps = 0
    for i, v in enumerate(order):
        par[v] = v; comps += 1
        for u in adj[v]:
            if u in par:
                ru, rv = find(u), find(v)
                if ru != rv:
                    par[ru] = rv; comps -= 1
        seen.add(lab[v]); ncomm[i + 1] = len(seen); ncc[i + 1] = comps
    return ncomm, ncc


def depth_of(order, src, k, pw, n):
    pos = np.full(n, np.inf); pos[order] = np.arange(1, len(order) + 1)
    return np.sort(pos[src])[pix.qneed(k, pw) - 1]


def boot_ratio(a, b, idx):
    pt = a.mean() / b.mean(); bs = a[idx].mean(1) / b[idx].mean(1)
    return [float(pt), float(np.quantile(bs, 0.025)), float(np.quantile(bs, 0.975))]


def run(graph, rz):
    t0 = dt.datetime.now()
    n, A, S = pix.load(graph, rz); N = len(S)
    G = nx.from_scipy_sparse_array(A)
    adj = [np.nonzero(A[v].toarray().ravel())[0].tolist() for v in range(n)]
    Kk = np.array([int(s[2].sum()) for s in S]); SRC = [np.nonzero(s[2])[0] for s in S]
    nI = np.array([len(s[0]) for s in S], float)
    assert all(np.isin(SRC[i], S[i][0]).all() for i in range(N)), "nguồn phải thuộc tập nhiễm"
    Xf = np.array([jk.feats(A, s[0]) for s in S])
    perm = np.random.default_rng(20261118).permutation(N); ktr, rest = perm[:jk.N_KTR], perm[jk.N_KTR:]
    rf = RandomForestClassifier(n_estimators=300, min_samples_leaf=5, random_state=0, n_jobs=-1).fit(Xf[ktr], Kk[ktr])
    P = np.zeros((N, K)); P[:, [c - 1 for c in rf.classes_]] = rf.predict_proba(Xf)
    rk = Kk[rest]; rx = np.random.default_rng(9100)
    xi = np.concatenate([rx.permutation(rest[rk == k])[: 1800 // K] for k in range(1, K + 1)])
    pool = np.setdiff1d(rest, xi)
    parts = partitions(G, n)
    out = {"N": N, "n": n, "ncomm_part": {p: int(len(np.unique(l))) for p, l in parts.items()}, "cells": {}}
    # thứ tự và thống kê tiền tố
    ORD, PS = {}, {}
    for pn, lab in parts.items():
        for b in BETAS:
            key = ("base" if b == 0 else pn, b)
            if key in ORD:
                continue
            ORD[key] = [order_beta(s[0], s[1], lab, b) for s in S]
    for pn, lab in parts.items():
        for b in BETAS:
            key = ("base" if b == 0 else pn, b)
            PS[(pn, b)] = [prefix_stats(o, lab, adj) for o in ORD[key]]   # ncomm đo theo phân hoạch pn
    for pw in POWS:
        for pn in parts:
            DEP = {b: np.array([depth_of(ORD[("base" if b == 0 else pn, b)][i], SRC[i], Kk[i], pw, n) for i in range(N)]) for b in BETAS}
            for b in BETAS:
                assert np.isfinite(DEP[b]).all() and (DEP[b] <= nI).all()
            # chọn beta trên X (chéo 2 nửa, Union)
            f = pix.strat_split(Kk[xi], np.random.default_rng(9101)); sel = {}
            for b in BETAS:
                sz, nc = [], []
                for h in (0, 1):
                    ca, tb = xi[f == h], xi[f != h]
                    q = pix.mq(DEP[b][ca], Kk[ca]).max()
                    mm = np.minimum(q, nI[tb]).astype(int)
                    sz.append(mm.mean()); nc.append(np.mean([PS[(pn, b)][i][0][m] for i, m in zip(tb, mm)]))
                sel[b] = (float(np.mean(sz)), float(np.mean(nc)))
            ok = [b for b in BETAS if sel[b][0] <= 1.05 * sel[0.0][0]]
            bh = min(ok, key=lambda b: sel[b][1])
            meths = list(dict.fromkeys([("Union", 0.0), ("Union", bh), ("NAPS", 0.0), ("NAPS", bh)]))  # bỏ trùng khi bh = 0
            acc = {mb: {"size": np.zeros(len(pool)), "ncomm": np.zeros(len(pool)), "ncc": np.zeros(len(pool)), "cov": np.zeros((K, 2))} for mb in meths}
            cnt = np.zeros(len(pool)); pidx = {g: j for j, g in enumerate(pool)}
            for r in range(B):
                f2 = pix.strat_split(Kk[pool], np.random.default_rng(9200 + r))
                ci, ti = pool[f2 == 1], pool[f2 == 0]
                for (mname, b) in meths:
                    d = DEP[b]
                    if mname == "Union":
                        m = np.full(len(ti), pix.mq(d[ci], Kk[ci]).max())
                    else:
                        cal = dict(k=Kk[ci], d=d[ci], P=P[ci]); te = dict(k=Kk[ti], P=P[ti])
                        m = pix.m_naps(cal, te, 0.02, 0.08)
                    mi = np.minimum(m, nI[ti]).astype(int)
                    a = acc[(mname, b)]
                    for i, mm in zip(ti, mi):
                        j = pidx[i]; a["size"][j] += mm
                        a["ncomm"][j] += PS[(pn, b)][i][0][mm]; a["ncc"][j] += PS[(pn, b)][i][1][mm]
                    c = d[ti] <= m
                    for k in range(1, K + 1):
                        s_ = Kk[ti] == k; a["cov"][k - 1] += [s_.sum(), c[s_].sum()]
                cnt[[pidx[i] for i in ti]] += 1
            keep = cnt > 0; idx = np.random.default_rng(9300).integers(0, keep.sum(), size=(2000, keep.sum()))
            cell = {"beta_hat": bh, "sel_X": {str(b): v for b, v in sel.items()}}
            for mname in ("Union", "NAPS"):
                a0, a1 = acc[(mname, 0.0)], acc[(mname, bh)]
                mean = lambda a, key: a[key][keep] / cnt[keep]
                cv = a1["cov"][:, 1] / np.maximum(a1["cov"][:, 0], 1)
                cell[mname] = {"worst_k_bh": float(cv.min()), "worst_k_b0": float((a0["cov"][:, 1] / np.maximum(a0["cov"][:, 0], 1)).min()),
                               "size_b0": float(mean(a0, "size").mean()), "size_bh": float(mean(a1, "size").mean()),
                               "ncomm_b0": float(mean(a0, "ncomm").mean()), "ncomm_bh": float(mean(a1, "ncomm").mean()),
                               "ncc_b0": float(mean(a0, "ncc").mean()), "ncc_bh": float(mean(a1, "ncc").mean()),
                               "r_size": boot_ratio(mean(a1, "size"), mean(a0, "size"), idx) if bh != 0 else [1, 1, 1],
                               "r_ncomm": boot_ratio(mean(a1, "ncomm"), mean(a0, "ncomm"), idx) if bh != 0 else [1, 1, 1],
                               "r_ncc": boot_ratio(mean(a1, "ncc"), mean(a0, "ncc"), idx) if bh != 0 else [1, 1, 1]}
            u = cell["Union"]
            cell["pass"] = bool(u["worst_k_bh"] >= 0.88 and u["r_ncomm"][2] <= 0.80 and u["r_size"][2] <= 1.05)
            cell["passC"] = bool(u["r_ncomm"][2] <= 0.80)
            out["cells"][f"{pn}|{pw}"] = cell
            print(f"  {graph} R{rz} {pn} pow {pw}: beta^={bh} ncomm {u['ncomm_b0']:.2f}->{u['ncomm_bh']:.2f} {u['r_ncomm']} "
                  f"size {u['r_size']} worst-k {u['worst_k_bh']:.3f} -> {'ĐẠT' if cell['pass'] else 'không'} ({(dt.datetime.now()-t0).total_seconds():.0f}s)", flush=True)
    return out


if __name__ == "__main__":
    sha = {f: hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest()[:16] for f in ("GIAO_THUC_Bb.md", "bb.py")}
    print(f"B-b bắt đầu {dt.datetime.now():%Y-%m-%d %H:%M:%S} SHA {sha}", flush=True)
    cfgs = pix.CFGS[:1] if SMOKE else pix.CFGS
    R = {"sha": sha}
    for g, rz in cfgs:
        R[f"{g}_R{rz}"] = run(g, rz)
        json.dump(R, open(os.path.join(RES, "bb_smoke.json" if SMOKE else "bb.json"), "w"))
    print("xong", flush=True)
