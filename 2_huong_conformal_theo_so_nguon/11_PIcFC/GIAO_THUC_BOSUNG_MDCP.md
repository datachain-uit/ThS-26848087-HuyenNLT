# Bổ sung giao thức PIc-FC: so với MDCP-M1 (lập 18/12/2026, trước khi chạy)

**THĂM DÒ.** Bổ sung baseline MDCP-M1 (Yang & Jin, ICML 2026) theo QĐ24/QĐ28; không đổi tiêu chí ở `GIAO_THUC_PIcFC.md`.

## MDCP-M1 dạng độ sâu (ghi khác biệt với bản gốc)
- Điểm phù hợp: σ(x, d) = Σ_k μ_k w_k(x) ĝ_k(d | x), với ĝ_k(d | x) = F_k(d | x) − F_k(d − 1 | x) từ cùng mô hình có điều kiện Ĝ (học trên X+) và cùng w, μ của PIc. Mật độ thấp = không phù hợp.
- p-giá trị theo nhóm: p_k(x, d) = (1 + #{i ∈ cal, k_i = k : σ(x_i, d_i) ≤ σ(x, d)}) / (n_k + 1).
- Chấp nhận d nếu max_k p_k(x, d) > α (tổng hợp max-p của MDCP); m(x) = max d được chấp nhận (0 nếu không có). Hợp lệ theo từng k vì p-giá trị của nhóm thật > α với xác suất ≥ 1 − α và d thật ≤ m(x) khi d thật được chấp nhận.
- Khác bản gốc: nhãn là độ sâu (họ top-m lồng nhau) thay vì nhãn lớp; mật độ từ mô hình HGB có điều kiện thay vì mô hình mật độ của bài; trọng số λ_k(x) = μ_k w_k(x) lấy từ bộ giải plug-in thay vì bài toán đối ngẫu của bài.

## Tiêu chí bổ sung
- Một ô **đạt bổ sung** khi PIc-FC đạt theo `GIAO_THUC_PIcFC.md` **và** cận trên CI95 của PIc-FC/MDCP-M1 < 0,90.
- Báo kèm: MDCP-M1/Union, MDCP-M1/PIc, phủ theo k của MDCP-M1.
- Lần chạy lại toàn bộ 18 ô dùng 1 luồng (OMP_NUM_THREADS = 1) để tái lập.
