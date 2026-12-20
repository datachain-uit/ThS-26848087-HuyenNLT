# H-Bc1 — giao thức thăm dò (lập 16/12/2026)

**Trạng thái: THĂM DÒ, không phải xác nhận.** Thực hiện theo Review 13/12/2026, Mục 7.3 và QĐ20, QĐ27. Kết quả chỉ dùng để chọn B-c hay B-b cho thiết kế v2; không trích dẫn như kết quả xác nhận.

## 1. Câu hỏi
Phương pháp gốc G (Jian et al., AAAI 2026) và NAPS (KSU\*, α_K = 0,02, α_T = 0,08) có thiếu phủ có hệ thống theo lớp kích thước cộng đồng chứa nguồn không?

## 2. Dữ liệu (bộ dev cho H-Bc1)
- 3 đồ thị của tác giả (highSchool, sfhh, bkFratB) × 3 dải R0 (1-15, 11-25, 21-35), SIR, đầu ra SD-STGCN có sẵn (`res.pickle`). 10 seed chia dữ liệu: 9000–9009.
- LFR n = 1 000, μ ∈ {0,1; 0,3} (đồ thị `lfr_mu0.1_0`, `lfr_mu0.3_0` trong `3_D1_D2_uoc_luong_so_nguon/data`), cơ chế SI và IC, k = 1..15, vùng nhiễm 5% số nút, bộ chấm điểm HGB cấu trúc như J-K10. 10 thế giới mô phỏng: seed 9000–9009, mỗi thế giới 3 000 ảnh chụp.
- Lưu ý: bản nháp khung v2 (24/11) từng xếp 3 đồ thị của tác giả vào bộ xác nhận. H-Bc1 dùng chúng theo chỉ định Mục 7.3 của cô; nếu cô giữ cách chia đó, phải chọn lại bộ xác nhận cho E1.

## 3. Phân hoạch cộng đồng (chỉ dùng đồ thị, không dùng thông tin cascade)
- Louvain (networkx, seed 0) và Leiden (leidenalg, RBConfiguration, seed 0), γ ∈ {0,5; 1; 2} → 6 phân hoạch mỗi đồ thị.
- 3 lớp kích thước: xếp cộng đồng theo kích thước tăng dần, gán lần lượt vào lớp "nhỏ", "vừa", "lớn" sao cho mỗi lớp chứa xấp xỉ 1/3 số nút (theo tích lũy số nút; cộng đồng vắt qua ranh giới thuộc lớp mà phần lớn nút của nó rơi vào).
- Đối chứng: phân hoạch ngẫu nhiên giữ nguyên phân phối kích thước cộng đồng (hoán vị nhãn cộng đồng giữa các nút, seed 0), gán lớp theo cùng quy tắc.

## 4. Nhóm
- k = 1: nhóm = lớp cộng đồng chứa nguồn (3 nhóm rời nhau).
- k ≥ 2: nhóm chồng lấn "có ít nhất một nguồn thuộc lớp c" (3 nhóm).
- Tổng 6 nhóm cho mỗi cấu hình; báo số mẫu kiểm tra mỗi nhóm.

## 5. Đo
- Phủ: recall ≥ pow, pow = 0,3, α = 0,10. Dữ liệu tác giả: hàm điểm recall của tác giả, tập = {v : điểm ≤ ngưỡng}. LFR: không gian độ sâu như J-K10.
- G: một ngưỡng biên trên tập cal. NAPS: như `jk5.py` (K̂ Mondrian mức 0,02 trên kcal ∪ cal; ngưỡng mức 0,08; K̂ rỗng → mọi k).
- Chia: dữ liệu tác giả — ktr 1 400, kcal 600 (cố định, seed 20261118 như J-K5), phần còn lại chia đôi cal/test theo từng seed. LFR — ktr 20%, kcal 10%, còn lại chia đôi cal/test.
- Hàm phân vị chuẩn (r > n → +∞). Không đo kích thước tập trong H-Bc1.
- Một **cấu hình** = (bộ dữ liệu, phân hoạch). Số cấu hình: (9 + 4) × 6 = 78. Phủ mỗi nhóm = trung bình trên 10 seed (gộp số đếm).

## 6. Quy tắc đọc (khóa trước khi chạy)
Theo Mục 7.3 của cô, áp dụng cho **G**:
- (R1) phủ ở lớp xấu nhất < 0,85 ở ít nhất 2/3 số cấu hình; **và**
- (R2) khoảng cách biến mất với phân hoạch ngẫu nhiên: trong số các cấu hình thỏa R1, ít nhất 2/3 có phủ lớp xấu nhất dưới phân hoạch ngẫu nhiên ≥ 0,85.
- R1 và R2 cùng đạt → chọn **B-c** cho E1; ngược lại → **B-b**.

Phân tích phụ (không đổi quy tắc trên, ghi rõ là phụ): vì G thiếu phủ mạnh theo k (đặc biệt k = 1), R1 có thể đạt do hiệu ứng k chứ không do cộng đồng. Do đó báo thêm:
- (P1) Khoảng cách giữa các lớp của cùng một tập k: Δ = max_c phủ − min_c phủ, cho phân hoạch thật và ngẫu nhiên, với G và NAPS; tách k = 1 và k ≥ 2.
- (P2) Với NAPS (hợp lệ theo k): số cấu hình có lớp xấu nhất < 0,85 dưới phân hoạch thật so với ngẫu nhiên.
- Cận Wilson 95% cho mỗi nhóm.

## 7. Hồ sơ
- SHA-256 của tệp này và `hbc1.py` ghi trong báo cáo sinh tự động. Kết quả commit ngay trong ngày chạy.
