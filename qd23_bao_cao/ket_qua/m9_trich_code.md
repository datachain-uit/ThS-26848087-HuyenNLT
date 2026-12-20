# Trích code kèm số dòng (QĐ23, Mục 7.6)

Số dòng theo tệp hiện có trong repo; nếu sửa tệp, chạy lại script này.

## cpquantile (phân vị của tác giả (J-K1..J-K4))
`2_huong_conformal_theo_so_nguon/0_tai_lap_Jian2026/cnsd/utils/functions.py`, dòng 651–657

```python
 651  def cpquantile(z, tau):
 652      """Custom implementation of inf quantile."""
 653      z_sorted = np.sort(z)
 654      n = len(z)
 655      rank = tau * n  # 0 < tau < 1
 656      idx = int(np.ceil(rank) - 1)  # smallest index where F_z(v) >= tau
 657      return z_sorted[idx] if idx < n else z_sorted[-1]
```

## cq (phân vị chuẩn (J-K5 trở đi))
`2_huong_conformal_theo_so_nguon/3_KSU_bao_dam_theo_k/JK5_so_sanh_MDCP/jk5.py`, dòng 34–40

```python
  34  def cq(z, a):
  35      """Ngưỡng conformal đúng: phần tử thứ ceil((1-a)(n+1)) của z đã sắp; +inf nếu vượt n."""
  36      n = len(z)
  37      if n == 0:
  38          return np.inf
  39      r = int(np.ceil((1 - a) * (n + 1)))
  40      return np.inf if r > n else np.sort(z)[r - 1]
```

## cq (J-K4: bọc cpquantile của tác giả)
`2_huong_conformal_theo_so_nguon/3_KSU_bao_dam_theo_k/JK4_KSU/jk4.py`, dòng 29–30

```python
  29  def cq(z, a):  # ngưỡng conformal mức a (quy ước của tác giả)
  30      return jk.cpquantile(z, (1 - a) * (1 + 1 / len(z))) if len(z) else np.inf
```

## qneed (số nguồn cần phủ)
`2_huong_conformal_theo_so_nguon/4_gia_cua_bao_dam/JK8_diem_theo_k/jk8.py`, dòng 33–34

```python
  33  def qneed(k):
  34      return next(q for q in range(1, k + 1) if q / k >= POW)
```

## order_full (thứ hạng nút trong vùng nhiễm)
`2_huong_conformal_theo_so_nguon/4_gia_cua_bao_dam/JK8_diem_theo_k/jk8.py`, dòng 63–64

```python
  63  def order_full(score_I, inf):
  64      return inf[np.argsort(-score_I, kind="stable")]
```

## depth (độ sâu)
`2_huong_conformal_theo_so_nguon/4_gia_cua_bao_dam/JK8_diem_theo_k/jk8.py`, dòng 67–69

```python
  67  def depth(order, src, n, k):
  68      pos = np.full(n, n); pos[order] = np.arange(1, len(order) + 1)
  69      r = np.sort(pos[src]); return int(r[qneed(k) - 1])
```

## topset (tập top-m)
`2_huong_conformal_theo_so_nguon/4_gia_cua_bao_dam/JK8_diem_theo_k/jk8.py`, dòng 72–75

```python
  72  def topset(order, mdep, n):
  73      if not np.isfinite(mdep) or mdep > len(order):
  74          return None  # cả đồ thị
  75      return order[:int(mdep)]
```

## simulate (bộ sinh (lấy mẫu loại bỏ))
`2_huong_conformal_theo_so_nguon/2_chan_doan_phu_theo_k/JK11_do_thi_lon/jk11.py`, dòng 53–61

```python
  53  def simulate(A, n, sim, rng, target):
  54      out = []
  55      while len(out) < NS:
  56          k = int(rng.integers(1, 16)); src = rng.choice(n, k, replace=False)
  57          inf = sim(A, src, rng, target)
  58          if inf is None or len(inf) != target:
  59              continue
  60          out.append((np.asarray(inf, int), np.asarray(src, int)))
  61      return out
```

## simulate (bộ sinh dùng ở J-K17..J-K19b)
`2_huong_conformal_theo_so_nguon/6_do_ben/JK17_18_lech_mo_hinh_thieu_nut/jk17.py`, dòng 96–107

