# PI-cond — quy tắc plug-in có điều kiện, kèm đặc trưng cộng đồng (lập 16/12/2026)

**Trạng thái: THĂM DÒ, không phải xác nhận** (QĐ19). Nối tiếp `9_PIX_du_lieu_tac_gia` (PI_X: 1/18 ô; P_bigX thắng PI_X). Giả thuyết: PI_X thua vì ước lượng F_k(m | x) chỉ qua phân phối biên của d/|I| theo k (bỏ qua x), và vì dữ liệu học hình dạng ít (120 mẫu/k).

## 1. Dữ liệu
- 9 cấu hình tác giả (highSchool, sfhh, bkFratB × R0 1-15, 11-25, 21-35), SIR, k = 1..15, pow ∈ {0,3; 1,0} → 18 ô. Thứ tự nút: xác suất SD-STGCN trong I. Kích thước = min(m, |I|) (QĐ29; assert nguồn ⊂ I).
- Chia mỗi cấu hình như `9_PIX`: ktr 1 400 (seed 20261118), X 1 800 (seed 9100, 120/k), pool còn lại, 20 lần xoay vòng cal/test (seed 9200 + r).
- **X+** = X của cấu hình đang xét ∪ toàn bộ mẫu của 2 cấu hình còn lại cùng đồ thị (dải R0 khác; tập mẫu độc lập với pool của cấu hình đang xét). p̂(k|x) của mọi mẫu tính bằng bộ phân loại k của cấu hình đang xét.

## 2. Mô hình phân phối có điều kiện
- Ĝ(m | x, k) ≈ P(d ≤ m | x, k): HistGradientBoostingClassifier (max_iter 300, lr 0,05, seed 0) trên các cặp (mẫu, m) với m ∈ lưới 24 điểm của u = m/|I| ∈ (0, 1]; nhãn 1{d ≤ m}; đặc trưng: `jk.feats` (19), |I|, tổng xác suất SD-STGCN trong I, xác suất lớn nhất, p̂(·|x) (15), k, u, m; ràng buộc đơn điệu tăng theo u và m.
- F_k(m | x) = Ĝ(m | x, k) với m = 0..|I| (m ≥ |I| → 1; m = 0 → 0), làm đơn điệu bằng max tích lũy.
- **Đặc trưng cộng đồng** (Leiden γ = 1, seed 0, chỉ dùng đồ thị): số cộng đồng I chạm tới, entropy phân bố I theo cộng đồng, tỉ lệ lớn nhất, số cộng đồng có ≥ 2 nút nhiễm. **Đối chứng:** cùng đặc trưng tính trên phân hoạch ngẫu nhiên (hoán vị nhãn Leiden, seed 0).

## 3. Phương pháp (α = 0,10)
- Baseline: O, Union, NAPS_bestX (α_K chọn trên X), P_bigX (QR trên X), **P_bigX+** (QR trên X+), PI_X (hình dạng ratio trên X, như `9_PIX`).
- **PIc** (chính, trục A): quy tắc plug-in m_t(x) = argmax_m [t·Σ_k μ_k w_k(x) F_k(m|x) − min(m,|I|)], w_k = p̃_k/π̃_k; Ĝ học trên X+ không có đặc trưng cộng đồng; μ học trên X; hiệu chỉnh Mondrian theo k trên cal + max (như `9_PIX`).
- PIc_own: như PIc nhưng Ĝ chỉ học trên X (ablation ngân sách).
- **PIc_comm** (chính, trục B): như PIc, Ĝ có thêm đặc trưng cộng đồng thật. PIc_rcomm: đặc trưng cộng đồng ngẫu nhiên.

## 4. Tiêu chí (khóa trước khi chạy)
Hợp lệ: phủ theo từng k (trung bình 20 lần xoay vòng) ≥ 0,88. Tỉ số kích thước ghép cặp với CI95 bootstrap theo mẫu (2 000 lần), như `9_PIX`.
- **Trục A — PIc đạt một ô** khi hợp lệ, cận trên CI95 < 0,90 so với Union và NAPS_bestX, **và** cận trên CI95 < 1,00 so với P_bigX+. Kết luận: ≥ 6/18 → "PIc giữ lợi thế trên dữ liệu tác giả"; 1–5 → "một phần"; 0 → "không".
- **Trục B — đặc trưng cộng đồng có ích** khi PIc_comm/PIc có cận trên CI95 < 0,97 ở ≥ 6/18 ô **và** PIc_rcomm/PIc có cận trên CI95 < 0,97 ở ≤ 2/18 ô; nếu PIc_rcomm cũng đạt nhiều như PIc_comm → "lợi ích không do cộng đồng"; ngược lại → "không có ích".
- Báo kèm: PIc/O, PIc/PI_X, PIc_own/PIc, nhóm k quyết định.

## 5. Hồ sơ
SHA-256 tệp này ghi trong `results/SHA_GIAO_THUC.txt` trước khi chạy. Không commit/push.
