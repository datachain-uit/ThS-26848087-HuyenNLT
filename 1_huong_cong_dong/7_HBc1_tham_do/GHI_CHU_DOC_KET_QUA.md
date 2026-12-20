# H-Bc1 — ghi chú đọc kết quả (16/12/2026)

**THĂM DÒ — không phải xác nhận.** Kết luận chính thức là dòng "Kết luận theo quy tắc khóa trước" trong `BAO_CAO_HBc1.md` (sinh tự động). Ghi chú này chỉ diễn giải, không đổi quy tắc.

## 1. Kết luận theo quy tắc: B-b
- R1 đạt (66/78), R2 không đạt (0/66) → chọn B-b cho E1.

## 2. Diễn giải
- R1 đạt **do hiệu ứng số nguồn k, không do cộng đồng**: G thiếu phủ ở k = 1 trên mọi dữ liệu tác giả (0,18–0,45) và LFR-IC (0,58–0,61); lớp xấu nhất gần như luôn là nhóm k = 1. Với phân hoạch ngẫu nhiên giữ phân phối kích thước, số cấu hình có lớp xấu nhất < 0,85 vẫn là 66/78 — đúng như với phân hoạch thật.
- Khi đã có bảo đảm theo k (NAPS), **không cấu hình nào** có lớp cộng đồng xấu nhất < 0,85 (0/78 cả phân hoạch thật lẫn ngẫu nhiên; lớp xấu nhất 0,93–0,98).
- Khoảng cách giữa các lớp (Δ, nhóm k = 1): G 0,076 (thật) so với 0,050 (ngẫu nhiên); NAPS 0,013 so với 0,015 (trung vị). Có dấu hiệu nhỏ với G ở một vài cấu hình (ví dụ highSchool R11-25: Δ 0,148 so với 0,035), nhưng không còn với NAPS.
- Hệ quả cho thiết kế v2: không có bằng chứng thiếu phủ có hệ thống theo lớp cộng đồng sau khi đã bảo đảm theo k → B-c (bảo đảm phủ theo cộng đồng) thiếu động cơ thực nghiệm trên bộ dev này.

## 3. Hạn chế
- Tập kiểm tra của 10 seed được rút lại từ cùng một kho mẫu (chia cal/test khác nhau), nên n trong bảng là số lượt, không phải số mẫu độc lập; cận Wilson hẹp hơn thực tế.
- sfhh và bkFratB với γ = 0,5 cho 1 cộng đồng (phân hoạch suy biến); highSchool có 6 cộng đồng nên 3 lớp lệch số nút (ví dụ 214/363/197).
- Chỉ đo pow = 0,3, hàm điểm recall; chỉ G và NAPS.
- Dữ liệu tác giả dùng ở đây từng được xếp vào bộ xác nhận trong bản nháp khung v2 (24/11) — cần cô xác nhận cách chia dev/xác nhận cho E1.

## 4. Lưu ý cho B-b
- Thăm dò trục A (14/12) cho thấy đổi thứ tự nút gần như không làm nhỏ tập hợp lệ, kể cả khi dùng k thật. Vì vậy giá trị của B-b nên được đo ở **tính gọn/cấu trúc** của tập (số cộng đồng chạm tới, độ liên thông, khả năng diễn giải) chứ không chỉ kích thước; cần khai báo metric này trong thiết kế v2.
