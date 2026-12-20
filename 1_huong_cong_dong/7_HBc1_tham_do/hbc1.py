"""H-Bc1 — thăm dò phủ theo lớp cộng đồng chứa nguồn. Giao thức: GIAO_THUC_HBc1.md.
Chạy: python hbc1.py author | lfr | report   (thêm --smoke để chạy thử nhỏ)"""
import os
import sys
import json
import pickle
import hashlib
import datetime as dt
import platform

os.environ.setdefault("NO_VENV", "1")
import numpy as np
import networkx as nx
import scipy.sparse as sp
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
for p in ("2_huong_conformal_theo_so_nguon/2_chan_doan_phu_theo_k/JK1_phu_theo_k",
          "2_huong_conformal_theo_so_nguon/4_gia_cua_bao_dam/JK8_diem_theo_k",
          "2_huong_conformal_theo_so_nguon/1_tap_du_doan_so_nguon/PK2_lech_mo_hinh",
          "1_huong_cong_dong/5_E0_ho_so_cong_dong_da_thang"):
    sys.path.append(os.path.join(ROOT, p))
import jk  # noqa: E402  (hàm điểm của tác giả, feats)
import e0  # noqa: E402
import pk2  # noqa: E402
from jk8 import prep, order_full, depth  # noqa: E402

SMOKE = "--smoke" in sys.argv
POW, ALPHA, AK, AS = 0.3, 0.10, 0.02, 0.08
KS = list(range(1, 16))
SEEDS = [9000, 9001] if SMOKE else list(range(9000, 9010))
GAMMAS = [0.5, 1.0, 2.0]
AUTHOR = [(g, r) for g in ("highSchool", "sfhh", "bkFratB") for r in ("1-15", "11-25", "21-35")]
LFR = [(g, m) for g in ("lfr_mu0.1_0", "lfr_mu0.3_0") for m in ("SI", "IC")]
RES = os.path.join(HERE, "results")
os.makedirs(RES, exist_ok=True)


def cq(z, a):
    """Ngưỡng conformal chuẩn: phần tử thứ ceil((1-a)(n+1)); +inf nếu vượt n."""
    n = len(z)
    if n == 0:
        return np.inf
    r = int(np.ceil((1 - a) * (n + 1)))
    return np.inf if r > n else np.sort(z)[r - 1]


# ---------------- phân hoạch và lớp kích thước ----------------
def tiers_from_labels(lab):
    n = len(lab)
    _, inv, cnt = np.unique(lab, return_inverse=True, return_counts=True)
    order = np.argsort(cnt, kind="stable")
    tier_of = np.zeros(len(cnt), int)
    cum = 0
    for c in order:
        mid = cum + cnt[c] / 2.0
        tier_of[c] = min(2, int(3 * mid / n))
        cum += cnt[c]
    return tier_of[inv]


def partitions(G, n):
    import igraph as ig
    import leidenalg as la
    out = {}
    H = ig.Graph(n=n, edges=list(G.edges()))
    for gm in GAMMAS:
        comms = nx.community.louvain_communities(G, resolution=gm, seed=0)
        lab = np.zeros(n, int)
        for i, c in enumerate(comms):
            lab[list(c)] = i
        out[f"louvain_g{gm}"] = lab
        part = la.find_partition(H, la.RBConfigurationVertexPartition, resolution_parameter=gm, seed=0)
        out[f"leiden_g{gm}"] = np.array(part.membership, int)
    res = {}
    rng = np.random.default_rng(0)
    for name, lab in out.items():
        t = tiers_from_labels(lab)
        perm = rng.permutation(n)
        res[name] = {"real": t, "rand": t[perm], "ncomm": int(len(np.unique(lab))),
                     "tier_nodes": [int((t == c).sum()) for c in range(3)]}
    return res


# ---------------- gom số đếm theo nhóm ----------------
def add_counts(acc, key, kk, srcs, tier, cov):
    """acc[key] = mảng (2, 3, 2): [k=1 | k>=2][lớp][n, số phủ]."""
    a = acc.setdefault(key, np.zeros((2, 3, 2), int))
    for k, s, c in zip(kk, srcs, cov):
        ts = np.unique(tier[s])
        r = 0 if k == 1 else 1
        for t in ts:
            a[r, t, 0] += 1
            a[r, t, 1] += int(c)


def ksu_thresholds(P, SK, K, kidx, te, ts_by_k):
    qk = np.array([cq(SK[kidx][K[kidx] == c], AK) for c in KS])
    KH = (1 - P[te]) <= qk[None, :]
    return np.array([ts_by_k[h].max() if h.any() else ts_by_k.max() for h in KH])


