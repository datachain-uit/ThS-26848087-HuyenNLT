# Giao thức đợt 10 (THĂM DÒ, mô phỏng): phủ dư và số nhóm hiệu dụng

Viết ngày 25/12/2026, push trước khi chạy (QĐ36). Không phải thí nghiệm xác nhận của luận văn (QĐ34). Công thức của PIc-FC không đổi. Không dùng dữ liệu đồ thị nào, không dùng dữ liệu mới của E1.

## Câu hỏi
Khi số nguồn k ẩn, các phương pháp lấy ngưỡng lớn nhất qua K nhóm luôn phủ dư. Nếu các nhóm cùng phân phối, phủ kỳ vọng là

D(n, K) = E[max của K biến Beta(r, n + 1 − r)], r = ⌈(n + 1)(1 − α)⌉.

**Giả thuyết F:** PIc-FC cũng trả cái giá này, nhưng chỉ trên **số nhóm hiệu dụng** K_hd, tức số giá trị k mà mô hình còn phân vân khi nhìn x, chứ không trên cả K nhóm. K_hd = trung bình của 1/Σ_k p̂_k(x)², với p̂ là trọng số của mô hình (0,9·p̂_k + 0,01, chuẩn hóa tổng bằng 1), tính trên 6.000 mẫu tổng thể trước khi hiệu chỉnh.

**Phát biểu G (trường hợp đúng chính xác theo lý thuyết, chứng minh học viên viết):** nếu x cho biết đúng khối gồm m nhóm chứa k, trong khối các nhóm không phân biệt được, và bộ giải tìm đúng nhân tử nhỏ nhất, thì phủ của PIc-FC bằng D(n, m). Khi đó 1/Σp² = m.

## Hai bản lưới
Bộ giải `fcport2.py` chọn nhân tử trên lưới 193 mức, hai mức cạnh nhau cách 8,7%. Nhân tử luôn được làm tròn **lên** mức gần nhất nên tập có thể to hơn mức cần. Đợt này chạy hai bản: **lưới gốc** (như đợt 5–9) và **lưới mịn** (mỗi bậc chia 4, cách 2,1%; cùng khoảng và chứa mọi mức của lưới gốc). Lưới chỉ phụ thuộc nhân tử tổng thể học ngoài tập hiệu chỉnh, nên không ảnh hưởng tính hợp lệ.

## Những gì đã biết trước khi khóa
Giả thuyết F **được tìm ra sau khi xem số liệu đợt 7 (lưới gốc)**, nên đợt 7 không phải bằng chứng cho nó:
- Trong 48 cấu hình đợt 7, D(n, K_hd) lệch phủ đo được của PIc-FC trung bình tuyệt đối 0,38 điểm phần trăm, lớn nhất 1,03. Dùng K thật thì lệch 1,20; luôn dùng 5 nhóm thì lệch 0,91.
- 1/Σp² là cách đo tốt nhất trong bốn cách đã thử. Việc chọn này cũng dựa trên đợt 7.
- Trên 18 ô dữ liệu dev, số nhóm hiệu dụng chỉ từ 6,8 đến 10,5 nên D gần như không đổi: dữ liệu dev **không** phân biệt được F với một hằng số.
- **Chạy thử bằng seed khác** (16–24 bộ dữ liệu, sai số chuẩn khoảng 0,6 điểm) để kiểm lỗi: ở sáu cấu hình khối, phủ của lưới gốc cao hơn D(n, m) từ 0,6 đến 1,2 điểm; ở bốn cấu hình khối đã thử lưới mịn, phần dư còn 0,2 đến 0,9 điểm. Ở hai cấu hình K = 15, n_k = 160, mô hình đúng: lưới mịn phủ 0,902 (σ = 0,5) và 0,921 (σ = 1,5), trong khi D(n, K_hd) là 0,916 và 0,928. Vì vậy **có khả năng F chỉ khớp ở lưới gốc**, do phần dư của lưới bù vào; đây là lý do phải kiểm cả hai bản. Ngưỡng của L5 đặt sau khi thấy các số chạy thử này; ngưỡng L1–L4 đặt theo đợt 7, trước khi chạy thử.

Đợt 10 chạy trên seed mới (gốc 71000), giá trị σ, n_k mới và thêm K = 30.

