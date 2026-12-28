# Cài lại độc lập PIc-FC từ tài liệu mô tả

> Ghi ngày 23/12/2026, đưa lên repo ngày 27/12 theo Mục 7.2 của Review 27/12. TK, CM và BL là các bản nháp nội bộ lúc đó, không có trên repo; nội dung TK về sau nằm trong thiết kế v2. Kết quả chạy lại 450 bài: `KET_QUA_CAI_LAI_450_BAI.txt`.

## 1. Ghi trước khi mở code (Giai đoạn 1)

Ghi lúc 05:58 UTC 23/12/2026, khi chưa mở `fcport.py`, `fcport2.py`, `kiem_tra_picfc*.py`. SHA-256 của `cai_lai_picfc.py` lúc này bắt đầu bằng e5c20b4ae348b941.

Tài liệu đã đọc: `THIET_KE_v2_NHAP_23_12.md` (viết tắt TK), các tệp .md trong `11_PIcFC/`, `CHUNG_MINH_PIcFC_NHAP.md` (CM), `BO_LUYEN_CHUNG_MINH_23_12.md` (BL), `10_PIcond/GIAO_THUC_PIcond.md`.

| # | Chỗ mơ hồ hoặc thiếu | Tài liệu nói gì | Đã đoán |
|---|---|---|---|
| 1 | Lưới θ 194 điểm | TK 3.2 chỉ ghi "lưới 194 điểm"; giao thức ghi "grid2(μ)", không có công thức | Không đoán được. Coi lưới là đầu vào, mỗi nhóm một lưới tăng dần |
| 2 | θ⁰ | CM: θ⁰ = μ; không nói μ có nằm trên lưới không | Đầu vào là chỉ số lưới khởi đầu |
| 3 | Tắt dần η = 0,5 trên đại lượng nào | TK không nói; CM nhắc "làm tròn np.round", bộ luyện nhắc "làm tròn chỉ số" | Trên chỉ số lưới: round(0,5·cũ + 0,5·mới) |
| 4 | Làm tròn khi trung điểm có phần lẻ ,5 | CM chỉ nhắc np.round | Về số chẵn |
| 5 | "Phản hồi tốt nhất" của nhóm j | CM: chỉ số nhỏ nhất có số phủ ≥ r_j | Như CM |
| 6 | Không mức lưới nào đủ r_j | TK, CM không nói; BL có một hàng cho thấy θ ở mức lớn nhất | Lấy mức lớn nhất |
| 7 | Lượt sửa khả thi | Không tài liệu nào mô tả | Duyệt nhóm một lượt, nhóm nào thiếu r_j thì nâng thẳng lên phản hồi tốt nhất, không giảm nhóm nào |
| 8 | Thứ tự duyệt nhóm | CM: j = 0..K−1; TK không nói | Tăng dần, nhóm k̃ nằm đúng vị trí của nó |
| 9 | Dừng sớm khi hội tụ | Không nói | Luôn đủ 4 vòng |
| 10 | Miền của m | TK không nói; BL ghi 0..5 | 0..\|I\| |
| 11 | Điểm không phù hợp | TK 3.2 **không nêu**; giao thức và CM nói nhị phân | e = 1 khi d > m(x; θ̂) |
| 12 | So p với α | Giao thức: so bằng số nguyên | 10·#{e_i ≥ e_test} > n + 1 |
| 13 | N_j | TK 3.3 không nói đã gồm điểm kiểm tra; giao thức đợt 5 nói | n_j + 1 cho nhóm k̃, n_j cho nhóm khác |
| 14 | Lượng tử hóa | G bội 2^−20 (giao thức đợt 5, không có trong TK); lưới θ "bội của một lũy thừa của 2", không nói lũy thừa nào | np.rint cho w·F; lưới 2^−20 |
| 15 | Lượng tử hóa trước hay sau khi nhân w với F | Không nói | Sau khi nhân |
| 16 | Miền của d̃ | CM: 1..\|I\| | 1..\|I\| |
| 17 | Không ứng viên nào được nhận | CM: m = 0 | 0 |
| 18 | \|I\| khác nhau giữa các điểm khi xếp vào một mảng | Không nói | Cột m > \|I\| cần có cách xử lý, chờ xem API |
| 19 | Nhóm không có điểm hiệu chỉnh nào (n_j = 0) | Không nói | r_j = 0, phản hồi là chỉ số 0 |

