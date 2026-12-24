# Giao thức đợt 9 (THĂM DÒ, dữ liệu dev): bước hiệu chỉnh K nhân tử cho mọi hàm điểm

Viết ngày 24/12/2026, push trước khi chạy (QĐ36). Không phải thí nghiệm xác nhận (QĐ34). Không sửa `fcport2.py`. Bản đóng băng vẫn là PIc-FC2; có thay hay không do giảng viên quyết.

## Vì sao cần đợt này
Đợt 8 cho thấy PIc-FC2 chỉ ngang hồi quy phân vị bằng gradient boosting (QR_GB). Nhưng QR_GB, cũng như Union và PIc, hiệu chỉnh riêng từng k rồi lấy ngưỡng lớn nhất. Khi k ẩn, cách lấy max làm tập to ra ở **mọi** điểm. Bước full conformal K nhân tử của PIc-FC sinh ra để tránh việc đó, và nó không phụ thuộc vào mô hình F.

**Câu hỏi:** nếu áp bước này cho chính điểm của QR_GB, và cho các điểm khác, thì tập có nhỏ hơn cách lấy max không? Nếu có, phần đóng góp là một **bước hiệu chỉnh dùng cho mọi hàm điểm**, thay vì một phương pháp gắn với mô hình F.

## Phương pháp
Cho một điểm s(x, m) tăng theo độ sâu m, học trên dữ liệu tách khỏi tập hiệu chỉnh. Tập top-m chứa đủ nguồn khi d ≤ m, tức s(x, d) ≤ s(x, m).

- **MAX[s]** (cách thường dùng): ngưỡng q_k là phân vị conformal của s trong nhóm k; lấy m lớn nhất có s(x, m) ≤ max_k q_k.
- **FC[s]** (đề xuất): đặt F_k(m | x) = tỉ lệ mẫu học của nhóm k có điểm ≤ s(x, m), rồi dùng nguyên quy tắc và bộ giải của PIc-FC2: m(x; θ) = argmax_m [Σ_k θ_k w_k(x) F_k(m | x) − min(m, |I|)], khớp θ ∈ R^K trên tập hiệu chỉnh đã thêm điểm kiểm tra, Mondrian theo k̃. Chỉ F đổi; w, lưới θ, lịch cập nhật và mức ngưỡng giữ như PIc-FC2.
- **PL[s]** (đối chứng của bước full conformal): cùng quy tắc và cùng F, nhưng nhân tử khớp trên tập học, chỉ hiệu chỉnh một ngưỡng vô hướng theo từng k rồi lấy max (như PIc_min).

| Điểm s(x, m) | Mô hình | MAX[s] là |
|---|---|---|
| Union: m | Không có | Union |
| QR: m − q(x) | Hồi quy phân vị tuyến tính | QR tuyến tính (P_bigX+) |
| QR_GB: m − q(x) | Hồi quy phân vị gradient boosting, đích d | QR_GB |
| QR_GBr: m/\|I\| − q(x) | Như trên, đích d/\|I\| | QR_GBr |

**Vì sao vẫn hợp lệ:** F, w và θ ban đầu học trên X+ (tách khỏi kho hiệu chỉnh và kiểm tra), nên lập luận của PIc-FC2 giữ nguyên: bộ khớp chỉ dùng số đếm phủ theo nhóm và đối xứng trong nhóm k̃. Ba kiểm tra KT1–KT3 của `fcport2.py` chạy với F bất kỳ nên vẫn áp dụng.

**Phân phối điểm theo nhóm.** Với QR_GB và QR_GBr, điểm của mẫu học lấy từ dự đoán ngoài mẫu (5 phần trên X+), để không lạc quan. QR tuyến tính dùng phần dư trong mẫu vì số tham số rất nhỏ so với số mẫu. Mô hình dùng trên kho là mô hình khớp đủ X+, trùng với đợt 8.

Không dò siêu tham số. Báo cả bốn điểm.

## Dữ liệu và sai số
Như đợt 8: 3 đồ thị × 3 dải R0 × pow ∈ {0,3; 0,5}, B = 20 lần chia, cùng seed chia nên ghép cặp được với kết quả đợt 8 (O, PIc_min, PIc-FC2 lấy từ `picfc8_mau_*.npz`). CI95 dùng SD hiệu chỉnh Nadeau–Bengio. CI chưa gồm biến thiên do khớp lại mô hình, và 18 ô không độc lập.

**Tái lập:** bốn bản MAX phải trùng đợt 8 ở từng lần chia trong mức 10⁻⁶. **Phủ:** phủ ở k xấu nhất của mọi bản FC phải ≥ 0,88. Nếu một trong hai không đạt, script không in kết luận.

## Cách đọc (khóa trước)
Mức thấp hơn ngưỡng 0,015 như đợt 8, để dự báo E1. b* là phương pháp có kích thước trung bình nhỏ nhất trong {MAX của bốn điểm, PIc_min} ở từng ô.

