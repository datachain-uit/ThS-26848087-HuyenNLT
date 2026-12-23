"""Tổng hợp đợt 6 theo cách đọc khóa trong GIAO_THUC_DOT6_CO_HIEU_CHINH.md. Chỉ đọc results/picfc7_*.json. Chạy: python tong_hop_dot6.py"""
import json, os, sys
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__)); rows = []
for g in ("highSchool", "sfhh", "bkFratB"):
    for cfg, x in json.load(open(os.path.join(HERE, "results", f"picfc7_{g}.json"), encoding="utf-8")).items():
        if cfg != "sha":
            rows += [(cfg, pw, y) for pw, y in x["cells"].items()]
vn = lambda v: f"{v:.3f}".replace(".", ",").replace("-", "−"); NK = ("20", "40", "80", "0")
print("| Cấu hình | pow | FC2/PIc n_k = 20 | 40 | 80 | toàn bộ (≈ 160) | Δ = tỉ số(20) − tỉ số(toàn bộ) [CI95] | Ủng hộ | FC2/QR n_k = 20 | toàn bộ | Phủ k xấu nhất FC2, n_k = 20 | toàn bộ |\n|" + "---|" * 12)
sp = nguoc = 0
for cfg, pw, y in sorted(rows, key=lambda q: (q[1], q[0])):
    r = y["ratio"]; d = y["hieu_ti_so_voi_toan_bo"]["20"]; sp += d[2] < 0; nguoc += d[1] > 0
    print(f"| {cfg} | {pw.replace('.', ',')} | " + " | ".join(vn(r[f"PIc_FC2/PIc@{n}"][0]) for n in NK) + f" | {vn(d[0])} [{vn(d[1])}; {vn(d[2])}] | {'có' if d[2] < 0 else 'ngược' if d[1] > 0 else 'không rõ'} | {vn(r['PIc_FC2/P_bigX+@20'][0])} | {vn(r['PIc_FC2/P_bigX+@0'][0])} | {vn(y['worst_k']['PIc_FC2@20'])} | {vn(y['worst_k']['PIc_FC2@0'])} |")
n = len(rows); kl = '"lợi ích tập trung ở chế độ ít mẫu hiệu chỉnh"' if sp >= 12 else '"một phần"' if sp >= 6 else '"không"'
print(f"\nSố ô: {n}/18. Ủng hộ (cận trên CI95 của Δ < 0): {sp}. Ngược (cận dưới > 0): {nguoc}. " + (f"Kết luận theo cách đọc đã khóa: {kl}." if n == 18 else f"Chưa đủ ô. Nhiều nhất có thể đạt {sp + 18 - n}/18."))
print(f"So với PIc, PIc-FC2 có cận trên CI95 < 1 ở {sum(y['ratio'][f'PIc_FC2/PIc@{m}'][2] < 1 for *_, y in rows for m in NK)}/{4 * n} cặp (ô, n_k).")
