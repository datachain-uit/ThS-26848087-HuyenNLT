# Giao thức: ba kiểm tra tính đúng của PIc-FC với lưới nhân tử mịn

Viết ngày 25/12/2026, push trước khi chạy (QĐ36). **Chỉ chạy nếu M1 của đợt 11 đạt** (`GIAO_THUC_DOT11_LUOI_MIN.md`). Nếu M1 không đạt thì giữ lưới cũ và không cần các kiểm tra này.

## Vì sao phải kiểm lại
KT1–KT3 đã đạt với lưới 194 mức (`KIEM_TRA_PIcFC2.md`). Bộ giải `fcport2.py` không đổi một dòng nào, nhưng lưới mịn có 770 mức nên các mức nằm sát nhau hơn: lối tắt đếm hòa, bước làm tròn chỉ số lưới và phép tính bằng số nguyên đều phải kiểm lại trên lưới này trước khi đề xuất dùng cho E1.

## Nội dung (`kiem_tra_picfc3.py`)
Giống `GIAO_THUC_DOT5_NGUONG.md` phần A, cùng tiêu chí, chỉ khác lưới, seed và tên tệp.

| Kiểm tra | Nội dung | Seed | Đạt khi |
|---|---|---|---|
| KT1 | Lối tắt so với tính trực tiếp theo định nghĩa: 1.100 bài (600 thường, 400 nhiều hòa, 100 biên), K = 3–5 | 34001 | 0 bài lệch về tập nhận, giá trị lớn nhất và m(x); ít nhất 100 bài thường và 100 bài nhiều hòa có hơn một lá |
| KT2 | Hoán vị tập hiệu chỉnh 10 lần: 100 bài ngẫu nhiên và 200 điểm của một ô dữ liệu dev | 34100–34109 | 0 lần lệch |
| KT3 | 2.000 tập hiệu chỉnh từ mô hình đã biết (K = 5, n_k = 58), mô hình đúng và mô hình sai | 35000–36999 | Không k nào có tỉ lệ nhận cặp thật hoặc phủ thấp hơn 0,90 rõ rệt (trung bình + 2,326 sai số chuẩn < 0,90); đối chứng α = 0,20 phát hiện thiếu phủ ở ≥ 4/5 k |
| Chi phí | 27 cỡ bài (K, \|I\|, n_k) | 38000 | Chỉ báo |

Bài nhiều hòa dùng lưới là bội của 1/16 hoặc 1/12 để vẫn có hòa trên lưới mịn.

**Nếu một trong ba kiểm tra không đạt:** không đề xuất lưới mịn cho E1, tìm nguyên nhân trước. Kết quả đợt 11 khi đó chỉ được báo kèm lý do này.

## Đã biết trước khi khóa
Chạy thử bằng seed 1–99 để kiểm script (60 bài KT1, 9 bài và 200 điểm dev của KT2, 20 tập KT3): không bài nào lệch. Phần KT2 trên dữ liệu dev chỉ in "trùng" hay "lệch", không in kích thước tập. Lượt này không tính là kết quả.

## Chạy
`python kiem_tra_picfc3.py --kt=1` (rồi `--kt=2`, `--kt=3`, `--kt=4`), sau đó `--bao-cao`. Kết quả: `results/kiem_tra3_*`, `KIEM_TRA_LUOI_MIN.md`. Ngắt giữa chừng thì chạy lại cùng lệnh.
