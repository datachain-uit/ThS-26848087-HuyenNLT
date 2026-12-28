> **Bản nháp ngày 23/12/2026, đưa lên repo làm bằng chứng cho Mục 7.2 của Review 27/12.** Chưa khóa. Giao thức E1 chính thức (hạn 03/01/2027) sẽ thay bản này theo QĐ37–QĐ41: tách H3 thành H3a và H3b, MDCP dạng TACH_X, thêm O_x, pow 1,0 trên 10 thế giới, khối Digg. Phần kiểm chứng ở đây là Mục 4.1 (xác suất trượt H1).

# Giao thức E1 — BẢN NHÁP (hạn gửi 03/01/2027)

> Nháp ngày 23/12/2026. Chưa khóa, chưa chạy. Chỉ chạy khi giảng viên duyệt (Mục 8 Review 20/12). Chỗ **[chốt]** là quyết định của học viên. Đã điền kết quả đợt 5.

## 1. Câu hỏi
Trên dữ liệu chưa từng dùng để phát triển, PIc-FC có (H1) phủ hợp lệ theo từng k, (H2) nhỏ hơn PIc, (H3) nhỏ hơn baseline hợp lệ tốt nhất ít nhất 5% hay không?

## 2. Phương pháp (đóng băng)
- PIc-FC: `fcport2.py`, SHA `64bc3c06425334c6`, mức ngưỡng ⌈N_j(1 − α)⌉ (PIc-FC2), chọn theo quy tắc khóa ở `GIAO_THUC_DOT5_NGUONG.md`.
- Đối chứng: PIc với ngưỡng tìm nhị phân (PIc_min ở đợt 8; lưới 160 mức của đợt 1–6 làm PIc lớn thêm 1–3%); QR tuyến tính (P_bigX+); **QR_GB và QR_GBr** (hồi quy phân vị bằng gradient boosting, cùng đặc trưng, dữ liệu và siêu tham số với F của PIc-FC; định nghĩa ở `GIAO_THUC_DOT8_QR_MANH.md`); Union; NAPS_bestX; MDCP tích lũy; O (biết k).
- Ablation: TACH, khớp nhân tử trên nửa đầu tập hiệu chỉnh, hiệu chỉnh ngưỡng theo k trên nửa sau; TACH_X, khớp nhân tử trên 1.800 mẫu xi, dành cả tập hiệu chỉnh cho ngưỡng.
- Ding et al., Kandinsky, MDCP-M1 và PI_X: đã so ở đợt 3 trên dữ liệu dev. **[chốt]** Đề xuất không chạy lại ở E1, vì QĐ35 không tính thắng trước các phương pháp này và mỗi phương pháp thêm giờ máy cho 390 thế giới.
- α = 0,10; k = 1..15; pow ∈ {0,3; 0,5; 1,0}, pow 1,0 chỉ báo.
- Không sửa code phương pháp sau khi khóa. Sửa lỗi bắt buộc phải ghi vào `DEVIATIONS.md` và chạy lại toàn bộ khối.

## 3. Dữ liệu

### 3.1 Khối SIR (9 cấu hình)
highSchool, sfhh, bkFratB × R0 ∈ {1–15, 11–25, 21–35}, γ ∈ [0,1; 0,4].

| Vai trò | Số mẫu mỗi cấu hình | Dùng cho |
|---|---|---|
| Huấn luyện SD-STGCN | 21.200, sinh 1.414 mẫu mỗi k rồi bỏ ngẫu nhiên 10 (20.000 huấn luyện, 400 validation, 800 kiểm tra mô hình) | Huấn luyện một lần, siêu tham số theo `batch_process.sh` của tác giả |
| Thế giới 1..W | 8.010 mỗi thế giới (534 mẫu mỗi k) | Mỗi thế giới chạy trọn quy trình như dữ liệu dev: 1.400 mẫu học bộ đoán k; 1.800 mẫu xi học w và μ; F và mọi bản QR học trên X+ (định nghĩa dưới bảng); phần còn lại (khoảng 320 mẫu mỗi k) chia đôi hiệu chỉnh/kiểm tra |

