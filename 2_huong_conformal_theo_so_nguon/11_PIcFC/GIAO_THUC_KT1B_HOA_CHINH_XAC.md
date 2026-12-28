# Giao thức KT1b: lối tắt so với tính trực tiếp trên bài có hòa chính xác

Viết ngày 27/12/2026, theo mục Y2 và Mục 7.1 của Review 27/12/2026. Push **trước khi chạy** (QĐ36). Chỉ là kiểm tra, không đổi đặc tả PIc-FC2 (`fcport2.py`, SHA 64bc3c06425334c6).

## Vì sao có kiểm tra này
Ở KT1 của bản sửa, chỉ 26/400 bài "nhiều hòa" có điểm hòa tại θ khởi đầu. Nửa số bài đó dùng bội 1/3; sau khi lượng tử hóa về lũy thừa của 2 thì chúng chỉ gần hòa, không còn hòa đúng. Phần xử lý hòa vì vậy chưa được thử đủ.

## Bài toán
400 bài, seed 610010000–610010399, K ∈ {3, 4, 5}, |I| ∈ [5, 30], α = 0,10, mỗi bài một điểm kiểm tra.

- F là bội 1/q với q ∈ {2, 4, 8}; w là bội 1/s với s ∈ {1, 2, 4, 8}; lưới θ là bội của 1, 1/2, 1/4 hoặc 1/8. Cả F, w và lưới θ đều là bội của 1/8.
- Vì vậy θ·w·F là bội của 2⁻⁹ và |I| là số nguyên, phép lượng tử hóa trong `fcport2.py` không làm đổi giá trị nào. Hai độ sâu có giá trị bằng nhau thì bằng nhau tuyệt đối.
- Seed chẵn dùng bậc thô để có nhiều điểm hòa. Seed chia hết cho 4 dùng nhóm nhỏ (5–12 điểm).

Các tham số của bộ sinh được chỉnh trên seed 1–99 để đủ bài hòa, trước khi khóa giao thức; seed này không tính vào kết quả.

## So sánh
Bản tham chiếu là `tc_tap` của `kiem_tra_picfc2.py`: thêm từng (k̃, d̃) vào tập hiệu chỉnh, khớp lại θ̂ từ đầu, tính p-giá trị bằng số nguyên, không gọi hàm nào của lớp `FC`. So ba đại lượng: tập d̃ được nhận theo từng k̃, d̃ lớn nhất theo từng k̃, và m(x). Tệp `kiem_tra_picfc2.py` không bị sửa.

## Cách đọc (khóa trước)
- **Đủ sức kiểm tra:** ít nhất 200 bài có điểm hòa tại θ khởi đầu và ít nhất 100 bài có > 1 lá. Thiếu thì chạy thêm 200 bài với `--bo_sung` (seed 610020000 trở đi) rồi mới kết luận.
- **Đạt:** 0 bài lệch ở cả ba đại lượng.
- **Không đạt:** không sửa đặc tả ngay. Tìm nguyên nhân, ghi `docs/DEVIATIONS.md` và báo giảng viên, vì đặc tả đã khóa.

0 lệch trên 400 bài chỉ cho biết tỉ lệ lệch dưới khoảng 0,75% (cận trên 95%) với bộ sinh này, không thay cho chứng minh bổ đề đếm hòa.

## Lệnh chạy (sau khi push)
`python kiem_tra_picfc2b.py`. Kết quả: `results/kiem_tra2b_kt1b.jsonl` và `KIEM_TRA_PIcFC2_KT1B.md` (sinh tự động, ghi SHA và commit).
