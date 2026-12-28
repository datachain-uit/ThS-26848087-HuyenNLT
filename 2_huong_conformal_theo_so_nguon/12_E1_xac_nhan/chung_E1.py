"""Hằng số và hàm dùng chung cho việc sinh dữ liệu xác nhận E1 (GIAO_THUC_SINH_DU_LIEU.md). Không chứa phương pháp conformal nào."""
import os, sys, json, gzip, hashlib, subprocess

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
SD = os.path.join(ROOT, "2_huong_conformal_theo_so_nguon", "0_tai_lap_Jian2026", "cnsd", "SD-STGCN")
SEED_GOC, SEED_LFR, SEED_LFR_THU = 50000, 50000, 59999
GR, RZ, VAI = ("highSchool", "sfhh", "bkFratB"), ("1-15", "11-25", "21-35"), ("huan_luyen", "the_gioi", "thu")
MU, CC = ("0.1", "0.3"), ("SI", "IC")
K, N_FRAME, SO_THE_GIOI, SO_ME = 15, 16, 30, 3
MK_HL, BO_HL, MK_TG = 1414, 10, 534                                    # huấn luyện: 15 × 1.414 − 10 = 21.200; thế giới: 15 × 534 = 8.010
SO_NUT = {"highSchool": 774, "sfhh": 403, "bkFratB": 58}
KHOA = ("GIAO_THUC_SINH_DU_LIEU.md", "chung_E1.py", "sinh_du_lieu_E1.py", "sinh_do_thi_LFR_E1.py", "sinh_lan_truyen_LFR_E1.py", "huan_luyen_E1.py", "huan_luyen_tren_Colab.py", "kiem_toan_ven_E1.py", "chay_sinh_E1.py")


def tham_so():
    """--ten=giá_trị trên dòng lệnh."""
    return {a[2:].split("=", 1)[0]: a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--") and "=" in a}


def sha(f):
    h = hashlib.sha256()
    with open(f, "rb") as g:
        for b in iter(lambda: g.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def doc_so(f):
    return [json.loads(l) for l in open(f, encoding="utf-8") if l.strip()] if os.path.exists(f) else []


def ghi_so(f, r):
    with open(f, "a", encoding="utf-8", newline="\n") as h:
        h.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(json.dumps(r, ensure_ascii=False), flush=True)


def nen(du_lieu, f):
    """Ghi gzip không kèm giờ và tên tệp, để chạy lại cho đúng cùng SHA-256."""
    with open(f + ".tam", "wb") as g, gzip.GzipFile(filename="", mode="wb", compresslevel=6, fileobj=g, mtime=0) as z:
        z.write(du_lieu)
    os.replace(f + ".tam", f)


def da_xong(so, ten, ra):
    """Tệp đã có trong sổ và SHA-256 trên đĩa còn khớp thì không sinh lại."""
    return any(r["tep"] == ten and os.path.exists(os.path.join(ra, ten)) and sha(os.path.join(ra, ten)) == r["sha256"] for r in doc_so(so))


def kiem_da_push():
    """Dừng nếu giao thức hoặc script trên máy khác bản trên GitHub (QĐ36: giao thức lên GitHub trước khi chạy). Chế độ thử (vai = thu) không gọi hàm này."""
    g = lambda *a: subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True)
    g("fetch", "-q", "origin", "main"); lech = []
    for t in KHOA:
        p = os.path.relpath(os.path.join(HERE, t), ROOT).replace(os.sep, "/"); a, b = g("hash-object", p).stdout.strip(), g("rev-parse", f"origin/main:{p}")
        if b.returncode or a != b.stdout.strip():
            lech.append(t)
    if lech:
        sys.exit("Chưa được chạy: các tệp này chưa có trên GitHub hoặc khác bản trên GitHub: " + ", ".join(lech))
    return g("rev-parse", "--short", "origin/main").stdout.strip()