# ---------------- dữ liệu tác giả ----------------
def run_author():
    CN = jk.CN
    allres = {}
    cfgs = AUTHOR[:1] if SMOKE else AUTHOR
    for graph, rz in cfgs:
        t0 = dt.datetime.now()
        exp = f"SIR_nsrc1-15_Rzero{rz}_gamma0.1-0.4_ls8000_nf16"
        d = pickle.load(open(os.path.join(CN, "SD-STGCN", "output", "test_res", graph, exp, "res.pickle"), "rb"))
        n = np.asarray(d["predictions"][0][0]).shape[0]
        G = nx.read_edgelist(os.path.join(CN, "SD-STGCN", "dataset", graph, "data", "graph", graph + ".edgelist"), nodetype=int)
        G.add_nodes_from(range(n))
        A = sp.csr_matrix(nx.to_scipy_sparse_array(G, nodelist=range(n), format="csr", dtype=float))
        samples = [(np.nonzero(np.asarray(d["inputs"][b][j]))[0], np.asarray(d["predictions"][b][j])[:, 1],
                    np.asarray(d["ground_truth"][b][j]))
                   for b in range(len(d["inputs"])) for j in range(len(d["inputs"][b]))]
        if SMOKE:
            samples = samples[:2600]
        N = len(samples)
        K = np.array([int(s[2].sum()) for s in samples])
        SRC = [np.nonzero(s[2])[0] for s in samples]
        X = np.array([jk.feats(A, s[0]) for s in samples])
        rng0 = np.random.default_rng(20261118)
        perm = rng0.permutation(N)
        ktr, kcal, rest = perm[:jk.N_KTR], perm[jk.N_KTR:jk.N_K], perm[jk.N_K:]
        rf = RandomForestClassifier(n_estimators=300, min_samples_leaf=5, random_state=0, n_jobs=-1).fit(X[ktr], K[ktr])
        P = np.zeros((N, 15)); P[:, [KS.index(c) for c in rf.classes_]] = rf.predict_proba(X)
        SK = 1 - P[np.arange(N), K - 1]
        CS = np.array([jk.recall_score(s[1], jk.set_truncate(s[2], s[1], POW), jk.PROP, s[0]) for s in samples], float)
        TS = [np.asarray(jk.recall_score_gtunknown(s[1], jk.PROP, s[0]), float) for s in samples]
        parts = partitions(G, n)
        acc = {}
        for seed in SEEDS:
            p = np.random.default_rng(seed).permutation(rest)
            h = len(p) // 2
            cal, te = p[:h], p[h:]
            Kc, Cc = K[cal], CS[cal]
            ts08 = np.array([cq(Cc[Kc == c], AS) for c in KS])
            th = {"G": np.full(len(te), cq(Cc, ALPHA)),
                  "NAPS": ksu_thresholds(P, SK, K, np.concatenate([kcal, cal]), te, ts08)}
            for m, tv in th.items():
                cov = []
                for i, t in zip(te, tv):
                    pred = TS[i] <= t
                    cov.append(pred[SRC[i]].sum() / len(SRC[i]) >= POW)
                cov = np.array(cov)
                for pn, pt in parts.items():
                    for ctl in ("real", "rand"):
                        add_counts(acc, f"{m}|{pn}|{ctl}", K[te], [SRC[i] for i in te], pt[ctl], cov)
                acc.setdefault(f"{m}|perk", np.zeros((15, 2), int))
                for k in KS:
                    sel = K[te] == k
                    acc[f"{m}|perk"][k - 1] += [sel.sum(), cov[sel].sum()]
        allres[f"{graph}_R{rz}"] = {"acc": {k: v.tolist() for k, v in acc.items()},
                                    "parts": {k: {"ncomm": v["ncomm"], "tier_nodes": v["tier_nodes"]} for k, v in parts.items()},
                                    "N": N, "n": n, "sec": (dt.datetime.now() - t0).total_seconds()}
        print(f"{graph} R{rz} xong {(dt.datetime.now() - t0).total_seconds():.0f}s", flush=True)
        json.dump(allres, open(os.path.join(RES, "author_smoke.json" if SMOKE else "author.json"), "w"))


# ---------------- LFR mô phỏng ----------------
NS = 400 if SMOKE else 3000
FRAC = 0.05
STRUCT = [3, 4, 5, 6, 7, 8]
MODELS = {"SI": e0.si_fixed, "IC": pk2.ic_fixed}
DATA = os.path.join(ROOT, "1_huong_cong_dong", "3_D1_D2_uoc_luong_so_nguon", "data")


