# Kết luận đợt 4: PIc-FC so với PIc, QR và MDCP tích lũy (dữ liệu dev)

Chạy 01:18–02:31 ngày 23/12/2026 (giờ Việt Nam), sau khi giao thức đã lên GitHub (commit e2fc9ff). Bảng sinh từ `tong_hop_dot4.py`. **Thăm dò trên dữ liệu dev (QĐ34), không phải kết quả xác nhận.**

## Kết quả

| Cấu hình | pow | Phủ k xấu nhất PIc-FC | MDCP_TL | PIc-FC/PIc [CI95] | PIc-FC/QR [CI95] | PIc-FC/Union | PIc-FC/MDCP_TL | Baseline nhỏ nhất | H2 | H3 |
|---|---|---|---|---|---|---|---|---|---|---|
| bkFratB_R1-15 | 0,3 | 0,911 | 1,000 | 0,866 [0,864; 0,869] | 0,958 [0,953; 0,963] | 0,794 | 0,383 | QR | đạt | không |
| bkFratB_R11-25 | 0,3 | 0,913 | 1,000 | 0,920 [0,918; 0,923] | 0,950 [0,944; 0,957] | 0,844 | 0,381 | QR | đạt | không |
| bkFratB_R21-35 | 0,3 | 0,909 | 0,967 | 0,967 [0,965; 0,969] | 0,920 [0,914; 0,926] | 0,882 | 0,444 | QR | đạt | đạt |
| highSchool_R1-15 | 0,3 | 0,902 | 1,000 | 0,871 [0,868; 0,875] | 0,892 [0,886; 0,898] | 0,784 | 0,281 | QR | đạt | đạt |
| highSchool_R11-25 | 0,3 | 0,915 | 1,000 | 0,888 [0,885; 0,891] | 0,897 [0,890; 0,904] | 0,759 | 0,250 | QR | đạt | đạt |
| highSchool_R21-35 | 0,3 | 0,905 | 1,000 | 0,929 [0,926; 0,931] | 0,840 [0,833; 0,846] | 0,787 | 0,256 | QR | đạt | đạt |
| sfhh_R1-15 | 0,3 | 0,910 | 1,000 | 0,925 [0,921; 0,928] | 0,892 [0,888; 0,897] | 0,790 | 0,284 | QR | đạt | đạt |
| sfhh_R11-25 | 0,3 | 0,910 | 1,000 | 0,962 [0,959; 0,966] | 0,958 [0,952; 0,965] | 0,777 | 0,252 | QR | đạt | không |
| sfhh_R21-35 | 0,3 | 0,911 | 0,923 | 0,991 [0,990; 0,993] | 0,924 [0,917; 0,932] | 0,830 | 0,343 | QR | đạt | đạt |
| bkFratB_R1-15 | 0,5 | 0,909 | 1,000 | 0,985 [0,984; 0,987] | 1,009 [1,007; 1,012] | 0,767 | 0,579 | QR | đạt | – |
| bkFratB_R11-25 | 0,5 | 0,909 | 1,000 | 0,910 [0,907; 0,913] | 0,995 [0,992; 0,999] | 0,827 | 0,579 | QR | đạt | – |
| bkFratB_R21-35 | 0,5 | 0,916 | 0,968 | 0,980 [0,978; 0,982] | 0,992 [0,989; 0,996] | 0,858 | 0,638 | QR | đạt | – |
| highSchool_R1-15 | 0,5 | 0,904 | 1,000 | 0,949 [0,947; 0,951] | 0,941 [0,937; 0,945] | 0,725 | 0,488 | QR | đạt | – |
| highSchool_R11-25 | 0,5 | 0,918 | 1,000 | 0,936 [0,933; 0,940] | 0,952 [0,948; 0,956] | 0,744 | 0,463 | QR | đạt | – |
| highSchool_R21-35 | 0,5 | 0,913 | 1,000 | 0,847 [0,844; 0,849] | 0,934 [0,930; 0,938] | 0,736 | 0,468 | QR | đạt | – |
| sfhh_R1-15 | 0,5 | 0,919 | 1,000 | 0,921 [0,918; 0,924] | 0,949 [0,945; 0,953] | 0,741 | 0,476 | QR | đạt | – |
| sfhh_R11-25 | 0,5 | 0,912 | 1,000 | 0,925 [0,921; 0,928] | 0,986 [0,982; 0,991] | 0,741 | 0,459 | QR | đạt | – |
| sfhh_R21-35 | 0,5 | 0,910 | 0,924 | 0,899 [0,897; 0,902] | 0,977 [0,972; 0,983] | 0,777 | 0,562 | QR | đạt | – |

