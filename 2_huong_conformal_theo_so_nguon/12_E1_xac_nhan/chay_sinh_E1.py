"""Chạy lần lượt mọi việc sinh dữ liệu xác nhận E1, tối đa --song_song tiến trình. Bị ngắt thì chạy lại cùng lệnh, tệp đã xong được bỏ qua. Giao thức: GIAO_THUC_SINH_DU_LIEU.md.
Chạy: python chay_sinh_E1.py --ra=<thư mục dữ liệu, không đưa lên repo> [--phan=sir|lfr|tat_ca] [--song_song=2]"""
import os, sys, time, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chung_E1 as Q  # noqa: E402

opt = Q.tham_so(); RA, PHAN, SS = os.path.abspath(opt["ra"]), opt.get("phan", "tat_ca"), int(opt.get("song_song", 2)); print("bản trên GitHub:", Q.kiem_da_push(), flush=True)
os.makedirs(RA, exist_ok=True); sir, dt, lt = (os.path.join(RA, t) for t in ("SIR", "LFR_do_thi", "LFR_lan_truyen")); W = str(Q.SO_THE_GIOI); viec = []
if PHAN in ("sir", "tat_ca"):
    viec += [("sinh_du_lieu_E1.py", f"--graph={g}", f"--rz={z}", "--vai=huan_luyen", "--tu=0", "--den=0", f"--ra={sir}") for g in ("bkFratB", "sfhh", "highSchool") for z in Q.RZ]
    viec += [("sinh_du_lieu_E1.py", f"--graph={g}", f"--rz={z}", "--vai=the_gioi", "--tu=1", f"--den={W}", f"--ra={sir}") for g in ("bkFratB", "sfhh", "highSchool") for z in Q.RZ]
if PHAN in ("lfr", "tat_ca"):
    for m in Q.MU:
        subprocess.check_call([sys.executable, os.path.join(Q.HERE, "sinh_do_thi_LFR_E1.py"), f"--mu={m}", "--tu=1", f"--den={W}", "--vai=the_gioi", f"--ra={dt}"])
    viec += [("sinh_lan_truyen_LFR_E1.py", f"--mu={m}", f"--co_che={c}", "--tu=1", f"--den={W}", "--vai=the_gioi", f"--do_thi={dt}", f"--ra={lt}") for m in Q.MU for c in Q.CC]
os.makedirs(os.path.join(RA, "log"), exist_ok=True); dang, hong = {}, []
while viec or dang:
    while viec and len(dang) < SS:
        v = viec.pop(0); ten = "_".join(x.split("=")[-1] for x in v[1:4] + v[4:5]) + "_" + v[0].split("_")[1]; f = open(os.path.join(RA, "log", ten + ".txt"), "a", encoding="utf-8"); dang[subprocess.Popen([sys.executable, "-u", os.path.join(Q.HERE, v[0]), *v[1:]], stdout=f, stderr=subprocess.STDOUT)] = (v, time.time()); print(time.strftime("%d/%m %H:%M"), "chạy", ten, flush=True)
    time.sleep(3)
    for p in [p for p in dang if p.poll() is not None]:
        v, t = dang.pop(p); print(time.strftime("%d/%m %H:%M"), "xong" if p.returncode == 0 else f"LỖI mã {p.returncode}", *v[1:5], f"{(time.time() - t) / 60:.0f} phút", flush=True); hong += [v] if p.returncode else []
print("hết việc;", f"{len(hong)} việc lỗi, chạy lại cùng lệnh để làm tiếp" if hong else "không có lỗi"); sys.exit(bool(hong))
