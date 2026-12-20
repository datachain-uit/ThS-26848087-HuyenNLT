# PIc-FC — đợt 2: LFR, MDCP-M1 theo định nghĩa của cô, trục B1 (lập 19/12/2026, trước khi chạy)

**THĂM DÒ** (QĐ19). Mọi tiêu chí khóa trước; 1 luồng (OMP_NUM_THREADS = 1); không commit/push.

## (1) PIc-FC trên LFR (kiểm dữ liệu khác)
- Đồ thị `lfr_mu0.1_0`, `lfr_mu0.3_0` (thư mục `3_D1_D2_uoc_luong_so_nguon/data`) × cơ chế SI, IC → 4 thiết lập. Mỗi thiết lập 3 thế giới độc lập (seed 9500, 9501, 9502), mỗi thế giới 8 000 ảnh chụp, k ∈ 1..15 đều, vùng nhiễm 5% số nút (như J-K10), assert nguồn ⊂ I.
- Thứ tự nút: HGB cấu trúc (đặc trưng `jk8.prep` cột 3–8) học trên ktr của chính thế giới đó. Bộ phân loại k: RandomForest trên `jk.feats`.
- Ba thế giới đóng vai trò ba "dải R0": X+ của thế giới đích = X của nó ∪ toàn bộ 2 thế giới còn lại. Chia ktr/X/pool, 20 lần xoay vòng như `GIAO_THUC_PIcFC.md`.
- 4 thiết lập × 3 thế giới × pow {0,3; 1,0} = 24 ô. Tiêu chí ô **đạt** như `GIAO_THUC_PIcFC.md` (hợp lệ; cận trên CI95 < 0,90 vs Union và NAPS_bestX; < 1,00 vs P_bigX+). Kết luận: ≥ 8/24 → "giữ lợi thế trên LFR"; 1–7 → "một phần"; 0 → "không".

## (2) MDCP-M1 theo định nghĩa của cô (Review 21/11, QĐ24): điểm chung s(x, d) = Σ_k p̂(k|x)·ĝ_k(d|x)
- Như MDCP-M1 trong `GIAO_THUC_BOSUNG_MDCP.md` nhưng trọng số là p̂(k|x) (không nhân μ_k/π_k). Ký hiệu MDCP_M1b. Chạy trên dữ liệu tác giả (18 ô) và LFR (24 ô).
- Tiêu chí bổ sung 2: ô đạt `GIAO_THUC_PIcFC.md` **và** cận trên CI95 PIc-FC/MDCP_M1b < 0,90.

## (3) Trục B1: bảo đảm theo nhóm ẩn (số nguồn × lớp cộng đồng)
- Dữ liệu tác giả, 9 cấu hình × pow {0,3; 1,0}. Phân hoạch Leiden γ = 1 (seed 0), 3 lớp kích thước như H-Bc1. Lớp cộng đồng của ảnh chụp = lớp xuất hiện nhiều nhất trong các nguồn (hòa → lớp nhỏ hơn). Nhóm k: {1}, {2–3}, {4–7}, {8–15}. Nhóm ẩn g = (nhóm k, lớp) → 12 nhóm.
- p̂(g|x): RandomForest trên [`jk.feats`, đặc trưng cộng đồng của I] học trên ktr. Ĝ(m|x, g) học trên X+ với g thay cho k. PIc-FC_g = PIc-FC với nhóm g (bảo đảm P(phủ | g) ≥ 1 − α mọi g). So với PIc-FC_k (nhóm k như cũ) và Union_g.
- Tiêu chí: (B1-chi phí) PIc-FC_g/PIc-FC_k có cận trên CI95 ≤ 1,05 ở ≥ 2/3 số ô → "bảo đảm theo cộng đồng gần như miễn phí"; (B1-động cơ) PIc-FC_k có phủ nhóm g xấu nhất < 0,88 ở ≥ 1/3 số ô → "bảo đảm theo k không tự kéo theo bảo đảm theo cộng đồng". Báo kèm PIc-FC_g/Union_g, phủ từng nhóm g và số mẫu.