def run_lfr():
    allres = {}
    which = [a for a in sys.argv if a.startswith("--only=")]
    cfgs = LFR[:1] if SMOKE else LFR
    if which:
        cfgs = [c for c in cfgs if f"{c[0]}_{c[1]}" == which[0].split("=")[1]]
    for gid, mname in cfgs:
        t0 = dt.datetime.now()
        G = nx.read_edgelist(os.path.join(DATA, f"{gid}_edges.txt"), nodetype=int)
        n = G.number_of_nodes(); G.add_nodes_from(range(n))
        A = sp.csr_matrix(nx.to_scipy_sparse_array(G, nodelist=range(n), format="csr", dtype=float))
        parts = partitions(G, n)
        acc = {}
        target = int(round(FRAC * n))
        half = np.full(n, 0.5)
        for seed in SEEDS:
            rng = np.random.default_rng(seed)
            S = []
            while len(S) < NS:
                k = int(rng.integers(1, 16)); src = rng.choice(n, k, replace=False)
                inf = MODELS[mname](A, src, rng, target)
                if inf is None or len(inf) != target:
                    continue
                inf = np.asarray(inf, int)
                assert np.isin(src, inf).all(), "nguồn phải thuộc vùng nhiễm"
                S.append((inf, np.asarray(src, int)))
            N = len(S); K = np.array([len(s[1]) for s in S])
            X = np.array([jk.feats(A, s[0]) for s in S])
            perm = rng.permutation(N)
            ntr, nk = int(0.2 * N), int(0.3 * N)
            ktr, kcal, rest = perm[:ntr], perm[ntr:nk], perm[nk:]
            rf = RandomForestClassifier(n_estimators=300, min_samples_leaf=5, random_state=0, n_jobs=-1).fit(X[ktr], K[ktr])
            P = np.zeros((N, 15)); P[:, [KS.index(c) for c in rf.classes_]] = rf.predict_proba(X)
            SK = 1 - P[np.arange(N), K - 1]
            PR = {i: prep(A, S[i][0], half)[0][:, STRUCT] for i in np.concatenate([ktr, rest])}
            y = np.concatenate([np.isin(S[i][0], S[i][1]).astype(int) for i in ktr])
            ms = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, random_state=0).fit(np.vstack([PR[i] for i in ktr]), y)
            DEP = np.zeros(N); MI = np.zeros(N)
            for i in rest:
                inf = S[i][0]; o = order_full(ms.predict_proba(PR[i])[:, 1], inf); MI[i] = len(inf)
                DEP[i] = depth(o, S[i][1], n, K[i])
                assert DEP[i] <= MI[i]
            p = np.random.default_rng(seed + 100).permutation(rest)
            h = len(p) // 2
            cal, te = p[:h], p[h:]
            Kc, dc = K[cal], DEP[cal]
            t08 = np.array([cq(dc[Kc == c], AS) for c in KS])
            th = {"G": np.full(len(te), cq(dc, ALPHA)),
                  "NAPS": ksu_thresholds(P, SK, K, np.concatenate([kcal, cal]), te, t08)}
            for m, M in th.items():
                cov = DEP[te] <= M  # M = +inf hoặc M >= |I| đều phủ
                for pn, pt in parts.items():
                    for ctl in ("real", "rand"):
                        add_counts(acc, f"{m}|{pn}|{ctl}", K[te], [S[i][1] for i in te], pt[ctl], cov)
                acc.setdefault(f"{m}|perk", np.zeros((15, 2), int))
                for k in KS:
                    sel = K[te] == k
                    acc[f"{m}|perk"][k - 1] += [sel.sum(), cov[sel].sum()]
            print(f"  {gid} {mname} seed {seed} xong {(dt.datetime.now() - t0).total_seconds():.0f}s", flush=True)
        allres[f"{gid}_{mname}"] = {"acc": {k: v.tolist() for k, v in acc.items()},
                                    "parts": {k: {"ncomm": v["ncomm"], "tier_nodes": v["tier_nodes"]} for k, v in parts.items()},
                                    "n": n, "NS": NS, "sec": (dt.datetime.now() - t0).total_seconds()}
        tag = "_smoke" if SMOKE else (f"_{gid}_{mname}" if which else "")
        json.dump(allres, open(os.path.join(RES, f"lfr{tag}.json"), "w"))


if __name__ == "__main__":
    mode = sys.argv[1]
    print(f"H-Bc1 {mode} bắt đầu {dt.datetime.now():%Y-%m-%d %H:%M:%S} SHA giao thức "
          f"{hashlib.sha256(open(os.path.join(HERE, 'GIAO_THUC_HBc1.md'), 'rb').read()).hexdigest()[:16]} "
          f"SHA code {hashlib.sha256(open(__file__, 'rb').read()).hexdigest()[:16]}", flush=True)
    {"author": run_author, "lfr": run_lfr}[mode]()
