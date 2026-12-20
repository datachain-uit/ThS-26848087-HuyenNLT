"""QĐ23 mục 7.6 — trích code kèm tên tệp và số dòng (cq/cpquantile, depth, qneed, topset, simulate, ic_fixed, sir_fixed,
và phần tính ngưỡng KSU*-mk trong jk19.py). Ghi ra ket_qua/m9_trich_code.md để dán vào báo cáo Word.
Chạy: python qd23_m9_trich_code.py"""
import ast, os, re
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..")); H2 = os.path.join(ROOT, "2_huong_conformal_theo_so_nguon")
P = lambda *a: os.path.join(*a)
FUN = [  # (tệp, tên hàm, ghi chú)
    (P(H2, "0_tai_lap_Jian2026/cnsd/utils/functions.py"), "cpquantile", "phân vị của tác giả (J-K1..J-K4)"),
    (P(H2, "3_KSU_bao_dam_theo_k/JK5_so_sanh_MDCP/jk5.py"), "cq", "phân vị chuẩn (J-K5 trở đi)"),
    (P(H2, "3_KSU_bao_dam_theo_k/JK4_KSU/jk4.py"), "cq", "J-K4: bọc cpquantile của tác giả"),
    (P(H2, "4_gia_cua_bao_dam/JK8_diem_theo_k/jk8.py"), "qneed", "số nguồn cần phủ"),
    (P(H2, "4_gia_cua_bao_dam/JK8_diem_theo_k/jk8.py"), "order_full", "thứ hạng nút trong vùng nhiễm"),
    (P(H2, "4_gia_cua_bao_dam/JK8_diem_theo_k/jk8.py"), "depth", "độ sâu"),
    (P(H2, "4_gia_cua_bao_dam/JK8_diem_theo_k/jk8.py"), "topset", "tập top-m"),
    (P(H2, "2_chan_doan_phu_theo_k/JK11_do_thi_lon/jk11.py"), "simulate", "bộ sinh (lấy mẫu loại bỏ)"),
    (P(H2, "6_do_ben/JK17_18_lech_mo_hinh_thieu_nut/jk17.py"), "simulate", "bộ sinh dùng ở J-K17..J-K19b"),
    (P(H2, "1_tap_du_doan_so_nguon/PK2_lech_mo_hinh/pk2.py"), "ic_fixed", "IC cố định kích thước"),
    (P(H2, "1_tap_du_doan_so_nguon/PK2_lech_mo_hinh/pk2.py"), "sir_fixed", "SIR cố định kích thước"),
    (P(ROOT, "1_huong_cong_dong/5_E0_ho_so_cong_dong_da_thang/e0.py"), "si_fixed", "SI cố định kích thước"),
]
L = ["# Trích code kèm số dòng (QĐ23, Mục 7.6)", "", "Số dòng theo tệp hiện có trong repo; nếu sửa tệp, chạy lại script này.", ""]
def block(path, a, b, title):
    src = open(path, encoding="utf-8").read().splitlines()
    rel = os.path.relpath(path, ROOT).replace("\\", "/")
    L.extend([f"## {title}", f"`{rel}`, dòng {a}–{b}", "", "```python"] + [f"{i:4d}  {src[i-1]}" for i in range(a, b + 1)] + ["```", ""])
for path, name, note in FUN:
    if not os.path.exists(path):
        L.append(f"## {name} — không thấy tệp {path}\n"); continue
    t = ast.parse(open(path, encoding="utf-8").read())
    hit = [n for n in ast.walk(t) if isinstance(n, ast.FunctionDef) and n.name == name]
    if not hit:
        L.append(f"## {name} — không thấy trong {os.path.basename(path)}\n"); continue
    n = hit[0]; block(path, n.lineno, n.end_lineno, f"{name} ({note})")
j19 = P(H2, "7_KSU_mk_ho_co_che/JK19_JK19b/jk19.py"); s = open(j19, encoding="utf-8").read().splitlines()
idx = [i + 1 for i, x in enumerate(s) if re.search(r"t08|qg\b|qg =|KHg|KSU\*-mk", x)]
if idx:
    block(j19, max(1, idx[0] - 2), min(len(s), idx[-1] + 1), "Ngưỡng KSU*-mk trong jk19.py (sàng lọc nhóm qg mức α_K = 0,02, ngưỡng t08 mức α_T = 0,08, lấy max trên K̂)")
open(P(HERE, "ket_qua", "m9_trich_code.md"), "w", encoding="utf-8").write("\n".join(L) + "\n"); print("xong", len(L), "dòng")
