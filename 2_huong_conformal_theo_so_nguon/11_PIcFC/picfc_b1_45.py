"""Trục B1: PIc-FC với nhóm ẩn (nhóm k × lớp cộng đồng). Giao thức: GIAO_THUC_DOT2.md mục 3. Chạy: python picfc_b1.py --graph=highSchool [--smoke]"""
import os, sys, json, time, hashlib, datetime as dt
os.environ.setdefault("NO_VENV", "1"); os.environ["SIZE_RULE"] = "I"
import numpy as np
import networkx as nx
from sklearn.ensemble import RandomForestClassifier

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
sys.path.append(HERE)
sys.path.append(os.path.join(ROOT, "1_huong_cong_dong", "7_HBc1_tham_do"))
import picfc3 as P3  # noqa: E402
import fcport as FCm  # noqa: E402
PC, pix = P3.PC, P3.pix
jk = PC.jk
from hbc1 import tiers_from_labels  # noqa: E402
SMOKE = "--smoke" in sys.argv
GRAPH = [a.split("=")[1] for a in sys.argv if a.startswith("--graph=")][0]
RZS = PC.RZS
ALPHA, B = 0.10, (2 if SMOKE else 20)
KB = [(k, k) for k in range(1, 16)]
NG = 45


def kbin(k):
    return next(i for i, (a, b) in enumerate(KB) if a <= k <= b)


def cq(z):
    return pix.conf_q(z)


def F_tensor_g(model, Zb, nI, MM, Kg):
    n = len(nI); F = np.zeros((n, Kg, MM + 1), np.float32); ii, mm = [], []
    for i in range(n):
        ms = np.arange(1, int(nI[i])); ii.append(np.full(len(ms), i)); mm.append(ms)
    ii = np.concatenate(ii).astype(int); mm = np.concatenate(mm).astype(float)
    for g in range(1, Kg + 1):
        if len(ii):
            X = np.hstack([Zb[ii], np.full((len(ii), 1), g), (mm / nI[ii])[:, None], mm[:, None]])
            F[ii, g - 1, mm.astype(int)] = model.predict_proba(X)[:, 1]
    full = np.arange(MM + 1)[None, :] >= nI[:, None]
    F[np.broadcast_to(full[:, None, :], F.shape)] = 1.0; F[:, :, 0] = 0.0
    return np.maximum.accumulate(F, axis=2)


def fit_mu_g(W, F, S, Kg, iters=120, eta=2.0):
    n = len(W); mu = np.full(Kg, 100.0, np.float32)
    for _ in range(iters):
        mi = pix.argmax_last(np.einsum("ik,ikm->im", W * mu[None, :], F) - S)
        cov = (W * F[np.arange(n), :, mi]).mean(0)
        mu = (mu * np.exp(eta * ((1 - ALPHA) - cov))).astype(np.float32)
    return mu


