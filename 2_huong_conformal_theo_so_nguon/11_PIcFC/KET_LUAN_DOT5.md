# Kết luận đợt 5: chọn bản PIc-FC để đóng băng

Chạy 08:02–10:19 ngày 23/12/2026 (giờ Việt Nam), sau khi giao thức lên GitHub (commit 94013ad, bản đang chạy 27597d0). Bảng sinh từ `tong_hop_dot5.py`. **Dữ liệu dev (QĐ34), không phải kết quả xác nhận.** FC2 là bản ngưỡng tối thiểu, số học nguyên (`fcport2.py`); bản cũ là `fcport.py`.

## Kết luận
**Chọn PIc-FC2 làm đặc tả đóng băng**, vì đạt đủ ba điều kiện khóa trước:
1. KT1, KT2, KT3 đều đạt (`KIEM_TRA_PIcFC2.md`).
2. Phủ k xấu nhất ≥ 0,88 ở 18/18 ô.
3. Nhỏ hơn bản cũ ở 18/18 ô (cần ≥ 12/18).

## Số liệu

| Cấu hình | pow | Phủ k xấu nhất FC2 | bản cũ | FC2/bản cũ [CI95] | FC2/PIc [CI95] | FC2/QR [CI95] | FC2/Union | H3 FC2 | H3 bản cũ |
|---|---|---|---|---|---|---|---|---|---|
| bkFratB_R1-15 | 0,3 | 0,909 | 0,915 | 0,981 [0,980; 0,982] | 0,884 [0,881; 0,886] | 0,938 [0,933; 0,943] | 0,777 | đạt | không |
| bkFratB_R11-25 | 0,3 | 0,908 | 0,913 | 0,975 [0,974; 0,976] | 0,898 [0,895; 0,900] | 0,927 [0,921; 0,933] | 0,823 | đạt | không |
| bkFratB_R21-35 | 0,3 | 0,905 | 0,910 | 0,981 [0,981; 0,982] | 0,949 [0,947; 0,951] | 0,902 [0,897; 0,909] | 0,865 | đạt | đạt |
| highSchool_R1-15 | 0,3 | 0,898 | 0,905 | 0,986 [0,985; 0,987] | 0,876 [0,873; 0,880] | 0,879 [0,873; 0,885] | 0,772 | đạt | đạt |
| highSchool_R11-25 | 0,3 | 0,908 | 0,917 | 0,974 [0,973; 0,975] | 0,884 [0,880; 0,887] | 0,869 [0,863; 0,876] | 0,735 | đạt | đạt |
| highSchool_R21-35 | 0,3 | 0,901 | 0,907 | 0,967 [0,966; 0,968] | 0,903 [0,900; 0,905] | 0,816 [0,810; 0,823] | 0,765 | đạt | đạt |
| sfhh_R1-15 | 0,3 | 0,904 | 0,910 | 0,983 [0,982; 0,984] | 0,909 [0,906; 0,913] | 0,877 [0,873; 0,882] | 0,777 | đạt | đạt |
| sfhh_R11-25 | 0,3 | 0,903 | 0,910 | 0,980 [0,979; 0,980] | 0,943 [0,939; 0,947] | 0,939 [0,933; 0,945] | 0,762 | đạt | không |
| sfhh_R21-35 | 0,3 | 0,908 | 0,913 | 0,979 [0,978; 0,980] | 0,946 [0,945; 0,948] | 0,906 [0,899; 0,913] | 0,814 | đạt | đạt |
| bkFratB_R1-15 | 0,5 | 0,904 | 0,913 | 0,986 [0,985; 0,987] | 0,962 [0,960; 0,964] | 0,993 [0,990; 0,996] | 0,754 | – | – |
| bkFratB_R11-25 | 0,5 | 0,904 | 0,909 | 0,997 [0,996; 0,997] | 0,909 [0,906; 0,912] | 0,993 [0,990; 0,997] | 0,826 | – | – |
| bkFratB_R21-35 | 0,5 | 0,907 | 0,914 | 0,986 [0,986; 0,987] | 0,960 [0,958; 0,962] | 0,970 [0,966; 0,973] | 0,839 | – | – |
| highSchool_R1-15 | 0,5 | 0,900 | 0,905 | 0,989 [0,988; 0,989] | 0,925 [0,923; 0,928] | 0,928 [0,924; 0,932] | 0,715 | – | – |
| highSchool_R11-25 | 0,5 | 0,911 | 0,916 | 0,983 [0,982; 0,984] | 0,920 [0,916; 0,923] | 0,937 [0,932; 0,941] | 0,732 | – | – |
| highSchool_R21-35 | 0,5 | 0,907 | 0,913 | 0,989 [0,988; 0,989] | 0,837 [0,834; 0,839] | 0,924 [0,920; 0,928] | 0,728 | – | – |
| sfhh_R1-15 | 0,5 | 0,914 | 0,919 | 0,992 [0,992; 0,993] | 0,913 [0,910; 0,916] | 0,941 [0,937; 0,944] | 0,735 | – | – |
| sfhh_R11-25 | 0,5 | 0,908 | 0,912 | 0,986 [0,985; 0,986] | 0,911 [0,908; 0,915] | 0,972 [0,968; 0,976] | 0,731 | – | – |
| sfhh_R21-35 | 0,5 | 0,900 | 0,908 | 0,991 [0,990; 0,991] | 0,896 [0,893; 0,899] | 0,961 [0,956; 0,967] | 0,764 | – | – |

