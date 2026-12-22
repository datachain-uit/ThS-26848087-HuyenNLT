"""Tổng hợp đợt 3 theo tiêu chí khóa trong GIAO_THUC_DOT3_BASELINE.md. Chỉ đọc results/picfc4_*.json, không chạy lại thí nghiệm."""
import glob, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
rows = []
for f in sorted(glob.glob(os.path.join(HERE, "results", "picfc4_*_R1-15_11-25_21-35.json"))):
    for cfg, x in json.load(open(f, encoding="utf-8")).items():
        if cfg == "sha":
            continue
        for pw, y in x["cells"].items():
            w, r = y["worst_k"], y["ratio"]
            hop_le = w["PIc_FC"] >= 0.88
            kd, dg = r["PIc_FC/Kandinsky"], r["PIc_FC/Ding"]
            rows.append(dict(cfg=cfg, pw=pw, fc=w["PIc_FC"], wk=w["Kandinsky"], wd=w["Ding"], kd=kd, dg=dg, pic=r["PIc_FC/PIc"], qr=r["PIc_FC/P_bigX+"],
                             a=hop_le, b=kd[2] < 0.90, c=dg[2] < 0.90, dat=hop_le and kd[2] < 0.90 and dg[2] < 0.90, luu=y["pass_dot3"]))
assert len(rows) == 18 and all(q["dat"] == q["luu"] for q in rows)
vn = lambda v: f"{v:.3f}".replace(".", ",")
ci = lambda t: f"{vn(t[0])} [{vn(t[1])}; {vn(t[2])}]"
print("| Cấu hình | pow | Phủ k xấu nhất PIc-FC | Kandinsky | Ding | PIc-FC/Kandinsky [CI95] | PIc-FC/Ding [CI95] | PIc-FC/PIc | PIc-FC/QR | Đạt |")
print("|---|---|---|---|---|---|---|---|---|---|")
for q in rows:
    print(f"| {q['cfg']} | {q['pw'].replace('.', ',')} | {vn(q['fc'])} | {vn(q['wk'])} | {vn(q['wd'])} | {ci(q['kd'])} | {ci(q['dg'])} | {vn(q['pic'][0])} | {vn(q['qr'][0])} | {'đạt' if q['dat'] else 'không'} |")
s = lambda k: sum(q[k] for q in rows)
n = s("dat")
print(f"\nPIc-FC hợp lệ: {s('a')}/18; cận trên so với Kandinsky < 0,90: {s('b')}/18; cận trên so với Ding < 0,90: {s('c')}/18; Ding hợp lệ theo k (≥ 0,88): {sum(q['wd'] >= 0.88 for q in rows)}/18.")
print(f"Đạt đủ tiêu chí: {n}/18 → kết luận \"{'giữ lợi thế' if n >= 6 else 'một phần' if n >= 3 else 'không'}\".")
