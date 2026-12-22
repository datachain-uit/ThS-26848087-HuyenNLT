"""PIc-FC đợt 6 (thăm dò, dữ liệu dev): lợi ích so với PIc theo cỡ hiệu chỉnh n_k. Giao thức: GIAO_THUC_DOT6_CO_HIEU_CHINH.md (dựa trên picfc6.py).
Chạy: python picfc7.py --graph=highSchool [--rz=1-15 ...] [--smoke]"""
import os, sys, json, time, hashlib, datetime as dt
os.environ.setdefault("NO_VENV", "1"); os.environ["SIZE_RULE"] = "I"
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..")
sys.path.append(os.path.join(ROOT, "2_huong_conformal_theo_so_nguon", "10_PIcond"))
sys.path.append(HERE)
import picond as PC  # noqa: E402
import fcport as FCm  # noqa: E402
import fcport2 as FC2m  # noqa: E402
pix = PC.pix


def probs_tat_dinh(rf, Xf):
    """predict_proba đa luồng cộng cây theo thứ tự không cố định (lệch cỡ 1e-16), đủ để mô hình F phía sau khác giữa hai lần chạy.
    Chạy một luồng và làm tròn 10 chữ số để kết quả tái lập được."""
    rf.n_jobs = 1
    P = np.zeros((len(Xf), K)); P[:, [c - 1 for c in rf.classes_]] = rf.predict_proba(Xf); return np.round(P, 10)


PC.probs = probs_tat_dinh
SMOKE = "--smoke" in sys.argv
GRAPHS = [a.split("=")[1] for a in sys.argv if a.startswith("--graph=")] or ["highSchool", "sfhh", "bkFratB"]
RZS = PC.RZS
RUN_RZ = [a.split("=")[1] for a in sys.argv if a.startswith("--rz=")] or RZS
K, ALPHA, B = 15, 0.10, (1 if SMOKE else 10)
RES = os.path.join(HERE, "results"); os.makedirs(RES, exist_ok=True)


