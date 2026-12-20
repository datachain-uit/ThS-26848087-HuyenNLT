# B-b — giao thức thăm dò (lập 16/12/2026)

**Trạng thái: THĂM DÒ, không phải xác nhận.** Theo kết luận H-Bc1 (16/12: chọn B-b theo quy tắc Mục 7.3) và QĐ20. Câu hỏi: thứ tự nút có dùng cấu trúc cộng đồng có cho tập dự đoán **gọn hơn về cấu trúc** mà không lớn hơn đáng kể và vẫn hợp lệ theo từng k không?

## 1. Dữ liệu
- 9 cấu hình tác giả (highSchool, sfhh, bkFratB × R0 1-15, 11-25, 21-35), SIR, k = 1..15, đầu ra SD-STGCN. pow = 0,3 (chính) và 1,0 (phụ).
- Phân hoạch (chỉ dùng đồ thị): Louvain γ = 1 và Leiden γ = 1 (seed 0, như H-Bc1). Đối chứng: phân hoạch ngẫu nhiên giữ phân phối kích thước (hoán vị nhãn của Leiden γ = 1, seed 0).
- Cách đếm kích thước: min(m, |I|), có assert nguồn ⊂ I (QĐ29).

## 2. Họ thứ tự
- Điểm nút s_v = xác suất nguồn của SD-STGCN. Điểm cộng đồng c(C) = Σ_{v ∈ C ∩ I} s_v.
- Khóa xếp hạng z_v(β) = (1 − β)·hạng phần trăm của s_v trong I + β·hạng phần trăm của c(C(v)) trong các cộng đồng chạm I; xếp z giảm dần, hòa → s_v giảm dần.
- β ∈ {0; 0,25; 0,5; 0,75; 1}. β = 0 là thứ tự gốc. Mỗi β cho một họ top-m lồng nhau.

## 3. Chia dữ liệu và hiệu chỉnh (mỗi cấu hình)
- ktr = 1 400 (seed 20261118) cho bộ phân loại k (dùng bởi NAPS); X = 1 800 (seed 9100, phân tầng theo k) để chọn β; pool còn lại: B = 20 lần xoay vòng chia đôi cal/test (seed 9200 + r).
- Chọn β̂ trên X (chéo 2 nửa, Union): β có **trung bình số cộng đồng chạm tới nhỏ nhất** trong các β có kích thước trung bình ≤ 1,05 × kích thước của β = 0. β cố định trước khi chạm pool.
- Phương pháp hiệu chỉnh: Union (Mondrian theo k, lấy max) và NAPS (0,02; 0,08), α = 0,10. Tính hợp lệ giữ nguyên vì thứ tự là hàm cố định của (x, G) và β chọn trên X tách khỏi pool.

## 4. Chỉ số (trên tập triển khai của mỗi mẫu test)
- size; **ncomm** = số cộng đồng (của phân hoạch đang xét) mà tập chạm tới; **ncc** = số thành phần liên thông của đồ thị con cảm sinh bởi tập; phủ theo từng k.

## 5. Tiêu chí (khóa trước khi chạy) — cho Union, pow = 0,3, phân hoạch thật
Một (cấu hình, phân hoạch) **đạt** khi đồng thời:
- (V) phủ theo từng k (trung bình 20 lần) ≥ 0,88 với mọi k;
- (C) tỉ số ncomm trung bình (β̂ / β = 0) có cận trên CI95 bootstrap (theo mẫu, 2 000 lần) ≤ 0,80;
- (S) tỉ số kích thước (β̂ / β = 0) có cận trên CI95 ≤ 1,05.
**Kết luận:** ≥ 2/3 trong 18 cặp (9 cấu hình × 2 phân hoạch) đạt **và** với phân hoạch ngẫu nhiên số cặp đạt (C) ≤ 1/3 của 9 → "B-b có giá trị về cấu trúc, đưa vào E1"; chỉ phân hoạch thật đạt < 2/3 → "không đủ bằng chứng"; nếu phân hoạch ngẫu nhiên cũng đạt như thật → "lợi ích không do cộng đồng".
- Báo kèm: ncc, NAPS, pow = 1,0, β̂ đã chọn.

## 6. Hồ sơ
SHA-256 tệp này ghi trong `results/SHA_GIAO_THUC.txt` trước khi chạy.
