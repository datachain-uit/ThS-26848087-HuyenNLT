"""Tạo bản *_cap.py (QĐ29) từ script gốc: kích thước = min(ngưỡng, |I|), thêm assert 'nguồn ⊂ vùng nhiễm', ghi kết quả ra results_cap/.
Không sửa script gốc. Chạy: python thu_vien_chung/tao_ban_cap.py"""
import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
H = "2_huong_conformal_theo_so_nguon"
OLD_SZ_A = "np.where(whole, n, np.where(np.isfinite(M_), M_, 0))"
OLD_SZ_B = "np.where(whole, n, np.where(np.isfinite(M), M, 0))"
IMP = 'sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), {up}, "thu_vien_chung")); from dem_kich_thuoc import kich_thuoc, kiem_tra_tap_mau  # CAP\n'


def make(rel, name, reps, up):
    src = os.path.join(ROOT, rel, name + ".py"); dst = os.path.join(ROOT, rel, name + "_cap.py")
    s = open(src, encoding="utf-8").read()
    s = '"""[CAP, QĐ29] Bản sao của ' + name + '.py: kích thước = min(ngưỡng, |I|) qua thu_vien_chung/dem_kich_thuoc.py, có assert nguồn ⊂ vùng nhiễm; kết quả ở results_cap/. Độ phủ không đổi."""\n' + s
    for old, new in reps:
        c = s.count(old); assert c >= 1, (name, old); s = s.replace(old, new)
    open(dst, "w", encoding="utf-8").write(s); print("tạo", dst)


UP3 = '"..", "..", ".."'
for name, tag in (("jk19", "JK19"), ("jk19b", "JK19b")):
    sizevar = "mt[te]" if name == "jk19" else "mte"
    reps = [("import numpy as np\n", "import numpy as np\n" + IMP.format(up=UP3)),
            (OLD_SZ_A, f"kich_thuoc(M_, {sizevar})"),
            ('"results", "' + tag, '"results_cap", "' + tag),
            (f'("{tag}_PLAN.md", "{name}.py")', f'("{tag}_PLAN.md", "{name}_cap.py")'),
            ("    S = {m: simulate(A, n, m, np.random.default_rng(seed + 11 * i), t, N_CALD) for i, m in enumerate(FAM)}\n",
             "    S = {m: simulate(A, n, m, np.random.default_rng(seed + 11 * i), t, N_CALD) for i, m in enumerate(FAM)}\n    for _m in S: kiem_tra_tap_mau(S[_m])  # CAP\n")]
    make(f"{H}/7_KSU_mk_ho_co_che/JK19_JK19b", name, reps, UP3)
for name, d in (("jk13", "4_gia_cua_bao_dam/JK13_LDCP"), ("jk14", "4_gia_cua_bao_dam/JK14_LDCP_v2")):
    reps = [("import numpy as np", "import numpy as np\n" + IMP.format(up=UP3).rstrip("\n"), ),
            (OLD_SZ_B, "kich_thuoc(M, MI[te])"),
            ('os.path.join(HERE, "results")', 'os.path.join(HERE, "results_cap")'),
            ('os.path.join(HERE, "results", ', 'os.path.join(HERE, "results_cap", '),
            ("    S = jk11.simulate(A, n, jk11.MODELS[mname], rng, target)\n", "    S = jk11.simulate(A, n, jk11.MODELS[mname], rng, target); kiem_tra_tap_mau(S)  # CAP\n")]
    if name == "jk13":
        reps.append(("sz = np.mean([min(m_of(Hvec(i, lam), tau), n) if m_of(Hvec(i, lam), tau) <= MI[i] else n for i in a2b])",
                     "sz = np.mean([kich_thuoc(m_of(Hvec(i, lam), tau), MI[i]) for i in a2b])  # CAP: tiêu chí chọn λ cũng đếm đúng"))
    make(f"{H}/{d}", name, reps, UP3)
make(f"{H}/8_kiem_tra_doc_lap", "v3_K_gop", [
    ("from common import *\n", "from common import *\n" + IMP.format(up='"..", ".."')),
    ("s = np.where(whole, n, np.where(np.isfinite(M), M, 0)).sum()", "s = kich_thuoc(M, MI[te]).sum()"),
    ('"V3_KET_QUA.txt"', '"V3_cap_KET_QUA.txt"'),
    ("    S = jk11.simulate(Adj, n, jk11.MODELS[mname], rng, target)\n", "    S = jk11.simulate(Adj, n, jk11.MODELS[mname], rng, target); kiem_tra_tap_mau(S)  # CAP\n")], '"..", ".."')
