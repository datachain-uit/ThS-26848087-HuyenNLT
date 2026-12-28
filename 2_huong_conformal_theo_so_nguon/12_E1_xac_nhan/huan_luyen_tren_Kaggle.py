"""Huấn luyện 4 mô hình SD-STGCN còn lại của E1 trên Kaggle (2 GPU T4), sau khi Colab hết hạn mức GPU ngày 28/12/2026. Xem docs/DEVIATIONS.md.
Không sửa script đã khóa: tải đúng huan_luyen_tren_Colab.py ở commit aae2d26 (kiểm SHA-256) và chạy hai bản song song, mỗi bản một GPU, một thư mục làm việc và một thư mục kết quả riêng.
Cấu hình không thuộc bản đó được đánh dấu "đã có" bằng một tệp KQ giữ chỗ, nên script tự bỏ qua. Mỗi cấu hình chỉ huấn luyện một lần. Chạy bằng Save Version → Save & Run All để /kaggle/working được lưu lại."""
import os, sys, json, glob, hashlib, subprocess, threading, urllib.request

W, RA = os.environ.get("KG_W", "/tmp/e1"), os.environ.get("KG_RA", "/kaggle/working/E1_mo_hinh")
U = os.environ.get("KG_U", "https://raw.githubusercontent.com/datachain-uit/ThS-26848087-HuyenNLT/aae2d26/2_huong_conformal_theo_so_nguon/12_E1_xac_nhan/huan_luyen_tren_Colab.py"); SHA = os.environ.get("KG_SHA", "bdac0fa5c2c31a9a")
TAT_CA = [f"{g}_R{z}" for g in ("bkFratB", "sfhh", "highSchool") for z in ("1-15", "11-25", "21-35")]
VIEC = {0: ["sfhh_R21-35", "highSchool_R1-15"], 1: ["highSchool_R11-25", "highSchool_R21-35"]}
ma = urllib.request.urlopen(U).read(); assert hashlib.sha256(ma).hexdigest().startswith(SHA), "script khác bản đã khóa"
os.makedirs(W, exist_ok=True); f = f"{W}/huan_luyen_tren_Colab.py"; open(f, "wb").write(ma); subprocess.run([sys.executable, "-m", "pip", "install", "-q", "uv"], check=True)


def chay(i):
    ra = f"{RA}/gpu{i}"; [os.makedirs(f"{ra}/{t}", exist_ok=True) for t in TAT_CA]
    for t in TAT_CA:
        if t not in VIEC[i]:
            open(f"{ra}/{t}/KQ_HUAN_LUYEN_{t}.json", "w", encoding="utf-8").write(json.dumps({"giu_cho": "không chạy ở đây"}, ensure_ascii=False))
    p = subprocess.Popen([sys.executable, "-u", f], env=dict(os.environ, CUDA_VISIBLE_DEVICES=str(i), E1_W=f"{W}/gpu{i}", E1_RA=ra), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    for l in p.stdout:
        if "bỏ qua" not in l: print(f"[GPU {i}] {l}", end="", flush=True)
    MA[i] = p.wait()


MA, T = {}, [threading.Thread(target=chay, args=(i,)) for i in VIEC]; [t.start() for t in T]; [t.join() for t in T]; so = []
for i, v in VIEC.items():
    for t in TAT_CA:
        d = f"{RA}/gpu{i}/{t}"; k = f"{d}/KQ_HUAN_LUYEN_{t}.json"
        if t not in v:
            os.remove(k); os.rmdir(d); continue          # bỏ tệp giữ chỗ
        ok = os.path.exists(k); K = json.load(open(k, encoding="utf-8")) if ok else {}
        so.append(dict(cau_hinh=t, xong=ok, giay=K.get("giay_huan_luyen"), chat_luong=K.get("chat_luong_800_mau_kiem_tra"), sha256_du_lieu=str(K.get("sha256_du_lieu"))[:16], sha256_checkpoint={os.path.basename(c): hashlib.sha256(open(c, "rb").read()).hexdigest()[:16] for c in sorted(glob.glob(f"{d}/checkpoint/*"))})); print(json.dumps(so[-1], ensure_ascii=False), flush=True)
json.dump(so, open(f"{RA}/TONG_HOP_KAGGLE.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1); print("mã thoát", MA, "| xong", sum(s["xong"] for s in so), "/ 4"); sys.exit(0 if all(s["xong"] for s in so) else 1)
