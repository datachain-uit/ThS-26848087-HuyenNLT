"""Kiểm tính toàn vẹn của dữ liệu xác nhận E1. Giao thức: GIAO_THUC_SINH_DU_LIEU.md, Mục 5.
Chỉ kiểm: SHA-256, số mẫu theo k, phân phối số nút nhiễm |I|, nguồn thuộc I, mẫu trùng giữa các tệp. Không chấm điểm nút, không tính phủ hay kích thước của phương pháp nào.
Chạy: python kiem_toan_ven_E1.py --sir=<thư mục> --lfr=<thư mục> --ra=<thư mục> [--vai=the_gioi]"""
import os, sys, glob, gzip, json, pickle, hashlib, collections
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chung_E1 as Q  # noqa: E402

opt = Q.tham_so(); os.makedirs(opt["ra"], exist_ok=True); B, LOI, DEM, GAP = [], [], collections.Counter(), collections.defaultdict(collections.Counter)


def kiem(r, thu_muc, k, nI, ngoai, van):
    """r: dòng trong sổ. van: dấu vân tay của từng mẫu (nguồn + vùng nhiễm)."""
    f = os.path.join(thu_muc, r["tep"]); dem = np.bincount(k, minlength=Q.K + 1)[1:]; ok = {"SHA-256": Q.sha(f) == r["sha256"], "số mẫu": len(k) == r["so_mau"], "đủ mẫu mỗi k": bool((dem == r["moi_k"]).all() if not r.get("bo_bot") else dem.min() >= r["moi_k"] - r["bo_bot"]), "nguồn thuộc I": ngoai == 0}
    LOI.extend(f"{r['tep']}: {t}" for t, o in ok.items() if not o); nhom = r["tep"].split("_the_gioi_")[0].split("_huan_luyen_")[0].split("_thu_")[0]; GAP[nhom].update(set(van)); DEM[nhom] += len(set(van)); q = np.quantile(nI, [0, 0.25, 0.5, 0.75, 1]).astype(int); B.append((r["tep"], len(k), int(dem.min()), int(dem.max()), *q.tolist(), ngoai)); print(r["tep"], "đạt" if all(ok.values()) else "LỖI", flush=True)


loc = lambda r: "vai" not in opt or r["vai"] == opt["vai"]
for so in sorted(glob.glob(os.path.join(opt["sir"], "SO_DU_LIEU_SIR_*.jsonl"))) if "sir" in opt else []:
    for r in filter(loc, Q.doc_so(so)):
        X, y, _ = pickle.loads(gzip.open(os.path.join(opt["sir"], r["tep"])).read()); nI, ngoai, van = [], 0, []
        for x, s in zip(X, y):
            t = dict(x[0]["status"]); t.update(x[1]["status"]); I = sorted(v for v, a in t.items() if a != 0); nI.append(len(I)); ngoai += not set(s) <= set(I); van.append(hashlib.sha1(repr((sorted(s), I)).encode()).digest()[:8])          # khung đầu mà mô hình thấy là bước 1; I gồm trạng thái nhiễm và đã khỏi
        kiem(r, opt["sir"], np.array([len(s) for s in y]), nI, ngoai, van)
for so in sorted(glob.glob(os.path.join(opt["lfr"], "SO_LAN_TRUYEN_LFR_*.jsonl"))) if "lfr" in opt else []:
    for r in filter(loc, Q.doc_so(so)):
        z = np.load(os.path.join(opt["lfr"], r["tep"])); I, S, k = z["nhiem"], z["nguon"], z["k"].astype(int); assert I.shape[1] == r["so_nut_nhiem"]
        kiem(r, opt["lfr"], k, np.array([len(set(a.tolist())) for a in I]), sum(not set(s[s >= 0].tolist()) <= set(a.tolist()) or (s >= 0).sum() != kk for s, a, kk in zip(S, I, k)), [hashlib.sha1(repr((sorted(s[s >= 0].tolist()), a.tolist())).encode()).digest()[:8] for s, a in zip(S, I)])
trung = {n: DEM[n] - len(GAP[n]) for n in GAP}
L = ["# Kiểm tính toàn vẹn dữ liệu xác nhận E1", "", "Sinh tự động bởi `kiem_toan_ven_E1.py`. Không chạy phương pháp nào trên dữ liệu này.", "", f"**Kết luận: {'đạt' if not LOI else 'CÓ LỖI'}** ({len(B)} tệp)." + ("" if not LOI else " " + "; ".join(LOI)), "", "Mẫu trùng hoàn toàn (cùng tập nguồn và cùng vùng nhiễm) giữa các tệp của một cấu hình: " + "; ".join(f"{n}: {v}/{DEM[n]}" for n, v in sorted(trung.items())) + ".", "",
     "| Tệp | Số mẫu | Ít nhất mỗi k | Nhiều nhất mỗi k | \\|I\\| nhỏ nhất | 25% | Trung vị | 75% | Lớn nhất | Mẫu có nguồn ngoài I |", "|" + "---|" * 10] + ["| " + " | ".join(map(str, b)) + " |" for b in B]
open(os.path.join(opt["ra"], "KIEM_TOAN_VEN.md"), "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n"); print("\n".join(L[4:7])); sys.exit(bool(LOI))
