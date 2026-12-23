# Giao thức đợt 8 (THĂM DÒ, dữ liệu dev): đối thủ mạnh hơn và khoảng tin cậy đúng hơn

Viết ngày 23/12/2026, push trước khi chạy (QĐ36). Không phải thí nghiệm xác nhận (QĐ34). Không thay đổi PIc-FC: dùng bản đóng băng `fcport2.py`.

## Vì sao cần đợt này
Soát lại đợt 1–6 thấy bốn điểm làm lợi thế của PIc-FC có thể bị thổi lên:

1. **QR yếu hơn mức công bằng.** QR ở đợt 1–6 là hồi quy phân vị **tuyến tính** trên 17 đặc trưng, còn F của PIc-FC và PIc là gradient boosting trên bộ đặc trưng lớn hơn. Mức "nhỏ hơn QR 6–18%" trộn hai nguyên nhân: cách hiệu chỉnh và loại mô hình. QR là đối thủ quyết định H3 của E1.
2. **Khoảng tin cậy quá hẹp.** 20 lần chia dùng chung một kho; bootstrap theo mẫu coi các ngưỡng là cố định. Thử trên dữ liệu giả: SD thật giữa các kho gấp 5,6–9 lần SD bootstrap.
3. **PIc dùng lưới ngưỡng thô** (160 mức, bước 9%), làm PIc lớn thêm 1–3% trên dữ liệu giả.
4. **Chưa có ablation tách mẫu trên dữ liệu thật.** Bhattacharyya, Ding & Barber (arXiv 2606.28598) và Aldirawi & Guo (arXiv 2611.10472) khớp nhân tử hoặc hình dạng tập trên dữ liệu riêng, nên phải so với cách làm đó.

## Phương pháp
- Giữ đúng như đợt 5: O, Union, QR tuyến tính (P_bigX+), PIc, PIc-FC2.
- **PIc_min:** PIc với ngưỡng vô hướng tìm nhị phân thay cho lưới 160 mức.
- **QR_GB:** hồi quy phân vị mức 0,90 bằng gradient boosting, cùng đặc trưng, cùng dữ liệu X+ và cùng siêu tham số với F (300 vòng, tốc độ học 0,05, seed 0, tắt dừng sớm). Đích là d. Hiệu chỉnh: dịch cộng theo từng k, lấy max.
- **QR_GBr:** như trên, đích là d/|I|, dịch theo tỉ lệ rồi nhân lại |I|.
- **TACH:** khớp K nhân tử trên nửa đầu của tập hiệu chỉnh, ngưỡng vô hướng theo từng k trên nửa sau, lấy max.
- **TACH_X:** khớp K nhân tử trên tập học X (1.800 mẫu có nhãn, tách khỏi kho), ngưỡng vô hướng trên toàn bộ tập hiệu chỉnh, lấy max. F đã học trên X nên nhân tử có thể lệch lạc quan; vẫn hợp lệ vì ngưỡng hiệu chỉnh trên dữ liệu riêng.

TACH và TACH_X dùng cùng F, w và cùng bộ giải nhân tử với PIc-FC2, ngưỡng tìm nhị phân. Không dò siêu tham số cho phương pháp nào. Báo mọi bản, không chọn bản có lợi cho PIc-FC.

## Dữ liệu và sai số
Như đợt 5: 3 đồ thị × 3 dải R0 × pow ∈ {0,3; 0,5}, B = 20 lần chia, cùng seed chia.

- **CI95 chính:** tỉ số từng lần chia, SD hiệu chỉnh Nadeau–Bengio s·√(1/B + n_kiểm tra/n_hiệu chỉnh), phân phối t với 19 bậc tự do. Trên dữ liệu giả CI này hơi rộng hơn cần thiết. Nó chưa gồm biến thiên do khớp lại F, và 18 ô không độc lập với nhau.
- CI bootstrap cũ vẫn lưu, ghi rõ là "có điều kiện trên kho", chỉ để đối chiếu đợt 5.
- Lưu kích thước và số phủ của từng lần chia, từng phương pháp, để tính lại được về sau.
- **Tái lập:** kích thước trung bình của PIc-FC2, PIc, QR tuyến tính phải trùng đợt 5 trong mức 10⁻⁶. Nếu lệch, script không in kết luận; phải tìm nguyên nhân trước.

