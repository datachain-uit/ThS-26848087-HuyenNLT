# Giao thức đợt 4 (THĂM DÒ, dữ liệu dev): PIc-FC so với MDCP dạng tích lũy, thêm pow 0,5

Viết ngày 21/12/2026, push trước khi chạy (QĐ36). Không phải thí nghiệm xác nhận: dữ liệu tác giả là dữ liệu dev (QĐ34). Mục đích là biết trước rủi ro của H2, H3 (Mục 7.3 Review 20/12) để đặt ngưỡng trong thiết kế v2 và giao thức E1.

## Phương pháp thêm
- **MDCP_TL (chính):** σ(x, m) = Σ_k p̂(k | x)·F_k(m | x), không giảm theo m nên tập nhận là đoạn đầu. Hiệu chỉnh theo từng nhóm k, lấy max-p: m(x) = max{m ≤ |I| : σ(x, m) ≤ max_k q_k}, q_k là phân vị conformal của σ(x_i, d_i) trong nhóm k. F_k và p̂ dùng chung với PIc-FC.
- **MDCP_TLmu (phụ, chỉ báo):** như trên với λ_k(x) ∝ w_k(x)·μ_k, chuẩn hóa tổng bằng 1.
- Giữ O, Union, NAPS_bestX, QR (P_bigX+), PIc, PIc-FC như `picfc4.py`. Bỏ Kandinsky, Ding, MDCP-M1 vì đã có ở đợt 3.

## Dữ liệu
Như đợt 3: 3 đồ thị × 3 dải R0, B = 20 lần chia, cùng seed. pow ∈ {0,3; 0,5}. pow 1,0 không chạy lại vì không tuyên bố.

## Cách đọc (khóa trước)
- Hợp lệ: phủ k xấu nhất của PIc-FC ≥ 0,88. Nếu MDCP_TL có phủ k xấu nhất < 0,88 ở ô nào thì ghi rõ.
- H2 trên dev: số ô có cận trên CI95 của PIc-FC/PIc < 1,00 (trên 18).
- H3 trên dev: số ô pow 0,3 có cận trên CI95 của PIc-FC/b < 0,95 (trên 9), b là phương pháp có kích thước trung bình nhỏ nhất trong {Union, NAPS_bestX, QR, MDCP_TL}.
- H3 đạt ≥ 8/9: giữ H3 như đề xuất. 6–7/9: sát ngưỡng, nêu rủi ro trong v2. ≤ 5/9: báo cô trong v2 rằng H3 nhiều khả năng trượt ở E1.
- Không đổi PIc-FC theo kết quả đợt này.

## Chạy
`python picfc5.py --graph=highSchool`, tương tự sfhh, bkFratB (3 cửa sổ song song, 1 luồng mỗi cửa sổ). Kết quả: `results/picfc5_*.json`.
