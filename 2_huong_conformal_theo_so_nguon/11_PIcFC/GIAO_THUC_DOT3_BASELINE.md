# Giao thức đợt 3 (THĂM DÒ): PIc-FC so với hai baseline bắt buộc còn thiếu — Kandinsky CP và Ding et al.

Viết và khóa ngày 20/12/2026, trước khi chạy. Không phải thí nghiệm xác nhận (QĐ19): dữ liệu tác giả đã dùng ở các đợt trước.

## Câu hỏi
Lợi thế kích thước của PIc-FC (đợt 1–2) có còn khi so với Kandinsky CP (Bairaktari, Wu & Wu, ICML 2025) và Clustered CP (Ding et al., NeurIPS 2023) — hai baseline bắt buộc của QĐ24 chưa cài?

## Cài đặt baseline (chuyển thể sang họ top-m; ghi vào DEVIATIONS)
- **Kandinsky (biến thể XY, nhóm theo nhãn k):** hồi quy phân vị pinball mức 1 − α của độ sâu d trên cơ sở Φ(x, k) = 1{k = c} ⊗ [1, đặc trưng chuẩn hóa feats_big(x)], khớp trên tập hiệu chỉnh của mỗi lần chia (tương đương hồi quy phân vị tuyến tính riêng cho từng k). Vì k ẩn lúc kiểm tra, duyệt nhãn ứng viên: m(x) = max_k q̂(x, k). Bảo đảm của Kandinsky là cận độ lệch xác suất cao, không chính xác hữu hạn mẫu.
- **Ding (Clustered CP):** chia tập hiệu chỉnh mỗi lần thành phần gom cụm (γ = 0,3) và phần hiệu chỉnh; mỗi k mô tả bằng vectơ phân vị {0,5; 0,6; 0,7; 0,8; 0,9} của d/|I| trên phần gom cụm; k có < 20 mẫu ở phần gom cụm vào cụm "null"; k-means với M = 5 cụm (seed 0); ngưỡng conformal mức α trên từng cụm ở phần hiệu chỉnh; k ẩn nên m(x) = max_k q_{cụm(k)}.
- Mọi phương pháp khác, dữ liệu, chia, seed: giữ nguyên picfc3.py (B = 20 lần chia, 3 đồ thị × 3 dải R0 × pow ∈ {0,3; 1,0}). Kích thước = min(m, |I|) (QĐ29).

## Tiêu chí (khóa trước)
Một ô **đạt** khi PIc-FC hợp lệ (phủ k xấu nhất ≥ 0,88) và cận trên CI95 bootstrap của tỉ số kích thước PIc-FC/Kandinsky < 0,90 **và** PIc-FC/Ding < 0,90.
- Báo kèm phủ k xấu nhất của Kandinsky và Ding (nếu < 0,88 thì baseline đó không hợp lệ theo k; ghi rõ, tỉ số vẫn báo nhưng không dùng để kết luận thắng).
- Kết luận: "PIc-FC giữ lợi thế trước Kandinsky và Ding" nếu đạt ≥ 6/18 ô (cùng ngưỡng đợt 1); "một phần" nếu 3–5; "không" nếu ≤ 2.

## Chạy
`python picfc4.py` (1 luồng, OMP_NUM_THREADS = 1). Kết quả: `results/picfc4_*.json`, nhật ký `results/log_dot3_*.txt`.