## Thiết kế (`dot10_so_nhom_hieu_dung.py`)
- **72 cấu hình chính**, bộ sinh như đợt 7: K ∈ {5, 15, 30} × σ ∈ {0,3; 1; 2,5; 6} × mô hình ∈ {đúng, sai} × n_k ∈ {30, 90, 240}. Lưới mịn chỉ chạy ở 48 cấu hình có K ≤ 15 vì tốn giờ máy.
- **12 cấu hình khối:** K = 15, m ∈ {1, 3, 5, 15}, n_k ∈ {30, 90, 240}, cả hai bản lưới.
- **8 cấu hình phụ** (K = 15, n_k = 90, mô hình đúng): các nhóm giống hệt nhau, và các nhóm khác nhau gấp 1,5 lần (gấp đôi thì có nhóm không thể đạt mức phủ 0,90 theo mô hình). Chỉ báo số.

Mỗi cấu hình 200, 100, 60 bộ dữ liệu độc lập khi K = 5, 15, 30 (giảm theo K vì giờ máy; sai số chuẩn của phủ khoảng 0,2–0,4 điểm), mỗi bộ 60 điểm kiểm tra chia đều theo k. Nhân tử tổng thể khớp 120 vòng như đợt 7, chưa hội tụ thì tăng lên 500 rồi 2.000 vòng. So với PIc (ngưỡng tìm nhị phân) và O (biết k). α = 0,10. Đo phủ trung bình trên các nhóm và kích thước tập.

## Cách đọc (khóa trước)

| Mã | Nội dung | Đạt khi |
|---|---|---|
| L1 (chính, tính riêng cho từng bản lưới) | D(n_k, K_hd) dự báo đúng phủ của PIc-FC | Sai số tuyệt đối trung bình ≤ 0,60 điểm phần trăm **và** lệch ≤ 1,5 điểm ở ≥ 65/72 cấu hình (lưới gốc) hoặc ≥ 43/48 (lưới mịn) |
| L2 (riêng từng bản) | K_hd dự báo tốt hơn K thật, và tốt hơn một hằng số chung được chọn tốt nhất **sau khi** xem kết quả | Cận trên CI95 (bootstrap 4.000 lần theo cấu hình) của hiệu sai số tuyệt đối < 0 với cả hai |
| L3 (riêng từng bản) | Số nhóm tương đương K* không đổi theo cỡ mẫu | K*(240)/K*(30) trong [0,67; 1,50] ở ≥ 18/24 bộ (lưới gốc) hoặc ≥ 12/16 (lưới mịn) |
| L4 | D(n_k, K) dự báo phủ của PIc | Phủ của PIc trừ D(n_k, K) trong [−0,5; +2,0] điểm ở ≥ 65/72 cấu hình |
| L5 | Phát biểu G, bản lưới mịn | Sai số tuyệt đối trung bình ≤ 1,00 điểm và ≥ 11/12 cấu hình lệch ≤ 1,5 điểm |

K* là số nhóm sao cho D(n_k, K*) bằng phủ đo được.

- **L1 và L2 đạt ở bản lưới mịn:** được viết F như một quy luật thực nghiệm trong mô phỏng.
- **Chỉ đạt ở lưới gốc:** F là hệ quả của lưới thô, không được dùng làm giải thích trong bài.
- **L5 đạt:** phát biểu G khớp thực tế trong sai số của bộ giải.
- Giả thuyết không đạt vẫn báo đầy đủ. Không đổi ngưỡng, không thêm cấu hình, không đổi cách đo K_hd sau khi xem kết quả.

## Giới hạn
- Một họ mô phỏng, tín hiệu về k một chiều. Không thay cho kết quả trên đồ thị thật.
- K_hd tính từ trọng số của mô hình. Khi mô hình đoán k sai, K_hd cũng sai theo.
- CI của L2 lấy theo cấu hình; các cấu hình chỉ khác n_k hoặc mô hình dùng chung bộ dữ liệu nên không độc lập hoàn toàn.

## Chạy
`python dot10_so_nhom_hieu_dung.py --lo=0/2` và `--lo=1/2` (tối đa hai cửa sổ vì RAM), sau đó `--bao-cao`. Kết quả: `results/dot10_lo*.jsonl`, `KET_QUA_DOT10.md`. Ngắt giữa chừng thì chạy lại cùng lệnh.
