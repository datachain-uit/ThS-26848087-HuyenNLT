# Kết luận đợt 8: đối thủ QR mạnh, PIc ngưỡng mịn, bản tách mẫu

Chạy từ 22:18 ngày 23/12 đến 00:30 ngày 24/12/2026 (giờ Việt Nam), sau khi giao thức lên GitHub (commit 71bf21a, bản đang chạy 54b65b4). Bảng đầy đủ ở `KET_QUA_DOT8.md`, sinh từ `picfc8.py --bao-cao`. **Dữ liệu dev (QĐ34), không phải kết quả xác nhận.** Tái lập đợt 5: lệch 0 ở cả ba phương pháp. Bốn kết luận đã được đếm lại bằng một đoạn mã riêng đọc từ `picfc8_mau_*.npz`, kết quả trùng.

## Kết luận theo quy tắc đã khóa

| Mã | Câu hỏi | Kết quả | Mức cần | Kết luận |
|---|---|---|---|---|
| Q1 | Nhỏ hơn hẳn đối thủ mạnh nhất, pow 0,3 (H3) | 1/9 ô | ≥ 6/9 | **Không đạt** |
| Q2 | Nhỏ hơn mọi đối thủ | 8/18 ô | ≥ 12/18 | **Không đạt** |
| Q3 | Khớp trong full conformal nhỏ hơn khớp trên dữ liệu riêng | 18/18 ô | ≥ 12/18 | Đạt |
| Q4 | Nhỏ hơn PIc dùng ngưỡng mịn (H2) | 18/18 ô | ≥ 12/18 | Đạt |

Hệ quả bắt buộc theo giao thức:
1. **H3 nhiều khả năng trượt ở E1.** Tuyên bố chính chỉ còn H2. Phải báo trong thiết kế v2.
2. **Không viết "nhỏ hơn mọi đối thủ".** Hồi quy phân vị bằng gradient boosting (QR_GB) ngang PIc-FC2.

## Độ lớn

| Tỉ số kích thước của PIc-FC2 so với | pow 0,3: trung bình nhân (nhỏ nhất – lớn nhất) | pow 0,5 |
|---|---|---|
| PIc_min | 0,918 (0,880–0,957) | 0,920 (0,842–0,968) |
| Bản nhỏ hơn trong TACH, TACH_X | 0,930 (0,865–0,964) | 0,945 (0,897–0,981) |
| QR_GB | 0,969 (0,908–1,018) | 0,987 (0,925–1,025) |
| Đối thủ nhỏ nhất b* | 0,971 (0,926–1,018) | 0,989 (0,933–1,025) |
| O (biết k) | 1,109 (1,064–1,154) | 1,022 (0,980–1,052) |

- QR_GB cho tập nhỏ hơn PIc-FC2 ở 4/18 ô: sfhh R21–35 (pow 0,3 và 0,5), sfhh R11–25 (pow 0,5), bkFratB R21–35 (pow 0,5). Mức chênh 0,3–2,5%, CI95 đều chứa 1.
- QR_GB cũng nhỏ hơn PIc_min, trung bình 5–7%.
- Phủ k xấu nhất của PIc-FC2: 0,898–0,914. Mọi phương pháp trong bảng đều được hiệu chỉnh theo từng k.

## Vì sao khác đợt 5
Ở đợt 5, H3 đạt 9/9 vì đối thủ là QR tuyến tính, trong khi mô hình F của PIc-FC là gradient boosting. Khi QR dùng cùng loại mô hình, phần lớn lợi thế mất đi. Kết luận H3 của đợt 5 không được trích riêng.

PIc dùng lưới 160 mức chỉ làm PIc lớn thêm 0,4–1,4%, nên H2 không phụ thuộc vào lỗi này.

## Cần nói rõ khi dùng
1. Theo CI95 hiệu chỉnh Nadeau–Bengio, chỉ 9/18 ô có cận trên của PIc-FC2/PIc_min dưới 1, và 3/18 ô so với bản tách mẫu. Hướng nhất quán ở cả 18 ô, nhưng từng ô riêng lẻ chưa chắc.
2. CI này chưa gồm biến thiên do khớp lại F, và 18 ô không độc lập (chung 3 đồ thị, 9 bộ dữ liệu).
3. PIc-FC2 được chọn trên chính dữ liệu dev này. E1 trên dữ liệu mới mới là phép kiểm tra.
4. QR_GB cũng có bảo đảm phủ theo từng k. Bài báo phải trả lời vì sao dùng PIc-FC thay cho QR_GB; đợt này chưa có câu trả lời.
