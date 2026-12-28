"""Sinh dữ liệu SIR cho E1 bằng bộ mô phỏng của Jian et al., có seed tái lập được và phân tầng theo k. Giao thức: GIAO_THUC_SINH_DU_LIEU.md, Mục 2.
Khác bản gốc (sim_entire_mix_random.py) hai điểm:
  1. ndlib gọi np.random.seed(None) mỗi lần tạo mô hình, nên bản gốc (seed 42) không tái lập được. Ở đây mỗi lượt lây nhận một seed riêng.
  2. Mỗi k có đúng số mẫu định trước. Bản gốc bốc k đều rồi loại các lượt ngắn hơn 17 bước, nên phân phối k bị lệch.
Giữ nguyên: đồ thị, cách bốc R0, γ, nguồn, điều kiện độ dài, và hành vi thật của bộ lọc "bùng phát" (bản gốc viết `sim.is_outbreak` thiếu dấu ngoặc nên không lọc).
Chạy: python sinh_du_lieu_E1.py --graph=highSchool --rz=1-15 --vai=huan_luyen|the_gioi|thu --tu=1 --den=30 --ra=<thư mục> [--moi_k=..] [--bo=..] [--goc=<thư mục SD-STGCN>]
Tập huấn luyện: --vai=huan_luyen --tu=0 --den=0. Tệp ra là pickle nén gzip; sổ ghi vào SO_DU_LIEU_SIR_{đồ thị}_R{dải}.jsonl."""
import os, sys, json, time, pickle, hashlib
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chung_E1 as Q  # noqa: E402

opt = Q.tham_so(); GOC, g, rz, vai, RA = os.path.abspath(opt.get("goc", Q.SD)), opt["graph"], opt["rz"], opt["vai"], opt["ra"]
NK, BO = {"huan_luyen": (Q.MK_HL, Q.BO_HL), "the_gioi": (Q.MK_TG, 0), "thu": (int(opt.get("moi_k", Q.MK_TG)), int(opt.get("bo", 0)))}[vai]
sys.path.insert(0, os.path.join(GOC, "dataset", g, "code"))
import networkx as nx  # noqa: E402
from scipy.sparse.linalg import eigs  # noqa: E402
import sim_utils as U  # noqa: E402

class SIR(U.MultiSIR):
    """Như MultiSIR của tác giả, nhưng nhận sẵn tập nguồn và seed cho ndlib."""

    def dat(self, src, seed):
        self.src = src; self.model = U.ep.SIRModel(self.g, seed=seed); c = U.mc.Configuration()
        c.add_model_parameter("beta", self.beta); c.add_model_parameter("gamma", self.gamma); c.add_model_initial_configuration("Infected", src); self.model.set_initial_status(c)

def sinh(G, n, lam, ID):
    khoa = [Q.SEED_GOC, Q.GR.index(g), Q.RZ.index(rz), Q.VAI.index(vai), ID]; r = np.random.default_rng(khoa); lo, hi = map(int, rz.split("-")); X, y, thu = [], [], {}
    for k in range(1, Q.K + 1):
        co = lan = 0
        while co < NK:
            lan += 1; R0, gamma = r.uniform(lo, hi), r.uniform(0.1, 0.4); src = r.choice(n, k, replace=False).tolist()
            s = SIR(n, G, R0 * gamma / lam, gamma, num_sources=k, min_outbreak_frac=0.02); s.dat(src, int(r.integers(2 ** 31 - 1))); s.run()
            if len(s.iterations) > Q.N_FRAME:
                X.append(s.iterations); y.append(src); co += 1
        thu[k] = lan
    o = r.permutation(len(X))[: len(X) - BO]; return khoa, thu, ([X[i] for i in o], [y[i] for i in o], [[1]] * len(o))

def main():
    ban = None if vai == "thu" else Q.kiem_da_push(); os.makedirs(RA, exist_ok=True); so = os.path.join(RA, f"SO_DU_LIEU_SIR_{g}_R{rz}.jsonl")
    G = nx.read_edgelist(os.path.join(GOC, "dataset", g, "data", "graph", g + ".edgelist"), nodetype=int); n = G.number_of_nodes(); assert n == Q.SO_NUT[g]
    A = nx.to_scipy_sparse_array(G, dtype=float); lam = eigs(A, k=1, which="LR", v0=np.ones(n))[0][0].real; v = lambda p: __import__("importlib.metadata").metadata.version(p)
    for ID in range(int(opt["tu"]), int(opt["den"]) + 1):
        ten = f"{g}_R{rz}_{vai}_{ID:02d}.pickle.gz"
        if Q.da_xong(so, ten, RA):
            print("đã có", ten, flush=True); continue
        t0 = time.time(); khoa, thu, du = sinh(G, n, lam, ID); tho = pickle.dumps(du, protocol=4); f = os.path.join(RA, ten); Q.nen(tho, f)
        Q.ghi_so(so, dict(tep=ten, khoi="SIR", vai=vai, the_gioi=ID, khoa_seed=khoa, so_mau=len(du[0]), moi_k=NK, bo_bot=BO, so_luot_thu_moi_k=thu, sha256_pickle=hashlib.sha256(tho).hexdigest(), sha256=Q.sha(f), byte=os.path.getsize(f), byte_pickle=len(tho), giay=round(time.time() - t0, 1), commit=ban, python=sys.version.split()[0], ndlib=v("ndlib"), numpy=np.__version__, networkx=nx.__version__))

if __name__ == "__main__":
    main()