## Cách đọc (khóa trước)
Mục đích là dự báo E1. E1 có 30 thế giới; với SD giữa các thế giới khoảng 0,04 thì nửa bề rộng CI95 khoảng 0,015. Vì vậy một ô được coi là "dự báo đạt" khi tỉ số ước lượng thấp hơn mức cần **ít nhất 0,015**. Báo kèm số ô có cận trên CI95 dưới mức cần.

b* là phương pháp có kích thước trung bình nhỏ nhất trong {Union, QR tuyến tính, QR_GB, QR_GBr} ở từng ô; t* là bản nhỏ hơn trong {TACH, TACH_X}.

| Mã | Câu hỏi | Đạt khi | Nếu không đạt |
|---|---|---|---|
| Q1 | H3 còn đứng với đối thủ mạnh không? | PIc-FC2/b* < 0,935 ở ≥ 6/9 ô pow 0,3 | Báo cô trong v2 rằng H3 nhiều khả năng trượt ở E1; tuyên bố chính chỉ còn H2 |
| Q2 | PIc-FC2 có nhỏ hơn mọi đối thủ không? | PIc-FC2/b* < 0,985 ở ≥ 12/18 ô | Phải viết rõ QR ngang hoặc tốt hơn, nêu ô nào |
| Q3 | Khớp nhân tử trong full conformal có nhỏ hơn khớp trên dữ liệu riêng không? | PIc-FC2/t* < 0,985 ở ≥ 12/18 ô | Không tuyên bố lợi ích của full conformal so với tách mẫu |
| Q4 | H2 còn đứng khi PIc dùng ngưỡng mịn không? | PIc-FC2/PIc_min < 0,985 ở ≥ 12/18 ô | Báo cô rằng H2 có thể trượt ở E1; xét lại tính mới |

**Dù kết quả thế nào, E1 dùng bộ đối thủ gồm cả QR_GB, QR_GBr; đối chứng PIc là PIc_min; ablation gồm TACH và TACH_X.** H2 và H3 tính trên các bản này.

## Những gì đã biết trước khi khóa
- Toàn bộ kết quả đợt 1–6. PIc/QR tuyến tính ở đợt 5 nằm trong 0,90–1,10.
- Script chạy thử hai lần trên mẫu nhỏ của highSchool R1–15 (n_k = 20, 2 lần chia). Bản đầu dùng QR có dừng sớm. Tỉ số ở bản sửa, pow 0,3 rồi 0,5: PIc-FC2/QR_GB 0,88 và 0,85; /QR_GBr 0,76 và 0,69; /PIc_min 0,83 và 0,73; /TACH_X 0,86 và 0,74; TACH rất lớn vì mỗi nửa chỉ còn 10 mẫu mỗi k. CI95 của các số này rộng tới mức không nói được gì. Mẫu quá nhỏ để đoán lượt chính thức.
- Bản đầu của quy tắc đọc dùng CI bootstrap cũ và chưa có PIc_min, TACH_X. Quy tắc trên được viết lại sau khi soát code, trước khi có kết quả chính thức nào.

## Chạy
`python picfc8.py --graph=highSchool`, tương tự sfhh, bkFratB (tối đa 2 cửa sổ cùng lúc vì RAM, `OMP_NUM_THREADS=2`), rồi `python picfc8.py --bao-cao`. Kết quả: `results/picfc8_*.json`, `results/picfc8_mau_*.npz`, `KET_QUA_DOT8.md`. Script lưu theo từng dải R0 và chạy tiếp được nếu bị ngắt; không chạy tiếp trên kết quả của bản code khác.