| Mã | Câu hỏi | Đạt khi | Nếu không đạt |
|---|---|---|---|
| V1 (chính) | FC[QR_GB] có nhỏ hơn chính QR_GB không? | FC[QR_GB]/MAX[QR_GB] < 0,985 ở ≥ 12/18 ô | Không tuyên bố bước hiệu chỉnh cải thiện được mô hình mạnh nhất |
| V2 | H3 có cơ hội đạt với FC[QR_GB] không? | FC[QR_GB]/b* < 0,935 ở ≥ 6/9 ô pow 0,3 | Giữ kết luận đợt 8: H3 nhiều khả năng trượt |
| V3 | Bước này dùng được cho mọi điểm không? | FC[s]/MAX[s] < 0,985 ở ≥ 12/18 ô, với **cả bốn** điểm | Chỉ nêu tên những điểm đạt, không viết "mọi điểm" |
| V4 | Có nên đề nghị thay bản đóng băng không? | FC[QR_GB]/PIc-FC2 < 0,985 ở ≥ 12/18 ô | Giữ PIc-FC2 |
| V5 | Lợi ích đến từ bước full conformal hay từ hình dạng? | FC[QR_GB]/PL[QR_GB] < 0,985 ở ≥ 12/18 ô | Không quy lợi ích cho bước full conformal |

Báo đủ cả năm mục dù kết quả thế nào. Không đổi ngưỡng, không thêm điểm sau khi xem kết quả.

## Những gì đã biết trước khi khóa
- Toàn bộ kết quả đợt 1–8 trên chính dữ liệu dev này. Ý tưởng đợt 9 nảy ra sau khi đợt 8 cho thấy PIc-FC2 ngang QR_GB.
- **Mô phỏng thử** (bộ sinh của đợt 7, mô hình biết trước, n_k = 160, 10 bộ dữ liệu, 1.000 mẫu học mỗi k), tỉ số FC/MAX:

| K, σ | Union | QR (dư cộng) | QR (dư theo \|I\|) |
|---|---|---|---|
| 15; 0,5 (k dễ đoán) | 0,792 | 0,937 | 0,888 |
| 15; 1,5 | 0,848 | 0,973 | 0,920 |
| 15; 4 (k khó đoán) | 0,866 | 0,978 | 0,925 |
| 5; 4 | 0,910 | 0,982 | 0,954 |

  Với dư cộng, dạng mà QR_GB dùng, mức giảm chỉ 2–6%, nên **V1 có thể sát ngưỡng và V2 khó đạt**.
- **Một cách khác đã thử và bỏ, cũng trên mô phỏng:** cộng vào QR một mức dịch Σ_k θ_k p̂_k(x) với K mức dịch khớp cùng lúc. Tỉ số so với QR lấy max là 0,895; 0,978; 0,996 ở σ = 0,5; 1,5; 4 (K = 15), kém hơn cách trên khi k khó đoán vì các cột p̂_k gần trùng nhau. Chưa chạy cách này trên dữ liệu dev.
- **Script chạy thử** trên mẫu nhỏ của highSchool R1–15 (n_k = 20, 2 lần chia) để tìm lỗi code. FC/MAX ở pow 0,3 rồi 0,5: Union 0,84 và 1,04; QR 0,94 và 0,89; QR_GB 0,93 và 0,88; QR_GBr 0,77 và 0,68. FC/PL từ 0,71 đến 0,99. CI95 rất rộng, nhiều khoảng chứa 1, nên không nói được gì.
- Phần tổng hợp đã kiểm bằng số bịa có đáp án biết trước (5 trường hợp, đều ra đúng).
- Bốn bản MAX đã kiểm trùng đợt 8 (lệch 0) trên highSchool R1–15, đủ 20 lần chia. Lượt kiểm này không tính FC.

## Giới hạn
- F_k chỉ phụ thuộc x qua q(x), |I| và w. Nếu phân phối phần dư thay đổi mạnh theo x thì F kém chính xác; vẫn hợp lệ nhưng tập to hơn.
- Phép so sánh vẫn trên dữ liệu đã dùng để phát triển phương pháp. Kết quả tốt chỉ đủ để đề nghị đưa vào E1.
- Chưa so với Gibbs et al. (2025) dùng lớp hàm sinh bởi p̂_k(x); phương pháp đó không bảo đảm phủ theo từng k ẩn.

## Chạy
`python picfc9.py --graph=highSchool`, tương tự sfhh, bkFratB (tối đa 2 cửa sổ cùng lúc vì RAM, `OMP_NUM_THREADS=2`), rồi `python picfc9.py --bao-cao`. Cần có `results/picfc8_mau_*.npz` của đợt 8. Kết quả: `results/picfc9_*.json`, `results/picfc9_mau_*.npz`, `KET_QUA_DOT9.md`. Script lưu theo từng dải R0 và chạy tiếp được nếu bị ngắt; không chạy tiếp trên kết quả của bản code khác.