def run_cfg(C, tgt, LAB):
    t0 = dt.datetime.now(); c = C[tgt]; others = [r for r in C if r != tgt]
    xi, pool = c["xi"], c["pool"]
    if SMOKE:
        pool = pool[np.random.default_rng(0).permutation(len(pool))[:900]]
    MM = int(max(c["nI"].max(), *(C[r]["nI"].max() for r in others))) + 1
    out = {"N": c["N"], "group_counts_pool": np.bincount(LAB[tgt]["g"][pool], minlength=NG + 1)[1:].tolist(), "cells": {}}
    for pw in (0.3, 1.0):
        d = c["D"][pw]; res = {}
        shapes = {}
        for tag in ("k", "g"):
            Kg = 15 if tag == "k" else NG
            lab = {r: (C[r]["K"] if tag == "k" else LAB[r]["g"]) for r in C}
            Pt = {r: LAB[r]["P" + tag] for r in C}          # p(label | x) bằng bộ phân loại của cấu hình đích, tính sẵn
            Zt = np.vstack([PC.base_feats(c, xi, Pt[tgt][xi], None)] + [PC.base_feats(C[r], np.arange(C[r]["N"]), Pt[r], None) for r in others])
            yt = np.concatenate([lab[tgt][xi]] + [lab[r] for r in others]).astype(float)
            dt_ = np.concatenate([d[xi]] + [C[r]["D"][pw] for r in others]); nt = np.concatenate([c["nI"][xi]] + [C[r]["nI"] for r in others])
            model = PC.fit_G(Zt, yt, dt_, nt)
            P = Pt[tgt]; pi = (0.9 * P[xi] + 0.01).mean(0)
            Wx = ((0.9 * P[xi] + 0.01) / pi[None, :]).astype(np.float32); Wp = ((0.9 * P[pool] + 0.01) / pi[None, :]).astype(np.float32)
            Sx = np.minimum(np.arange(MM + 1)[None, :], c["nI"][xi][:, None]).astype(np.float32)
            Sp = np.minimum(np.arange(MM + 1)[None, :], c["nI"][pool][:, None]).astype(np.float32)
            Fx = F_tensor_g(model, PC.base_feats(c, xi, P[xi], None), c["nI"][xi], MM, Kg)
            mu = fit_mu_g(Wx, Fx, Sx, Kg)
            Fp = F_tensor_g(model, PC.base_feats(c, pool, P[pool], None), c["nI"][pool], MM, Kg)
            shapes[tag] = dict(G=(Wp[:, :, None] * Fp).astype(np.float32), S=Sp, mu=mu.astype(float), Kg=Kg, lab=lab[tgt][pool])
        gp, kp = LAB[tgt]["g"][pool], c["K"][pool]; dp, nIp = d[pool], c["nI"][pool]
        meths = ("Union_k", "Union_g", "PIcFC_k", "PIcFC_g")
        ssum = {m: np.zeros(len(pool)) for m in meths}; cnt = np.zeros(len(pool))
        covg = {m: np.zeros((NG, 2)) for m in meths}; covk = {m: np.zeros((15, 2)) for m in meths}
        for r in range(B):
            f = pix.strat_split(gp, np.random.default_rng(9200 + r)) if False else None
            rng = np.random.default_rng(9200 + r); f = np.zeros(len(pool), int)
            for g in range(1, NG + 1):
                ids = rng.permutation(np.where(gp == g)[0]); f[ids[: len(ids) // 2]] = 1
            ci, ti = np.where(f == 1)[0], np.where(f == 0)[0]
            ms = {"Union_k": np.full(len(ti), max(cq(dp[ci][kp[ci] == k]) for k in range(1, 16))),
                  "Union_g": np.full(len(ti), max(cq(dp[ci][gp[ci] == g]) for g in range(1, NG + 1) if (gp[ci] == g).any()))}
            for tag in ("k", "g"):
                sh = shapes[tag]; FCm.K = sh["Kg"]
                Tc = FCm.Tens(sh["G"][ci], sh["S"][ci], dp[ci], sh["lab"][ci]); Tt = FCm.Tens(sh["G"][ti], sh["S"][ti], dp[ti], sh["lab"][ti])
                fc = FCm.FC(Tc, sh["mu"], score="scale", repair=True, CS=np.array([1.0], np.float32))
                m_, _ = fc.predict(Tt, np.arange(len(ti)), ks=range(sh["Kg"])); ms["PIcFC_" + tag] = m_; del fc
            cnt[ti] += 1
            for m, mv in ms.items():
                sz = np.minimum(np.maximum(mv, 0), nIp[ti]); cc = dp[ti] <= mv; ssum[m][ti] += sz
                for g in range(1, NG + 1):
                    s_ = gp[ti] == g; covg[m][g - 1] += [s_.sum(), cc[s_].sum()]
                for k in range(1, 16):
                    s_ = kp[ti] == k; covk[m][k - 1] += [s_.sum(), cc[s_].sum()]
        keep = cnt > 0; msz = {m: ssum[m][keep] / cnt[keep] for m in meths}
        idx = np.random.default_rng(9300).integers(0, keep.sum(), size=(2000, keep.sum()))
        def ratio(a, b):
            bs = msz[a][idx].mean(1) / msz[b][idx].mean(1)
            return [float(msz[a].mean() / msz[b].mean()), float(np.quantile(bs, 0.025)), float(np.quantile(bs, 0.975))]
        wg = {m: float((covg[m][:, 1] / np.maximum(covg[m][:, 0], 1))[covg[m][:, 0] > 0].min()) for m in meths}
        wkk = {m: float((covk[m][:, 1] / np.maximum(covk[m][:, 0], 1)).min()) for m in meths}
        R = {"PIcFC_g/PIcFC_k": ratio("PIcFC_g", "PIcFC_k"), "PIcFC_g/Union_g": ratio("PIcFC_g", "Union_g"), "PIcFC_k/Union_k": ratio("PIcFC_k", "Union_k"),
             "Union_g/Union_k": ratio("Union_g", "Union_k")}
        out["cells"][str(pw)] = {"worst_g": wg, "worst_k": wkk, "size": {m: float(msz[m].mean()) for m in meths}, "ratio": R,
                                 "cov_g": {m: (covg[m][:, 1] / np.maximum(covg[m][:, 0], 1)).tolist() for m in meths}, "n_g": covg["PIcFC_g"][:, 0].tolist(),
                                 "B1_cost_ok": bool(R["PIcFC_g/PIcFC_k"][2] <= 1.05), "B1_motive": bool(wg["PIcFC_k"] < 0.88)}
        print(f"  {GRAPH} R{tgt} pow {pw}: g/k {R['PIcFC_g/PIcFC_k'][0]:.3f} [{R['PIcFC_g/PIcFC_k'][2]:.3f}] | worst-g: FC_k {wg['PIcFC_k']:.3f} FC_g {wg['PIcFC_g']:.3f} Union_k {wg['Union_k']:.3f} "
              f"| FC_g/Union_g {R['PIcFC_g/Union_g'][0]:.3f} ({(dt.datetime.now()-t0).total_seconds():.0f}s)", flush=True)
    return out


if __name__ == "__main__":
    sha = {f: hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest()[:16] for f in ("GIAO_THUC_B1_45.md", "picfc_b1_45.py", "picfc3.py", "fcport.py")}
    print(f"B1 {GRAPH} bắt đầu {dt.datetime.now():%Y-%m-%d %H:%M:%S} SHA {sha}", flush=True)
    C = {rz: PC.prep(GRAPH, rz) for rz in RZS}
    path = os.path.join(jk.CN, "SD-STGCN", "dataset", GRAPH, "data", "graph", GRAPH + ".edgelist")
    n = C[RZS[0]]["n"]; G = nx.read_edgelist(path, nodetype=int); G.add_nodes_from(range(n))
    ld, _ = PC.leiden_labels(G, n); tier = tiers_from_labels(ld)
    LAB = {}
    for rz in RZS:
        _, _, S = pix.load(GRAPH, rz)
        tg = np.array([int(np.argmax(np.bincount(tier[np.nonzero(s[2])[0]], minlength=3))) for s in S])   # mode, hòa -> lớp nhỏ hơn
        g = np.array([kbin(int(s[2].sum())) * 3 + t + 1 for s, t in zip(S, tg)])
        LAB[rz] = {"g": g}
    tgt_rf = {}
    for rz in RZS:                                     # bộ phân loại của từng cấu hình đích, áp cho mọi cấu hình
        c = C[rz]; Zf = np.hstack([c["Xf"], c["CF"]])
        rfg = RandomForestClassifier(n_estimators=300, min_samples_leaf=5, random_state=0, n_jobs=1).fit(Zf[c["ktr"]], LAB[rz]["g"][c["ktr"]])
        tgt_rf[rz] = rfg
    R = {"sha": sha}
    for tgt in (RZS[:1] if SMOKE else RZS):
        for rz in RZS:
            c = C[rz]; Zf = np.hstack([c["Xf"], c["CF"]])
            Pg = np.zeros((c["N"], NG)); Pg[:, [g - 1 for g in tgt_rf[tgt].classes_]] = tgt_rf[tgt].predict_proba(Zf)
            LAB[rz]["Pg"] = Pg; LAB[rz]["Pk"] = PC.probs(C[tgt]["rf"], c["Xf"])
        R[f"{GRAPH}_R{tgt}"] = run_cfg(C, tgt, LAB)
        json.dump(R, open(os.path.join(P3.RES, ("b1_45_smoke_" if SMOKE else "b1_45_") + GRAPH + ".json"), "w"))
    print("xong", flush=True)
