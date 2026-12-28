# Chạy thử huấn luyện SD-STGCN trên GPU Colab. Chỉ dùng dữ liệu THỬ (vai = thu), không phải kết quả.
# Dữ liệu phải trùng SHA-256 với lượt chạy CPU ngày 23/12; siêu tham số và hai bản vá giống huan_luyen_E1.py.
import os, sys, subprocess, json, re, time, pickle, shutil
W = os.environ.get("E1_W", "/content/e1"); TFP = os.environ.get("E1_TF", "tensorflow[and-cuda]==2.18.1"); VONG = int(os.environ.get("E1_VONG", 15))
os.makedirs(W, exist_ok=True); PY, SD = f"{W}/mt/bin/python", f"{W}/j/SD-STGCN"
def sh(s):
    r = subprocess.run(s, shell=True, capture_output=True, text=True); assert r.returncode == 0, s + "\n" + (r.stdout + r.stderr)[-2000:]; return r.stdout.strip()
GPU = subprocess.run("nvidia-smi --query-gpu=name,driver_version --format=csv,noheader", shell=True, capture_output=True, text=True).stdout.strip() or "không có"; print("GPU:", GPU, "| số lõi:", os.cpu_count(), flush=True)
if not os.path.exists(f"{W}/xong_cai"):
    sh(f"{sys.executable} -m pip install -q uv && {sys.executable} -m uv venv -q --clear --python 3.12 {W}/mt && {sys.executable} -m uv pip install -q --python {PY} '{TFP}' numpy==1.26.4 ndlib==6.0.1 networkx==3.4.2 scipy pandas scikit-learn")
    sh(f"rm -rf {W}/j && git clone -q --filter=blob:none --no-checkout https://github.com/xcjian/Conformalized-Network-Source-Detection {W}/j && cd {W}/j && git sparse-checkout set --no-cone /SD-STGCN/main_SIR_T.py /SD-STGCN/data_loader/ /SD-STGCN/models/ /SD-STGCN/utils/ '/SD-STGCN/dataset/*/code/' '/SD-STGCN/dataset/*/data/graph/' && git checkout -q e861d51")
    p = f"{SD}/data_loader/data_utils.py"; s = open(p).read(); assert s.count("np.array(data[0])[") == 3; open(p, "w").write(s.replace("np.array(data[0])[", "np.array(data[0], dtype=object)["))
    p = f"{SD}/main_SIR_T.py"; s = open(p).read(); a = "tf.compat.v1.disable_eager_execution() # disable eager execution"; assert s.count(a) == 1
    open(p, "w").write(s.replace(a, a + "\ntf.compat.v1.set_random_seed(50000)\nimport random as _r, numpy as _np; _r.seed(50000); _np.random.seed(50000)")); open(f"{W}/xong_cai", "w").close()
