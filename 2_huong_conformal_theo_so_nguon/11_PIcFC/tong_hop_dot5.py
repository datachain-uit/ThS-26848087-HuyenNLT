"""Tổng hợp đợt 5 phần B theo quy tắc chọn khóa trong GIAO_THUC_DOT5_NGUONG.md. Chỉ đọc results/picfc6_*.json. Chạy: python tong_hop_dot5.py"""
import json, os, sys
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__)); rows = []
for g in ("highSchool", "sfhh", "bkFratB"):
    for cfg, x in json.load(open(os.path.join(HERE, "results", f"picfc6_{g}.json"), encoding="utf-8")).items():
        if cfg != "sha":
            rows += [dict(cfg=cfg, pw=pw, wk=y["worst_k"], r=y["ratio"], size=y["size"], khac=y["diem_khac_do_lam_tron"]) for pw, y in x["cells"].items()]
vn = lambda v: f"{v:.3f}".replace(".", ","); ci = lambda t: f"{vn(t[0])} [{vn(t[1])}; {vn(t[2])}]"; BL = ("Union", "NAPS_bestX", "P_bigX+", "MDCP_TL")
for q in rows:
    q["b"] = min(BL, key=lambda m: q["size"][m])
h3 = lambda q, m: q["r"][f"{m}/{q['b']}"][2] < 0.95
print("| Cấu hình | pow | Phủ k xấu nhất FC2 | bản cũ | FC2/bản cũ [CI95] | FC2/PIc [CI95] | FC2/QR [CI95] | FC2/Union | H3 FC2 | H3 bản cũ |\n|" + "---|" * 10)
for q in sorted(rows, key=lambda q: (q["pw"], q["cfg"])):
    r = q["r"]; d = lambda m: ("đạt" if h3(q, m) else "không") if q["pw"] == "0.3" else "–"
    print(f"| {q['cfg']} | {q['pw'].replace('.', ',')} | {vn(q['wk']['PIc_FC2'])} | {vn(q['wk']['PIc_FC'])} | {ci(r['PIc_FC2/PIc_FC'])} | {ci(r['PIc_FC2/PIc'])} | {ci(r['PIc_FC2/P_bigX+'])} | {vn(r['PIc_FC2/Union'][0])} | {d('PIc_FC2')} | {d('PIc_FC')} |")
n = len(rows); a = [q for q in rows if q["pw"] == "0.3"]; d2 = sum(q["wk"]["PIc_FC2"] >= 0.88 for q in rows); d3 = sum(q["r"]["PIc_FC2/PIc_FC"][2] < 1 for q in rows)
print(f"\nSố ô: {n}/18. Điều kiện 2 (phủ k xấu nhất ≥ 0,88): {d2}/{n}. Điều kiện 3 (cận trên FC2/bản cũ < 1,00): {d3}/{n}, cần ≥ 12/18.")
print(f"H2 (cận trên so với PIc < 1,00): FC2 {sum(q['r']['PIc_FC2/PIc'][2] < 1 for q in rows)}/{n}; bản cũ {sum(q['r']['PIc_FC/PIc'][2] < 1 for q in rows)}/{n}. H3 (pow 0,3, cận trên < 0,95): FC2 {sum(h3(q, 'PIc_FC2') for q in a)}/{len(a)}; bản cũ {sum(h3(q, 'PIc_FC') for q in a)}/{len(a)}.")
print(f"Baseline nhỏ nhất: {', '.join(sorted({q['b'] for q in rows})).replace('P_bigX+', 'QR')}. Số điểm có m(x) khác chỉ do làm tròn: {sum(q['khac'][0] for q in rows)}/{sum(q['khac'][1] for q in rows)}.")
for pw in ("0.3", "0.5"):
    for k, t in (("PIc_FC2/PIc", "PIc"), ("PIc_FC2/P_bigX+", "QR"), ("PIc_FC2/Union", "Union"), ("PIc_FC2/MDCP_TL", "MDCP tích lũy"), ("PIc_FC2/O", "O")):
        v = [q["r"][k][0] for q in rows if q["pw"] == pw]; print(f"- pow {pw.replace('.', ',')}: FC2/{t} từ {vn(min(v))} đến {vn(max(v))}.")
