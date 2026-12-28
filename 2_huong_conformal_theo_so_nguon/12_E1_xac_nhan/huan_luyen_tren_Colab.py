"""Huấn luyện 9 mô hình SD-STGCN của E1 trên Colab (máy T4). Giao thức: GIAO_THUC_SINH_DU_LIEU.md, Mục 4. Chép cả tệp vào một ô của Colab rồi chạy, chỉ sau khi giao thức và script đã push.
Mỗi cấu hình: sinh lại tệp huấn luyện từ seed đã khóa, huấn luyện bằng huan_luyen_E1.py, chép kết quả, log và checkpoint vào Drive. Bị ngắt thì chạy lại ô này: cấu hình đã xong được bỏ qua, chỉ cấu hình đang dở phải huấn luyện lại từ đầu (cùng seed). TIEN_DO.txt trong Drive ghi mọi lượt bắt đầu, xong, lỗi, nên lượt bị ngắt cũng có dấu vết.
Biến môi trường E1_THU=1: chạy thử một cấu hình với dữ liệu thử, không phải kết quả."""
import os, sys, glob, json, time, shutil, subprocess

W, RA, THU = os.environ.get("E1_W", "/content/e1"), os.environ.get("E1_RA", "/content/drive/MyDrive/E1_mo_hinh"), os.environ.get("E1_THU") == "1"
REPO = os.environ.get("E1_REPO", "https://github.com/datachain-uit/ThS-26848087-HuyenNLT"); TFP = os.environ.get("E1_TF", "tensorflow[and-cuda]==2.18.1")
R, PY = f"{W}/repo", f"{W}/mt/bin/python"; E1, CN = f"{R}/2_huong_conformal_theo_so_nguon/12_E1_xac_nhan", f"{R}/2_huong_conformal_theo_so_nguon/0_tai_lap_Jian2026/cnsd"


def sh(s):
    r = subprocess.run(s, shell=True, capture_output=True, text=True); assert r.returncode == 0, s + "\n" + (r.stdout + r.stderr)[-2000:]; return r.stdout.strip()


def ghi(s):
    s = time.strftime("%d/%m %H:%M:%S UTC ", time.gmtime()) + s; print(s, flush=True)
    with open(f"{RA}/TIEN_DO.txt", "a", encoding="utf-8") as f: f.write(s + "\n"); f.flush(); os.fsync(f.fileno())


if RA.startswith("/content/drive") and not os.path.isdir("/content/drive/MyDrive"):
    from google.colab import drive; drive.mount("/content/drive")
os.makedirs(W, exist_ok=True); os.makedirs(RA, exist_ok=True)
if not os.path.exists(f"{W}/xong_cai"):
    sh(f"{sys.executable} -m pip install -q uv && {sys.executable} -m uv venv -q --clear --python 3.12 {W}/mt && {sys.executable} -m uv pip install -q --python {PY} '{TFP}' numpy==1.26.4 ndlib==6.0.1 networkx==3.4.2 scipy pandas scikit-learn")
    sh(f"rm -rf {R} {W}/j && git clone -q {REPO} {R} && git clone -q --filter=blob:none --no-checkout https://github.com/xcjian/Conformalized-Network-Source-Detection {W}/j && cd {W}/j && git sparse-checkout set --no-cone /SD-STGCN/main_SIR_T.py /SD-STGCN/data_loader/ /SD-STGCN/models/ /SD-STGCN/utils/ '/SD-STGCN/dataset/*/code/' '/SD-STGCN/dataset/*/data/graph/' && git checkout -q e861d51 && mkdir -p {CN} && mv SD-STGCN {CN}/"); open(f"{W}/xong_cai", "w").close()
ghi("== phiên mới, commit " + sh(f"cd {R} && git rev-parse --short HEAD") + ", GPU " + (subprocess.run("nvidia-smi --query-gpu=name --format=csv,noheader", shell=True, capture_output=True, text=True).stdout.strip() or "không có")); env = dict(os.environ); env.pop("MPLBACKEND", None); env.pop("PYTHONSAFEPATH", None)
CH = [("bkFratB", "1-15")] if THU else [(g, z) for g in ("bkFratB", "sfhh", "highSchool") for z in ("1-15", "11-25", "21-35")]; vai = "thu" if THU else "huan_luyen"
for g, z in CH:
    ten = f"{g}_R{z}"; dich = f"{RA}/{ten}"; kq = f"{dich}/KQ_HUAN_LUYEN_{ten}.json"
    if os.path.exists(kq):
        ghi(f"đã có {ten}, bỏ qua"); continue
    ghi(f"bắt đầu {ten}"); dl, mh = f"{W}/du_lieu", f"{W}/mo_hinh_{ten}"; shutil.rmtree(mh, ignore_errors=True)
    for lenh in (["sinh_du_lieu_E1.py", f"--graph={g}", f"--rz={z}", f"--vai={vai}", "--tu=0", "--den=0", f"--ra={dl}"] + (["--moi_k=100"] if THU else []), ["huan_luyen_E1.py", f"--graph={g}", f"--rz={z}", f"--du_lieu={dl}/{ten}_{vai}_00.pickle.gz", f"--ra={mh}"] + (["--thu", "--epoch=1"] if THU else [])):
        r = subprocess.run([PY, *lenh], cwd=E1, env=env, capture_output=True, text=True)
        if r.returncode:
            ghi(f"LỖI {ten}: " + (r.stdout + r.stderr)[-1500:]); raise SystemExit("dừng, xem dòng LỖI ở trên")
    os.makedirs(f"{dich}/checkpoint", exist_ok=True); [shutil.copy(f, dich) for f in glob.glob(f"{mh}/log_*.txt") + [f"{dl}/SO_DU_LIEU_SIR_{ten}.jsonl"]]; [shutil.copy(f, f"{dich}/checkpoint") for f in glob.glob(f"{mh}/ma_{ten}/output/models/{g}/*/*")]; shutil.copy(f"{mh}/KQ_HUAN_LUYEN_{ten}.json", kq)          # chép KQ sau cùng: có tệp này nghĩa là cấu hình đã xong trọn
    K = json.load(open(kq)); ghi(f"xong {ten}: {K['giay_huan_luyen']:.0f} giây, {K['chat_luong_800_mau_kiem_tra']}, SHA dữ liệu {K['sha256_du_lieu'][:16]}"); os.remove(f"{dl}/{ten}_{vai}_00.pickle.gz")
ghi(f"== xong cả {len(CH)} cấu hình; kết quả ở {RA}")
