"""Tổng hợp đợt 4 theo cách đọc khóa trong GIAO_THUC_DOT4_MDCP_TICH_LUY.md. Chỉ đọc results/picfc5_*.json, không chạy lại thí nghiệm.
Chạy: python tong_hop_dot4.py"""
import glob, json, os, sys
sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__)); rows = []
for f in sorted(glob.glob(os.path.join(HERE, "results", "picfc5_*_R1-15_11-25_21-35.json"))):
    for cfg, x in json.load(open(f, encoding="utf-8")).items():
        if cfg != "sha":
            rows += [dict(cfg=cfg, pw=pw, wk=y["worst_k"], r=y["ratio"], size=y["size"]) for pw, y in x["cells"].items()]
vn = lambda v: f"{v:.3f}".replace(".", ","); ci = lambda t: f"{vn(t[0])} [{vn(t[1])}; {vn(t[2])}]"
BL = ("Union", "NAPS_bestX", "P_bigX+", "MDCP_TL")
for q in rows:
    q["b"] = min(BL, key=lambda m: q["size"][m]); q["h2"] = q["r"]["PIc_FC/PIc"][2] < 1.0; q["h3"] = q["r"]["PIc_FC/" + q["b"]][2] < 0.95; q["hl"] = q["wk"]["PIc_FC"] >= 0.88
print("| Cấu hình | pow | Phủ k xấu nhất PIc-FC | MDCP_TL | PIc-FC/PIc [CI95] | PIc-FC/QR [CI95] | PIc-FC/Union | PIc-FC/MDCP_TL | Baseline nhỏ nhất | H2 | H3 |\n|" + "---|" * 11)
for q in sorted(rows, key=lambda q: (q["pw"], q["cfg"])):
    r = q["r"]; print(f"| {q['cfg']} | {q['pw'].replace('.', ',')} | {vn(q['wk']['PIc_FC'])} | {vn(q['wk']['MDCP_TL'])} | {ci(r['PIc_FC/PIc'])} | {ci(r['PIc_FC/P_bigX+'])} | {vn(r['PIc_FC/Union'][0])} | {vn(r['PIc_FC/MDCP_TL'][0])} | {q['b'].replace('P_bigX+', 'QR')} | {'đạt' if q['h2'] else 'không'} | {('đạt' if q['h3'] else 'không') if q['pw'] == '0.3' else '–'} |")
n = len(rows); a = [q for q in rows if q["pw"] == "0.3"]; h3 = sum(q["h3"] for q in a)
print(f"\nSố ô: {n}/18. PIc-FC hợp lệ (≥ 0,88): {sum(q['hl'] for q in rows)}/{n}. H2: {sum(q['h2'] for q in rows)}/{n}. H3 (pow 0,3): {h3}/{len(a)}. MDCP_TL có phủ k xấu nhất < 0,88: {sum(q['wk']['MDCP_TL'] < 0.88 for q in rows)}/{n}.")
if n == 18:
    print("Cách đọc đã khóa cho H3:", "giữ H3 như đề xuất." if h3 >= 8 else "sát ngưỡng, nêu rủi ro trong v2." if h3 >= 6 else "báo cô trong v2 rằng H3 nhiều khả năng trượt ở E1.")
for pw in ("0.3", "0.5"):
    g = [q for q in rows if q["pw"] == pw]
    for k, t in (("PIc_FC/PIc", "PIc"), ("PIc_FC/P_bigX+", "QR"), ("PIc_FC/Union", "Union"), ("PIc_FC/MDCP_TL", "MDCP_TL")):
        v = [q["r"][k][0] for q in g]; print(f"pow {pw.replace('.', ',')}: PIc-FC/{t} từ {vn(min(v))} đến {vn(max(v))} ({len(v)} ô).")
