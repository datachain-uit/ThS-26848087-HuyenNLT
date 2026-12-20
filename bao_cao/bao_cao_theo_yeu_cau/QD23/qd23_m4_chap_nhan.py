"""QĐ23 Mục 4: đo hệ quả của lấy mẫu loại bỏ trong simulate (giống jk11.py dòng 53–61).
Ghi lại, theo từng k: số lần thử, số lần được chấp nhận, tỉ lệ chấp nhận; và bậc trung bình của nút nguồn
được chấp nhận so với bậc trung bình toàn đồ thị.
Chạy: python qd23_m4_chap_nhan.py --graph lfr10k_mu0.1_0 --model IC --target 200 --accept 800
"""
import argparse, os, sys, time
import numpy as np, networkx as nx, scipy.sparse as sp

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))  # 20/12: thư mục chuyển vào bao_cao/bao_cao_theo_yeu_cau/QD23
sys.path.append(os.path.join(ROOT, "1_huong_cong_dong/5_E0_ho_so_cong_dong_da_thang"))
sys.path.append(os.path.join(ROOT, "2_huong_conformal_theo_so_nguon/1_tap_du_doan_so_nguon/PK2_lech_mo_hinh"))
import e0, pk2
DATA = os.path.join(ROOT, "1_huong_cong_dong/4_P6F_hieu_chinh_ti_le_nhiem/data")
MODELS = {"SI": e0.si_fixed, "IC": pk2.ic_fixed, "SIR": pk2.sir_fixed}

ap = argparse.ArgumentParser()
ap.add_argument("--graph", default="lfr10k_mu0.1_0")
ap.add_argument("--model", default="IC")
ap.add_argument("--target", type=int, default=200)
ap.add_argument("--accept", type=int, default=800)     # số mẫu chấp nhận cần thu
ap.add_argument("--max_try", type=int, default=200000)
ap.add_argument("--seed", type=int, default=20261212)
A_ = ap.parse_args()

G = nx.read_edgelist(os.path.join(DATA, f"{A_.graph}_edges.txt"), nodetype=int)
n = G.number_of_nodes(); G.add_nodes_from(range(n))
A = sp.csr_matrix(nx.to_scipy_sparse_array(G, nodelist=range(n), format="csr", dtype=float))
deg = np.asarray(A.sum(1)).ravel()
rng = np.random.default_rng(A_.seed)
tries = np.zeros(16, int); acc = np.zeros(16, int); src_deg = []
t0 = time.time(); total = 0
while acc.sum() < A_.accept and total < A_.max_try:
    k = int(rng.integers(1, 16)); src = rng.choice(n, k, replace=False)
    tries[k] += 1; total += 1
    inf = MODELS[A_.model](A, src, rng, A_.target)
    if inf is None or len(inf) != A_.target:
        continue
    acc[k] += 1; src_deg.extend(deg[src].tolist())
print(f"# {A_.graph} | {A_.model} | target {A_.target} | n = {n} | {total} lần thử | {acc.sum()} chấp nhận | {time.time()-t0:.0f} s")
print("| k | lần thử | chấp nhận | tỉ lệ chấp nhận | tỉ trọng k sau loại bỏ |")
print("|---|---|---|---|---|")
for k in range(1, 16):
    r = acc[k] / tries[k] if tries[k] else float("nan")
    print(f"| {k} | {tries[k]} | {acc[k]} | {r:.3f} | {acc[k]/max(acc.sum(),1):.3f} |")
print(f"\nBậc trung bình toàn đồ thị: {deg.mean():.2f} | bậc trung bình nút nguồn được chấp nhận: {np.mean(src_deg) if src_deg else float('nan'):.2f}")
