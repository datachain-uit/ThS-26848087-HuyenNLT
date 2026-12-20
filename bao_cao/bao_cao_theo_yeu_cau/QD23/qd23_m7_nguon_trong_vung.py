"""QĐ23 mục 7.6 — kiểm tra giả định 'nguồn ⊂ vùng đếm' (QĐ29).
(a) dữ liệu tác giả (SIR, 3 đồ thị × 3 dải R0): nguồn thật có nằm trong các nút quan sát nhiễm không;
(b) SI/IC/SIR mô phỏng (bộ sinh của J-K11..J-K19) trên LFR μ 0,1 / 0,3, vùng nhiễm 50 và 200;
(c) J-K18 (che q nút nhiễm): tỉ lệ mẫu có nguồn bị che, và tỉ lệ mẫu không thể phủ trong vùng quan sát (số nguồn còn thấy < qneed(k)).
(b), (c) dùng seed riêng (không phải đúng mẫu của từng thí nghiệm); bộ sinh và hàm che là của chính các script đó.
Chạy (từ thư mục này): python qd23_m7_nguon_trong_vung.py   → ket_qua/m7_nguon_trong_vung.txt"""
import os, sys, pickle, time
os.environ.setdefault("NO_VENV", "1")
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
H2 = os.path.join(ROOT, "2_huong_conformal_theo_so_nguon")
sys.path.insert(0, os.path.join(H2, "6_do_ben", "JK17_18_lech_mo_hinh_thieu_nut"))
import numpy as np
import jk17  # kéo theo jk11, jk, e0, pk2, jk8 (bộ sinh, hàm che, qneed)
from jk17 import qneed
import jk11
os.chdir(HERE)
OUT = os.path.join(HERE, "ket_qua", "m7_nguon_trong_vung.txt"); L = []
def say(s): print(s, flush=True); L.append(s)

say("== (a) Dữ liệu tác giả: nguồn ⊂ nút nhiễm quan sát (inputs ≠ 0)")
CN = os.path.join(H2, "0_tai_lap_Jian2026", "cnsd", "SD-STGCN", "output", "test_res")
for g in ("highSchool", "sfhh", "bkFratB"):
    for rz in ("1-15", "11-25", "21-35"):
        p = os.path.join(CN, g, f"SIR_nsrc1-15_Rzero{rz}_gamma0.1-0.4_ls8000_nf16", "res.pickle")
        if not os.path.exists(p):
            say(f"{g} R0 {rz}: không có tệp"); continue
        d = pickle.load(open(p, "rb")); tot = bad = 0; vals = set()
        for b in range(len(d["inputs"])):
            for j in range(len(d["inputs"][b])):
                inp = np.asarray(d["inputs"][b][j]); gt = np.asarray(d["ground_truth"][b][j])
                vals.update(np.unique(inp).tolist()[:5]); tot += 1
                bad += int(not np.all(inp[np.nonzero(gt)[0]] != 0))
        say(f"{g} R0 {rz}: {tot} mẫu, {bad} mẫu có nguồn ngoài vùng quan sát; giá trị inputs gặp: {sorted(vals)[:6]}")

say("\n== (b) Mô phỏng SI/IC/SIR (hàm sinh của J-K11, dùng lại ở J-K13/14/17/19): nguồn ⊂ vùng nhiễm")
NB = 400
for g in ("lfr10k_mu0.1_0", "lfr10k_mu0.3_0"):
    n, A = jk11.load(g)
    for t in (50, 200):
        for m, f in jk11.MODELS.items():
            rng = np.random.default_rng(7700 + t); tot = bad = tries = 0; t0 = time.time()
            while tot < NB and tries < 200000 and time.time() - t0 < 240:
                tries += 1; k = int(rng.integers(1, 16)); src = rng.choice(n, k, replace=False)
                inf = f(A, src, rng, t)
                if inf is None or len(inf) != t:
                    continue
                tot += 1; bad += int(not np.isin(src, np.asarray(inf)).all())
            say(f"{g} {m} I={t}: {tot} mẫu chấp nhận (sau {tries} lần thử), {bad} mẫu có nguồn ngoài vùng nhiễm")

say("\n== (c) J-K18: che q nút nhiễm (hàm mask của jk17), vùng nhiễm 50")
for g in ("lfr10k_mu0.1_0", "cora_ml"):
    try:
        n, A = jk17.load(g)
    except Exception as e:
        say(f"{g}: không tải được ({e})"); continue
    for m in ("SI", "IC", "SIR"):
        try:
            S = jk17.simulate(A, n, m, np.random.default_rng(8800), 50, 1500)
        except jk17.TooHard as e:
            say(f"{g} {m}: bộ sinh bỏ ({e})"); continue
        for q in (0.05, 0.15):
            M = jk17.mask(S, q, np.random.default_rng(8801))
            miss = np.array([not np.isin(src, inf).all() for inf, src in M])
            imp = np.array([np.isin(src, inf).sum() < qneed(len(src)) for inf, src in M])
            say(f"{g} {m} q={q}: {miss.mean():.1%} mẫu có ≥ 1 nguồn bị che; {imp.mean():.1%} mẫu không thể phủ trong vùng quan sát (pow 0,3)")
say("\nHệ quả: ở (c), độ sâu của nguồn bị che = n (jk8.depth) nên mẫu chỉ được tính là phủ khi tập dự đoán là 'cả đồ thị'; "
    "khi đó kích thước đúng là n, không phải |I quan sát|. Cách đếm min(m, |I|) KHÔNG áp dụng được cho J-K18.")
open(OUT, "w", encoding="utf-8").write("\n".join(L) + "\n")