**X+ = 1.800 mẫu xi + toàn bộ 2 × 8.010 mẫu của hai dải R0 còn lại, cùng đồ thị và cùng thế giới.** Đúng như pipeline đã dùng ở đợt 1–6. X+ không chứa mẫu nào của phần hiệu chỉnh/kiểm tra, nên không ảnh hưởng tính hợp lệ. Hệ quả: ba cấu hình của cùng một đồ thị dùng chung dữ liệu trong mỗi thế giới nên không độc lập với nhau; CI từng cấu hình vẫn đúng, còn số cấu hình đạt không được coi là số lần lặp độc lập.

Mỗi thế giới khớp lại F, bộ đoán k và QR từ đầu, nên CI theo thế giới đã gồm biến thiên do khớp mô hình. Trên dữ liệu dev, biến thiên này làm tỉ số PIc-FC/PIc lệch tới 0,03 ở một ô.

### 3.2 Khối LFR (4 cấu hình)
μ ∈ {0,1; 0,3} × {SI, IC}. **Mỗi thế giới một đồ thị LFR mới** cùng tham số, bộ chấm điểm HGB cấu trúc như đợt 2. Không dùng lại các thế giới 9500–9502.

Script: `sinh_do_thi_LFR_E1.py`. Đã thử 12 đồ thị với seed thử: chạy lại cho cùng SHA-256, cỡ và cấu trúc tương đương đồ thị dev. **μ là tham số đưa vào bộ sinh, không phải tỉ lệ đo được.** Trên đồ thị dev, tỉ lệ cạnh nối hai cộng đồng đo được là 0,195 khi μ = 0,1 và 0,405 khi μ = 0,3; 12 đồ thị sinh thử cho 0,185–0,192 và 0,401–0,412. Hàm `LFR_benchmark_graph` của networkx nối cạnh ngoài cộng đồng lần lượt theo nút, và cạnh nhận từ nút khác cũng tính vào bậc, nên tỉ lệ thật cao hơn μ (suy từ cách cài, chưa kiểm riêng). Bài phải ghi cả hai con số.

X+ ở khối này: trên mỗi đồ thị mới, mô phỏng **ba mẻ** với ba seed riêng, mỗi mẻ 8.010 mẫu và một bộ chấm điểm riêng. Mẻ 1 là mẻ đánh giá; mẻ 2 và 3 chỉ vào X+. Đợt 2 cũng dùng hai mẻ khác làm X+, nhưng trên cùng một đồ thị cố định cho mọi thế giới. **[chốt]**

### 3.3 Hai điểm phải sửa so với bộ sinh của tác giả
Phát hiện khi rà code `sim_entire_mix_random.py` và chạy thử:

| Vấn đề | Bằng chứng | Xử lý trong E1 |
|---|---|---|
| **Seed không có tác dụng.** ndlib gọi `np.random.seed(None)` mỗi khi tạo mô hình lây, xóa seed 42 | Chạy hai lần cùng lệnh cho hai tệp khác nhau. Chỉ mẫu đầu tiên trùng tập nguồn, và mẫu này trùng ở cả ba dải R0 của dữ liệu bkFratB | Mỗi lượt lây nhận một seed riêng. Chạy lại hai lần cho cùng SHA-256 |
| **Điều kiện bùng phát không chạy.** Code viết `if sim.is_outbreak and …`, thiếu dấu `()` | Đọc code; biểu thức luôn đúng | **[chốt]** Đề xuất giữ hành vi thật của bản gốc (không lọc) để cùng phân phối với dữ liệu dev, và ghi rõ trong bài |

Ngoài ra k được phân tầng: bản gốc bốc k đều rồi loại các lượt ngắn hơn 17 bước, nên k nhỏ bị thiếu mẫu.

