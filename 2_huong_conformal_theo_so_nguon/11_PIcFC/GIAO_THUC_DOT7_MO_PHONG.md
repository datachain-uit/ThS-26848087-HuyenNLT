# Giao thức đợt 7 (THĂM DÒ): PIc-FC có lợi khi nào và vì sao

Viết ngày 23/12/2026, push trước khi chạy (QĐ36). Không phải thí nghiệm xác nhận (QĐ34). Không thay đổi phương pháp.

## Câu hỏi
Trên dữ liệu dev, tỉ số kích thước PIc-FC/PIc dao động từ 0,87 đến 0,99 giữa các ô mà chưa có lời giải thích. PIc dùng chung một ngưỡng cho mọi k, lấy max trên 15 nhóm, nên một nhóm khó hoặc một nhóm có ngưỡng dao động mạnh làm tập to ra ở **mọi** điểm. PIc-FC có một nhân tử cho mỗi k, nên phần nới ra của nhóm k chỉ ảnh hưởng tới các điểm mà mô hình cho là có k nguồn. Nếu cách hiểu này đúng thì lợi ích phải phụ thuộc vào: số mẫu mỗi nhóm, số nhóm, và mức dễ đoán k từ x.

## 7A. Mô phỏng (`dot7_mo_phong.py`)
**Sinh dữ liệu.** k ∈ {1..K}. Tín hiệu về k: z | k ~ N(k, σ²). |I| đều trên {10..40}. d | x, k có F_k(m | x) = (m/|I|)^{a_k(z)}, với log a_k = giá trị cách đều từ −1,8 đến −0,6 theo k, cộng 0,6/(K−1)·(z − (K+1)/2). d tính trên cùng thang với dữ liệu dev: số nút phải lấy từ đầu bảng xếp hạng.

**48 cấu hình:** K ∈ {5, 15} × n_k ∈ {20, 40, 80, 160} × σ ∈ {0,5; 1,5; 4} × mô hình ∈ {đúng, sai}. Mô hình sai: số mũ nhân e^{±0,4} xen kẽ theo k, và posterior của k tính với 1,5σ. Trọng số như trên dữ liệu dev: w_k(x) = (0,9·p̂_k(x) + 0,01)/π_k, với π_k là trung bình của tử số trên tập tổng thể 6.000 mẫu, tính riêng cho từng mô hình.

**Lặp:** 200 bộ dữ liệu độc lập mỗi cấu hình, mỗi bộ 60 điểm kiểm tra chia đều theo k. Seed gốc 41000. Cùng bộ dữ liệu cho hai mô hình và cho mọi n_k (tập nhỏ nằm trong tập lớn).

**Phương pháp (α = 0,10, hiệu chỉnh theo k, k ẩn lúc kiểm tra):**
- PIc-FC2 (`fcport2.py`), PIc, Union, O (biết k). Ngưỡng vô hướng của PIc, TACH và TACH_X tìm nhị phân nên gần như chính xác; trên dữ liệu dev (đợt 1–6) PIc dùng lưới 160 mức, làm PIc lớn thêm 1–3%.
- **TACH:** cùng quy tắc K nhân tử, nhưng khớp nhân tử trên nửa đầu của tập hiệu chỉnh, rồi hiệu chỉnh một ngưỡng vô hướng theo từng k trên nửa sau và lấy max. Đây là cách tách mẫu thông thường, cùng khung "khớp ở phần riêng, ngưỡng vô hướng, max theo nhóm" với Aldirawi & Guo (2026), **không phải bản cài lại** phương pháp của họ.
- **TACH_X:** khớp K nhân tử trên một tập học X riêng (120 mẫu có nhãn mỗi k, độc lập với tập hiệu chỉnh), rồi dành **toàn bộ** tập hiệu chỉnh cho ngưỡng vô hướng. Trên dữ liệu dev tập X này có sẵn, nên đây là đối chứng mạnh hơn TACH. Khi n_k nhỏ, TACH_X dùng nhiều mẫu có nhãn hơn PIc-FC2.
- LT: quy tắc với mô hình đúng và nhân tử tổng thể đúng, làm mốc kích thước (không dùng được trong thực tế).

**Đo:** kích thước min(m, |I|); tỉ số kích thước với CI95 bootstrap 4.000 lần theo bộ dữ liệu; độ phủ từng k; số nhóm hiệu dụng = trung bình của exp(entropy của trọng số k).

### Cách đọc (khóa trước)
Lợi ích của một cấu hình là tỉ số PIc-FC2/PIc (nhỏ hơn là lợi hơn). Mỗi so sánh tính khi CI95 của hiệu hai tỉ số nằm hẳn dưới 0.