Kiểm trên ví dụ tính tay của BL (K = 2, α = 0,25, 10 ứng viên): bản giai đoạn 1 cho đúng θ̂, số phủ và p ở **10/10** hàng, m(x) = 3. Ví dụ này phân biệt được các mục 3, 4, 6, 7 (đổi sang phương án khác thì lệch 1–9 hàng), nhưng **không** phân biệt được mục 8 và 10.

## 2. Sau khi mở `fcport2.py` (Giai đoạn 2)

`fcport2.py` SHA-256 bắt đầu 64bc3c06425334c6, trùng bản đóng băng ghi trong TK. Bản cài lại vẫn tính trực tiếp, không chép code.

**Không đoán được hoặc đoán khác code (3 chỗ, đều về lưới):**

| Mục | Đã đoán | Code làm |
|---|---|---|
| 1. Lưới | Mỗi nhóm một lưới, không có công thức | **Một lưới chung**: mức 0 và 193 mức max_k(μ_k)·e^u, u từ −10 đến 6, bước 1/12 |
| 2. θ⁰ | Chỉ số cho sẵn | Mức lưới gần μ_k nhất **theo log** |
| 14. Lượng tử hóa lưới | Bội 2^−20 | Bội của 2^(⌈log₂(mức lớn nhất)⌉ − 28), tức 28 bit tính từ mức lớn nhất |

**Đoán đúng:** các mục 3–13, 15–17 và 19 (mục 19 chỉ đối chiếu bằng cách đọc code, chưa chạy). Mục 18: code dùng cột m > |I| với F_k = 1, S = |I|; các cột này luôn hòa với m = |I| nên không đổi việc nhận hay loại.

**Bẫy khi gọi `fcport2.py`:** `repair` mặc định là `False`, trong khi đặc tả cần `True`; `K = 15` là hằng số mô-đun, bài có K khác phải gán lại và truyền `ks`; nhóm đánh số từ 1; cột đầu của G là m = 0. Các script `picfc6.py`, `picfc7.py`, `picfc8.py` đều bật `repair=True`.

## 3. So hai bản (Giai đoạn 3)

Bài toán giả ngẫu nhiên, seed 23120001 trở đi, α = 0,10, K = 2–5, n_k = 10–30, |I| lớn nhất 10–40, mỗi bài một điểm kiểm tra. Bộ sinh được chỉnh độ khó trên seed 900–924 trước lượt chính; lúc đó cũng chưa thấy lệch.

| Loại | Số bài | Lệch m(x) | Lệch tập được nhận | Lệch θ̂ (trên số ứng viên) | Bài có hòa | Bài có m(x) < \|I\| | Bài có θ̂ đổi theo d̃ |
|---|---|---|---|---|---|---|---|
| Thường (lưới 194 điểm) | 150 | 0 | 0 | 0/8 567 | 0 | 70 | 125 |
| Hòa đúng tuyệt đối (F, w là bội lũy thừa của 1/2, lưới nguyên) | 150 | 0 | 0 | 0/8 407 | 147 | 117 | 133 |
| Bội 1/3, 1/5, 1/6, 1/7 | 100 | 0 | 0 | 0/5 423 | 5 | 47 | 86 |
| Biên (n_k ∈ {10, 19, 29}, lưới 194 điểm) | 50 | 0 | 0 | 0/2 791 | 0 | 34 | 46 |
| **Tổng** | **450** | **0** | **0** | **0/25 188** | 152 | 268 | 390 |

- 126 bài có ít nhất 5% số điểm bị hòa ở độ sâu tối ưu, đều thuộc loại thứ hai.
- 85 bài có ứng viên với p bằng đúng α, nên dấu ">" được thử thật.
- 368 bài có ít nhất một ứng viên bị bác. 5 bài có tập nhận không liền khối.
- 0 lệch trên 450 bài chỉ cho biết tỉ lệ lệch dưới khoảng 0,7% (cận trên 95%) **với bộ sinh này**. Không phải chứng minh hai bản luôn trùng nhau.

## 4. Mỗi cách hiểu khác làm đổi bao nhiêu bài

Lấy 120 bài đầu của lượt chính (30 thường, 50 hòa, 30 bội lẻ, 10 biên). Mỗi hàng đổi đúng một chỗ so với bản đã khớp. Bảng này cũng cho thấy bộ bài đủ nhạy để bắt lỗi cài đặt.

