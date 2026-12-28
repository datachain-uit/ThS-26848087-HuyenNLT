"""Đo thời gian và dung lượng sinh dữ liệu E1 trên dữ liệu THỬ (vai = thu), rồi suy ra cả khối. Không dùng seed của dữ liệu xác nhận.
SIR: 300 mẫu cho mỗi cấu hình. LFR: một thế giới thử, ba mẻ 8.010 mẫu cho mỗi cấu hình. Chạy: python do_chi_phi.py"""
import os, sys, time, platform, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); E1 = os.path.join(HERE, "..", ".."); sys.path.insert(0, E1)
import chung_E1 as Q  # noqa: E402

chay = lambda *a: subprocess.run([sys.executable, *a], cwd=E1, check=True, capture_output=True); vn = lambda x, n=1: f"{x:.{n}f}".replace(".", ","); cpu = next((l.split(":")[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name")), platform.processor()) if os.path.exists("/proc/cpuinfo") else platform.processor()
L = ["# Đo chi phí sinh dữ liệu E1 (dữ liệu thử)", "", f"Sinh tự động bởi `do_chi_phi.py`, ngày {time.strftime('%d/%m/%Y')}. Máy đo: {cpu}, một tiến trình; Python {platform.python_version()}. Thời gian ở máy khác sẽ khác.", "", "## SIR, 300 mẫu mỗi cấu hình", "", "| Cấu hình | Giây | Giây suy ra cho 8.010 mẫu | MB sau nén suy ra cho 8.010 mẫu |", "|---|---|---|---|"]; tong = mb = 0.0
with tempfile.TemporaryDirectory() as t:
    for g in Q.GR:
        for z in Q.RZ:
            chay("sinh_du_lieu_E1.py", f"--graph={g}", f"--rz={z}", "--vai=thu", "--tu=7", "--den=7", "--moi_k=20", f"--ra={t}"); r = Q.doc_so(os.path.join(t, f"SO_DU_LIEU_SIR_{g}_R{z}.jsonl"))[0]; s, b = r["giay"] * 8010 / 300, r["byte"] * 8010 / 300 / 1e6; tong += s; mb += b; L.append(f"| {g}, R0 {z} | {vn(r['giay'])} | {vn(s, 0)} | {vn(b)} |")
    he_so = Q.SO_THE_GIOI + 21200 / 8010; L += ["", f"Cả khối SIR (9 cấu hình, {Q.SO_THE_GIOI} thế giới và một tập huấn luyện 21.200 mẫu mỗi cấu hình): khoảng **{vn(tong * he_so / 3600)} CPU-giờ**, **{vn(mb * he_so / 1000)} GB** sau nén.", "", "## LFR, một thế giới thử, ba mẻ 8.010 mẫu", "", "| Cấu hình | Giây cho ba mẻ | MB cho ba mẻ |", "|---|---|---|"]; tl = ml = 0.0
    for m in Q.MU:
        chay("sinh_do_thi_LFR_E1.py", f"--mu={m}", "--tu=7", "--den=7", "--vai=thu", f"--ra={t}")
        for c in Q.CC:
            chay("sinh_lan_truyen_LFR_E1.py", f"--mu={m}", f"--co_che={c}", "--tu=7", "--den=7", "--vai=thu", f"--do_thi={t}", f"--ra={t}"); R = Q.doc_so(os.path.join(t, f"SO_LAN_TRUYEN_LFR_mu{m}_{c}.jsonl")); s, b = sum(r["giay"] for r in R), sum(r["byte"] for r in R) / 1e6; tl += s; ml += b; L.append(f"| μ = {m.replace('.', ',')}, {c} | {vn(s)} | {vn(b, 2)} |")
L += ["", f"Cả khối LFR (4 cấu hình, {Q.SO_THE_GIOI} thế giới): khoảng **{vn(tl * Q.SO_THE_GIOI / 3600, 2)} CPU-giờ**, **{vn(ml * Q.SO_THE_GIOI / 1000, 2)} GB**. Chỉ gồm mô phỏng lan truyền, chưa gồm tính đặc trưng và khớp bộ chấm điểm."]
open(os.path.join(HERE, "KET_QUA_CHI_PHI.md"), "w", encoding="utf-8", newline="\n").write("\n".join(L) + "\n"); print("\n".join(L))
