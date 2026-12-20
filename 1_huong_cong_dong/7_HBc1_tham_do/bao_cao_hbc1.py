"""Đọc kết quả H-Bc1 theo quy tắc khóa trước (GIAO_THUC_HBc1.md, mục 6) và sinh BAO_CAO_HBc1.md + results/bang_HBc1.csv."""
import os, json, hashlib, datetime as dt
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); RES = os.path.join(HERE, "results")
TIER = ["nhỏ", "vừa", "lớn"]; ROW = ["k=1", "k≥2"]


def wilson(x, n, z=1.96):
    if n == 0:
        return (np.nan, np.nan)
    p = x / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h, c + h)


def worst(a, min_n=1):
    """a: (2,3,2). Trả (phủ thấp nhất trên 6 nhóm có n>=min_n, nhóm, n)."""
    best = (np.inf, None, 0)
    for r in range(2):
        for t in range(3):
            n, x = a[r, t]
            if n >= min_n and x / n < best[0]:
                best = (x / n, f"{ROW[r]}/{TIER[t]}", int(n))
    return best


def delta(a, r):
    v = [a[r, t, 1] / a[r, t, 0] for t in range(3) if a[r, t, 0] > 0]
    return max(v) - min(v) if len(v) > 1 else np.nan


R = {}
for f in ("author.json", "lfr.json"):
    p = os.path.join(RES, f)
    if os.path.exists(p):
        R.update(json.load(open(p)))
rows = []
for ds, v in R.items():
    acc = {k: np.array(x) for k, x in v["acc"].items()}
    parts = sorted({k.split("|")[1] for k in acc if k.count("|") == 2})
    for pn in parts:
        rec = {"data": ds, "part": pn, "ncomm": v["parts"][pn]["ncomm"]}
        for m in ("G", "NAPS"):
            for ctl in ("real", "rand"):
                a = acc[f"{m}|{pn}|{ctl}"]
                w = worst(a)
                rec[f"{m}_{ctl}_worst"] = w[0]; rec[f"{m}_{ctl}_grp"] = w[1]; rec[f"{m}_{ctl}_n"] = w[2]
                rec[f"{m}_{ctl}_d1"] = delta(a, 0); rec[f"{m}_{ctl}_d2"] = delta(a, 1)
                rec[f"{m}_{ctl}_cells"] = a.tolist()
        rows.append(rec)

N = len(rows)
r1 = [r for r in rows if r["G_real_worst"] < 0.85]
R1 = len(r1) >= 2 * N / 3
r2 = [r for r in r1 if r["G_rand_worst"] >= 0.85]
R2 = len(r1) > 0 and len(r2) >= 2 * len(r1) / 3
choice = "B-c" if (R1 and R2) else "B-b"

sha = {f: hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest()[:16] for f in ("GIAO_THUC_HBc1.md", "hbc1.py", "bao_cao_hbc1.py")}
L = ["# H-Bc1 — báo cáo (sinh tự động)\n",
     "**THĂM DÒ — không phải xác nhận** (Review 13/12/2026, Mục 7.3).\n",
     f"{dt.datetime.now():%d/%m/%Y %H:%M}. SHA: {sha}. Số cấu hình: {N} ({len(R)} bộ dữ liệu × phân hoạch).\n",
     f"## Kết luận theo quy tắc khóa trước: **{choice}**\n",
     f"- R1 (G: phủ lớp xấu nhất < 0,85 ở ≥ 2/3 cấu hình): {len(r1)}/{N} → {'đạt' if R1 else 'không đạt'}",
     f"- R2 (trong các cấu hình thỏa R1, ≥ 2/3 có phủ lớp xấu nhất với phân hoạch ngẫu nhiên ≥ 0,85): {len(r2)}/{len(r1)} → {'đạt' if R2 else 'không đạt'}\n",
     "## Phân tích phụ (P1, P2 — không đổi quy tắc trên)\n"]
