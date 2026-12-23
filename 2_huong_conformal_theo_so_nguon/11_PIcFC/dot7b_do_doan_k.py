"""Đợt 7B: độ dễ đoán k trên 9 cấu hình dev và tỉ số PIc-FC2/PIc của đợt 5. Giao thức: GIAO_THUC_DOT7_MO_PHONG.md, phần 7B.
Chạy sau đợt 5: python dot7b_do_doan_k.py [--graph=...]; tổng hợp: python dot7b_do_doan_k.py --bao-cao"""
import os, sys, json
import numpy as np
from scipy.stats import spearmanr

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); RES = os.path.join(HERE, "results")
GR = [a.split("=")[1] for a in sys.argv if a.startswith("--graph=")] or ["highSchool", "sfhh", "bkFratB"]


def do(g):
    import picfc6 as P6
    out = {}
    for rz in P6.RZS:
        c = P6.PC.prep(g, rz); P = P6.PC.probs(c["rf"], c["Xf"])[c["pool"]]; k = c["K"][c["pool"]].astype(int); X = P6.PC.probs(c["rf"], c["Xf"])[c["xi"]]; w = (0.9 * P + 0.01) / (0.9 * X + 0.01).mean(0); w = w / w.sum(1, keepdims=True)      # trọng số w_k(x) mà PIc và PIc-FC2 dùng, chuẩn hóa tổng bằng 1
        out[f"{g}_R{rz}"] = dict(nhom_hd=float(np.exp(-(w * np.log(w)).sum(1)).mean()), dung_top1=float((P.argmax(1) + 1 == k).mean()), sai_so_k=float(np.abs(P @ np.arange(1, P.shape[1] + 1) - k).mean()), n=len(k))
        print(g, rz, out[f"{g}_R{rz}"], flush=True)
    json.dump(out, open(os.path.join(RES, f"dot7b_{g}.json"), "w"))


def bao_cao():
    M, S = {}, {}
    for g in GR:
        M.update(json.load(open(os.path.join(RES, f"dot7b_{g}.json")))); S.update({k: v for k, v in json.load(open(os.path.join(RES, f"picfc6_{g}.json"))).items() if k != "sha"})
    vn = lambda v, n=3: f"{v:.{n}f}".replace(".", ","); r = lambda c, p: S[c]["cells"][p]["ratio"]["PIc_FC2/PIc"][0]; C = sorted(M, key=lambda c: M[c]["nhom_hd"])
    L = ["# Kết quả đợt 7B: độ dễ đoán k và lợi ích trên dữ liệu dev", "", "| Cấu hình | Nhóm hiệu dụng (tối đa 15) | Đoán đúng k | Sai số tuyệt đối của k̂ | FC2/PIc pow 0,3 | FC2/PIc pow 0,5 |", "|---|---|---|---|---|---|"]
    L += [f"| {c} | {vn(M[c]['nhom_hd'], 2)} | {vn(M[c]['dung_top1'])} | {vn(M[c]['sai_so_k'], 2)} | {vn(r(c, '0.3'))} | {vn(r(c, '0.5'))} |" for c in C]; L += [""]
    for p in ("0.3", "0.5"):
        q = spearmanr([M[c]["nhom_hd"] for c in C], [r(c, p) for c in C])[0]; L.append(f"- pow {p.replace('.', ',')}: Spearman(nhóm hiệu dụng, FC2/PIc) = {vn(q, 2)} trên {len(C)} cấu hình. Dự đoán đã khóa: dương → {'khớp hướng' if q > 0 else 'ngược hướng'}.")
    open(os.path.join(HERE, "KET_QUA_DOT7B.md"), "w", encoding="utf-8").write("\n".join(L) + "\n"); print("\n".join(L))


if __name__ == "__main__":
    bao_cao() if "--bao-cao" in sys.argv else [do(g) for g in GR]
