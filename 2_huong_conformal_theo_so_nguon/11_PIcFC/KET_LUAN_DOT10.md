# Kết luận đợt 10: phủ dư và số nhóm hiệu dụng

Chạy từ 18:20 ngày 27/12 đến 00:51 ngày 28/12/2026 (giờ Việt Nam), sau khi giao thức lên GitHub (commit f4f613a). Bảng đầy đủ ở `KET_QUA_DOT10.md`, sinh từ `dot10_so_nhom_hieu_dung.py --bao-cao`. **Mô phỏng, thăm dò (QĐ41), không phải kết quả xác nhận.** Đủ 92/92 cấu hình.

## Kết luận theo quy tắc đã khóa

| Mã | Câu hỏi | Lưới mịn | Lưới gốc | Kết luận |
|---|---|---|---|---|
| L1 | D(n_k, K_hd) dự báo đúng phủ của PIc-FC? | Lệch trung bình 0,46 điểm (cần ≤ 0,60); 47/48 cấu hình | 0,39 điểm; 70/72 | Đạt cả hai |
| L2 | K_hd dự báo tốt hơn K thật và tốt hơn hằng số tốt nhất? | Hiệu sai số −1,04 [−1,43; −0,71] và −0,70 [−0,95; −0,46] | −0,92 [−1,21; −0,65] và −0,65 [−0,86; −0,44] | Đạt cả hai |
| L3 | Số nhóm tương đương K* không đổi theo cỡ mẫu? | 11/16 bộ (cần 12) | 12/24 (cần 18) | **Không đạt cả hai** |
| L4 | D(n_k, K) dự báo phủ của PIc? | 60/72 cấu hình (cần 65), không phụ thuộc lưới | | **Không đạt** |
| L5 | Phát biểu G ở mô hình khối? | Lệch trung bình 0,24 điểm; 12/12 | | Đạt |

Hệ quả theo giao thức:
1. L1 và L2 đạt ở lưới mịn, nên quan sát F được viết như **một quy luật thực nghiệm trong mô phỏng**: phủ dư của PIc-FC đi theo số nhóm mà mô hình còn phân vân khi nhìn x, không theo tổng số nhóm K. F không phải hệ quả của lưới thô.
2. L3 trượt, nên **không** viết rằng số nhóm tương đương là một hằng số không phụ thuộc cỡ mẫu.
3. L4 trượt, nên **không** viết rằng công thức với K thật dự báo chính xác phủ của cách lấy max. Công thức này chỉ đúng khi các nhóm cùng phân phối.
4. L5 đạt: phát biểu G khớp mô phỏng trong sai số của bộ giải. Chứng minh do học viên viết.

## Đọc thêm (sau khi xem kết quả, chỉ để gợi ý)
1. **L4 trượt theo một chiều.** Phủ của PIc trừ công thức nằm từ −0,2 đến +4,5 điểm, trung bình +1,1. 12 cấu hình trượt đều vì PIc phủ **nhiều hơn** công thức. Lệch lớn nhất (4,1–4,5 điểm) ở σ = 0,3, mô hình sai, n_k = 240.
2. **L3 sát mức cần ở lưới mịn.** Một bộ (K = 5, σ = 2,5, mô hình sai) có tỉ số 1,5004, vừa vượt mức 1,50. Lấy lại mẫu theo bộ dữ liệu 2.000 lần thì chỉ 12,5% số lần đủ 12 bộ, nên kết luận "không đạt" không phải do một bộ sát biên.
3. **1/max p** dự báo tốt hơn K_hd ở lưới mịn (0,31 so với 0,46) nhưng kém hơn ở lưới gốc (0,55 so với 0,39). Không đổi cách đo đã khóa.
4. **Kích thước PIc-FC/PIc** (lưới gốc): 0,82–1,04 khi K = 5; 0,77–0,99 khi K = 15; 0,75–0,98 khi K = 30. PIc-FC lớn hơn hoặc bằng PIc ở 9/72 cấu hình, đều có K = 5 và k khó đoán.

## Đếm lại độc lập
Năm tiêu chí được tính lại từ `results/dot10_lo*.jsonl` bằng một đoạn mã riêng, kết luận trùng. Riêng bộ sát biên ở L3, lần đếm đầu dùng sai số tính toán 10⁻³ nên ra 12/16; tính lại với sai số 10⁻¹⁰ thì ra 11/16, trùng script.

## Giới hạn
1. Quan sát F được đặt ra sau khi xem đợt 7. Đợt 10 dùng seed và cấu hình mới nhưng cùng một họ mô phỏng, tín hiệu về k một chiều.
2. Dữ liệu dev trên đồ thị không phân biệt được F với một hằng số, vì số nhóm hiệu dụng ở đó chỉ từ 6,8 đến 10,5. Phần kiểm trên đồ thị là phân tích thăm dò P2 của E1.
3. K = 30 chỉ chạy lưới gốc.
4. Các cấu hình cùng K, σ và mô hình không độc lập hoàn toàn, nên CI của L2 có thể hẹp hơn thực tế.
5. Lô 1 bị hệ thống dừng hai lần (20:49 và 20:52 ngày 27/12) vì thiếu RAM khi chạy song song. Các cấu hình đã xong được giữ, 20 cấu hình còn lại chạy tiếp từ 22:51 bằng cùng script và cùng seed; không cấu hình nào bị trùng hay thiếu.