for m in ("G", "NAPS"):
    d1r = np.nanmedian([r[f"{m}_real_d1"] for r in rows]); d1x = np.nanmedian([r[f"{m}_rand_d1"] for r in rows])
    d2r = np.nanmedian([r[f"{m}_real_d2"] for r in rows]); d2x = np.nanmedian([r[f"{m}_rand_d2"] for r in rows])
    bad_r = sum(r[f"{m}_real_worst"] < 0.85 for r in rows); bad_x = sum(r[f"{m}_rand_worst"] < 0.85 for r in rows)
    L.append(f"- **{m}**: trung vị Δ giữa các lớp — k=1: thật {d1r:.3f} / ngẫu nhiên {d1x:.3f}; k≥2: thật {d2r:.3f} / ngẫu nhiên {d2x:.3f}. "
             f"Số cấu hình có lớp xấu nhất < 0,85: thật {bad_r}/{N}, ngẫu nhiên {bad_x}/{N}.")
L.append("\n## Bảng theo bộ dữ liệu (trung vị trên 6 phân hoạch)\n")
L.append("| Dữ liệu | G thật: lớp xấu nhất | G ngẫu nhiên | NAPS thật | NAPS ngẫu nhiên | G Δ(k=1) thật/ngẫu nhiên | NAPS Δ(k=1) thật/ngẫu nhiên |")
L.append("|---|---|---|---|---|---|---|")
for ds in R:
    rr = [r for r in rows if r["data"] == ds]
    md = lambda key: np.nanmedian([r[key] for r in rr])
    L.append(f"| {ds} | {md('G_real_worst'):.3f} | {md('G_rand_worst'):.3f} | {md('NAPS_real_worst'):.3f} | {md('NAPS_rand_worst'):.3f} | "
             f"{md('G_real_d1'):.3f} / {md('G_rand_d1'):.3f} | {md('NAPS_real_d1'):.3f} / {md('NAPS_rand_d1'):.3f} |")
L.append("\n## Phủ theo k của G và NAPS (gộp 10 seed)\n")
L.append("| Dữ liệu | G k=1 | G k xấu nhất | NAPS k xấu nhất |")
L.append("|---|---|---|---|")
for ds, v in R.items():
    g = np.array(v["acc"]["G|perk"]); s = np.array(v["acc"]["NAPS|perk"])
    cg = g[:, 1] / np.maximum(g[:, 0], 1); cs = s[:, 1] / np.maximum(s[:, 0], 1)
    L.append(f"| {ds} | {cg[0]:.3f} | {cg[g[:, 0] > 0].min():.3f} | {cs[s[:, 0] > 0].min():.3f} |")
L.append("\n## Chi tiết từng cấu hình (G, phân hoạch thật): lớp xấu nhất, nhóm, n, cận Wilson 95%\n")
L.append("| Dữ liệu | Phân hoạch | #cộng đồng | G thật | nhóm | n | Wilson | G ngẫu nhiên | NAPS thật | NAPS ngẫu nhiên |")
L.append("|---|---|---|---|---|---|---|---|---|---|")
for r in rows:
    lo, hi = wilson(r["G_real_worst"] * r["G_real_n"], r["G_real_n"])
    L.append(f"| {r['data']} | {r['part']} | {r['ncomm']} | {r['G_real_worst']:.3f} | {r['G_real_grp']} | {r['G_real_n']} | [{lo:.3f}; {hi:.3f}] | "
             f"{r['G_rand_worst']:.3f} | {r['NAPS_real_worst']:.3f} | {r['NAPS_rand_worst']:.3f} |")
open(os.path.join(HERE, "BAO_CAO_HBc1.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
import csv
keys = [k for k in rows[0] if not k.endswith("_cells")]
with open(os.path.join(RES, "bang_HBc1.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, keys, extrasaction="ignore"); w.writeheader(); w.writerows(rows)
print(f"Kết luận: {choice}; R1 {len(r1)}/{N}; R2 {len(r2)}/{len(r1)}")
