# Kết luận đợt 6: lợi ích của PIc-FC theo cỡ tập hiệu chỉnh

Chạy 09:50–11:22 ngày 23/12/2026 (giờ Việt Nam), sau khi giao thức lên GitHub (commit 27597d0). Lúc 10:40 một tiến trình bị hệ điều hành dừng vì hết RAM; chạy tiếp bằng đúng lệnh cũ, script tự bỏ qua các dải R0 đã lưu. Bảng sinh từ `tong_hop_dot6.py`. **Dữ liệu dev (QĐ34), không phải kết quả xác nhận.** FC2 là bản đóng băng (`fcport2.py`).

## Kết luận
Theo cách đọc đã khóa: **"một phần"** (10/18 ô ủng hộ, mức cần cho kết luận mạnh là 12). Không được viết "lợi ích tập trung ở chế độ ít mẫu hiệu chỉnh".

## Số liệu

| Cấu hình | pow | FC2/PIc n_k = 20 | 40 | 80 | toàn bộ (≈ 160) | Δ = tỉ số(20) − tỉ số(toàn bộ) [CI95] | Ủng hộ | FC2/QR n_k = 20 | toàn bộ | Phủ k xấu nhất FC2, n_k = 20 | toàn bộ |
|---|---|---|---|---|---|---|---|---|---|---|---|
| bkFratB_R1-15 | 0,3 | 0,999 | 0,886 | 0,872 | 0,881 | 0,117 [0,110; 0,125] | ngược | 1,055 | 0,939 | 0,950 | 0,910 |
| bkFratB_R11-25 | 0,3 | 0,935 | 0,922 | 0,902 | 0,891 | 0,043 [0,037; 0,050] | ngược | 1,029 | 0,925 | 0,940 | 0,892 |
| bkFratB_R21-35 | 0,3 | 0,929 | 0,952 | 0,946 | 0,961 | −0,033 [−0,038; −0,028] | có | 0,879 | 0,905 | 0,917 | 0,900 |
| highSchool_R1-15 | 0,3 | 0,829 | 0,891 | 0,894 | 0,885 | −0,056 [−0,063; −0,049] | có | 0,901 | 0,879 | 0,890 | 0,870 |
| highSchool_R11-25 | 0,3 | 0,904 | 0,888 | 0,920 | 0,892 | 0,012 [0,005; 0,019] | ngược | 0,826 | 0,865 | 0,897 | 0,897 |
| highSchool_R21-35 | 0,3 | 0,781 | 0,863 | 0,913 | 0,897 | −0,117 [−0,123; −0,110] | có | 0,831 | 0,808 | 0,927 | 0,897 |
| sfhh_R1-15 | 0,3 | 0,896 | 0,861 | 0,864 | 0,914 | −0,018 [−0,026; −0,010] | có | 0,939 | 0,879 | 0,943 | 0,902 |
| sfhh_R11-25 | 0,3 | 0,911 | 0,933 | 0,916 | 0,926 | −0,015 [−0,022; −0,008] | có | 0,861 | 0,922 | 0,932 | 0,895 |
| sfhh_R21-35 | 0,3 | 0,888 | 0,964 | 0,913 | 0,947 | −0,059 [−0,066; −0,051] | có | 0,869 | 0,913 | 0,930 | 0,885 |
| bkFratB_R1-15 | 0,5 | 0,970 | 0,954 | 0,971 | 0,963 | 0,008 [0,003; 0,013] | ngược | 0,964 | 0,988 | 0,960 | 0,892 |
| bkFratB_R11-25 | 0,5 | 0,962 | 0,911 | 0,930 | 0,910 | 0,052 [0,048; 0,056] | ngược | 1,002 | 0,996 | 0,943 | 0,910 |
| bkFratB_R21-35 | 0,5 | 0,947 | 0,941 | 0,944 | 0,963 | −0,016 [−0,019; −0,013] | có | 0,966 | 0,972 | 0,925 | 0,902 |
| highSchool_R1-15 | 0,5 | 0,913 | 0,916 | 0,905 | 0,914 | −0,001 [−0,006; 0,004] | không rõ | 0,947 | 0,925 | 0,905 | 0,895 |
| highSchool_R11-25 | 0,5 | 0,884 | 0,912 | 0,911 | 0,916 | −0,032 [−0,037; −0,027] | có | 0,932 | 0,936 | 0,910 | 0,885 |
| highSchool_R21-35 | 0,5 | 0,776 | 0,828 | 0,828 | 0,840 | −0,064 [−0,069; −0,059] | có | 0,874 | 0,922 | 0,935 | 0,895 |
| sfhh_R1-15 | 0,5 | 0,935 | 0,903 | 0,899 | 0,898 | 0,037 [0,033; 0,041] | ngược | 0,994 | 0,933 | 0,940 | 0,900 |
| sfhh_R11-25 | 0,5 | 0,913 | 0,915 | 0,893 | 0,925 | −0,012 [−0,019; −0,007] | có | 0,951 | 0,984 | 0,930 | 0,922 |
| sfhh_R21-35 | 0,5 | 0,929 | 0,917 | 0,916 | 0,876 | 0,053 [0,047; 0,058] | ngược | 0,915 | 0,965 | 0,920 | 0,907 |

