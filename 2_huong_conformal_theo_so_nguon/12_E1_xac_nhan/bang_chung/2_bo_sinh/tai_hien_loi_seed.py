"""Tái hiện hai lỗi của bộ sinh gốc sim_entire_mix_random.py (Jian et al., commit e861d51) và kiểm bản đã sửa.
  A. Chạy bản gốc hai lần cùng lệnh: np.random.seed(42) không giữ được, vì ndlib gọi np.random.seed(None) khi tạo mô hình lây.
  B. `if sim.is_outbreak and ...` thiếu dấu ngoặc nên điều kiện "bùng phát" luôn đúng.
  C. Chạy sinh_du_lieu_E1.py (đã sửa seed, giữ hành vi của B) hai lần: phải ra cùng SHA-256.
Không dùng dữ liệu E1: phần C chạy ở vai thử. Chạy: python tai_hien_loi_seed.py [--so=60]"""
import os, sys, json, pickle, shutil, hashlib, tempfile, inspect, subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); E1 = os.path.join(HERE, "..", ".."); sys.path.insert(0, E1)
import chung_E1 as Q  # noqa: E402
opt = Q.tham_so(); SO = opt.get("so", "60"); g = "bkFratB"; bam = lambda f: hashlib.sha256(open(f, "rb").read()).hexdigest(); L = []


def noi(s=""):
    print(s, flush=True); L.append(s)


def ban_goc(thu_muc):
    """Chạy nguyên bản script của tác giả trong một thư mục tạm, trả về (SHA-256, dữ liệu)."""
    for d in ("code", "data/graph"):
        shutil.copytree(os.path.join(Q.SD, "dataset", g, d), os.path.join(thu_muc, d), dirs_exist_ok=True)
    subprocess.run([sys.executable, "sim_entire_mix_random.py", "--graph_type", g, "--len_seq", SO], cwd=os.path.join(thu_muc, "code"), check=True, capture_output=True, env={k: v for k, v in os.environ.items() if k != "PYTHONSAFEPATH"}); d = os.path.join(thu_muc, "data", "SIR"); f = os.path.join(d, os.listdir(d)[0]); return bam(f), pickle.load(open(f, "rb"))


with tempfile.TemporaryDirectory() as t1, tempfile.TemporaryDirectory() as t2, tempfile.TemporaryDirectory() as t3:
    import ndlib, ndlib.models.DiffusionModel as DM
    noi(f"Môi trường: Python {sys.version.split()[0]}, NumPy {np.__version__}, ndlib {__import__('importlib.metadata').metadata.version('ndlib')}"); noi()
    noi(f"A. Bản gốc, hai lần cùng lệnh, np.random.seed(42), {SO} mẫu, đồ thị {g}"); (a, da), (b, db) = ban_goc(t1), ban_goc(t2)
    noi(f"   lần 1: SHA-256 {a[:16]}   lần 2: SHA-256 {b[:16]}   {'TRÙNG' if a == b else 'KHÁC NHAU'}"); cung = [sorted(x) == sorted(y) for x, y in zip(da[1], db[1])]
    noi(f"   mẫu có cùng tập nguồn ở hai lần chạy: {sum(cung)}/{len(cung)}; vị trí: {[i for i, c in enumerate(cung) if c]}"); src = inspect.getsource(DM.DiffusionModel.__init__).split("\n"); noi("   dòng gây lỗi trong ndlib, DiffusionModel.__init__: " + "; ".join(s.strip() for s in src if "random.seed" in s)); noi()
    s = open(os.path.join(Q.SD, "dataset", g, "code", "sim_entire_mix_random.py"), encoding="utf-8").read().split("\n"); i = next(i for i, x in enumerate(s) if "is_outbreak and" in x)
    noi(f"B. Bộ lọc bùng phát, dòng {i + 1} của sim_entire_mix_random.py: {s[i].strip()}"); sys.path.insert(0, os.path.join(Q.SD, "dataset", g, "code")); import sim_utils as U
    m = U.MultiSIR(58, None, 0.1, 0.1); noi(f"   m.is_outbreak là phương thức, bool = {bool(m.is_outbreak)}; m.is_outbreak() trên lượt lây rỗng = {m.is_outbreak()}. Điều kiện luôn đúng, bộ lọc không có tác dụng."); noi()
    noi("C. Bản đã sửa sinh_du_lieu_E1.py, hai lần cùng lệnh, vai thử"); h = []
    for j in (1, 2):
        ra = os.path.join(t3, str(j)); subprocess.run([sys.executable, os.path.join(E1, "sinh_du_lieu_E1.py"), f"--graph={g}", "--rz=1-15", "--vai=thu", "--tu=3", "--den=3", "--moi_k=4", f"--ra={ra}"], check=True, capture_output=True); h.append(Q.doc_so(os.path.join(ra, f"SO_DU_LIEU_SIR_{g}_R1-15.jsonl"))[0]["sha256"])
    noi(f"   lần 1: SHA-256 {h[0][:16]}   lần 2: SHA-256 {h[1][:16]}   {'TRÙNG' if h[0] == h[1] else 'KHÁC NHAU'}")
open(os.path.join(HERE, "KET_QUA_TAI_HIEN_LOI_SEED.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n")
