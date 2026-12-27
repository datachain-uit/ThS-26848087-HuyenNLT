# Kết luận đợt 11: PIc-FC với lưới nhân tử mịn

Chạy từ 14:31 đến 18:20 ngày 27/12/2026 (giờ Việt Nam), sau khi giao thức lên GitHub (commit f4f613a). Bảng đầy đủ ở `KET_QUA_DOT11.md`, sinh từ `picfc11.py --bao-cao`. **Dữ liệu dev (QĐ34), không phải kết quả xác nhận.** PIc_min chạy lại trùng đợt 8 (lệch 0). Phủ k xấu nhất: 0,894 với PIc-FC lưới mịn, 0,899 với FCm[QR_GB], đều trên mức dừng 0,88. Năm kết luận đã được đếm lại bằng một đoạn mã riêng từ dữ liệu từng lần chia, kết quả trùng.

## Kết luận theo quy tắc đã khóa

| Mã | Câu hỏi | Kết quả | Mức cần | Kết luận |
|---|---|---|---|---|
| M1 | Lưới mịn cho tập nhỏ hơn lưới cũ? | Trung bình 0,995; nhỏ hơn 1 ở 18/18 ô | ≤ 0,990 và ≥ 16 ô | **Không đạt** |
| M2 | H3 với đối thủ mạnh nhất, pow 0,3? | 1/9 ô | ≥ 6 | **Không đạt** |
| M3 | Nhỏ hơn mọi đối thủ? | 9/18 ô | ≥ 12 | **Không đạt** |
| M4 | H2 với PIc ngưỡng chính xác? | 18/18 ô | ≥ 12 | Đạt |
| M5 | Bước hiệu chỉnh có ích cho QR_GB? | 10/18 ô | ≥ 12 | **Không đạt** |

Hệ quả bắt buộc theo giao thức:
1. **Giữ lưới cũ** (`fcport2.py`), không thử mức mịn khác. Không chạy ba kiểm tra trên lưới mịn, vì `GIAO_THUC_KT_LUOI_MIN.md` chỉ cho chạy khi M1 đạt.
2. Tuyên bố chính vẫn là H2, như sau đợt 8. H3 nhiều khả năng trượt.

## Độ lớn (trung bình nhân qua 9 ô)

| So sánh | pow 0,3 | pow 0,5 |
|---|---|---|
| Lưới mịn / lưới cũ | 0,994 | 0,996 |
| Lưới mịn / PIc_min | 0,913 | 0,916 |
| Lưới mịn / QR_GB | 0,964 | 0,983 |
| FCm[QR_GB] / QR_GB | 0,967 | 0,983 |
| Lưới mịn / O (biết trước k) | 1,103 | 1,018 |

## Đọc thêm (sau khi xem kết quả, chỉ để gợi ý)
1. Lưới thô chỉ làm tập to thêm khoảng 0,5% trên dữ liệu dev, ít hơn mức 1,2–2,8% ở lượt chạy thử trên mô phỏng. Vì vậy lưới không phải lý do PIc-FC chỉ ngang QR_GB. Giới hạn 3 trong `KET_LUAN_DOT9.md` không làm đổi kết luận nào.
2. PIc-FC lưới mịn nhỏ hơn PIc_min ở cả 18 ô (tỉ số 0,838–0,963), nhưng chỉ 10 ô có cận trên CI95 dưới 1.

## Giới hạn
1. CI95 chưa gồm biến thiên do khớp lại mô hình, và 18 ô không độc lập.
2. Đây là lần thứ mười một nhìn vào cùng một bộ dữ liệu dev. Bước tiếp theo là xác nhận trên dữ liệu mới (E1).
3. Trong ba tệp log của đợt này, đường dẫn thư viện trên máy đã được rút gọn thành `.../site-packages/`; nội dung khác giữ nguyên.
