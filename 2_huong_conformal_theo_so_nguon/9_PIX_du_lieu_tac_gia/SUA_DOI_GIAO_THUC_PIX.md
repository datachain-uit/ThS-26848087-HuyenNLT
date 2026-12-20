# Sửa đổi giao thức PI_X (16/12/2026, sau lần chạy thử)

**Thời điểm:** sau khi chạy `pix.py --smoke` (highSchool R1-15, 4 000 mẫu, 3 lần xoay vòng), **trước** khi chạy bản đầy đủ. Kết quả chạy thử không được dùng cho kết luận.

**Lý do:** chạy thử cho thấy 0% mẫu có nguồn nằm ngoài tập nhiễm I trên dữ liệu tác giả (kiểm tra "nguồn ⊂ vùng đếm" của QĐ29 đạt). Khi đó quy ước ở Mục 1 của giao thức ("m > |I| → toàn đồ thị V, kích thước n") phạt oan các phương pháp ngưỡng hằng (Union, NAPS, O): với ảnh chụp nhỏ, ngưỡng hằng vượt |I| và bị tính kích thước n thay vì |I|, dù tập I đã đủ phủ. Cách đếm đúng theo QĐ29 là kích thước = số nút nhiễm thuộc tập dự đoán = min(m, |I|).

**Sửa đổi:**
1. Cách đếm **chính** (dùng cho tiêu chí Mục 4): size(m) = min(m, |I|); nếu một mẫu có nguồn ngoài I thì dừng với lỗi (assert).
2. Cách đếm ban đầu (m > |I| → n) vẫn chạy và báo cáo như **phụ**, không dùng cho kết luận.
3. Hình dạng PI_X được tối ưu theo đúng hàm chi phí của từng cách đếm.
4. Mọi tiêu chí khác ở Mục 2–4 giữ nguyên.
