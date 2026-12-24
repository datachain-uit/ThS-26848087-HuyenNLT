# Kết luận đợt 7: PIc-FC có lợi khi nào

Chạy từ 22:18 ngày 23/12 đến 01:23 ngày 24/12/2026 (giờ Việt Nam), sau khi giao thức lên GitHub (commit beb682d, bản đang chạy 54b65b4). Bảng đầy đủ ở `KET_QUA_DOT7A.md` và `KET_QUA_DOT7B.md`. **Thăm dò, không phải kết quả xác nhận.** Phần 7A là mô phỏng: 48 cấu hình × 200 bộ dữ liệu. Năm kết luận G1–G5 đã được đếm lại bằng một đoạn mã riêng, với seed bootstrap khác, kết quả trùng.

## Kết luận theo quy tắc đã khóa

| Giả thuyết | Ủng hộ | Mức cần | Kết luận |
|---|---|---|---|
| G1. Lợi hơn khi ít mẫu | 6/12 (ngược rõ: 3) | ≥ 8/12 | Không ủng hộ |
| G2. Lợi hơn khi nhiều nhóm (K = 15 so với 5) | 12/12 | ≥ 8/12 | Ủng hộ |
| G3. Lợi hơn khi k dễ đoán từ x | 16/16 | ≥ 11/16 | Ủng hộ |
| G4. Lợi hơn khi mô hình sai | 0/6 (ngược rõ: 6) | ≥ 4/6 | Không ủng hộ; số liệu theo hướng ngược |
| G5. Khớp trong full conformal nhỏ hơn khớp trên dữ liệu riêng | 40/48 | ≥ 32/48 | Ủng hộ |

Phủ: 0/480 cặp (cấu hình, k) của PIc-FC2 có trung bình + 3 sai số chuẩn dưới 0,90 (đạt yêu cầu).

7B, dữ liệu dev, 9 cấu hình: Spearman giữa số nhóm hiệu dụng và PIc-FC2/PIc là 0,60 (pow 0,3) và 0,13 (pow 0,5). Cả hai dương như dự đoán đã khóa, nhưng ở pow 0,5 gần như không có liên hệ.

## Đọc kết quả
- **Cơ chế khớp với cách hiểu ban đầu:** PIc dùng một ngưỡng chung nên một nhóm khó làm tập to ra ở mọi điểm. PIc-FC chỉ nới ở các điểm mà mô hình cho là thuộc nhóm đó, nên cần đoán được k ở mức nào đó mới có lợi.
- **Độ lớn trong mô phỏng:** K = 15 và k dễ đoán (σ = 0,5) thì PIc-FC2/PIc từ 0,832 đến 0,903. K = 5 và k khó đoán (σ = 4) thì từ 1,004 đến 1,028.
- **PIc-FC2 không phải lúc nào cũng tốt hơn PIc.** Tỉ số có cận dưới CI95 trên 1 ở 7/48 cấu hình, đều là K = 5, σ = 4; mức thua tới 2,8%. Khi báo cáo phải nêu trường hợp này.
- **Mô hình sai làm giảm lợi ích**, trung vị hiệu tỉ số 0,021. Không được viết rằng PIc-FC bù được cho mô hình kém.

## Giới hạn
1. G2 và G3 được viết sau khi xem lượt chạy thử, nên đây là lặp lại trên seed mới, không phải phép thử mù.
2. Mô phỏng một chiều tín hiệu, một họ phân phối. Kết luận nói về cơ chế, không thay cho đồ thị thật.
3. Ở 7B, số nhóm hiệu dụng gần như xếp theo đồ thị (highSchool thấp nhất, bkFratB cao nhất), nên không tách được tác động của "k khó đoán" với khác biệt giữa ba đồ thị.
4. Mô phỏng không có QR.