**Đã kiểm rò rỉ trên dữ liệu dev:** tệp huấn luyện (21.200) và tệp kiểm tra (8.000) của tác giả chỉ trùng tập nguồn ở mẫu đầu tiên trong 5.000 mẫu đầu, kiểm ở 2 cấu hình bkFratB. Không thấy dấu hiệu dữ liệu kiểm tra nằm trong dữ liệu huấn luyện.

### 3.4 Seed
Khóa seed = [50000, đồ thị, dải R0, vai trò, số thứ tự thế giới]. Mọi tệp ghi số mẫu, số lượt thử mỗi k và SHA-256 vào `SO_DU_LIEU.jsonl` ngay khi sinh. Script: `sinh_du_lieu_E1.py`.

## 4. Đánh giá
- Mỗi thế giới chia hiệu chỉnh/kiểm tra B lần, phân tầng theo k. Lấy trung bình trong thế giới, rồi tính CI95 theo thế giới.
- Kích thước = min(m, |I|); báo kèm |C|/|I|.
- Tỉ số kích thước = tỉ số của hai trung bình, ghép cặp theo thế giới; CI95 bootstrap 10.000 lần theo thế giới. Không dùng bootstrap theo mẫu trong một kho như đợt 1–6 vì cách đó cho CI quá hẹp.
- CI này vẫn có điều kiện trên một mô hình SD-STGCN cho mỗi cấu hình (huấn luyện một lần); phải ghi rõ trong bài.
- "Phủ ở k xấu nhất" chỉ để mô tả: giá trị nhỏ nhất trong 15 nhóm lệch xuống dưới mức thật (một phương pháp phủ đúng 0,90 ở mọi k vẫn cho trung bình khoảng 0,887 với cỡ mẫu của một kho). H1 đọc theo từng k.
- Phủ theo k: trung bình theo thế giới, CI95 dùng phân phối t.
- Mọi bảng ghi rõ số sau dấu ± là độ lệch chuẩn hay sai số chuẩn, tính trên đơn vị nào (thế giới), và gồm những nguồn biến thiên nào.

### 4.1 Chọn B và số thế giới W **[chốt]**
H1 đòi **mọi** cặp (thiết lập, k) có cận dưới CI95 ≥ 0,89. Có 13 cấu hình × 3 mức pow × 15 = 585 cặp, nên một phương pháp hoàn toàn hợp lệ vẫn có thể trượt do nhiễu. Bảng tính xác suất cả 585 cặp cùng đạt khi phủ thật đúng mức danh nghĩa 0,90 (`do_manh_H1.py`, coi các cặp độc lập):

| B | W | P(mọi cặp đạt) | Số lần chia so với B = 20, W = 30 |
|---|---|---|---|
| 5 | 30 | 0,000 | 0,25 |
| 10 | 30 | 0,755 | 0,50 |
| 20 | 20 | 0,978 | 0,67 |
| 10 | 40 | 0,993 | 0,67 |
| 20 | 30 | 1,000 | 1,00 |

- Đề xuất: **B = 20, W = 30** (đúng yêu cầu Mục 7.4 của Review). Phương án B = 10, W = 40 chỉ tiết kiệm khoảng 12% thời gian vì phần khớp mô hình của mỗi thế giới không giảm, lại phải sinh thêm dữ liệu, nên chỉ dùng khi thật cần.
- Không dùng B = 10, W = 30: xác suất trượt oan khoảng 25% nếu phủ thật đúng 0,90.

### 4.2 Script và dữ liệu lưu lại
- `danh_gia_E1.py` chạy mọi phương pháp trên từng thế giới và tổng hợp H1–H3 theo Mục 5. `thu_tong_hop_E1.py` kiểm phần tổng hợp bằng dữ liệu bịa có đáp án biết trước (5 trường hợp, đều ra đúng kết luận).
- Mỗi thế giới lưu: kích thước và số phủ từng lần chia của mọi phương pháp; m(x) từng điểm của PIc-FC và PIc, để làm phân tích phụ mà không phải chạy lại; SHA của code và của tệp dữ liệu vào.
- QR tuyến tính: bỏ các cột phụ thuộc tuyến tính trước khi khớp. Ở khối LFR |I| không đổi nên có cột thừa, và bộ giải HiGHS báo lỗi ở một thế giới thử. Khi các cột độc lập, kết quả trùng với bản dùng ở đợt 1–8.
- Mỗi thế giới chạy trọn trên một máy, cố định số luồng và phiên bản thư viện.

