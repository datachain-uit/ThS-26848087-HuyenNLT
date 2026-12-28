"""Sinh đồ thị LFR cho khối LFR của E1: mỗi thế giới một đồ thị mới, cùng tham số với đồ thị dev (config.py của 3_D1_D2_uoc_luong_so_nguon). Giao thức: GIAO_THUC_SINH_DU_LIEU.md, Mục 3.
Chạy: python sinh_do_thi_LFR_E1.py --mu=0.1 --tu=1 --den=30 --vai=the_gioi|thu --ra=<thư mục>"""
import os, sys, hashlib
import numpy as np, networkx as nx
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chung_E1 as Q  # noqa: E402

D1 = os.path.join(Q.ROOT, "1_huong_cong_dong", "3_D1_D2_uoc_luong_so_nguon"); sys.path.insert(0, D1)
import h0lib  # noqa: E402
opt = Q.tham_so(); vai, RA = opt["vai"], opt["ra"]; assert opt["mu"] in Q.MU; mu = float(opt["mu"]); GOC = {"the_gioi": Q.SEED_LFR, "thu": Q.SEED_LFR_THU}[vai]; ban = None if vai == "thu" else Q.kiem_da_push()
os.makedirs(RA, exist_ok=True); so = os.path.join(RA, f"SO_DO_THI_LFR_mu{mu}.jsonl"); canh = lambda G: sorted(tuple(sorted(map(int, e))) for e in G.edges())
E_dev = sorted(tuple(sorted(map(int, l.split()[:2]))) for l in open(os.path.join(D1, "data", f"lfr_mu{mu}_0_edges.txt"), encoding="utf-8") if l.strip())
for w in range(int(opt["tu"]), int(opt["den"]) + 1):
    ten = f"lfr_mu{mu}_{vai}_{w:02d}_edges.txt"
    if Q.da_xong(so, ten, RA):
        print("đã có", ten, flush=True); continue
    G, t, tt = h0lib.make_lfr(mu, w, GOC); E = canh(G); assert E != E_dev, "trùng đồ thị dev"; assert nx.is_connected(G)
    s = "\n".join(f"{a} {b}" for a, b in E) + "\n"; f = os.path.join(RA, ten); open(f, "w", encoding="utf-8", newline="\n").write(s); np.save(f.replace("_edges.txt", "_cong_dong.npy"), t)
    lien = np.mean([t[a] != t[b] for a, b in E]); bac = np.array([d for _, d in G.degree()])
    Q.ghi_so(so, dict(tep=ten, khoi="LFR", vai=vai, mu=mu, the_gioi=w, seed=int(tt["seed"]), lan_thu=tt["attempt"], n=G.number_of_nodes(), m=len(E), so_cong_dong=int(t.max()) + 1, ti_le_canh_lien_cong_dong=round(float(lien), 4), bac_tb=round(float(bac.mean()), 2), bac_max=int(bac.max()), sha256=Q.sha(f), sha256_cong_dong=Q.sha(f.replace("_edges.txt", "_cong_dong.npy")), commit=ban, networkx=nx.__version__, numpy=np.__version__))