| Cách hiểu khác | Khác m(x) | Khác tập |
|---|---|---|
| Bỏ lượt sửa khả thi | 57/120 | 70/120 |
| Lượt sửa thay hẳn θ_j bằng phản hồi tốt nhất, cho phép giảm | 43/120 | 58/120 |
| Mức ⌈(N_j + 1)(1 − α)⌉ (bản cũ, còn trong CM) | 42/120 | 63/120 |
| Tắt dần trên giá trị θ thay cho chỉ số lưới | 19/120 | 25/120 |
| Tắt dần trên log(1 + θ) | 13/120 | 26/120 |
| Phần lẻ ,5 làm tròn xuống | 12/120 | 23/120 |
| Phần lẻ ,5 làm tròn lên | 7/120 | 19/120 |
| Duyệt nhóm từ K về 1 | 12/120 | 28/120 |
| Lưới riêng từng nhóm μ_j·e^u (chỉ 40 bài dùng lưới 194 điểm) | 4/40 | 6/40 |
| Không mức nào đủ r_j thì giữ nguyên | 0/120 | 2/120 |
| Miền m bắt đầu từ 1 | 0/120 | 0/120 |
| Lưới bội 2^−20, lưới 24 bit, hoặc float64 không lượng tử hóa | 0/120 | 0/120 |

Khác biệt ở đây là khác kết quả so với bản đóng băng, không có nghĩa là cách hiểu đó mất phủ. Hàng cuối không cho phép kết luận lượng tử hóa vô hại: KT1 của bản float32 từng lệch 10/400 bài nhiều hòa.

## 5. Chỗ duy nhất hai bản khác nhau: F không đơn điệu

Ngoài phạm vi đặc tả, tôi hoán vị F theo m để phá tính đơn điệu:

| Bộ bài | Lệch θ̂ | Lệch tập | Lệch m(x) |
|---|---|---|---|
| 40 bài cỡ như Mục 3 | 5 | 2 | 0 |
| 7 200 bài rất nhỏ (K = 2, n_k = 1–4, \|I\| = 2–5, α = 0,25) | 130 | 11 | 1 |
| Đối chứng F đơn điệu: 800 bài rất nhỏ | 0 | 0 | 0 |

**Ví dụ nhỏ nhất tìm được** (α = 0,25, K = 2, mỗi nhóm 1 điểm, |I| = 3, lưới {0; 2; 4; 6}, θ⁰ = (2; 2), w = 1). Điểm nhóm 1 có d = 2, F₁ = (1; 0,25; 1), F₂ = (0,5; 1; 1). Với ứng viên thuộc nhóm 2, bước đầu tiên giải θ₁ khi θ₂ = 2:

| θ₁ | Giá trị tại m = 0; 1; 2; 3 | m chọn | Phủ d = 2? |
|---|---|---|---|
| 0 | 0; 0; 0; −1 | 2 | có |
| 2 | 0; 2; 0,5; 1 | 1 | không |
| 4 | 0; 4; 1; 3 | 1 | không |
| 6 | 0; 6; 1,5; 5 | 1 | không |

Mức nhỏ nhất đủ r₁ = 1 là θ₁ = 0. `fcport2.py` thử mức lớn nhất trước, thấy không đủ nên coi như không mức nào đủ và lấy mức lớn nhất. So với câu "mức nhỏ nhất có số phủ ≥ r_j" thì **code sai ở ca này**, vì cách tìm của nó cần số phủ không giảm theo θ_j. Điều đó đúng khi F đơn điệu. Pipeline có bảo đảm: `10_PIcond/picond.py` lấy `np.maximum.accumulate` theo m. Vậy đây không phải lỗi trên dữ liệu đang dùng, nhưng bài báo phải nêu F_k đơn điệu theo m là điều kiện của thuật toán.

## 6. Bài báo phải viết thêm để người khác cài lại được

TK Mục 3 thiếu hoặc chưa nói đủ các ý dưới đây; vài ý chỉ có trong giao thức hoặc bản nháp chứng minh. Các ý 1–5 làm đổi kết quả nhiều nhất trong Mục 4.