POWS = (0.3, 0.5)
NKS = (20, 40, 80, 0)            # số mẫu hiệu chỉnh mỗi k; 0 = toàn bộ nửa hiệu chỉnh
N_TE = 40                        # số điểm kiểm tra mỗi k mỗi lần chia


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
        meths = ("O", "Union", "P_bigX+", "PIc", "PIc_FC2"); nm = [f"{m}@{nk}" for m in meths for nk in NKS]
        ssum = {m: np.zeros(len(pool)) for m in nm}; cnt = np.zeros(len(pool)); cov = {m: np.zeros((K, 2)) for m in nm}; tg = {nk: [] for nk in NKS}; n_tb = []
        for r in range(B):
            f = pix.strat_split(PL["k"], np.random.default_rng(9200 + r)); c0, t0_ = np.where(f == 1)[0], np.where(f == 0)[0]; rg = np.random.default_rng(9600 + r)
            lay = lambda ids, n: np.sort(np.concatenate([rg.permutation(ids[PL["k"][ids] == k])[:n] for k in range(1, K + 1)]))
            ti = lay(t0_, N_TE); te = pix.sub(PL, ti); Tt = FCm.Tens(Gp[ti], Sp[ti], te["d"], te["k"]); cnt[ti] += 1
            thu_tu = np.concatenate([rg.permutation(c0[PL["k"][c0] == k]) for k in range(1, K + 1)])          # tập nhỏ nằm trong tập lớn
            for nk in NKS:
                ci = thu_tu if nk == 0 else np.concatenate([thu_tu[PL["k"][thu_tu] == k][:nk] for k in range(1, K + 1)])
                cal = pix.sub(PL, ci); n_tb.append(len(ci) / K) if nk == 0 else None
                ms = {"O": pix.m_O(cal, te), "Union": pix.m_union(cal, te)}
                tq = max(pix.conf_q((cal["d"] - gP2[ci])[cal["k"] == k]) for k in range(1, K + 1))
                ms["P_bigX+"] = np.floor(gP2[ti] + tq + 1e-9) if np.isfinite(tq) else np.full(len(ti), np.inf)
                j, _ = pix.path_cal(Mpath[ci], cal["d"], cal["k"]); ms["PIc"] = Mpath[ti, j]
                tb = time.time(); fc = FC2m.FC(FCm.Tens(Gp[ci], Sp[ci], cal["d"], cal["k"]), mu.astype(float), score="scale", repair=True)
                ms["PIc_FC2"], _ = fc.predict(Tt, np.arange(len(ti))); del fc; tg[nk].append((time.time() - tb) / len(ti))
                for m, mv in ms.items():
                    q = f"{m}@{nk}"; ssum[q][ti] += pix.size_of(mv, te); cc = te["d"] <= mv
                    for k in range(1, K + 1):
                        s_ = te["k"] == k; cov[q][k - 1] += [s_.sum(), cc[s_].sum()]
        keep = cnt > 0; msz = {m: ssum[m][keep] / cnt[keep] for m in nm}
        idx = np.random.default_rng(9300).integers(0, keep.sum(), size=(2000, keep.sum()))
        bt = {m: msz[m][idx].mean(1) for m in nm}
        kq = lambda v, b: [float(v), float(np.quantile(b, 0.025)), float(np.quantile(b, 0.975))]
        tl = lambda a, b: kq(msz[a].mean() / msz[b].mean(), bt[a] / bt[b])
        R = {f"PIc_FC2/{b}@{nk}": tl(f"PIc_FC2@{nk}", f"{b}@{nk}") for b in meths if b != "PIc_FC2" for nk in NKS}
        hieu = {str(nk): kq(msz[f"PIc_FC2@{nk}"].mean() / msz[f"PIc@{nk}"].mean() - msz["PIc_FC2@0"].mean() / msz["PIc@0"].mean(), bt[f"PIc_FC2@{nk}"] / bt[f"PIc@{nk}"] - bt["PIc_FC2@0"] / bt["PIc@0"]) for nk in NKS[:-1]}
        wk = {m: float((cov[m][:, 1] / np.maximum(cov[m][:, 0], 1)).min()) for m in nm}; mk = {m: float((cov[m][:, 1] / np.maximum(cov[m][:, 0], 1)).mean()) for m in nm}
        out["cells"][str(pw)] = {"n_k_toan_bo": float(np.mean(n_tb)), "ratio": R, "hieu_ti_so_voi_toan_bo": hieu, "worst_k": wk, "mean_k": mk, "size": {m: float(msz[m].mean()) for m in nm}, "giay_moi_diem": {str(nk): float(np.mean(v)) for nk, v in tg.items()}}
        print(f"  {tgt} pow {pw} (n_k toàn bộ {np.mean(n_tb):.0f}): " + " | ".join(f"n_k={nk or 'hết'}: FC2/PIc {R[f'PIc_FC2/PIc@{nk}'][0]:.3f} [{R[f'PIc_FC2/PIc@{nk}'][2]:.3f}] FC2/QR {R[f'PIc_FC2/P_bigX+@{nk}'][0]:.3f} wk {wk[f'PIc_FC2@{nk}']:.3f}" for nk in NKS) + f" ({(dt.datetime.now()-t0).total_seconds():.0f}s)", flush=True)
    return out


if __name__ == "__main__":
    sha = {f: hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest()[:16] for f in ("GIAO_THUC_DOT6_CO_HIEU_CHINH.md", "fcport2.py", "picfc7.py")}
    print(f"PIc-FC bắt đầu {dt.datetime.now():%Y-%m-%d %H:%M:%S} SHA {sha}", flush=True)
    R = {"sha": sha}
    for g in (GRAPHS[:1] if SMOKE else GRAPHS):
        out = os.path.join(RES, ("picfc7_smoke" if SMOKE else f"picfc7_{g}") + ".json"); R = {"sha": sha}
        if os.path.exists(out) and not SMOKE:
            cu = json.load(open(out)); R = cu if cu.get("sha") == sha else R          # chạy tiếp phần còn thiếu nếu mã không đổi
        can = [rz for rz in (RUN_RZ[:1] if SMOKE else RUN_RZ) if f"{g}_R{rz}" not in R]
        if not can:
            print(f" {g}: đã đủ", flush=True); continue
        C = {rz: PC.prep(g, rz) for rz in RZS}
        for rz in RZS:
            them_pow(C[rz], g, rz, 0.5)
        for rz in can:
            R[f"{g}_R{rz}"] = run_cfg(C, rz)
            json.dump(R, open(out + ".tmp", "w")); os.replace(out + ".tmp", out)
    print("xong", flush=True)