Số ô: 18/18. Ủng hộ (cận trên CI95 của Δ < 0): 10. Ngược (cận dưới > 0): 7. Kết luận theo cách đọc đã khóa: "một phần".
So với PIc, PIc-FC2 có cận trên CI95 < 1 ở 71/72 cặp (ô, n_k).

## Đọc thêm (sau khi xem kết quả, chỉ để gợi ý)
1. **Chiều hướng phụ thuộc cấu hình, không nhất quán.** 7/18 ô cho kết quả ngược, tức PIc-FC lợi hơn khi có nhiều mẫu. bkFratB R1–15 và R11–25 ngược ở cả hai mức pow.
2. **PIc-FC nhỏ hơn PIc ở gần như mọi cỡ mẫu:** 71/72 cặp (ô, n_k). Ngoại lệ là bkFratB R1–15, pow 0,3, n_k = 20.
3. **Khi chỉ có 20 mẫu mỗi k, QR tốt hơn PIc-FC ở 3/18 ô** (bkFratB R1–15 và R11–25 ở pow 0,3; R11–25 ở pow 0,5).
4. **Phủ k xấu nhất chỉ để báo.** Mỗi k có 400 điểm kiểm tra nên giá trị này dao động mạnh; phương pháp O, vốn hợp lệ, cũng có ô xuống dưới 0,85.
5. Cỡ mẫu không đủ giải thích khi nào PIc-FC có lợi. Đợt 7 thử hai yếu tố khác: số nhóm và mức dễ đoán k.

## Hạn chế về khoảng tin cậy (bổ sung khi soát lại, sau khi đã có kết quả)
CI95 trong báo cáo này tính bằng bootstrap theo điểm kiểm tra, coi các ngưỡng hiệu chỉnh là cố định. 20 lần chia dùng chung một kho 4.800 mẫu nên cách tính này bỏ sót biến thiên giữa các kho. Thử trên dữ liệu giả: SD thật giữa các kho gấp 5,6 lần SD bootstrap với PIc-FC2/PIc (K = 5) và 8,8 lần với PIc/Union (K = 15). Vì vậy CI95 ở đây chỉ đúng **có điều kiện trên kho đã dùng**, và quá hẹp nếu hiểu là độ chắc chắn cho dữ liệu mới.

Kết luận "một phần" theo quy tắc đã khóa giữ nguyên, nhưng việc 10 ô ủng hộ và 7 ô ngược có thể phần lớn là nhiễu giữa các kho. Không nên giải thích riêng từng ô, kể cả điểm 1 ở mục trên. Đợt 7 dùng 200 bộ dữ liệu độc lập nên trả lời câu hỏi này chắc hơn.