Số ô: 18/18. Điều kiện 2 (phủ k xấu nhất ≥ 0,88): 18/18. Điều kiện 3 (cận trên FC2/bản cũ < 1,00): 18/18, cần ≥ 12/18.
H2 (cận trên so với PIc < 1,00): FC2 18/18; bản cũ 18/18. H3 (pow 0,3, cận trên < 0,95): FC2 9/9; bản cũ 6/9.
Baseline nhỏ nhất: QR. Số điểm có m(x) khác chỉ do làm tròn: 10/865320.
- pow 0,3: FC2/PIc từ 0,876 đến 0,949.
- pow 0,3: FC2/QR từ 0,816 đến 0,939.
- pow 0,3: FC2/Union từ 0,735 đến 0,865.
- pow 0,3: FC2/MDCP tích lũy từ 0,242 đến 0,435.
- pow 0,3: FC2/O từ 1,064 đến 1,154.
- pow 0,5: FC2/PIc từ 0,837 đến 0,962.
- pow 0,5: FC2/QR từ 0,924 đến 0,993.
- pow 0,5: FC2/Union từ 0,715 đến 0,839.
- pow 0,5: FC2/MDCP tích lũy từ 0,453 đến 0,623.
- pow 0,5: FC2/O từ 0,981 đến 1,053.

## Cần nói rõ khi dùng
1. **Mức cải thiện so với bản cũ nhỏ:** 0,3–3,3%. Mỗi k có khoảng 160 mẫu nên hai bản chỉ khác nhau một điểm phải phủ (145/161 so với 146/161).
2. **H3 tăng từ 6/9 lên 9/9 trong cùng lượt chạy**, nên là do đổi ngưỡng. Nhưng hai ô chỉ vừa qua mức 0,95: bkFratB R1–15 (cận trên 0,943) và sfhh R11–25 (0,945). Biến thiên do khớp lại mô hình F từng làm tỉ số so với PIc lệch tới 0,03 ở một ô, và CI95 trong bảng không gồm phần đó. H3 trên dữ liệu mới vẫn có thể trượt.
3. **Phủ k xấu nhất giảm nhẹ** so với bản cũ (0,898–0,914 so với 0,905–0,919) vì bớt phần phủ dư. Bảo đảm vẫn là ≥ 0,90 theo kỳ vọng; giá trị 0,898 nằm trong dao động của 15 nhóm.
4. **Ở pow 0,5 trên bkFratB, lợi thế so với QR chỉ còn 1–3%.**
5. Bản mới được chọn trên chính dữ liệu dev này, nên các tỉ số trên không phải ước lượng khách quan cho dữ liệu mới.

## Hạn chế về khoảng tin cậy (bổ sung khi soát lại, sau khi đã có kết quả)
CI95 trong báo cáo này tính bằng bootstrap theo điểm kiểm tra, coi các ngưỡng hiệu chỉnh là cố định. 20 lần chia dùng chung một kho 4.800 mẫu nên cách tính này bỏ sót biến thiên giữa các kho. Thử trên dữ liệu giả: SD thật giữa các kho gấp 5,6 lần SD bootstrap với PIc-FC2/PIc (K = 5) và 8,8 lần với PIc/Union (K = 15). Vì vậy CI95 ở đây chỉ đúng **có điều kiện trên kho đã dùng**, và quá hẹp nếu hiểu là độ chắc chắn cho dữ liệu mới.

Các kết luận theo quy tắc đã khóa giữ nguyên, nhưng số ô "đạt" H2 và H3 không phải bằng chứng ở mức tin cậy 95%. H2 đứng vững hơn vì cả 18 tỉ số đều dưới 1. H3 9/9 thì không chắc: các ô 0,927–0,939 có thể vượt 0,95 trên kho khác. Hai hạn chế khác làm lợi cho PIc-FC2: QR ở đây là mô hình tuyến tính trong khi F là gradient boosting, và PIc dùng lưới ngưỡng thô (trên dữ liệu giả làm PIc lớn thêm 1–3%). Đợt 8 đo lại cả ba điểm.
