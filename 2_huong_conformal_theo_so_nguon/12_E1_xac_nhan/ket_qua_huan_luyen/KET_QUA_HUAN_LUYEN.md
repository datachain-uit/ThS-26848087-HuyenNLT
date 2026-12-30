# Kết quả huấn luyện lại 9 mô hình SD-STGCN cho E1

Tỉ lệ trúng top-k trên 800 mẫu kiểm tra. Quy tắc dừng đã khóa: thấp hơn bản của tác giả quá 0,03 thì dừng tìm nguyên nhân. Đây là chất lượng mô hình nền, chưa chạy phương pháp nào.

| Đồ thị | Dải R0 | Nơi chạy | Trúng top-k | Bản của tác giả | Chênh | Giờ huấn luyện |
|---|---|---|---|---|---|---|
| highSchool | 1-15 | Kaggle | 0,6524 | 0,6433 | +0,0091 | 2,46 |
| highSchool | 11-25 | Kaggle | 0,5104 | 0,5192 | −0,0088 | 3,17 |
| highSchool | 21-35 | Kaggle | 0,4655 | 0,4634 | +0,0021 | 2,43 |
| sfhh | 1-15 | Colab | 0,6676 | 0,6855 | −0,0179 | 1,16 |
| sfhh | 11-25 | Colab | 0,5672 | 0,5675 | −0,0003 | 1,20 |
| sfhh | 21-35 | Kaggle | 0,5052 | 0,5096 | −0,0044 | 1,94 |
| bkFratB | 1-15 | Colab | 0,6291 | 0,6510 | −0,0219 | 0,20 |
| bkFratB | 11-25 | Colab | 0,5084 | 0,5127 | −0,0043 | 0,20 |
| bkFratB | 21-35 | Colab | 0,4620 | 0,4551 | +0,0069 | 0,18 |

Cả 9 mô hình qua quy tắc dừng: chênh thấp nhất −0,0219.

SHA của checkpoint và của dữ liệu huấn luyện nằm trong từng tệp `KQ_HUAN_LUYEN_*.json`; SHA dữ liệu khớp `../manifest`. Checkpoint không đưa lên repo vì dung lượng.
