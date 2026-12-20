"""PIc-FC trên LFR (đợt 2, mục 1). Giao thức: GIAO_THUC_DOT2.md. Chạy: python picfc_lfr.py --set=lfr_mu0.1_0:SI [--smoke]"""
import os, sys, json, hashlib, datetime as dt
os.environ.setdefault("NO_VENV", "1"); os.environ["SIZE_RULE"] = "I"
import numpy as np
import networkx as nx
import scipy.sparse as sp
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
sys.path.append(HERE)
import picfc3 as P3  # noqa: E402
PC, pix, jk = P3.PC, P3.pix, P3.PC.jk
for p in ("2_huong_conformal_theo_so_nguon/4_gia_cua_bao_dam/JK8_diem_theo_k", "2_huong_conformal_theo_so_nguon/1_tap_du_doan_so_nguon/PK2_lech_mo_hinh",
          "1_huong_cong_dong/5_E0_ho_so_cong_dong_da_thang"):
    sys.path.append(os.path.join(ROOT, p))
import e0, pk2  # noqa: E402
from jk8 import prep as node_prep  # noqa: E402
SMOKE = "--smoke" in sys.argv
SET = [a.split("=")[1] for a in sys.argv if a.startswith("--set=")][0]
GID, MECH = SET.split(":")
SIM = {"SI": e0.si_fixed, "IC": pk2.ic_fixed}[MECH]
DATA = os.path.join(ROOT, "1_huong_cong_dong", "3_D1_D2_uoc_luong_so_nguon", "data")
NS = 3500 if SMOKE else 8000
SEEDS = [9500, 9501, 9502]
STRUCT = [3, 4, 5, 6, 7, 8]
K = 15


def prep_lfr(seed):
    G = nx.read_edgelist(os.path.join(DATA, f"{GID}_edges.txt"), nodetype=int); n = G.number_of_nodes(); G.add_nodes_from(range(n))
    A = sp.csr_matrix(nx.to_scipy_sparse_array(G, nodelist=range(n), format="csr", dtype=float))
    rng = np.random.default_rng(seed); target = int(round(0.05 * n)); S = []
    while len(S) < NS:
        k = int(rng.integers(1, 16)); src = rng.choice(n, k, replace=False)
        inf = SIM(A, src, rng, target)
        if inf is None or len(inf) != target:
            continue
        inf = np.asarray(inf, int); assert np.isin(src, inf).all(), "nguồn phải thuộc I"
        S.append((inf, np.asarray(src, int)))
    N = len(S); Kk = np.array([len(s[1]) for s in S]); nI = np.array([len(s[0]) for s in S], float)
    Xf = np.array([jk.feats(A, s[0]) for s in S])
    perm = np.random.default_rng(20261118).permutation(N); ktr, rest = perm[:jk.N_KTR], perm[jk.N_KTR:]
    rf = RandomForestClassifier(n_estimators=300, min_samples_leaf=5, random_state=0, n_jobs=1).fit(Xf[ktr], Kk[ktr])
    half = np.full(n, 0.5)
    PR = [node_prep(A, s[0], half)[0][:, STRUCT] for s in S]
    y = np.concatenate([np.isin(S[i][0], S[i][1]).astype(int) for i in ktr])
    hg = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, random_state=0).fit(np.vstack([PR[i] for i in ktr]), y)
    ss, pmax, pos = np.zeros(N), np.zeros(N), []
    for i, (inf, src) in enumerate(S):
        sc = hg.predict_proba(PR[i])[:, 1]; ss[i] = sc.sum(); pmax[i] = sc.max()
        o = inf[np.argsort(-sc, kind="stable")]; pp = np.full(n, np.inf); pp[o] = np.arange(1, len(o) + 1); pos.append(pp)
    rk = Kk[rest]; rx = np.random.default_rng(9100)
    xi = np.concatenate([rx.permutation(rest[rk == k])[: 1800 // K] for k in range(1, K + 1)]); pool = np.setdiff1d(rest, xi)
    lab, rlab = PC.leiden_labels(G, n)
    CF = np.array([PC.comm_feats(s[0], lab) for s in S], float); RCF = np.array([PC.comm_feats(s[0], rlab) for s in S], float)
    D = {}
    for pw in (0.3, 1.0):
        D[pw] = np.array([np.sort(pos[i][S[i][1]])[pix.qneed(Kk[i], pw) - 1] for i in range(N)], float)
        assert (D[pw] >= 1).all() and (D[pw] <= nI).all()
    return dict(n=n, N=N, K=Kk, nI=nI, Xf=Xf, ss=ss, pmax=pmax, rf=rf, ktr=ktr, xi=xi, pool=pool, CF=CF, RCF=RCF, D=D)


if __name__ == "__main__":
    sha = {f: hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest()[:16] for f in ("GIAO_THUC_DOT2.md", "picfc3.py", "picfc_lfr.py", "fcport.py")}
    print(f"PIc-FC LFR {SET} bắt đầu {dt.datetime.now():%Y-%m-%d %H:%M:%S} SHA {sha}", flush=True)
    C = {f"w{s}": prep_lfr(s) for s in SEEDS}
    print(" đã mô phỏng 3 thế giới", flush=True)
    R = {"sha": sha}
    for tgt in (list(C)[:1] if SMOKE else list(C)):
        R[f"{SET}_{tgt}"] = P3.run_cfg(C, tgt)
        json.dump(R, open(os.path.join(P3.RES, ("lfr_smoke_" if SMOKE else "lfr_") + SET.replace(":", "_") + ".json"), "w"))
    print("xong", flush=True)