| Giả thuyết | So sánh | Ủng hộ khi |
|---|---|---|
| G1. Lợi ích tăng khi ít mẫu | n_k = 20 so với 160, 12 cặp | ≥ 8/12 |
| G2. Lợi ích tăng theo số nhóm | K = 15 so với 5, tại n_k ∈ {20, 40}, 12 cặp | ≥ 8/12 |
| G3. Lợi ích lớn hơn khi k dễ đoán | σ = 0,5 so với 4, 16 cặp | ≥ 11/16 |
| G4. Lợi ích lớn hơn khi mô hình sai | sai so với đúng, n_k = 160, 6 cặp | ≥ 4/6 |
| G5. Khớp trong full conformal thì tập nhỏ hơn khớp trên dữ liệu riêng | PIc-FC2/b có cận trên CI95 < 1, b là bản nhỏ hơn trong {TACH, TACH_X}, 48 cấu hình | ≥ 32/48 |

Độ phủ: báo số cặp (cấu hình, k) có trung bình + 3 sai số chuẩn < 0,90. PIc-FC2 phải bằng 0; nếu khác 0 thì dừng, tìm nguyên nhân trước khi dùng bất kỳ số nào của đợt này. Phép kiểm này yếu khi K = 15 (800 điểm mỗi cặp: phủ thật 0,871 chỉ bị phát hiện khoảng 27%), nên bằng chứng chính về phủ vẫn là KT3.

Giả thuyết không được ủng hộ cũng báo đầy đủ. Không đổi ngưỡng, không thêm cấu hình sau khi xem kết quả.

## 7B. Đối chiếu với dữ liệu dev (`dot7b_do_doan_k.py`)
Trên 9 cấu hình dev (3 đồ thị × 3 dải R0), tính số nhóm hiệu dụng của trọng số w_k(x) (chuẩn hóa tổng bằng 1) trên tập đánh giá, rồi so thứ hạng với PIc-FC2/PIc của đợt 5 tại pow 0,3 và 0,5.

**Dự đoán khóa trước:** Spearman dương (k càng khó đoán thì PIc-FC càng ít lợi). Chỉ có 9 cấu hình và chúng không độc lập, nên chỉ báo hướng và giá trị, không kiểm định.

## Những gì đã biết trước khi khóa
- Tỉ số PIc-FC/PIc trên dữ liệu dev từ đợt 1–4 đã xem. Số nhóm hiệu dụng trên dữ liệu dev **chưa** tính.
- **Hai bản script.** Bản đầu có lỗi: không chia w cho π, nên ở mô hình sai với K = 15 có nhóm không thể đạt phủ 0,90, nhân tử tổng thể phân kỳ và PIc hỏng. Lỗi tìm thấy khi soát code, trước khi push; các số chạy thử của bản đầu ở dòng dưới vì vậy không đáng tin ở mô hình sai.
- Bản đầu: chạy thử với seed khác (seed 1), 6 bộ dữ liệu mỗi cấu hình, xem được 42/48 cấu hình. PIc-FC2/PIc khoảng 0,78–0,92 tại σ = 0,5 và 0,89–1,02 tại σ = 4; PIc-FC2/TACH khoảng 0,74–1,04. **G2 và G3 được viết lại sau khi thấy các số này, nên lượt chính chỉ là lặp lại trên seed mới, không phải phép thử mù.** Lượt chạy thử **không** ủng hộ G1 (1/8 cặp) và G4 (0/3 cặp); vẫn giữ hai giả thuyết này để kiểm lại với đủ số lần lặp. G5 đạt ở 36/42 cấu hình.
- Bản sửa: thử 3 cấu hình (6 bộ dữ liệu): PIc-FC2/PIc = 0,880; 1,056; 0,978. Khi soát code còn thử trên seed riêng (20 bộ dữ liệu): PIc-FC2/PIc 0,926–0,946 ở ba cấu hình mô hình sai, K = 15; PIc-FC2/TACH_X 0,81–0,90 ở ba cấu hình mô hình đúng. Các ngưỡng G1–G5 giữ nguyên từ bản đầu.
- Lượt chạy thử được lưu tại máy, không tính vào kết quả.

## Giới hạn
- Mô phỏng một chiều tín hiệu, một họ phân phối của d. Kết luận chỉ nói về cơ chế, không thay cho kết quả trên đồ thị thật.
- QR không có trong mô phỏng vì cần tập huấn luyện riêng; so với QR chỉ dựa vào dữ liệu dev và E1.

## Chạy
`python dot7_mo_phong.py --lo=0/4` (và 1/4, 2/4, 3/4), sau đó `python dot7_mo_phong.py --bao-cao`. Tối đa 2 cửa sổ cùng lúc vì RAM. Phần 7B chạy sau đợt 5: `python dot7b_do_doan_k.py`, sau đó thêm `--bao-cao`. Ngắt giữa chừng thì chạy lại cùng lệnh. Kết quả: `results/dot7_lo*.jsonl`, `results/dot7b_*.json`, `KET_QUA_DOT7A.md`, `KET_QUA_DOT7B.md`.
