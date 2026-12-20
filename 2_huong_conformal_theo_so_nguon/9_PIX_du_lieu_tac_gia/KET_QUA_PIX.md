# PI_X trên dữ liệu tác giả — kết quả (sinh từ results/pix_all_ruleI.json)

**THĂM DÒ — không phải xác nhận.** Giao thức `GIAO_THUC_PIX.md` + sửa đổi `SUA_DOI_GIAO_THUC_PIX.md`. SHA: {"GIAO_THUC_PIX.md": "1c883a5c2e77cee1", "SUA_DOI_GIAO_THUC_PIX.md": "5eba3029e87cc777", "pix.py": "100ad1e1f5de019c"}

## Kết luận theo tiêu chí (cách đếm chính min(m, |I|)): **một phần** — 1/18 ô đạt

Kiểm tra QĐ29: 0% mẫu có nguồn ngoài tập nhiễm ở cả 9 cấu hình (assert đạt).

| Cấu hình | pow | PI_X phủ k xấu nhất | PI_X/Union [CI95] | PI_X/P_bigX | PI_X/O | Union/O | Union-norm/Union | Đạt |
|---|---|---|---|---|---|---|---|---|
| highSchool_R1-15 | 0.3 | 0.919 | 0.970 [0.959; 0.980] | 1.18 | 1.37 | 1.41 | 2.79 | — |
| highSchool_R1-15 | 1.0 | 0.901 | 0.969 [0.962; 0.977] | 0.96 | 1.02 | 1.05 | 1.01 | — |
| highSchool_R11-25 | 0.3 | 0.914 | 1.009 [0.999; 1.020] | 1.18 | 1.46 | 1.45 | 3.03 | — |
| highSchool_R11-25 | 1.0 | 0.923 | 0.945 [0.936; 0.954] | 0.95 | 0.99 | 1.04 | 1.01 | — |
| highSchool_R21-35 | 0.3 | 0.914 | 0.928 [0.921; 0.935] | 1.02 | 1.37 | 1.48 | 3.08 | — |
| highSchool_R21-35 | 1.0 | 0.936 | 0.985 [0.980; 0.989] | 0.99 | 1.02 | 1.04 | 1.01 | — |
| sfhh_R1-15 | 0.3 | 0.932 | 0.998 [0.989; 1.008] | 1.27 | 1.45 | 1.45 | 2.78 | — |
| sfhh_R1-15 | 1.0 | 0.942 | 0.979 [0.971; 0.985] | 0.96 | 1.03 | 1.05 | 1.02 | — |
| sfhh_R11-25 | 0.3 | 0.927 | 0.926 [0.918; 0.934] | 1.10 | 1.35 | 1.46 | 3.09 | — |
| sfhh_R11-25 | 1.0 | 0.916 | 0.999 [0.996; 1.002] | 1.01 | 1.05 | 1.05 | 1.01 | — |
| sfhh_R21-35 | 0.3 | 0.927 | 1.004 [0.996; 1.013] | 1.09 | 1.37 | 1.37 | 3.20 | — |
| sfhh_R21-35 | 1.0 | 0.938 | 0.968 [0.961; 0.973] | 0.98 | 1.01 | 1.04 | 1.00 | — |
| bkFratB_R1-15 | 0.3 | 0.922 | 0.944 [0.937; 0.952] | 1.18 | 1.33 | 1.41 | 2.07 | — |
| bkFratB_R1-15 | 1.0 | 0.933 | 0.963 [0.955; 0.970] | 0.96 | 0.99 | 1.03 | 1.01 | — |
| bkFratB_R11-25 | 0.3 | 0.918 | 0.890 [0.886; 0.894] | 1.01 | 1.19 | 1.34 | 2.22 | đạt |
| bkFratB_R11-25 | 1.0 | 0.925 | 0.981 [0.976; 0.985] | 0.98 | 1.01 | 1.03 | 1.00 | — |
| bkFratB_R21-35 | 0.3 | 0.912 | 0.963 [0.959; 0.966] | 0.98 | 1.28 | 1.33 | 2.12 | — |
| bkFratB_R21-35 | 1.0 | 0.934 | 0.987 [0.984; 0.991] | 0.98 | 1.02 | 1.03 | 1.00 | — |

Ghi chú:
- NAPS_bestX chọn α_K = 0 ở mọi ô, tức trùng Union.
- Độ chính xác bộ phân loại k trên pool: highSchool_R1-15 0.44, highSchool_R11-25 0.45, highSchool_R21-35 0.46, sfhh_R1-15 0.27, sfhh_R11-25 0.28, sfhh_R21-35 0.26, bkFratB_R1-15 0.23, bkFratB_R11-25 0.24, bkFratB_R21-35 0.22.
- Cách đếm phụ (m > |I| → toàn đồ thị) cho PI_X nhỏ hơn Union 2–20 lần ở mọi ô, nhưng chỉ vì cách đếm này tính oan kích thước n cho các ngưỡng hằng khi ảnh chụp nhỏ; **không dùng cho kết luận**.