1. **Lượt sửa khả thi:** duyệt j = 1..K một lần; nếu số phủ nhóm j < r_j thì đặt θ_j = phản hồi tốt nhất, không tắt dần; không giảm nhóm nào.
2. **N_j là cỡ nhóm trong tập tăng cường:** n_j + 1 với j = k̃, n_j với nhóm khác. Bỏ mức cũ trong CM.
3. **Phản hồi tốt nhất:** mức lưới nhỏ nhất có số phủ ≥ r_j khi giữ các θ khác; không mức nào đủ thì lấy mức lớn nhất.
4. **Tắt dần trên chỉ số lưới:** chỉ số mới = round(0,5·cũ + 0,5·phản hồi), phần lẻ ,5 về số chẵn.
5. **Thứ tự:** nhóm 1 đến K trong mỗi vòng, dùng ngay giá trị vừa cập nhật, luôn đủ 4 vòng, không dừng sớm.
6. **Lưới 194 điểm:** công thức ở Mục 2, dùng chung cho mọi nhóm; θ⁰_k là mức gần μ_k nhất theo log.
7. **Điểm không phù hợp:** e = 1{d > m(x; θ̂)}. TK 3.2 nói "p-giá trị Mondrian" mà không nói điểm số là gì.
8. **p-giá trị:** #{i thuộc nhóm k̃ của tập tăng cường: e_i ≥ e_kiểm tra}/(n_k̃ + 1), nhận khi p > α (dấu lớn hơn hẳn).
9. **Miền:** m ∈ {0, …, |I|}, F_k(0) = 0, F_k(|I|) = 1, d̃ ∈ {1, …, |I|}, m(x) = 0 nếu không nhận ứng viên nào.
10. **F_k đơn điệu theo m** là điều kiện của thuật toán (Mục 5). TK 3.1 chỉ nhắc như một đặc điểm của mô hình.
11. **Số học:** w_k·F_k làm tròn về bội 2^−20 **sau khi nhân**; lưới θ theo Mục 2; tính bằng số nguyên 64 bit.
12. **π_k và μ:** TK dùng π_k mà không định nghĩa. Trong code, π_k là trung bình của 0,9·p̂_k + 0,01 trên tập học X; μ tính bằng 120 bước lặp nhân, khởi đầu 100, hệ số 2,0. Phần này tôi chỉ đọc, chưa cài lại.

**Một câu trong giao thức không khớp code:** `GIAO_THUC_DOT7_MO_PHONG.md` ghi trọng số trộn "0,9·p̂ + 0,1/K như trên dữ liệu dev", nhưng cả code dữ liệu dev lẫn `dot7_mo_phong.py` dùng 0,9·p̂ + 0,01 với mọi K (0,1/15 ≈ 0,0067; 0,1/5 = 0,02).

## 7. Giới hạn

- **TK Mục 2–4 một mình không đủ để cài lại.** Bản giai đoạn 1 đoán đúng phần lớn nhờ thêm CM, BL và giao thức đợt 5. Ví dụ trong BL do chính `fcport2.py` sinh ra, nên việc chọn cách hiểu ở giai đoạn 1 không hoàn toàn độc lập với code.
- **Chưa thử:** K = 15, n_k khoảng 160, |I| trên 40 (cỡ của dữ liệu dev và E1); α khác 0,10 ngoài các ví dụ nhỏ; nhóm không có điểm hiệu chỉnh.
- **Chưa cài lại:** mô hình F_k, p̂, π_k, μ. Kết quả chỉ nói về bước hiệu chỉnh khi đã có w, F, μ.
- **Khớp nhau không chứng minh phủ.** Hai bản cùng theo một định nghĩa; nếu định nghĩa sai thì cả hai cùng sai.
- Hòa đúng tuyệt đối chủ yếu nằm ở một kiểu bài. Loại bội 1/3, 1/5, 1/6, 1/7 chỉ có 5/100 bài còn hòa sau khi lượng tử hóa.
- So p với α trong `fcport2.py` dùng số thực `a*(n+1)`. Với α = 0,10 và n + 1 đến 20 000, kết quả trùng so bằng số nguyên. Với α tùy ý thì không chắc, ví dụ α = 0,29, n + 1 = 100 cho kết quả khác.

## 8. Chạy lại

```
python -B cai_lai_picfc.py thuong 23120001 150
python -B cai_lai_picfc.py hoa_2 23120001 150
python -B cai_lai_picfc.py hoa_le 23120001 100
python -B cai_lai_picfc.py bien 23120001 50
python -B cai_lai_picfc.py nhay hoa_2 23120001 50
python -B cai_lai_picfc.py khong_don_dieu
```

Bốn lệnh đầu mất khoảng 5 phút, một luồng; chỉ in ra màn hình. Số ở Mục 3 lấy từ bản `cai_lai_picfc.py` có SHA-256 bắt đầu d321f5be1e9053ae. Bảng 7 200 bài ở Mục 5 và hàng "lưới riêng từng nhóm" ở Mục 4 chạy bằng đoạn mã tạm, không nằm trong tệp.
