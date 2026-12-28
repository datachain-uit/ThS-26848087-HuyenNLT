"""Mô phỏng lan truyền trên đồ thị LFR mới của E1: cơ chế SI (β = 0,3) hoặc IC (p = 0,2), dừng khi số nút nhiễm đúng bằng 5% số nút, phân tầng theo k. Giao thức: GIAO_THUC_SINH_DU_LIEU.md, Mục 3.
Chỉ mô phỏng và lưu tập nhiễm, tập nguồn. Không khớp bộ chấm điểm, không chạy phương pháp nào.
Chạy: python sinh_lan_truyen_LFR_E1.py --mu=0.1 --co_che=SI --tu=1 --den=30 --vai=the_gioi|thu --do_thi=<thư mục đồ thị> --ra=<thư mục> [--moi_k=..]"""
import os, sys, time
os.environ.setdefault("NO_VENV", "1")
import numpy as np, networkx as nx, scipy.sparse as sp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chung_E1 as Q  # noqa: E402

av, sys.argv = sys.argv, sys.argv[:1]                                  # hai mô-đun cũ đọc sys.argv khi nạp
sys.path += [os.path.join(Q.ROOT, "1_huong_cong_dong", "5_E0_ho_so_cong_dong_da_thang"), os.path.join(Q.ROOT, "2_huong_conformal_theo_so_nguon", "1_tap_du_doan_so_nguon", "PK2_lech_mo_hinh")]
import e0, pk2  # noqa: E402
sys.argv = av; opt = Q.tham_so(); mu, cc, vai, RA = opt["mu"], opt["co_che"], opt["vai"], opt["ra"]; GOC = {"the_gioi": Q.SEED_LFR, "thu": Q.SEED_LFR_THU}[vai]; NK = Q.MK_TG if vai == "the_gioi" else int(opt.get("moi_k", Q.MK_TG)); ban = None if vai == "thu" else Q.kiem_da_push()
sim = {"SI": e0.si_fixed, "IC": pk2.ic_fixed}[cc]; assert e0.BETA == 0.3 and pk2.P_IC == 0.2; os.makedirs(RA, exist_ok=True); so = os.path.join(RA, f"SO_LAN_TRUYEN_LFR_mu{mu}_{cc}.jsonl")
for w in range(int(opt["tu"]), int(opt["den"]) + 1):
    fd = os.path.join(opt["do_thi"], f"lfr_mu{float(mu)}_{vai}_{w:02d}_edges.txt"); G = nx.read_edgelist(fd, nodetype=int); n = G.number_of_nodes(); assert set(G) == set(range(n)); A = sp.csr_matrix(nx.to_scipy_sparse_array(G, nodelist=range(n), format="csr", dtype=float)); T = int(round(0.05 * n))
    for b in range(Q.SO_ME):
        ten = f"lfr_mu{mu}_{cc}_{vai}_{w:02d}_me{b + 1}.npz"
        if Q.da_xong(so, ten, RA):
            print("đã có", ten, flush=True); continue
        t0 = time.time(); khoa = [GOC, 0, 1, Q.MU.index(mu), Q.CC.index(cc), w, b]; r = np.random.default_rng(khoa); I, S, k_, thu = [], [], [], {}
        for k in range(1, Q.K + 1):
            co = lan = 0
            while co < NK:
                lan += 1; src = r.choice(n, k, replace=False); inf = sim(A, src, r, T)
                if inf is not None and len(inf) == T:
                    I.append(np.sort(inf)); S.append(np.concatenate([src, np.full(Q.K - k, -1)])); k_.append(k); co += 1
            thu[k] = lan
        f = os.path.join(RA, ten); np.savez_compressed(f, nhiem=np.array(I, np.int16), nguon=np.array(S, np.int16), k=np.array(k_, np.int8))
        Q.ghi_so(so, dict(tep=ten, khoi="LFR", vai=vai, mu=mu, co_che=cc, the_gioi=w, me=b + 1, khoa_seed=khoa, so_mau=len(I), moi_k=NK, so_nut_nhiem=T, so_luot_thu_moi_k=thu, do_thi=os.path.basename(fd), sha256_do_thi=Q.sha(fd), sha256=Q.sha(f), byte=os.path.getsize(f), giay=round(time.time() - t0, 1), commit=ban, numpy=np.__version__, networkx=nx.__version__))
