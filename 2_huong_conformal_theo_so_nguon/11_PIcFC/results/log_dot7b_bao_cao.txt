# Kết quả đợt 7B: độ dễ đoán k và lợi ích trên dữ liệu dev

| Cấu hình | Nhóm hiệu dụng (tối đa 15) | Đoán đúng k | Sai số tuyệt đối của k̂ | FC2/PIc pow 0,3 | FC2/PIc pow 0,5 |
|---|---|---|---|---|---|
| highSchool_R1-15 | 6,83 | 0,440 | 0,89 | 0,876 | 0,925 |
| highSchool_R11-25 | 7,22 | 0,449 | 0,88 | 0,884 | 0,920 |
| highSchool_R21-35 | 7,40 | 0,456 | 0,89 | 0,903 | 0,837 |
| sfhh_R1-15 | 9,08 | 0,271 | 1,47 | 0,909 | 0,913 |
| sfhh_R11-25 | 9,34 | 0,283 | 1,54 | 0,943 | 0,911 |
| sfhh_R21-35 | 9,40 | 0,260 | 1,62 | 0,946 | 0,896 |
| bkFratB_R1-15 | 9,72 | 0,225 | 1,78 | 0,884 | 0,962 |
| bkFratB_R11-25 | 10,08 | 0,242 | 1,68 | 0,898 | 0,909 |
| bkFratB_R21-35 | 10,47 | 0,220 | 1,79 | 0,949 | 0,960 |

- pow 0,3: Spearman(nhóm hiệu dụng, FC2/PIc) = 0,60 trên 9 cấu hình. Dự đoán đã khóa: dương → khớp hướng.
- pow 0,5: Spearman(nhóm hiệu dụng, FC2/PIc) = 0,13 trên 9 cấu hình. Dự đoán đã khóa: dương → khớp hướng.
