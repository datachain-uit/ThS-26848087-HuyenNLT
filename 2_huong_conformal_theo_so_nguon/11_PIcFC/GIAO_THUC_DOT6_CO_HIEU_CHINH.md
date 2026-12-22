# Giao thức đợt 6 (THĂM DÒ, dữ liệu dev): lợi ích của bước full conformal theo cỡ tập hiệu chỉnh

Viết ngày 23/12/2026, push trước khi chạy (QĐ36). Không phải thí nghiệm xác nhận (QĐ34). Không thay đổi phương pháp; chỉ tìm hiểu PIc-FC có ích ở đâu.

## Câu hỏi
Ở khoảng 160 mẫu hiệu chỉnh mỗi k, PIc-FC chỉ nhỏ hơn PIc 1–12% (pow 0,3, đợt 3). PIc hiệu chỉnh từng k rồi lấy max của 15 ngưỡng, nên khi mỗi nhóm ít mẫu thì các ngưỡng dao động mạnh và max bị đẩy lên. **Giả thuyết:** lợi ích của PIc-FC so với PIc tăng khi số mẫu hiệu chỉnh mỗi k giảm.

## Thiết kế
- Dữ liệu dev như đợt 5: 3 đồ thị × 3 dải R0 × pow ∈ {0,3; 0,5}, tổng 18 ô. Mô hình F, w, μ giữ nguyên, chỉ đổi số mẫu hiệu chỉnh.
- n_k ∈ {20, 40, 80, toàn bộ nửa hiệu chỉnh}. Tập nhỏ nằm trong tập lớn. Cùng điểm kiểm tra cho mọi n_k: 40 điểm mỗi k mỗi lần chia.
- B = 10 lần chia (seed chia 9200 + r như các đợt trước; seed lấy mẫu con 9600 + r).
- Phương pháp: O, Union, QR, PIc, PIc-FC2 (`fcport2.py`). Kích thước = min(m, |I|). CI95 bootstrap ghép cặp theo mẫu, 2.000 lần.

## Cách đọc (khóa trước)
Với mỗi ô, tính hiệu Δ = (PIc-FC2/PIc tại n_k = 20) − (PIc-FC2/PIc tại toàn bộ).
- Một ô **ủng hộ** giả thuyết khi cận trên CI95 của Δ < 0.
- ≥ 12/18 ô: "lợi ích tập trung ở chế độ ít mẫu hiệu chỉnh". 6–11: "một phần". ≤ 5: "không".
- Báo kèm phủ k xấu nhất. Với n_k = 20 và 400 điểm kiểm tra mỗi k, phủ đo được dao động khoảng ±3–4 điểm phần trăm, nên chỉ báo, không dùng để kết luận thiếu phủ.
- Nếu đợt 5 không chọn PIc-FC2, kết quả đợt này chỉ có giá trị mô tả.

## Những gì đã biết trước khi khóa
Lượt chạy thử của đợt 5 trên một mẫu nhỏ của highSchool R1-15 có n_k = 20 cho PIc-FC2/PIc = 0,83 (pow 0,3) và 0,72 (pow 0,5). Lượt chạy thử của chính script này trên cùng mẫu cho 0,87 và 0,65; chạy hai lần độc lập thì trùng nhau hoàn toàn. Giả thuyết trên xuất phát từ quan sát này, nên ô highSchool R1-15 không phải bằng chứng độc lập.

## Chạy
`python picfc7.py --graph=highSchool`, tương tự sfhh, bkFratB. Kết quả: `results/picfc7_*.json`. Script lưu theo từng dải R0 và chạy tiếp được nếu bị ngắt.
