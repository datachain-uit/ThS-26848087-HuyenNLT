# Kết luận đợt 9: bước hiệu chỉnh K nhân tử cho mọi hàm điểm

Chạy từ 23:55 ngày 24/12 đến 02:52 ngày 25/12/2026 (giờ Việt Nam), sau khi giao thức lên GitHub (commit f4c94f4). Bảng đầy đủ ở `KET_QUA_DOT9.md`, sinh từ `picfc9.py --bao-cao`. **Dữ liệu dev (QĐ34), không phải kết quả xác nhận.** Bốn bản lấy max trùng đợt 8 (lệch 0). Phủ k xấu nhất của mọi bản FC ≥ 0,900. Năm kết luận đã được đếm lại bằng một đoạn mã riêng, kết quả trùng.

## Kết luận theo quy tắc đã khóa

| Mã | Câu hỏi | Kết quả | Mức cần | Kết luận |
|---|---|---|---|---|
| V1 (chính) | FC[QR_GB] nhỏ hơn chính QR_GB? | 7/18 ô | ≥ 12 | **Không đạt** |
| V2 | H3 có cơ hội đạt với FC[QR_GB]? | 0/9 ô | ≥ 6 | **Không đạt** |
| V3 | Dùng được cho mọi điểm? | Union 17/18; QR 11/18; QR_GB 7/18; QR_GBr 18/18 | cả bốn ≥ 12 | **Không đạt** (2/4 điểm) |
| V4 | Đề nghị thay bản đóng băng? | 4/18 ô | ≥ 12 | **Không đạt** |
| V5 | Lợi ích đến từ bước full conformal? | 15/18 ô | ≥ 12 | Đạt |

Hệ quả bắt buộc theo giao thức:
1. Không tuyên bố bước hiệu chỉnh cải thiện được mô hình mạnh nhất.
2. Giữ kết luận đợt 8: H3 nhiều khả năng trượt.
3. Không viết "dùng được cho mọi điểm". Chỉ nêu Union và QR_GBr.
4. **Giữ PIc-FC2 làm bản đóng băng.**

## Độ lớn (trung bình nhân qua 9 ô)

| Điểm | FC/MAX, pow 0,3 | FC/MAX, pow 0,5 | FC/PIc-FC2, pow 0,3 | FC/PIc-FC2, pow 0,5 |
|---|---|---|---|---|
| Union | 0,896 | 0,919 | 1,139 | 1,214 |
| QR tuyến tính | 0,970 | 0,990 | 1,086 | 1,034 |
| QR_GB | 0,973 | 0,989 | 1,004 | 1,001 |
| QR_GBr | 0,838 | 0,907 | 0,997 | 1,003 |

## Đọc thêm (sau khi xem kết quả, chỉ để gợi ý)
1. **Điểm càng tốt thì bước hiệu chỉnh càng ít giúp.** Mức giảm lớn ở QR_GBr và Union, nhỏ ở QR_GB.
2. **Ba mô hình gradient boosting cho tập gần bằng nhau sau bước hiệu chỉnh** (FC[QR_GB], FC[QR_GBr] và PIc-FC2 chênh trung bình dưới 0,5%), trong khi cách lấy max cho QR_GBr lớn hơn QR_GB rõ rệt. Có thể ích lợi của bước này là làm kết quả bớt phụ thuộc vào cách chọn điểm. Đây là giả thuyết nảy ra từ dữ liệu, phải kiểm trên dữ liệu mới.
3. **Ở pow 0,5 dư địa còn ít:** FC[QR_GB] chỉ lớn hơn phương pháp biết trước k (O) trung bình 2,4%. Ở pow 0,3 còn 11,4%.

## Giới hạn
1. CI95 chưa gồm biến thiên do khớp lại mô hình, và 18 ô không độc lập.
2. Đây là đợt thứ chín trên cùng dữ liệu dev. Không nên thiết kế thêm biến thể hiệu chỉnh dựa trên dữ liệu này; bước tiếp theo là xác nhận trên dữ liệu mới (E1).
3. Phát hiện ngày 25/12, sau khi có kết quả: bộ giải (`fcport2.py`) chọn nhân tử trên lưới có hai mức cạnh nhau cách 8,7% và làm tròn lên, nên các bản FC có thể to hơn mức cần. Các bản lấy max không chịu hao hụt này. Kết luận theo quy tắc đã khóa ở trên giữ nguyên; đợt 11 kiểm lại PIc-FC và FC[QR_GB] với lưới mịn hơn.
