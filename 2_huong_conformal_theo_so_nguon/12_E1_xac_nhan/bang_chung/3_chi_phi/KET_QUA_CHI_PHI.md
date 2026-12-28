# Đo chi phí sinh dữ liệu E1 (dữ liệu thử)

Sinh tự động bởi `do_chi_phi.py`, ngày 27/12/2026. Máy đo: Intel(R) Xeon(R) Processor @ 2.30GHz, một tiến trình; Python 3.12.16. Thời gian ở máy khác sẽ khác.

## SIR, 300 mẫu mỗi cấu hình

| Cấu hình | Giây | Giây suy ra cho 8.010 mẫu | MB sau nén suy ra cho 8.010 mẫu |
|---|---|---|---|
| highSchool, R0 1-15 | 9,2 | 246 | 26,1 |
| highSchool, R0 11-25 | 8,3 | 222 | 26,1 |
| highSchool, R0 21-35 | 7,7 | 206 | 25,4 |
| sfhh, R0 1-15 | 6,3 | 168 | 14,3 |
| sfhh, R0 11-25 | 4,9 | 131 | 13,5 |
| sfhh, R0 21-35 | 5,5 | 147 | 13,3 |
| bkFratB, R0 1-15 | 1,0 | 27 | 3,2 |
| bkFratB, R0 11-25 | 0,9 | 24 | 2,7 |
| bkFratB, R0 21-35 | 0,5 | 13 | 2,4 |

Cả khối SIR (9 cấu hình, 30 thế giới và một tập huấn luyện 21.200 mẫu mỗi cấu hình): khoảng **10,7 CPU-giờ**, **4,1 GB** sau nén.

## LFR, một thế giới thử, ba mẻ 8.010 mẫu

| Cấu hình | Giây cho ba mẻ | MB cho ba mẻ |
|---|---|---|
| μ = 0,1, SI | 6,4 | 1,83 |
| μ = 0,1, IC | 4,4 | 1,83 |
| μ = 0,3, SI | 3,9 | 1,86 |
| μ = 0,3, IC | 4,7 | 1,86 |

Cả khối LFR (4 cấu hình, 30 thế giới): khoảng **0,16 CPU-giờ**, **0,22 GB**. Chỉ gồm mô phỏng lan truyền, chưa gồm tính đặc trưng và khớp bộ chấm điểm.
