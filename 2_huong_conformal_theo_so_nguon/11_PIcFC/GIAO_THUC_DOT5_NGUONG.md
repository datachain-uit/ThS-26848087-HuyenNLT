# Giao thức đợt 5 (THĂM DÒ, dữ liệu dev): đặc tả cuối của PIc-FC — ngưỡng tối thiểu và số học chính xác

Viết ngày 23/12/2026, push trước khi chạy (QĐ36). Mục đích: chọn đặc tả cuối của PIc-FC **trước khi đóng băng** trong thiết kế v2 (QĐ32). Không phải thí nghiệm xác nhận (QĐ34).

## Vấn đề 1. Ngưỡng chặt hơn mức cần thiết
Trong `fcport.py`, bộ giải Θ yêu cầu mỗi nhóm có N_j điểm phải phủ ít nhất ⌈(N_j + 1)(1 − α)⌉ điểm. N_j đã gồm điểm kiểm tra (khi j = k̃), nên phép cộng 1 bị tính hai lần. Mức nhỏ nhất đủ dùng là ⌈N_j(1 − α)⌉:

- Nếu điểm kiểm tra không được phủ thì p = (số điểm nhóm k̃ không được phủ)/N_k̃.
- Khi số điểm được phủ ≥ ⌈N_k̃(1 − α)⌉, số điểm không được phủ ≤ ⌊αN_k̃⌋, nên p ≤ α và ứng viên bị bác bỏ.
- Khi điểm kiểm tra được phủ thì p = 1 và ứng viên được nhận. Vậy tập nhận đúng bằng {d̃ : d̃ ≤ m(x; θ̂)}, không nhận thừa.

Tính hợp lệ không phụ thuộc mức này: định lý chỉ cần Θ là hàm đối xứng của đa tập. Mức này chỉ ảnh hưởng kích thước tập. PIc (đối chứng) dùng phân vị ⌈(n + 1)(1 − α)⌉ trên n điểm hiệu chỉnh, tức cùng số điểm với mức tối thiểu ở đây; bản cũ của PIc-FC đòi nhiều hơn PIc 0 hoặc 1 điểm mỗi nhóm.

| n_k | Bản cũ cần phủ | Mức tối thiểu |
|---|---|---|
| 20 | 20/21 | 19/21 |
| 60 | 56/61 | 55/61 |
| 160 | 146/161 | 145/161 |

## Vấn đề 2. Hai thứ tự cộng ở float32
`fcport.py` tính Σ_k θ_k G_k(x, m) − S(x, m) ở float32 theo hai cách: hàm `c()` cộng các nhóm khác trước rồi mới cộng nhóm j; hàm `escores_cal()` cộng cả K nhóm một lượt. Khi hai độ sâu có giá trị bằng nhau, làm tròn khác nhau có thể chọn hai m khác nhau, nên số điểm được phủ ở bước giải Θ và ở bước p-giá trị lệch nhau. KT1 chính thức (`KIEM_TRA_PIcFC.md`, 23/12) xác nhận: 0/700 bài thường và bài biên lệch, 10/400 bài nhiều hòa lệch, nên KT1 của `fcport.py` không đạt. Trong 10 bài đó, so với tính trực tiếp, lối tắt nhận thừa 13 và nhận thiếu 48 giá trị d̃, tức lệch cả hai chiều. KT3 không phát hiện thiếu phủ ở `fcport.py`.

**Sửa:** làm tròn G về bội 2^−20 và lưới θ về bội của một lũy thừa của 2, rồi tính bằng số nguyên int64 (có assert chống tràn). Kết quả không còn phụ thuộc thứ tự cộng hay số luồng. Phép làm tròn cố định trước tập hiệu chỉnh nên không ảnh hưởng tính hợp lệ.

Hai thay đổi nằm trong `fcport2.py`; `fcport.py` giữ nguyên để đối chiếu.

## Vấn đề 3. Pipeline chưa tái lập chính xác
Hai lần chạy thử cùng seed cho PIc-FC2/PIc khác nhau (0,827 và 0,848). Nguồn: `predict_proba` của rừng ngẫu nhiên chạy đa luồng, lệch cỡ 4·10^−16 giữa các lần gọi; mô hình F dùng các xác suất này làm đặc trưng nên khớp khác đi. Đợt 3 và đợt 4 (cùng seed) cũng lệch nhau, ví dụ PIc-FC/PIc ở bkFratB R1-15, pow 0,3 là 0,896 và 0,866. CI95 bootstrap theo mẫu không gồm phần biến thiên này.

