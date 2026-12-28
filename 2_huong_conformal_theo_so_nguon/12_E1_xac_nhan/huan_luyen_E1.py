"""Huấn luyện lại SD-STGCN (Jian et al.) cho một cấu hình của E1. Giao thức: GIAO_THUC_SINH_DU_LIEU.md, Mục 4.
Dùng code gốc với hai bản vá: dtype=object ở ba dòng của data_utils.py (NumPy ≥ 1.24) và đặt seed ở main_SIR_T.py. Siêu tham số theo batch_process.sh của tác giả.
Chỉ đánh giá trên 800 mẫu kiểm tra nằm trong chính tệp huấn luyện (vai = huan_luyen). Không mở tệp thế giới nào.
Chạy: python huan_luyen_E1.py --graph=bkFratB --rz=1-15 --du_lieu=<tệp .pickle.gz> --ra=<thư mục> [--luong=2] [--epoch=..] [--thu]
Kết quả: KQ_HUAN_LUYEN_{đồ thị}_R{dải}.json (thời gian, phiên bản, SHA checkpoint), log, checkpoint."""
import os, sys, json, gzip, time, glob, pickle, shutil, platform, subprocess
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chung_E1 as Q  # noqa: E402

opt = Q.tham_so(); g, rz, RA, THU = opt["graph"], opt["rz"], os.path.abspath(opt["ra"]), "--thu" in sys.argv; assert THU or "epoch" not in opt, "lượt chính không được đổi số vòng"; GOC = os.path.abspath(opt.get("goc", Q.SD)); LG = opt.get("luong", "2")
KS, KT, EP, ST = {("highSchool", "1-15"): (5, 4, 10, 2), ("highSchool", "11-25"): (5, 2, 10, 1), ("highSchool", "21-35"): (5, 2, 10, 1), ("bkFratB", "1-15"): (6, 3, 15, 2), ("bkFratB", "11-25"): (5, 3, 15, 1), ("bkFratB", "21-35"): (5, 4, 15, 1), ("sfhh", "1-15"): (4, 3, 15, 2), ("sfhh", "11-25"): (5, 3, 15, 1), ("sfhh", "21-35"): (6, 4, 15, 1)}[(g, rz)]
SEED_TF = 50000; TEN = f"E1_R{rz}"


def va_code(ma):
    """Chép code gốc sang thư mục làm việc rồi vá. Dừng nếu code gốc khác bản đã thử."""
    for d in ("data_loader", "models", "utils"):
        shutil.copytree(os.path.join(GOC, d), os.path.join(ma, d), ignore=shutil.ignore_patterns("__pycache__"), dirs_exist_ok=True)
    s = open(os.path.join(GOC, "data_loader", "data_utils.py"), encoding="utf-8").read(); assert s.count("np.array(data[0])[") == 3
    open(os.path.join(ma, "data_loader", "data_utils.py"), "w", encoding="utf-8", newline="\n").write(s.replace("np.array(data[0])[", "np.array(data[0], dtype=object)["))
    s = open(os.path.join(GOC, "main_SIR_T.py"), encoding="utf-8").read(); a = "tf.compat.v1.disable_eager_execution() # disable eager execution"; assert s.count(a) == 1
    s = s.replace(a, a + f"\ntf.compat.v1.set_random_seed({SEED_TF})\nimport random as _r, numpy as _np; _r.seed({SEED_TF}); _np.random.seed({SEED_TF})"); open(os.path.join(ma, "main_SIR_T.py"), "w", encoding="utf-8", newline="\n").write(s)


def chat_luong(f):
    """Chất lượng xếp hạng trong vùng nhiễm I (nút có trạng thái I hoặc R ở khung đầu). Đây là chỉ số của mô hình nền, không phải kết quả conformal."""
    R = pickle.load(open(f, "rb")); P = np.concatenate([np.asarray(x) for x in R["predictions"]])[:, :, 1]; X = np.concatenate([np.asarray(x) for x in R["inputs"]]) != 0; Y = np.concatenate([np.asarray(x) for x in R["ground_truth"]]) != 0; r = np.random.default_rng(0); top, topn = [], []
    for p, x, y in zip(P, X, Y):
        I = np.nonzero(x)[0]; k = int(y.sum()); top.append(y[I[np.argsort(-p[I], kind="stable")]][:k].mean()); topn.append(y[r.permutation(I)][:k].mean())
    return dict(so_mau=len(Y), nguon_ngoai_vung_nhiem=int((Y & ~X).any(1).sum()), trung_top_k=round(float(np.mean(top)), 4), sai_so_chuan=round(float(np.std(top, ddof=1) / len(top) ** 0.5), 4), trung_top_k_xep_ngau_nhien=round(float(np.mean(topn)), 4))