```python
  96  def simulate(A, n, model, rng, target, N):
  97      out, tries = [], 0
  98      while len(out) < N:
  99          tries += 1
 100          if tries > MAX_TRY:
 101              raise TooHard(f"chỉ được {len(out)}/{N} mẫu")
 102          k = int(rng.integers(1, 16)); src = rng.choice(n, k, replace=False)
 103          inf = MODELS[model](A, src, rng, target)
 104          if inf is None or len(inf) != target:
 105              continue
 106          out.append((np.asarray(inf, int), np.asarray(src, int)))
 107      return out
```

## ic_fixed (IC cố định kích thước)
`2_huong_conformal_theo_so_nguon/1_tap_du_doan_so_nguon/PK2_lech_mo_hinh/pk2.py`, dòng 40–58

```python
  40  def ic_fixed(A, src, rng, target):
  41      ip, ix = A.indptr, A.indices
  42      act = np.zeros(A.shape[0], bool); act[src] = True
  43      front = np.asarray(src)
  44      while act.sum() < target:
  45          if front.size == 0:
  46              return None
  47          new = set()
  48          for u in front:
  49              nb = ix[ip[u]:ip[u + 1]]; nb = nb[~act[nb]]
  50              if nb.size:
  51                  new.update(nb[rng.random(nb.size) < P_IC].tolist())
  52          new = np.array(sorted(new), dtype=int)
  53          need = int(target - act.sum())
  54          if new.size > need:
  55              new = rng.choice(new, need, replace=False)
  56          act[new] = True
  57          front = new
  58      return np.flatnonzero(act)
```

## sir_fixed (SIR cố định kích thước)
`2_huong_conformal_theo_so_nguon/1_tap_du_doan_so_nguon/PK2_lech_mo_hinh/pk2.py`, dòng 61–81

```python
  61  def sir_fixed(A, src, rng, target):
  62      ip, ix = A.indptr, A.indices
  63      n = A.shape[0]
  64      ever = np.zeros(n, bool); ever[src] = True
  65      inf = np.zeros(n, bool); inf[src] = True
  66      while ever.sum() < target:
  67          I = np.flatnonzero(inf)
  68          if I.size == 0:
  69              return None
  70          new = set()
  71          for u in I:
  72              nb = ix[ip[u]:ip[u + 1]]; nb = nb[~ever[nb]]
  73              if nb.size:
  74                  new.update(nb[rng.random(nb.size) < BETA_SIR].tolist())
  75          inf[I[rng.random(I.size) < GAMMA_SIR]] = False
  76          new = np.array(sorted(new), dtype=int)
  77          need = int(target - ever.sum())
  78          if new.size > need:
  79              new = rng.choice(new, need, replace=False)
  80          ever[new] = True; inf[new] = True
  81      return np.flatnonzero(ever)
```

## si_fixed (SI cố định kích thước)
`1_huong_cong_dong/5_E0_ho_so_cong_dong_da_thang/e0.py`, dòng 57–79

```python
  57  def si_fixed(A, src, rng, target):
  58      """SI rời rạc beta=BETA; dừng khi số node nhiễm đúng bằng target
  59      (bước cuối chỉ nhận ngẫu nhiên đủ số node còn thiếu)."""
  60      ip, ix = A.indptr, A.indices
  61      act = np.zeros(A.shape[0], bool); act[src] = True
  62      stall = 0
  63      while act.sum() < target:
  64          new = set()
  65          for u in np.flatnonzero(act):
  66              nb = ix[ip[u]:ip[u + 1]]; nb = nb[~act[nb]]
  67              if nb.size:
  68                  new.update(nb[rng.random(nb.size) < BETA].tolist())
  69          if not new:
  70              stall += 1
  71              if stall > 200:
  72                  return None
  73              continue
  74          new = np.array(sorted(new))
  75          need = int(target - act.sum())
  76          if new.size > need:
  77              new = rng.choice(new, need, replace=False)
  78          act[new] = True
  79      return np.flatnonzero(act)
```

## Ngưỡng KSU*-mk trong jk19.py (sàng lọc nhóm qg mức α_K = 0,02, ngưỡng t08 mức α_T = 0,08, lấy max trên K̂)
`2_huong_conformal_theo_so_nguon/7_KSU_mk_ho_co_che/JK19_JK19b/jk19.py`, dòng 18–167