## 5. Giả thuyết và cách đọc (khóa trước)

| Mã | Đạt khi | Số thiết lập |
|---|---|---|
| H1 | Cận dưới CI95 của phủ ≥ 0,89 ở mọi (thiết lập, k) | 39 thiết lập × 15 k |
| H2 | Cận trên CI95 của PIc-FC/PIc < 1,00 ở ≥ 18/26 thiết lập | 13 cấu hình × pow {0,3; 0,5} |
| H3 | Cận trên CI95 của PIc-FC/b < 0,95 ở ≥ 9/13 thiết lập, b là phương pháp có kích thước trung bình nhỏ nhất trong {Union, NAPS_bestX, MDCP tích lũy, QR tuyến tính, QR_GB, QR_GBr} | 13 cấu hình, pow 0,3 |

**Thứ tự đọc:** O hợp lệ → H1 → H2 → H3 → phân tích phụ cộng đồng → độ bền. Báo riêng khối SIR và khối LFR, để một khối không che khối kia.

**Nếu trượt:** H1 trượt thì dừng, tìm lỗi. H2 trượt thì đóng góp chuyển sang PIc và phải xét lại tính mới. H3 trượt thì chỉ tuyên bố H2.

**Dự báo từ dữ liệu dev (đợt 5, bản đóng băng):** H2 đạt 18/18 ô; H3 đạt 9/9 ô, trong đó hai ô có cận trên 0,943 và 0,945. Bản này được chọn trên chính dữ liệu dev nên dự báo thiên lạc quan. Baseline quyết định H3 là QR, và dự báo trên mới chỉ so với **QR tuyến tính**; với QR gradient boosting (đợt 8), chỉ 1/9 ô ở pow 0,3 có tỉ số dưới 0,935, nên **dự báo H3 trượt**. H2 với PIc ngưỡng mịn: 18/18 tỉ số dưới 0,985, dự báo đạt. Cách xử lý H3 (giữ nguyên hoặc đổi thành phép kiểm không thua kém) chờ cô quyết trước khi khóa giao thức.

## 6. Phân tích phụ (đăng ký trước, không phải đóng góp)
1. **Phân phối k lúc dùng khác lúc hiệu chỉnh:** độ phủ của PIc-FC, PIc, QR_GB và Gop khi k đều, thiên về k lớn (tỉ lệ với k), thiên về k nhỏ (tỉ lệ với 16 − k), và ở k xấu nhất. Gop dùng cùng quy tắc với PIc nhưng một ngưỡng chung cho phủ gộp, không bảo đảm theo k. Dự đoán: Gop hụt dưới 0,90 khi k lớn chiếm nhiều, PIc-FC thì không. Báo kèm giá phải trả: tỉ số kích thước PIc-FC/Gop.
2. **Độ lệch ngưỡng giữa các nhóm:** trung bình log(ngưỡng lớn nhất / ngưỡng trung vị) của 15 nhóm trong PIc. Dự đoán: lệch càng nhiều thì PIc-FC/PIc càng nhỏ (Spearman âm). Các cấu hình không độc lập nên chỉ mô tả, không kiểm định.
3. **Khi nào PIc-FC có lợi** (đợt 6: cỡ hiệu chỉnh chỉ giải thích một phần; đợt 7: lợi hơn khi nhiều nhóm và khi k dễ đoán, mô phỏng): PIc-FC/PIc theo số nhóm hiệu dụng của trọng số k và theo n_k.
4. **Cộng đồng (QĐ33):** nhóm k × 3 lớp kích thước cộng đồng, Leiden γ = 1; phủ nhóm xấu nhất so với phân phối tham chiếu của phương pháp hợp lệ cùng số mẫu; giá của bảo đảm thêm.

