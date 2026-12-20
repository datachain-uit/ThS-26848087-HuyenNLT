# PIc-FC — plug-in có điều kiện + hiệu chỉnh full-conformal K chiều chính xác theo k ẩn (lập 17/12/2026)

**Trạng thái: THĂM DÒ, không phải xác nhận** (QĐ19). Ứng viên phương pháp mới cho trục A (QĐ28). Nối tiếp `10_PIcond` (hình dạng PI-cond) và thăm dò trên mô phỏng (FC-KEQ: hợp lệ hữu hạn mẫu chính xác, nhỏ hơn PI 6–11% ở pow 0,3).

## 1. Dữ liệu và chia
Giống hệt `10_PIcond/GIAO_THUC_PIcond.md` mục 1: 9 cấu hình tác giả × pow ∈ {0,3; 1,0} = 18 ô; ktr 1 400 (seed 20261118), X 1 800 (seed 9100), X+ = X ∪ 2 dải R0 còn lại cùng đồ thị; pool, 20 lần xoay vòng cal/test (seed 9200 + r). Kích thước = min(m, |I|), assert nguồn ⊂ I.

## 2. Phương pháp (α = 0,10)
- Hình dạng: Ĝ(m | x, k) như PIc (HGB đơn điệu, học trên X+, không đặc trưng cộng đồng); w_k = p̃_k/π̃_k; μ học trên X. G[i,k,m] = w_ik F_ik(m), S[i,m] = min(m, |I_i|).
- **PIc** (đối chứng trực tiếp): đường 1 chiều t·μ, Mondrian theo k + max (như `10_PIcond`).
- **PIc-FC** (chính): quy tắc m(x; θ) = argmax_m [Σ_k θ_k G(x,k,m) − S(x,m)]; θ̂ = Θ(cal ∪ {(x, k̃, d̃)}) với Θ = Gauss–Seidel tắt dần trên lưới grid2(μ) (4 vòng, η = 0,5) + lượt sửa khả thi; điểm nhị phân; nhận nếu p-giá trị Mondrian trong nhóm k̃ > α; m(x) = max d̃ được nhận (`fcport.py`). Bảo đảm: P(phủ | k) ≥ 1 − α với mọi k, hữu hạn mẫu (full conformal, Θ đối xứng).
- Baseline: O, Union, NAPS_bestX, P_bigX+ (QR trên X+).

## 3. Tiêu chí (khóa trước khi chạy)
Hợp lệ: phủ theo từng k (trung bình 20 lần xoay vòng) ≥ 0,88. Tỉ số kích thước ghép cặp, CI95 bootstrap theo mẫu (2 000 lần).
- Một ô **đạt** khi PIc-FC hợp lệ, cận trên CI95 < 0,90 so với Union và NAPS_bestX, **và** < 1,00 so với P_bigX+.
- Kết luận: ≥ 6/18 → "PIc-FC giữ lợi thế trên dữ liệu tác giả"; 1–5 → "một phần"; 0 → "không".
- Báo kèm: PIc-FC/PIc (giá trị của bước FC), PIc-FC/O, thời gian/điểm.

## 4. Hồ sơ
SHA-256 tệp này trong `results/SHA_GIAO_THUC.txt` trước khi chạy. Không commit/push.
