# Giao thức đợt 11 (THĂM DÒ, dữ liệu dev): PIc-FC với lưới nhân tử mịn

Viết ngày 25/12/2026, push trước khi chạy (QĐ36). Không phải thí nghiệm xác nhận (QĐ34).

## Vì sao có đợt này
Bộ giải của PIc-FC (`fcport2.py`) chọn mỗi nhân tử trên lưới 193 mức, hai mức cạnh nhau cách 8,7%, và làm tròn lên. Từ đợt 8, đối thủ PIc đã được tìm ngưỡng gần như chính xác (PIc_min), còn PIc-FC thì chưa. So sánh như vậy bất lợi cho PIc-FC vì lý do tính toán, không phải vì phương pháp.

Trên mô phỏng chạy thử (seed thử, 16–24 bộ dữ liệu), chia mỗi bậc lưới làm 4 cho tập nhỏ hơn 1,2–2,8% ở cả tám cấu hình đã thử, phủ trung bình vẫn từ 0,90 trở lên. Chia 8 chỉ thêm 0,1–0,6% nhưng tốn thêm khoảng 1,3–1,6 lần thời gian, nên chọn 4.

**Chưa có con số nào của lưới mịn trên dữ liệu dev được xem trước khi khóa giao thức.** Lượt chạy thử script trên dữ liệu dev chỉ in "chạy được" và thời gian.

## Cái gì đổi, cái gì không
- **Không đổi:** công thức m(x; θ), mô hình F, trọng số w, cách khớp đồng thời K nhân tử trên tập tăng cường, số vòng lặp, quy tắc nhận ứng viên. Tính hợp lệ không đổi vì lưới chỉ phụ thuộc nhân tử tổng thể, học ngoài tập hiệu chỉnh.
- **Đổi:** lưới 193 mức thành 769 mức, cùng khoảng và chứa mọi mức của lưới cũ.
- Mức mịn chọn trên mô phỏng, không chọn trên dữ liệu dev. Chỉ chạy đúng một mức mịn này.

## Thiết kế (`picfc11.py`)
18 ô như đợt 8 (3 đồ thị × 3 dải R0 × pow 0,3 và 0,5), cùng mô hình, cùng 20 lần chia. Hai bản:
- **PIc_FC2m:** PIc-FC với lưới mịn (chính).
- **FCm[QR_GB]:** bước hiệu chỉnh gắn vào điểm QR_GB như đợt 9, với lưới mịn (phụ), vì kết luận "không đạt" của đợt 9 cũng dùng lưới thô.

Các đối thủ (Union, QR tuyến tính, QR_GB, QR_GBr, PIc_min, O) và bản lưới cũ lấy từ tệp đã lưu của đợt 8, 9. Script chạy lại PIc_min và phải trùng đợt 8 trong mức 1e-6, nếu không thì không kết luận.

## Cách đọc (khóa trước)
Ngưỡng của M2–M5 giữ nguyên như đợt 8 và 9.

| Mã | Nội dung | Đạt khi |
|---|---|---|
| M1 | Lưới mịn cho tập nhỏ hơn lưới cũ | Trung bình tỉ số ≤ 0,990 và nhỏ hơn 1 ở ≥ 16/18 ô |
| M2 | H3 với đối thủ mạnh nhất (Q1 của đợt 8), pow 0,3 | PIc_FC2m/b* < 0,935 ở ≥ 6/9 ô |
| M3 | Nhỏ hơn mọi đối thủ (Q2 của đợt 8) | PIc_FC2m/b* < 0,985 ở ≥ 12/18 ô |
| M4 | H2 với PIc ngưỡng chính xác (Q4 của đợt 8) | PIc_FC2m/PIc_min < 0,985 ở ≥ 12/18 ô |
| M5 | Bước hiệu chỉnh có ích cho QR_GB (V1 của đợt 9) | FCm[QR_GB]/QR_GB < 0,985 ở ≥ 12/18 ô |

b* là đối thủ nhỏ nhất trong {Union, QR tuyến tính, QR_GB, QR_GBr} ở ô đó. Nếu một bản lưới mịn phủ dưới 0,88 ở một k bất kỳ thì dừng, tìm nguyên nhân, không kết luận.

- **M1 đạt:** đề xuất với giảng viên dùng lưới mịn cho E1. Đặc tả PIc-FC2 đã chọn ở đợt 5 chỉ được đổi khi giảng viên đồng ý, và phải chạy lại KT1–KT3 với lưới mịn trước.
- **M1 không đạt:** giữ nguyên lưới cũ, không thử mức mịn khác.
- **M2 hoặc M3 đạt:** chỉ được ghi là dự đoán cho E1, không phải kết luận. Đây là lần thứ mười một nhìn vào cùng một bộ dữ liệu dev.
- **M2, M3 không đạt:** giữ tuyên bố chính là H2 như sau đợt 8.
- **M5:** đạt hay không cũng không làm đổi phương pháp chính.

## Giới hạn
- CI95 (Nadeau–Bengio qua 20 lần chia) chưa gồm biến thiên do khớp lại mô hình.
- Lưới mịn tốn thời gian tính gấp khoảng 2–3 lần; phải tính lại chi phí E1 nếu dùng.

## Chạy
`python picfc11.py --graph=highSchool`, `--graph=sfhh`, `--graph=bkFratB` (tối đa hai cửa sổ), sau đó `--bao-cao`. Kết quả: `results/picfc11_*.json`, `results/picfc11_mau_*.npz`, `KET_QUA_DOT11.md`. Ngắt giữa chừng thì chạy lại cùng lệnh.