```python
  18  FAM = ("SI", "IC", "SIR"); OUTF = ("SIR-nhanh", "SIR-dai"); TESTS = FAM + OUTF
  19  NG = 15 * len(FAM)
  20  METH = ("G", "O", "WCP-mk", "MD-m", "MD-mk", "KSU*-SIR", "KSU*-k", "KSU*-mk")
  21  GR = ("lfr10k_mu0.1_0", "cora_ml")
  22  RUNS = [(g, t, s) for s in (0, 1, 2) for g in GR for t in (50, 200)]
  23  OUT = os.path.join(HERE, "results", "JK19_smoke.pkl" if SMOKE else "JK19_raw.pkl")
  24  
  25  
  26  def wcp_g(calv, calg, W, ng):
  27      cand = np.unique(calv); M = np.zeros((ng, len(cand)))
  28      for g in range(ng):
  29          s = np.sort(calv[calg == g])
  30          if len(s):
  31              M[g] = np.searchsorted(s, cand, side="right") / (len(s) + 1)
  32      ok = (W @ M) >= 1 - ALPHA
  33      return np.where(ok.any(1), cand[ok.argmax(1)], np.inf)
  34  
  35  
  36  def run(g, t, s):
  37      seed = 20261120 + 1000 * s + 100 * GR.index(g) + t
  38      n, A = load(g)
  39      S = {m: simulate(A, n, m, np.random.default_rng(seed + 11 * i), t, N_CALD) for i, m in enumerate(FAM)}
  40      T = {m: simulate(A, n, m, np.random.default_rng(seed + 500 + 11 * i), t, N_TEST) for i, m in enumerate(TESTS)}
  41      rng = np.random.default_rng(seed + 999)
  42      # gộp dữ liệu hiệu chỉnh; nhóm g = chỉ số cơ chế*15 + k-1
  43      smp, grp, part = [], [], []
  44      for i, m in enumerate(FAM):
  45          p = rng.permutation(N_CALD)
  46          lab = np.empty(N_CALD, object); lab[p[:N_KTR]] = "ktr"; lab[p[N_KTR:N_K]] = "kcal"; lab[p[N_K:]] = "rest"
  47          for j, (inf, src) in enumerate(S[m]):
  48              smp.append((inf, src)); grp.append(i * 15 + len(src) - 1); part.append(lab[j])
  49      grp = np.array(grp); part = np.array(part); mech = grp // 15; K = grp % 15 + 1
  50      X = np.array([jk.feats(A, x[0]) for x in smp])
  51      ktr = np.flatnonzero(part == "ktr"); kcal = np.flatnonzero(part == "kcal"); rest = np.flatnonzero(part == "rest")
  52      rf = RandomForestClassifier(n_estimators=300, min_samples_leaf=5, random_state=0, n_jobs=-1).fit(X[ktr], grp[ktr])
  53      P = np.zeros((len(smp), NG)); P[:, rf.classes_] = rf.predict_proba(X)
  54      half = np.full(n, 0.5)
  55      F = {i: prep(A, smp[i][0], half)[0][:, STRUCT] for i in np.concatenate([ktr, rest])}
  56      y = np.concatenate([np.isin(smp[i][0], smp[i][1]).astype(int) for i in ktr])
  57      hgb = HistGradientBoostingClassifier(max_iter=300, learning_rate=0.05, random_state=0).fit(np.vstack([F[i] for i in ktr]), y)
  58      D = np.zeros(len(smp), int); MI = np.zeros(len(smp), int)
  59      for i in rest:
  60          D[i] = depth(order_full(hgb.predict_proba(F[i])[:, 1], smp[i][0]), smp[i][1], n, K[i]); MI[i] = len(smp[i][0])
  61      TD = {}
  62      for m in TESTS:
  63          XT = np.array([jk.feats(A, x[0]) for x in T[m]]); PT = np.zeros((len(T[m]), NG)); PT[:, rf.classes_] = rf.predict_proba(XT)
  64          dt_ = np.zeros(len(T[m]), int); mt = np.zeros(len(T[m]), int)
  65          for i, (inf, src) in enumerate(T[m]):
  66              o = order_full(hgb.predict_proba(prep(A, inf, half)[0][:, STRUCT])[:, 1], inf)
  67              dt_[i] = depth(o, src, n, len(src)); mt[i] = len(inf)
  68              if SMOKE and i % 40 == 0:
  69                  for M_ in (1, 3, 8):
  70                      if M_ <= len(o):
  71                          assert (dt_[i] <= M_) == (np.isin(src, o[:M_]).sum() >= qneed(len(src))), "luật phủ sai"
  72          TD[m] = (dt_, mt, np.array([len(x[1]) for x in T[m]]), PT)
  73      SG = 1 - P[np.arange(len(smp)), grp]
  74      PK = P.reshape(len(smp), len(FAM), 15).sum(1)                     # P̂(k | x)
  75      SKk = 1 - PK[np.arange(len(smp)), K - 1]
  76      PKs = P[:, 30:45] / np.maximum(P[:, 30:45].sum(1, keepdims=True), 1e-12)  # P̂(k | x, SIR)
  77      SKs = 1 - PKs[np.arange(len(smp)), K - 1]
  78      cs = {(m, me): np.zeros(15) for m in TESTS for me in METH}; ss = {k: np.zeros(15) for k in cs}
  79      cnt = {m: np.zeros(15) for m in TESTS}; ksz = {m: [] for m in TESTS}
  80      for _ in range(REPS):
  81          cal = np.concatenate([rng.permutation(rest[mech[rest] == i])[:N_CAL] for i in range(len(FAM))])
  82          dc = D[cal].astype(float); gc = grp[cal]; kc = K[cal]; mc = mech[cal]
  83          kidx = np.concatenate([kcal, cal])
  84          t10 = np.array([cq(dc[gc == q], ALPHA) for q in range(NG)]); t08 = np.array([cq(dc[gc == q], AS) for q in range(NG)])
  85          qg = np.array([cq(SG[kidx][grp[kidx] == q], AG) for q in range(NG)])
  86          tk08 = np.array([cq(dc[kc == c], AS) for c in range(1, 16)])
  87          qk = np.array([cq(SKk[kidx][K[kidx] == c], AG) for c in range(1, 16)])
  88          sir = mech[kidx] == 2; qks = np.array([cq(SKs[kidx][sir & (K[kidx] == c)], AG) for c in range(1, 16)])
  89          ts08 = t08[30:45]
  90          tG = cq(dc, ALPHA); tMDm = max(cq(dc[mc == i], ALPHA) for i in range(len(FAM))); tMDmk = t10.max()
  91          for m in TESTS:
  92              dt_, mt, kt_, PT = TD[m]
  93              te = rng.choice(len(dt_), N_TE, replace=False); kt = kt_[te]; W = PT[te]
  94              KHg = (1 - W) <= qg[None, :]; KHg[~KHg.any(1)] = True; ksz[m].append(KHg.sum(1).mean())
  95              Wk = W.reshape(len(te), len(FAM), 15).sum(1)
  96              KHk = (1 - Wk) <= qk[None, :]; KHk[~KHk.any(1)] = True
  97              Ws = W[:, 30:45] / np.maximum(W[:, 30:45].sum(1, keepdims=True), 1e-12)
  98              KHs = (1 - Ws) <= qks[None, :]; KHs[~KHs.any(1)] = True
  99              mi = FAM.index(m) if m in FAM else 2
 100              th = {"G": np.full(N_TE, tG), "O": t10[mi * 15 + kt - 1], "WCP-mk": wcp_g(dc, gc, W, NG),
 101                    "MD-m": np.full(N_TE, tMDm), "MD-mk": np.full(N_TE, tMDmk),
 102                    "KSU*-SIR": np.array([ts08[h].max() for h in KHs]), "KSU*-k": np.array([tk08[h].max() for h in KHk]),
 103                    "KSU*-mk": np.array([t08[h].max() for h in KHg])}
 104              np.add.at(cnt[m], kt - 1, 1)
 105              for me in METH:
 106                  M_ = th[me]; whole = ~np.isfinite(M_) | (M_ > mt[te])
 107                  np.add.at(cs[(m, me)], kt - 1, whole | (dt_[te] <= M_)); np.add.at(ss[(m, me)], kt - 1, np.where(whole, n, np.where(np.isfinite(M_), M_, 0)))
 108      res = {}
 109      for m in TESTS:
 110          pr0 = cnt[m] / cnt[m].sum(); res[m] = {"_kset": float(np.mean(ksz[m]))}
 111          for me in METH:
 112              ck = cs[(m, me)] / np.maximum(cnt[m], 1); sk = ss[(m, me)] / np.maximum(cnt[m], 1)
 113              j = int(np.argmin(np.where(cnt[m] > 0, ck, np.inf)))
 114              res[m][me] = {"cov": float(pr0 @ ck), "size": float(pr0 @ sk), "kmin": float(ck[j]), "lo": wilson_lo(ck[j], cnt[m][j]), "karg": j + 1}
 115      return res
 116  
 117  
 118  def main():
 119      try:
 120          sys.stdout.reconfigure(encoding="utf-8")
 121      except Exception:
 122          pass
 123      runs = [("lfr10k_mu0.1_0", 50, 0)] if SMOKE else RUNS
 124      R = pickle.load(open(OUT, "rb")) if (os.path.exists(OUT) and not SMOKE) else {}
 125      t0 = time.time()
 126      for key in runs:
 127          if key in R:
 128              continue
 129          print(f"[{dt.datetime.now():%H:%M}] {key}", flush=True)
 130          try:
 131              R[key] = run(*key)
 132          except TooHard as e:
 133              R[key] = {"skip": str(e)}; print("  bỏ:", e, flush=True)
 134          pickle.dump(R, open(OUT, "wb"))
 135      if SMOKE:
 136          r = R[runs[0]]; print("smoke ok", {m: (round(r[m]["KSU*-mk"]["kmin"], 2), round(r[m]["KSU*-mk"]["size"], 1), round(r[m]["MD-mk"]["size"], 1)) for m in TESTS}, flush=True); return
 137      report(R, time.time() - t0)
 138  
 139  
 140  def report(R, secs):
 141      sha = {p: hashlib.sha256(open(os.path.join(HERE, p), "rb").read()).hexdigest()[:16] for p in ("JK19_PLAN.md", "jk19.py")}
 142      ok = [k for k in RUNS if "skip" not in R[k]]
 143      inb = [(k, m) for k in ok for m in FAM]
 144      v = [R[k][m]["KSU*-mk"]["kmin"] for k, m in inb]
 145      V1 = sum(x >= 0.88 for x in v) >= 34 and min(v) >= 0.86 and len(inb) == 36
 146      v2 = sum(R[k][m]["KSU*-mk"]["size"] < R[k][m]["MD-mk"]["size"] for k, m in inb); V2 = v2 >= 27
 147      verdict = "J-K19 ĐẠT — đóng góp phương pháp cho bản journal" if V1 and V2 else ("HỢP LỆ NHƯNG KHÔNG HIỆU QUẢ HƠN MDCP" if V1 else "CẦN XEM LẠI")
 148      L = ["# J-K19 — báo cáo (sinh tự động)", "",
 149           f"{dt.datetime.now():%d/%m/%Y %H:%M}. {platform.system()}, Python {platform.python_version()}. SHA {sha}. Thời gian lượt này {secs/60:.0f} phút.", "",
 150           f"## Kết luận: **{verdict}**", "",
 151           f"- Lượt chạy được: {len(ok)}/{len(RUNS)}; bộ trong họ: {len(inb)}/36",
 152           f"- V1: KSU*-mk ≥ 0,88 ở {sum(x >= 0.88 for x in v)}/{len(v)}, thấp nhất {min(v):.3f} → {'đạt' if V1 else 'trượt'}",
 153           f"- V2: KSU*-mk nhỏ hơn MD-mk ở {v2}/{len(inb)} → {'đạt' if V2 else 'trượt'}", "",
 154           "Mỗi ô: phủ k xấu nhất [cận Wilson] (k) / kích thước.", ""]
 155      for k in RUNS:
 156          if "skip" in R[k]:
 157              L.append(f"### {k}: bỏ — {R[k]['skip']}"); continue
 158          L += [f"### {k[0]}, vùng nhiễm {k[1]}, seed {k[2]}", "", "| Triển khai | \\|K̂\\| | " + " | ".join(METH) + " |", "|---|---|" + "---|" * len(METH)]
 159          for m in TESTS:
 160              r = R[k][m]
 161              L.append(f"| {m}{'' if m in FAM else ' (ngoài họ)'} | {r['_kset']:.1f} | " + " | ".join(f"{r[me]['kmin']:.2f} [{r[me]['lo']:.2f}] (k={r[me]['karg']}) / {r[me]['size']:.1f}" for me in METH) + " |")
 162          L.append("")
 163      L += ["## Tóm tắt trung bình trên các bộ trong họ", "", "| Phương pháp | phủ k xấu nhất (min / trung vị) | kích thước trung vị | tỉ số kích thước / KSU*-mk (trung vị) |", "|---|---|---|---|"]
 164      for me in METH:
 165          km = [R[k][m][me]["kmin"] for k, m in inb]; sz = [R[k][m][me]["size"] for k, m in inb]
 166          rt = [R[k][m][me]["size"] / R[k][m]["KSU*-mk"]["size"] for k, m in inb]
 167          L.append(f"| {me} | {min(km):.2f} / {np.median(km):.2f} | {np.median(sz):.1f} | {np.median(rt):.2f} |")
```