Số ô: 18/18. PIc-FC hợp lệ (≥ 0,88): 18/18. H2: 18/18. H3 (pow 0,3): 6/9. MDCP_TL có phủ k xấu nhất < 0,88: 0/18.
Cách đọc đã khóa cho H3: sát ngưỡng, nêu rủi ro trong v2.
pow 0,3: PIc-FC/PIc từ 0,866 đến 0,991 (9 ô).
pow 0,3: PIc-FC/QR từ 0,840 đến 0,958 (9 ô).
pow 0,3: PIc-FC/Union từ 0,759 đến 0,882 (9 ô).
pow 0,3: PIc-FC/MDCP_TL từ 0,250 đến 0,444 (9 ô).
pow 0,5: PIc-FC/PIc từ 0,847 đến 0,985 (9 ô).
pow 0,5: PIc-FC/QR từ 0,934 đến 1,009 (9 ô).
pow 0,5: PIc-FC/Union từ 0,725 đến 0,858 (9 ô).
pow 0,5: PIc-FC/MDCP_TL từ 0,459 đến 0,638 (9 ô).

## Đọc theo tiêu chí đã khóa

- **Hợp lệ:** PIc-FC phủ k xấu nhất ≥ 0,88 ở 18/18 ô.
- **H2 (nhỏ hơn PIc):** đạt 18/18 ô.
- **H3 (nhỏ hơn baseline hợp lệ tốt nhất ít nhất 5%, pow 0,3):** đạt 6/9 ô, rơi vào mức "sát ngưỡng, nêu rủi ro trong v2". Tiêu chí H3 của E1 là 2/3 số thiết lập, nên kết quả dev nằm đúng trên ngưỡng.
- **Baseline nhỏ nhất ở cả 18 ô là QR**, không phải MDCP tích lũy.

## Ba điều cần nói rõ khi dùng bảng này

1. **MDCP tích lũy là đối thủ yếu ở bài toán này.** Phủ k xấu nhất của nó gần 1,000 ở phần lớn các ô, tập lớn gấp 1,6–4 lần PIc-FC. Cách hiểu (suy luận, chưa đo riêng): σ(x, d) là hàm phân phối trộn theo k, nên với k khó nhất phân vị 0,9 của σ nằm sát 1; ngưỡng max đó áp cho mọi điểm làm tập bị nới ra ở mọi k. Không nên dùng tỉ số so với MDCP tích lũy làm bằng chứng chính.
2. **Ở pow 0,5 lợi thế so với QR gần như không có trên bkFratB** (0,992–1,009) và nhỏ trên sfhh (0,949–0,986). H3 chỉ đăng ký cho pow 0,3.
3. **Không tái lập được tới chữ số cuối.** Bước dự đoán k chạy nhiều luồng làm mô hình F khớp hơi khác giữa hai lần chạy cùng seed; tỉ số PIc-FC/PIc lệch tới 0,03 ở một ô (bkFratB R1-15, pow 0,3: 0,896 ở đợt 3, 0,866 ở đợt 4). Đã sửa từ đợt 5. CI95 trong bảng không tính phần biến thiên này.

## Hạn chế về khoảng tin cậy (bổ sung khi soát lại, sau khi đã có kết quả)
CI95 trong báo cáo này tính bằng bootstrap theo điểm kiểm tra, coi các ngưỡng hiệu chỉnh là cố định. 20 lần chia dùng chung một kho 4.800 mẫu nên cách tính này bỏ sót biến thiên giữa các kho. Thử trên dữ liệu giả: SD thật giữa các kho gấp 5,6 lần SD bootstrap với PIc-FC2/PIc (K = 5) và 8,8 lần với PIc/Union (K = 15). Vì vậy CI95 ở đây chỉ đúng **có điều kiện trên kho đã dùng**, và quá hẹp nếu hiểu là độ chắc chắn cho dữ liệu mới.

Các kết luận theo quy tắc đã khóa giữ nguyên, nhưng số ô "đạt" H2 và H3 không phải bằng chứng ở mức tin cậy 95%. H2 đứng vững hơn vì cả 18 tỉ số đều dưới 1; các tỉ số từ 0,96 trở lên có thể đổi chiều trên kho khác.
