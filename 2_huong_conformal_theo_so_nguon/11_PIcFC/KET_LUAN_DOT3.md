# Kết luận đợt 3 theo tiêu chí khóa: PIc-FC so với Kandinsky CP và Ding et al.

Lập ngày 21/12/2026 theo QĐ36. **Thăm dò, không phải xác nhận** (dữ liệu tác giả là dữ liệu dev, QĐ34). Số lấy từ `results/picfc4_*.json` bằng `tong_hop_dot3.py`; không chạy lại thí nghiệm.

## 1. Tiêu chí đã khóa (GIAO_THUC_DOT3_BASELINE.md, SHA 09a0c86870e27018)
Một ô đạt khi PIc-FC có phủ k xấu nhất ≥ 0,88, và cận trên CI95 của cả hai tỉ số PIc-FC/Kandinsky, PIc-FC/Ding đều < 0,90. Kết luận "giữ lợi thế" nếu ≥ 6/18 ô, "một phần" nếu 3–5, "không" nếu ≤ 2.

## 2. Kết luận
**0/18 ô đạt. Theo tiêu chí đã khóa: PIc-FC không giữ lợi thế trước Kandinsky và Ding.**

| Điều kiện | Số ô thỏa |
|---|---|
| PIc-FC hợp lệ (phủ k xấu nhất ≥ 0,88) | 18/18 |
| Cận trên PIc-FC/Kandinsky < 0,90 | 9/18 (đủ 9 ô pow 0,3; 0 ô pow 1,0) |
| Cận trên PIc-FC/Ding < 0,90 | 0/18 |

Nhãn "ĐẠT" in trong `results/log_dot3_*.txt` là theo tiêu chí của đợt 1 (so với Union, NAPS, QR), không phải tiêu chí đợt 3.

## 3. Cách đọc
- Ding et al. chỉ hợp lệ theo từng k ở 1/18 ô (phủ k xấu nhất 0,759–0,883). Theo giao thức, tỉ số với Ding ở 17 ô còn lại không dùng để kết luận thắng. Tập của Ding nhỏ một phần do thiếu phủ, nên kết quả này cũng không cho thấy Ding tốt hơn PIc-FC.
- Ở ô duy nhất Ding hợp lệ (bkFratB R21-35, pow 0,3), PIc-FC/Ding = 0,971 [0,964; 0,979]: PIc-FC nhỏ hơn khoảng 3%, chưa tới mức 10% mà tiêu chí yêu cầu.
- Kandinsky luôn phủ dư (0,994–1,000) vì phải lấy max trên mọi k khi k ẩn. Tỉ số 0,245–0,425 ở pow 0,3 phản ánh bất lợi cấu trúc này, không tính là thắng (QĐ35).
- Lợi thế cần báo là so với PIc và QR. Ở pow 0,3: PIc-FC/PIc 0,884–0,991; PIc-FC/QR 0,846–0,958. Ở pow 1,0: 0,954–1,002 và 0,920–1,003, không tuyên bố lợi ích.

## 4. Bảng đầy đủ
| Cấu hình | pow | Phủ k xấu nhất PIc-FC | Kandinsky | Ding | PIc-FC/Kandinsky [CI95] | PIc-FC/Ding [CI95] | PIc-FC/PIc | PIc-FC/QR | Đạt |
|---|---|---|---|---|---|---|---|---|---|
| bkFratB_R1-15 | 0,3 | 0,915 | 0,997 | 0,845 | 0,398 [0,395; 0,401] | 0,917 [0,907; 0,927] | 0,896 | 0,958 | không |
| bkFratB_R1-15 | 1,0 | 0,941 | 1,000 | 0,802 | 0,950 [0,943; 0,956] | 0,969 [0,962; 0,975] | 0,982 | 0,950 | không |
| bkFratB_R11-25 | 0,3 | 0,915 | 0,994 | 0,876 | 0,425 [0,421; 0,429] | 0,979 [0,970; 0,988] | 0,912 | 0,954 | không |
| bkFratB_R11-25 | 1,0 | 0,924 | 1,000 | 0,787 | 0,968 [0,964; 0,972] | 0,984 [0,979; 0,988] | 0,989 | 0,968 | không |
| bkFratB_R21-35 | 0,3 | 0,909 | 0,994 | 0,883 | 0,420 [0,416; 0,423] | 0,971 [0,964; 0,979] | 0,968 | 0,916 | không |
| bkFratB_R21-35 | 1,0 | 0,914 | 1,000 | 0,759 | 0,979 [0,976; 0,982] | 0,991 [0,988; 0,994] | 0,994 | 0,979 | không |
| highSchool_R1-15 | 0,3 | 0,905 | 1,000 | 0,845 | 0,285 [0,282; 0,288] | 0,941 [0,933; 0,950] | 0,884 | 0,894 | không |
| highSchool_R1-15 | 1,0 | 0,907 | 1,000 | 0,795 | 0,906 [0,895; 0,917] | 0,941 [0,931; 0,950] | 0,954 | 0,920 | không |
| highSchool_R11-25 | 0,3 | 0,915 | 1,000 | 0,866 | 0,255 [0,252; 0,258] | 0,919 [0,911; 0,929] | 0,888 | 0,897 | không |
| highSchool_R11-25 | 1,0 | 0,911 | 1,000 | 0,801 | 0,978 [0,975; 0,980] | 1,009 [1,005; 1,013] | 0,994 | 0,993 | không |
| highSchool_R21-35 | 0,3 | 0,907 | 0,997 | 0,854 | 0,266 [0,263; 0,270] | 0,964 [0,954; 0,973] | 0,953 | 0,846 | không |
| highSchool_R21-35 | 1,0 | 0,918 | 0,999 | 0,794 | 0,987 [0,987; 0,988] | 1,016 [1,013; 1,019] | 1,002 | 1,003 | không |
| sfhh_R1-15 | 0,3 | 0,912 | 0,997 | 0,843 | 0,313 [0,310; 0,317] | 0,956 [0,946; 0,966] | 0,929 | 0,897 | không |
| sfhh_R1-15 | 1,0 | 0,929 | 1,000 | 0,802 | 0,936 [0,927; 0,945] | 0,974 [0,967; 0,982] | 0,987 | 0,955 | không |
| sfhh_R11-25 | 0,3 | 0,910 | 0,997 | 0,816 | 0,271 [0,268; 0,274] | 0,992 [0,982; 1,002] | 0,962 | 0,958 | không |
| sfhh_R11-25 | 1,0 | 0,913 | 0,999 | 0,781 | 0,971 [0,969; 0,974] | 1,000 [0,996; 1,005] | 0,988 | 0,994 | không |
| sfhh_R21-35 | 0,3 | 0,911 | 0,998 | 0,872 | 0,245 [0,242; 0,248] | 0,987 [0,977; 0,998] | 0,991 | 0,924 | không |
| sfhh_R21-35 | 1,0 | 0,926 | 1,000 | 0,813 | 0,969 [0,966; 0,971] | 0,995 [0,992; 0,999] | 0,999 | 0,994 | không |

## 5. Giới hạn
- Kandinsky và Ding là bản chuyển thể sang họ top-m, không phải code gốc (ghi trong DEVIATIONS).
- CI95 bootstrap theo mẫu trên cùng 20 lần chia, chưa tính biến thiên giữa các thế giới độc lập.
- Giờ trong nhật ký là giờ UTC của máy chạy (19/12 20:06–21:58 UTC = 20/12 03:06–04:58 giờ Việt Nam). Giao thức được commit ngày 20/12 sau khi chạy, nên lịch sử GitHub không chứng minh được giao thức khóa trước.
