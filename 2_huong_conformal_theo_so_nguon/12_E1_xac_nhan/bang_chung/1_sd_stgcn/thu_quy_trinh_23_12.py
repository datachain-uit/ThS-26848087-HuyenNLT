"""NHÁP, chạy thử quy trình E1 trên một cấu hình với seed THỬ (vai = thu): sinh dữ liệu → huấn luyện SD-STGCN → chấm điểm một thế giới → kiểm định dạng. Đo thời gian và RAM. Không chạy phương pháp conformal nào, không dùng làm kết quả.
Chạy: python thu_quy_trinh_E1.py --graph=bkFratB --rz=1-15 --ra=<thư mục>"""
import os, sys, json, time, pickle, shutil, subprocess, resource, re

HERE = os.path.dirname(os.path.abspath(__file__))
opt = {a[2:].split("=", 1)[0]: a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--") and "=" in a}; g, rz, RA = opt["graph"], opt["rz"], os.path.abspath(opt["ra"])
GOC = os.path.abspath(opt.get("goc", os.path.join(HERE, "..", "..", "2_huong_conformal_theo_so_nguon", "0_tai_lap_Jian2026", "cnsd", "SD-STGCN"))); LG = opt.get("luong", "2"); MK, BO, MKT = opt.get("moi_k", "1414"), opt.get("bo", "10"), opt.get("moi_k_tg", "534")
N = {"highSchool": 774, "sfhh": 403, "bkFratB": 58}[g]          # tham số theo batch_process.sh của tác giả
KSKT = {("highSchool", "1-15"): (5, 4, 10, 2), ("highSchool", "11-25"): (5, 2, 10, 1), ("highSchool", "21-35"): (5, 2, 10, 1), ("bkFratB", "1-15"): (6, 3, 15, 2), ("bkFratB", "11-25"): (5, 3, 15, 1), ("bkFratB", "21-35"): (5, 4, 15, 1), ("sfhh", "1-15"): (4, 3, 15, 2), ("sfhh", "11-25"): (5, 3, 15, 1), ("sfhh", "21-35"): (6, 4, 15, 1)}[(g, rz)]
ep = int(opt.get("epoch", KSKT[2])); MA = os.path.join(RA, "ma"); LOG = os.path.join(RA, f"log_{g}_R{rz}.txt"); os.makedirs(RA, exist_ok=True); KQ = {"graph": g, "rz": rz, "epoch": ep}
env = dict(os.environ, OMP_NUM_THREADS=LG, OPENBLAS_NUM_THREADS="1", TF_NUM_INTRAOP_THREADS=LG, TF_NUM_INTEROP_THREADS="1", TF_CPP_MIN_LOG_LEVEL="2", PYTHONDONTWRITEBYTECODE="1", PYTHONUNBUFFERED="1")
HD = os.path.join(HERE, "..", "hang_doi_dem_23_12.txt")


def ban():
    """Hàng đợi đợt 7, 8 đã chạy thì nhường máy (RAM chỉ đủ 2 việc nặng)."""
    s = open(HD, encoding="utf-8").read() if os.path.exists(HD) else ""; return "bắt đầu chạy" in s.split("hàng đợi mới")[-1]


def chay(ten, lenh, cwd):
    t = time.time(); print(time.strftime("%H:%M:%S"), ten, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(f"\n===== {ten}\n"); f.flush(); p = subprocess.Popen([sys.executable, *lenh], cwd=cwd, env=env, stdout=f, stderr=subprocess.STDOUT)
        while p.poll() is None:
            time.sleep(5)
            if ban():
                p.terminate(); p.wait(); KQ["dung"] = f"nhường máy cho hàng đợi khi đang {ten}"; ghi(); sys.exit("nhường máy")
    KQ[ten] = {"giay": round(time.time() - t, 1), "ma": p.returncode, "ram_dinh_GB": round(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 2 ** 20, 2)}; ghi(); print("  ", KQ[ten], flush=True)
    if p.returncode:
        print(open(LOG, encoding="utf-8", errors="replace").read()[-2500:]); sys.exit(1)


def ghi():
    json.dump(KQ, open(os.path.join(RA, f"KQ_{g}_R{rz}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


for d in ("data_loader", "models", "utils"):
    shutil.copytree(os.path.join(GOC, d), os.path.join(MA, d), ignore=shutil.ignore_patterns("__pycache__"), dirs_exist_ok=True)
s = open(os.path.join(GOC, "data_loader", "data_utils.py"), encoding="utf-8").read(); assert s.count("np.array(data[0])[") == 3; open(os.path.join(MA, "data_loader", "data_utils.py"), "w", encoding="utf-8").write(s.replace("np.array(data[0])[", "np.array(data[0], dtype=object)["))
s = open(os.path.join(GOC, "main_SIR_T.py"), encoding="utf-8").read(); a = "tf.compat.v1.disable_eager_execution() # disable eager execution"; assert s.count(a) == 1
s = s.replace(a, a + "\ntf.compat.v1.set_random_seed(50000)\nimport random as _r, numpy as _np; _r.seed(50000); _np.random.seed(50000)"); open(os.path.join(MA, "main_SIR_T.py"), "w", encoding="utf-8").write(s)
open(os.path.join(MA, "cham_diem.py"), "w", encoding="utf-8").write('''import sys, tensorflow as tf
tf.compat.v1.disable_eager_execution()
from types import SimpleNamespace as A
from data_loader.data_utils import *
from models.tester import model_test_nodewise
seq, n, tai, luu, bat = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4], int(sys.argv[5]); os.makedirs(luu, exist_ok=True)
model_test_nodewise(data_gen(seq, n, 16, 0.0, 0.0), A(n_frame=16, n_node=n, n_channel=3, batch_size=64, start=bat, end=-1, random=0, prop_model="SIR"), load_path=tai, save_test_path=luu)
'''.replace("import sys, tensorflow", "import os, sys, tensorflow"))
SINH = os.path.join(HERE, "sinh_du_lieu_E1.py"); goc = f"--goc={os.path.abspath(GOC)}"; tep = lambda i: os.path.join(RA, f"{g}_R{rz}_thu_{i}.pickle"); mh = f"./output/models/{g}/thu_R{rz}/"
chay("sinh_huan_luyen", [SINH, goc, f"--graph={g}", f"--rz={rz}", "--vai=thu", "--id=0", f"--moi_k={MK}", f"--bo={BO}", f"--ra={RA}"], HERE)
chay("sinh_the_gioi", [SINH, goc, f"--graph={g}", f"--rz={rz}", "--vai=thu", "--id=1", f"--moi_k={MKT}", f"--ra={RA}"], HERE)
chay("huan_luyen", ["main_SIR_T.py", "--gt", g, "--pos_weight", "5", "--n_node", str(N), "--n_frame", "16", "--batch_size", "16", "--epoch", str(ep), "--ks", str(KSKT[0]), "--kt", str(KSKT[1]), "--sconv", "gcn", "--save", "1", "--graph", os.path.join(os.path.abspath(GOC), "dataset", g, "data", "graph", g + ".edgelist"), "--seq", tep(0), "--exp_name", f"thu_R{rz}", "--start", str(KSKT[3]), "--end", "-1", "--random", "0", "--lr", "1e-3", "--valid", "1", "--train_pct", "0.9434", "--val_pct", "0.0189"], MA)
chay("cham_diem", ["cham_diem.py", tep(1), str(N), mh, f"./output/the_gioi/{g}_R{rz}_1/", str(KSKT[3])], MA)

import numpy as np  # noqa: E402


def do(f):
    """Chất lượng mô hình chấm điểm (không phải kết quả conformal): xếp hạng trong vùng nhiễm I. ground_truth là nhãn 0/1 theo nút, đọc như pix.load."""
    R = pickle.load(open(f, "rb")); P = np.concatenate([np.asarray(x) for x in R["predictions"]])[:, :, 1]; X = np.concatenate([np.asarray(x) for x in R["inputs"]]) != 0; Y = np.concatenate([np.asarray(x) for x in R["ground_truth"]]) != 0
    r = np.random.default_rng(0); top, topn, dc, dcn, d3 = [], [], [], [], []
    for p, x, y in zip(P, X, Y):
        I = np.nonzero(x)[0]; k = int(y.sum()); h = y[I[np.argsort(-p[I], kind="stable")]]; hn = y[r.permutation(I)]; c = np.cumsum(h); q = int(np.ceil(0.3 * k - 1e-9))
        top.append(h[:k].mean()); topn.append(hn[:k].mean()); dc.append((np.argmax(c >= k) + 1) / len(I)); dcn.append((np.argmax(np.cumsum(hn) >= k) + 1) / len(I)); d3.append((np.argmax(c >= q) + 1) / len(I))
    k = Y.sum(1); t = lambda v: round(float(np.mean(v)), 4)
    return {"khoa": sorted(R), "so_mau": len(Y), "nguon_ngoai_vung_nhiem": int((Y & ~X).any(1).sum()), "I_trung_vi": float(np.median(X.sum(1))), "k_it_nhat_nhieu_nhat": [int(np.bincount(k)[1:].min()), int(np.bincount(k)[1:].max())], "trung_top_k": t(top), "trung_top_k_xep_ngau_nhien": t(topn), "do_sau_du_moi_nguon_chia_I": t(dc), "nhu_tren_xep_ngau_nhien": t(dcn), "do_sau_pow03_chia_I": t(d3)}


KQ["ban_E1_thu"] = do(os.path.join(MA, "output", "the_gioi", f"{g}_R{rz}_1", "res.pickle")); f0 = os.path.join(GOC, "output", "test_res", g, f"SIR_nsrc1-15_Rzero{rz}_gamma0.1-0.4_ls8000_nf16", "res.pickle"); KQ["ban_tac_gia"] = do(f0) if os.path.exists(f0) else None
KQ["sha_du_lieu"] = [json.loads(l)["sha256"] for l in open(os.path.join(RA, "SO_DU_LIEU.jsonl"), encoding="utf-8")][-2:]; ghi(); print(json.dumps(KQ, ensure_ascii=False, indent=1))