def main():
    ban = None if THU else Q.kiem_da_push(); MA = os.path.join(RA, f"ma_{g}_R{rz}"); os.makedirs(RA, exist_ok=True); va_code(MA); LOG = os.path.join(RA, f"log_huan_luyen_{g}_R{rz}.txt"); dl = os.path.abspath(opt["du_lieu"]); assert THU or f"{g}_R{rz}_huan_luyen_" in os.path.basename(dl)
    tho = os.path.join(RA, f"tam_{g}_R{rz}.pickle"); open(tho, "wb").write(gzip.open(dl).read()); env = dict(os.environ, OMP_NUM_THREADS=LG, OPENBLAS_NUM_THREADS="1", TF_NUM_INTRAOP_THREADS=LG, TF_NUM_INTEROP_THREADS="1", TF_CPP_MIN_LOG_LEVEL="2", PYTHONDONTWRITEBYTECODE="1", PYTHONUNBUFFERED="1"); env.pop("PYTHONSAFEPATH", None)          # code gốc cần nạp mô-đun từ thư mục làm việc
    lenh = ["main_SIR_T.py", "--gt", g, "--pos_weight", "5", "--n_node", str(Q.SO_NUT[g]), "--n_frame", "16", "--batch_size", "16", "--epoch", opt.get("epoch", str(EP)), "--ks", str(KS), "--kt", str(KT), "--sconv", "gcn", "--save", "1", "--graph", os.path.join(GOC, "dataset", g, "data", "graph", g + ".edgelist"), "--seq", tho, "--exp_name", TEN, "--start", str(ST), "--end", "-1", "--random", "0", "--lr", "1e-3", "--valid", "1", "--train_pct", "0.9434", "--val_pct", "0.0189"]
    t = time.time()
    with open(LOG, "w", encoding="utf-8") as f:
        ma_thoat = subprocess.call([sys.executable, *lenh], cwd=MA, env=env, stdout=f, stderr=subprocess.STDOUT)
    giay = round(time.time() - t, 1); os.remove(tho)
    m = os.path.join(MA, "output", "models", g, TEN); kq_thu = os.path.join(MA, "output", "test_res", g, TEN, "res.pickle"); co_mo_hinh = os.path.exists(os.path.join(m, "checkpoint"))
    if ma_thoat and not (THU and not co_mo_hinh):                        # code gốc chỉ lưu khi độ chính xác validation > 0; lượt thử quá ngắn có thể không lưu mô hình nào, khi đó chỉ báo thời gian
        sys.exit(open(LOG, encoding="utf-8", errors="replace").read()[-2500:])
    tb = subprocess.run([sys.executable, "-c", "import tensorflow as tf; print(tf.__version__, [d.name for d in tf.config.list_physical_devices('GPU')])"], capture_output=True, text=True).stdout.strip()
    gpu = subprocess.run("nvidia-smi --query-gpu=name,driver_version --format=csv,noheader", shell=True, capture_output=True, text=True).stdout.strip() or "không có"
    KQ = dict(graph=g, rz=rz, thu=THU, commit=ban, du_lieu=os.path.basename(dl), sha256_du_lieu=Q.sha(dl), sieu_tham_so=dict(ks=KS, kt=KT, epoch=int(opt.get("epoch", EP)), start=ST), seed=SEED_TF, giay_huan_luyen=giay, tensorflow=tb, gpu=gpu, python=platform.python_version(), numpy=np.__version__, luong=LG,
              checkpoint={os.path.basename(f): Q.sha(f) for f in sorted(glob.glob(os.path.join(m, "*")))}, chat_luong_800_mau_kiem_tra=chat_luong(kq_thu) if os.path.exists(kq_thu) else "không có: lượt thử quá ngắn, code gốc chưa lưu mô hình")
    json.dump(KQ, open(os.path.join(RA, f"KQ_HUAN_LUYEN_{g}_R{rz}.json"), "w", encoding="utf-8", newline="\n"), ensure_ascii=False, indent=1); print(json.dumps(KQ, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
