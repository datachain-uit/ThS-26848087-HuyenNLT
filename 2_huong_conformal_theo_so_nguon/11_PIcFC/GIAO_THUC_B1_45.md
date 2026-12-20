# Trục B1 sửa thiết kế: 45 nhóm ẩn (k × lớp cộng đồng) (lập 20/12/2026, trước khi chạy)

**THĂM DÒ.** Sửa lỗi thiết kế ở `GIAO_THUC_DOT2.md` mục 3: gộp k thành 4 nhóm làm PIc-FC_g mất bảo đảm theo từng k (phủ k xấu nhất 0,81–0,88), nên phép so chi phí không hợp lệ. Bản này dùng g = (k, lớp cộng đồng), k = 1..15 × 3 lớp = 45 nhóm; bảo đảm theo g kéo theo bảo đảm theo k.

Mọi thứ khác giữ nguyên mục 3 của `GIAO_THUC_DOT2.md` (Leiden γ = 1, 3 lớp, lớp của ảnh chụp = lớp nhiều nguồn nhất, p̂(g|x) bằng RF trên [jk.feats, đặc trưng cộng đồng], Ĝ học trên X+, 20 lần xoay vòng phân tầng theo g, 1 luồng).

## Tiêu chí (khóa trước)
- (B1-chi phí) PIc-FC_g/PIc-FC_k có cận trên CI95 ≤ 1,05 ở ≥ 2/3 trong 18 ô → "bảo đảm thêm theo cộng đồng gần như miễn phí".
- (B1-hợp lệ) PIc-FC_g có phủ theo từng k ≥ 0,88 và phủ theo từng g (nhóm có ≥ 30 mẫu test mỗi lần xoay) ≥ 0,88 ở mọi ô.
- Báo kèm: phủ nhóm g xấu nhất của PIc-FC_k (động cơ), PIc-FC_g/Union_g, số mẫu mỗi nhóm.