**Sửa:** `picfc6.py` và `picfc7.py` gọi `predict_proba` một luồng và làm tròn 10 chữ số. Số của đợt 1–4 giữ nguyên, khi trích phải ghi chú mức dao động này. E1 phải tính biến thiên do khớp lại mô hình vào CI (bootstrap theo thế giới, mỗi thế giới khớp lại F).

## Phần A. Tính đúng của bản mới
Chạy lại KT1, KT2, KT3 và đo chi phí như `GIAO_THUC_KIEM_TRA_PIcFC.md`, cùng tiêu chí, với seed mới (KT1: 31001; KT2: 31100–31109; KT3: 32000–33999; chi phí: 33000). Script: `kiem_tra_picfc2.py`. Bản tham chiếu dùng cùng mức ⌈0,9N_j⌉ và tính bằng int64 trên các giá trị đã lượng tử hóa, theo một thứ tự cộng riêng. Bài nhiều hòa gồm hai kiểu: seed chẵn dùng bội của 1/4 và 1/8 (vẫn bằng nhau sau khi lượng tử hóa), seed lẻ dùng bội của 1/3 như KT1 cũ (gần hòa, là kiểu đã làm lộ lỗi). Báo kèm số bài có điểm hòa tại θ khởi đầu.

## Phần B. Kích thước trên dữ liệu dev
Như đợt 4: 3 đồ thị × 3 dải R0, pow ∈ {0,3; 0,5}, B = 20 lần chia, cùng seed chia. Phương pháp: O, Union, NAPS_bestX, QR, PIc, PIc-FC (`fcport.py`), PIc-FC1x (ngưỡng cũ, số học chính xác), PIc-FC2 (ngưỡng tối thiểu, số học chính xác), MDCP tích lũy. PIc-FC1x tách riêng ảnh hưởng của làm tròn: báo số điểm kiểm tra có m(x) khác PIc-FC và tỉ số kích thước. Script: `picfc6.py`.

## Quy tắc chọn (khóa trước)
Chọn PIc-FC2 làm đặc tả đóng băng khi có đủ:
1. Phần A đạt cả KT1, KT2, KT3.
2. Phủ k xấu nhất của PIc-FC2 ≥ 0,88 ở cả 18 ô.
3. Cận trên CI95 của PIc-FC2/PIc-FC < 1,00 ở ≥ 12/18 ô.

Nếu đạt 1 và 2 nhưng trượt 3: chọn PIc-FC1x (giữ ngưỡng cũ, vẫn dùng số học chính xác), sau khi chạy phần A cho bản đó. Nếu trượt 1: chưa đóng băng, tìm nguyên nhân trước. Không thử thêm mức ngưỡng nào khác. H2 và H3 trên dev báo cho bản được chọn, kèm số của bản kia.

## Những gì đã biết trước khi khóa
Để kiểm tra code, đã chạy thử trên một mẫu nhỏ của highSchool R1-15 (600 mẫu trong pool, 2 lần chia, n_k = 20). Kết quả: PIc-FC2/PIc-FC = 0,48 (pow 0,3) và 0,62 (pow 0,5); PIc-FC2/PIc = 0,83 và 0,72; phủ k xấu nhất của PIc-FC2 0,905 và 0,913; PIc-FC1x trùng PIc-FC ở 606/606 điểm. Mẫu này có nhóm rất nhỏ nên lợi ích của mức tối thiểu lớn hơn nhiều so với lượt chính thức (n_k khoảng 160). Quy tắc chọn ở trên không đổi sau khi xem các số này. KT1 của bản mới đã chạy thử với seed 1–99: 0 lệch.

## Chạy (sau khi push)
`python kiem_tra_picfc2.py --kt=1` (rồi `--kt=2`, `--kt=3`, `--kt=4`, `--bao-cao`); `python picfc6.py --graph=highSchool`, tương tự sfhh, bkFratB. Kết quả: `results/kiem_tra2_*`, `results/picfc6_*.json`. Các script lưu theo từng phần và chạy tiếp được nếu bị ngắt.
