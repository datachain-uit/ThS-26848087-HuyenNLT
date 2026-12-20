# PI_X trên dữ liệu tác giả — giao thức thăm dò (lập 16/12/2026)

**Trạng thái: THĂM DÒ, không phải xác nhận** (QĐ19, QĐ27). Mục đích: kiểm xem quy tắc plug-in có hiệu chỉnh (PI_X) — ứng viên thay A1/A2 cho trục A (QĐ28) — có giữ được lợi thế trên đầu ra SD-STGCN của Jian et al. hay không, trước khi đưa vào thiết kế v2.

## 1. Dữ liệu
- 3 đồ thị (highSchool, sfhh, bkFratB) × 3 dải R0 (1-15, 11-25, 21-35), SIR, k = 1..15, đầu ra `res.pickle` có sẵn. 9 cấu hình × pow ∈ {0,3; 1,0} = **18 ô**.
- Thứ tự nút: xác suất nguồn của SD-STGCN trong tập nhiễm I, giảm dần (ổn định).
- Họ tập lồng nhau: m ≤ |I| → top-m trong I; m = |I| + 1 → toàn đồ thị V. Độ sâu d = vị trí của nguồn thứ qneed(k); nếu một nguồn cần thiết nằm ngoài I thì d = |I| + 1.
- **Kích thước:** size(m) = m nếu m ≤ |I|, = n (số nút đồ thị) nếu m > |I|. Báo tỉ lệ mẫu có nguồn nằm ngoài I.

## 2. Chia dữ liệu (mỗi cấu hình)
- ktr = 1 400 mẫu (seed 20261118, như J-K5): huấn luyện bộ phân loại k (RandomForest trên đặc trưng `jk.feats`).
- X = 1 800 mẫu tiếp theo (phân tầng theo k, seed 9100): học hình dạng PI_X, hồi quy phân vị của P_bigX, chọn α_K của NAPS_bestX.
- Phần còn lại (pool): B = 20 lần xoay vòng, mỗi lần chia đôi cal/test phân tầng theo k (seed 9200 + r).

## 3. Phương pháp (α = 0,10)
- O (biết k), Union, Union-norm (Union trên d/|I|, m = ⌈|I|·max_k q_k⌉), NAPS (0,02; 0,08), NAPS_bestX (α_K chọn trên X), P_bigX (ALT1-P: hồi quy phân vị trên X, dịch Mondrian theo k trên cal, lấy max), **PI_X** (hình dạng "ratio" học trên X; nhân tử Lagrange plug-in; họ m_t lồng nhau; hiệu chỉnh Mondrian theo k trên cal, lấy max).
- Hàm phân vị chuẩn: r = ⌈(n+1)(1−α)⌉, r > n → +∞.

## 4. Tiêu chí (khóa trước khi chạy)
- **Hợp lệ:** phủ theo từng k (trung bình 20 lần xoay vòng) ≥ 0,88 với mọi k.
- **Hiệu quả:** tỉ số kích thước ghép cặp (trung bình kích thước của mỗi mẫu test qua các lần nó nằm trong test; tỉ số của hai trung bình) có cận trên CI95 bootstrap (2 000 lần, lấy lại theo mẫu) **< 0,90 so với cả NAPS_bestX và Union**.
- Một ô **đạt** khi PI_X hợp lệ và đạt hiệu quả.
- **Kết luận:** ≥ 6/18 ô đạt → "giữ lợi thế trên dữ liệu tác giả"; 1–5 → "một phần"; 0 → "không giữ".
- Báo kèm (không thuộc tiêu chí): tỉ số PI_X/Union-norm, PI_X/P_bigX, PI_X/O; nhóm k quyết định ngưỡng.

## 5. Hồ sơ
- SHA-256 của tệp này ghi trong `results/SHA_GIAO_THUC.txt` trước khi chạy; báo cáo sinh tự động ghi SHA của code.
