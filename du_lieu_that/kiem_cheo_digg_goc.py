"""Kiểm chéo dung_digg_goc.py bằng cách tính viết riêng: chỉ dùng csv và dict, không dùng numpy, không dùng chung hàm.
Chạy: python kiem_cheo_digg_goc.py <thư mục chứa hai tệp zip và digg_goc_M*.jsonl>"""
import sys, os, csv, io, json, zipfile
from collections import defaultdict
D = sys.argv[1]; mo = lambda t, f: csv.reader(io.TextIOWrapper(zipfile.ZipFile(os.path.join(D, t + ".csv.zip")).open(f), "utf-8"))
def hang(t, f):
    r = mo(t, f); next(r); return r
nut = {h[0]: (h[1].strip() == "1", int(h[2])) for h in hang("votes", "nodes.csv")}; bau = defaultdict(dict)
for a, b, z in hang("votes", "edges.csv"):
    p, q = (nut[a], nut[b]) if nut[a][0] else (nut[b], nut[a]); d = bau[q[1]]; d[p[1]] = min(int(z), d.get(p[1], 1 << 60))
ten = {h[0]: int(h[1]) for h in hang("friends", "nodes.csv")}; theo = defaultdict(dict)
for a, b, m, z in hang("friends", "edges.csv"):
    x, y, z = ten[a], ten[b], int(z)
    for i, j in ((x, y),) + (((y, x),) if m.strip() == "1" else ()):
        if i != j: theo[i][j] = min(z, theo[i].get(j, 1 << 60))
tong = sai = 0
for M in (20, 30, 40):
    for ban in ("tinh", "theo_gio"):
        n = s = 0
        for l in open(os.path.join(D, f"digg_goc_M{M}_{ban}.jsonl"), encoding="utf-8"):
            r = json.loads(l); g = bau[r["id"]]; S = r["nguoi"]; t = [g[p] for p in S]; ok = t == r["t"] and t == sorted(t) and len(set(S)) == M and sum(z < t[-1] for z in g.values()) <= M          # đúng M người bầu sớm nhất
            t2 = [-1] + t[1:]; ng = []
            for i, p in enumerate(S):
                if not any(q in theo[p] and t2[j] < t2[i] and (ban == "tinh" or theo[p][q] <= t[i]) for j, q in enumerate(S)): ng.append(i)
            ok &= ng == r["nguon"] and len(ng) == r["k"]; lo = sum(not any(q in theo[p] and (ban == "tinh" or theo[p][q] <= t[-1]) for q in S) for p in S); ok &= lo == r["lo_san"] and lo <= r["k"]; n += 1; s += not ok
        print(f"M{M}_{ban}: {n} chuỗi, {s} lỗi", flush=True); tong += n; sai += s
print("tổng", tong, "chuỗi,", sai, "lỗi")