TF = sh(f"""{PY} -c "import tensorflow as tf, numpy, platform; print(platform.python_version(), tf.__version__, numpy.__version__, [d.name for d in tf.config.list_physical_devices('GPU')])" 2>/dev/null"""); print("Python, TensorFlow, NumPy, GPU:", TF, flush=True)
open(f"{W}/sinh.py", "w").write('''
import sys, pickle, hashlib, numpy as np
SD, g, rz, ID, NK, BO, ra = sys.argv[1:]; ID, NK, BO = int(ID), int(NK), int(BO); sys.path.insert(0, f"{SD}/dataset/{g}/code")
import networkx as nx, sim_utils as U
from scipy.sparse.linalg import eigs
class SIR(U.MultiSIR):
    def dat(self, src, seed):
        self.src = src; self.model = U.ep.SIRModel(self.g, seed=seed); c = U.mc.Configuration()
        c.add_model_parameter("beta", self.beta); c.add_model_parameter("gamma", self.gamma); c.add_model_initial_configuration("Infected", src); self.model.set_initial_status(c)
G = nx.read_edgelist(f"{SD}/dataset/{g}/data/graph/{g}.edgelist", nodetype=int); n = G.number_of_nodes(); lam = eigs(nx.to_scipy_sparse_array(G, dtype=float), k=1, which="LR", v0=np.ones(n))[0][0].real
r = np.random.default_rng([50000, ("highSchool", "sfhh", "bkFratB").index(g), ("1-15", "11-25", "21-35").index(rz), 2, ID]); lo, hi = map(int, rz.split("-")); X, y = [], []
for k in range(1, 16):
    co = 0
    while co < NK:
        R0, gamma = r.uniform(lo, hi), r.uniform(0.1, 0.4); src = r.choice(n, k, replace=False).tolist(); s = SIR(n, G, R0 * gamma / lam, gamma, num_sources=k, min_outbreak_frac=0.02); s.dat(src, int(r.integers(2 ** 31 - 1))); s.run()
        if len(s.iterations) > 16: X.append(s.iterations); y.append(src); co += 1
o = r.permutation(len(X))[: len(X) - BO]; b = pickle.dumps(([X[i] for i in o], [y[i] for i in o], [[1]] * len(o)), protocol=4); open(ra, "wb").write(b); print(hashlib.sha256(b).hexdigest())
''')
CH = {"bkFratB": (58, 6, 3, 15), "sfhh": (403, 4, 3, 15), "highSchool": (774, 5, 4, 10)}; KQ = []
def chay(g, ID, NK, BO, vong):
    n, ks, kt, ep = CH[g]; f = f"{W}/{g}.pickle"; h = sh(f"{PY} {W}/sinh.py {SD} {g} 1-15 {ID} {NK} {BO} {f}"); print(g, "SHA-256 dữ liệu:", h[:16], flush=True); L = f"{W}/log_{g}.txt"; t = time.time(); ra = f"{SD}/output"; shutil.rmtree(ra, ignore_errors=True)
    e = dict(os.environ, TF_CPP_MIN_LOG_LEVEL="2", PYTHONUNBUFFERED="1"); e.pop("PYTHONSAFEPATH", None); e.pop("MPLBACKEND", None)
    p = subprocess.Popen(f"{PY} main_SIR_T.py --gt {g} --pos_weight 5 --n_node {n} --n_frame 16 --batch_size 16 --epoch {vong} --ks {ks} --kt {kt} --sconv gcn --save 1 --graph {SD}/dataset/{g}/data/graph/{g}.edgelist --seq {f} --exp_name E1 --start 2 --end -1 --random 0 --lr 1e-3 --valid 1 --train_pct 0.9434 --val_pct 0.0189", shell=True, cwd=SD, env=e, stdout=open(L, "w"), stderr=subprocess.STDOUT); i = 0
    while p.poll() is None:
        time.sleep(5); i += 1
        if i % 24 == 0: print(f"  {time.time() - t:.0f} s:", open(L, errors="replace").read().strip().split("\n")[-1][:150], flush=True)
    s = open(L, errors="replace").read(); b = [(int(a), int(c), float(d)) for a, c, d in re.findall(r"Epoch\s+(\d+), Step\s+(\d+): Elapsed Time ([\d.]+)", s)]; assert b, s[-2000:]; q = max(b); r = f"{ra}/test_res/{g}/E1/res.pickle"; giay = round(time.time() - t, 1); cl = None
    if os.path.exists(r):
        cl = json.loads(sh(PY + " -c '" + f'''
import pickle, json, numpy as np
R = pickle.load(open("{r}", "rb")); P = np.concatenate([np.asarray(x) for x in R["predictions"]])[:, :, 1]; X = np.concatenate([np.asarray(x) for x in R["inputs"]]) != 0; Y = np.concatenate([np.asarray(x) for x in R["ground_truth"]]) != 0; t = []
for p, x, y in zip(P, X, Y):
    I = np.nonzero(x)[0]; t.append(y[I[np.argsort(-p[I], kind="stable")]][: int(y.sum())].mean())
print(json.dumps(dict(so_mau=len(t), trung_top_k=round(float(np.mean(t)), 4), sai_so_chuan=round(float(np.std(t, ddof=1) / len(t) ** 0.5), 4))))
''' + "'"))
    m = q[2] / max(q[1], 1); KQ.append(dict(graph=g, vong=vong, so_mau_sinh=15 * NK - BO, sha256_du_lieu=h, giay=giay, giay_moi_buoc=round(m, 4), gio_moi_mo_hinh=round(m * 1250 * ep / 3600, 2), best_val=re.findall(r"best validation accuracy: ([\d.]+)", s)[-1:], chat_luong=cl, gpu=GPU, moi_truong=TF)); print(json.dumps(KQ[-1], ensure_ascii=False), flush=True)
chay("sfhh", 9, 300, 0, 1); chay("highSchool", 9, 300, 0, 1); chay("bkFratB", 0, 1414, 10, VONG)
print("===== KẾT QUẢ ====="); [print(json.dumps(x, ensure_ascii=False)) for x in KQ]; print("Dữ liệu bkFratB trùng máy cá nhân:", KQ[-1]["sha256_du_lieu"].startswith("39274360183b7d80")); print("Ước 9 mô hình:", round(3 * sum(x["gio_moi_mo_hinh"] for x in KQ), 1), "giờ, chạy nối tiếp"); print("===== HẾT =====")