## 7. Môi trường và chi phí

**Đã chạy trọn quy trình với seed thử (23/12, bkFratB R1–15):** sinh dữ liệu, huấn luyện lại, chấm điểm 8.010 mẫu. Mô hình huấn luyện lại ngang bản của tác giả: tỉ lệ nguồn nằm trong k nút đầu là 0,6511 so với 0,6510 (xếp ngẫu nhiên: 0,53); độ sâu để đủ mọi nguồn chia cho |I| là 0,883 so với 0,879. Mỗi k đúng 534 mẫu, không có nguồn nằm ngoài vùng nhiễm. Mới thử một cấu hình. Script: `thu_quy_trinh_E1.py`.

**SD-STGCN chạy được trên môi trường mới.** Đã thử huấn luyện và kiểm tra trọn vòng với Python 3.12, TensorFlow 2.18.1, NumPy 1.26.4 trên cả ba đồ thị (dữ liệu thử, vài chục đến vài trăm mẫu). Chỉ cần sửa một chỗ: thêm `dtype=object` vào ba dòng `np.array(data[0])` trong `data_loader/data_utils.py`. Không cần dựng lại TensorFlow 2.3 và CUDA 10.1. **Chưa thử trên GPU.** Code gốc không đặt seed TensorFlow; E1 đặt seed và lưu checkpoint kèm SHA.

| Việc | Ước tính | Cơ sở |
|---|---|---|
| Sinh dữ liệu SIR, W = 30 | Khoảng 14 CPU-giờ | Đo 120 mẫu: bkFratB 0,5 s; sfhh 2,9 s; highSchool 4,5 s |
| Huấn luyện 9 mô hình SD-STGCN | 10–20 GPU-giờ (Review), sẽ đo trên Kaggle. Không có GPU: khoảng 120 giờ trên 2 lõi | Đo trọn một mô hình bkFratB R1–15 (21.200 mẫu, 15 vòng): 119 phút; suy cho sfhh, highSchool theo tỉ lệ thời gian mỗi bước. Số 43 giờ trước đây chưa tính việc kiểm tra mô hình sau mỗi 10 bước |
| Hiệu chỉnh và đánh giá, B = 20, W = 30 | Khoảng 165 CPU-giờ; B = 10 với 40 thế giới thì khoảng 145 | Đo ở đợt 4 và 5: 26 phút mỗi thế giới cho 3 mức pow với B = 20; giả định pow 1,0 bằng trung bình hai mức kia, LFR như SIR. **Chưa tính** QR_GB, QR_GBr, TACH. **Cập nhật sau đợt 8: ước khoảng 290 CPU-giờ trở lên.** Đợt 8 mất trung bình 14,7 phút mỗi cấu hình cho 2 mức pow trên 2 lõi, B = 20; nhân 1,5 cho 3 mức pow và 390 lượt (13 cấu hình × 30 thế giới). Chưa gồm NAPS, MDCP tích lũy. Vượt khoảng 150–250 của Review nên phải báo cô |
| Mô phỏng và tính đặc trưng khối LFR, 3 mẻ × 30 thế giới × 4 cấu hình | Khoảng 12–16 CPU-giờ | Đo 150 mẫu mỗi cấu hình: 2,0–2,6 phút mỗi mẻ 8.010 mẫu, chưa gồm khớp bộ chấm điểm |

## 8. Hồ sơ trước khi chạy
- [ ] Giảng viên duyệt thiết kế v2 và giao thức này
- [x] Viết và thử script sinh đồ thị LFR mới cho từng thế giới
- [ ] Push giao thức, gắn tag `e1-khoa`, ghi SHA của mọi script
- [ ] Sinh dữ liệu, push `SO_DU_LIEU.jsonl` và log huấn luyện
- [ ] Không chạy bất kỳ phương pháp nào trên dữ liệu E1 trước khi có tag
