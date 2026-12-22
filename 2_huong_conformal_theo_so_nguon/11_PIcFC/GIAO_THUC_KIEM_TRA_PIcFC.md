# Giao thức ba kiểm tra tính đúng của PIc-FC (QĐ32, Mục 7.1 Review 20/12/2026)

Viết ngày 21/12/2026. Giao thức và script được commit, push **trước khi chạy** (QĐ36). Đối tượng: `fcport.py` SHA f3ea0be0fa73fd1d (bản đợt 1–3 là a7a1faf37e4d5db0; khác nhau duy nhất ở tùy chọn `la` của `one`, mặc định tắt, để ghi lại các lá), cấu hình dùng ở đợt 1–3 (`score="scale"`, `CS=[1]`, 4 vòng, η = 0,5, `repair=True`, α = 0,10).

Đây là kiểm tra tính đúng của code và định lý, không so sánh kích thước với phương pháp khác.

## KT1. Lối tắt so với tính trực tiếp
**Câu hỏi.** Tập d̃ được nhận do `fcport.py` tính có trùng với tập theo định nghĩa (khớp lại θ̂ cho từng (k̃, d̃)) không?

- **Bản tham chiếu:** viết riêng, không gọi hàm nào của lớp `FC`. Với mỗi (k̃, d̃), thêm (x, k̃, d̃) vào tập hiệu chỉnh, chạy lại toàn bộ Θ, rồi tính p-giá trị Mondrian. Mọi điểm, kể cả điểm kiểm tra, dùng chung một hàm m(x; θ). So sánh p > α bằng số nguyên: 10·#{e_i ≥ e_test} > n_k̃ + 1.
- **Bài toán ngẫu nhiên (seed 21001):**
  - 600 bài thường: K ∈ {3, 4, 5}, n_k ∈ [20, 40], |I| ∈ [5, 30]; F_k lõm theo m để tập nằm giữa vùng nhiễm (F lồi làm quy tắc luôn chọn hết vùng nhiễm và lối tắt không được thử).
  - 400 bài nhiều hòa: như trên, nhưng F_k làm tròn về bội 1/q (q ∈ {3, 5, 6, 7}), w_k về bội 1/3 và lưới θ là bội 1/3, để tạo nhiều giá trị bằng nhau.
  - 100 bài biên: n_k ∈ [5, 12], gồm trường hợp r > n.
- **So sánh:** (a) tập d̃ được nhận với từng k̃; (b) giá trị lớn nhất theo từng k̃; (c) m(x). Đầu ra của `one` khi tắt và khi bật `la` phải trùng nhau ở mọi bài. `K` là hằng số mô-đun và là mặc định của `predict`, nên phải truyền `ks` rõ ràng khi K < 15.
- **Đạt:** 0 sai khác trên toàn bộ 1.100 bài, cho cả (a), (b), (c).
- **Điều kiện đủ sức kiểm tra:** ít nhất 100 bài thường và 100 bài nhiều hòa có > 1 lá (điểm kiểm tra thật sự làm đổi quỹ đạo). Nếu thiếu, tăng số bài với seed 21002 trước khi kết luận.

**Điểm cần chú ý.** `c()` cộng Σ_{l≠j} θ_l G_l trước rồi mới cộng nhóm j, còn `escores_cal()` cộng cả K nhóm một lượt, đều ở float32. Hai thứ tự cộng có thể làm tròn khác nhau khi hai độ sâu gần hòa, khiến cùng một điểm được đếm khác nhau ở hai bước. Bài nhiều hòa nhằm phát hiện trường hợp này. Tiêu chí áp dụng cho bản tham chiếu float32 (cùng độ chính xác với `fcport.py`). Bản float64 chỉ báo kèm: khác nhau do đổi độ chính xác ở chỗ hòa không phải lỗi hợp lệ, miễn là mọi điểm dùng chung một hàm m(x; θ).

## KT2. Đối xứng
- 100 bài của KT1 và một ô dữ liệu dev (highSchool R1-15, pow 0,3, lần chia r = 0, 200 điểm kiểm tra đầu).
- Hoán vị thứ tự tập hiệu chỉnh 10 lần (seed 21100–21109).
- **Đạt:** chỉ số lưới của θ̂ ở mọi lá, khoảng d̃ của lá, và m(x) trùng hoàn toàn ở cả 10 lần.

## KT3. Hợp lệ trên mô hình đã biết
- **Sinh dữ liệu:** K = 5; k đều trên 1..5; đặc trưng x sinh từ phân phối biết trước; d | x, k rời rạc trên 1..|I| với phân phối biết trước. Hai kịch bản: (i) F và w đúng; (ii) F và w sai (đảo thứ tự nhóm). Định lý không cần mô hình đúng, nên cả hai đều phải hợp lệ.
- **Quy mô:** 2.000 tập hiệu chỉnh độc lập (seed 22000–23999), n_k = 58; mỗi tập 20 điểm kiểm tra cho mỗi k.
- **Đại lượng:** (a) tỉ lệ cặp (k, d) thật được nhận, là đại lượng mà định lý chặn trực tiếp; (b) phủ d ≤ m(x), luôn ≥ (a). Chỉ đo (b) thì không đủ nhạy, vì phép lấy max trên k̃ tạo phủ dư.
- **Ước lượng:** theo từng k, sai số chuẩn tính theo tập hiệu chỉnh (đơn vị độc lập là tập, không phải điểm).
- **Đạt:** ở cả hai kịch bản, với cả (a) và (b), không k nào có cận trên một phía 99% < 0,90. Báo cả ước lượng điểm và sai số chuẩn.
- **Đối chứng độ nhạy:** chạy cùng thủ tục ở α = 0,20 (kịch bản i) và so với mức 0,90. Phải phát hiện thiếu phủ ở ≥ 4/5 k trên (a); nếu không, KT3 không đủ nhạy và không kết luận.
- **Giới hạn:** đạt KT3 không thay cho chứng minh; chỉ loại trừ thiếu phủ lớn hơn cỡ sai số Monte Carlo.

## Chi phí tính toán (Mục 7.1.6)
Đo thời gian mỗi điểm với K ∈ {5, 10, 15}, |I| ∈ {20, 50, 100}, n_k ∈ {30, 60, 120}, 50 điểm mỗi tổ hợp, 1 luồng; báo trung vị, phân vị 95% và số lá.

## Quy tắc xử lý kết quả
- Cả ba đạt → đóng băng đặc tả PIc-FC trong thiết kế v2 theo SHA của `fcport.py`.
- KT1 hoặc KT2 có sai khác → chưa đóng băng; tìm nguyên nhân, sửa, ghi DEVIATIONS, chạy lại **toàn bộ** với seed mới (+1.000), và đo mức ảnh hưởng tới các tỉ số đợt 1–3.
- KT3 trượt trong khi KT1, KT2 đạt → xem lại định lý và giả định trước khi làm tiếp.
- Không đổi tiêu chí sau khi đã xem kết quả. Chạy thử script chỉ dùng seed 1–99 và không tính vào kết quả.

## Hồ sơ
Script `kiem_tra_picfc.py`; kết quả `results/kiem_tra_*.json`; báo cáo `KIEM_TRA_PIcFC.md` sinh tự động, ghi SHA của giao thức, script, `fcport.py` và mã commit lúc chạy. Kết quả push trong ngày chạy.

## Lệnh chạy (sau khi push)
`python kiem_tra_picfc.py --kt=1`, rồi `--kt=2`, `--kt=3`, `--kt=4`, cuối cùng `--bao-cao`. KT3 chạy song song được: thêm `--lo=0/4` … `--lo=3/4` ở 4 cửa sổ.

Các chỉnh sửa về bộ sinh, cỡ nhóm và đối chứng ở trên được thực hiện trong giai đoạn chạy thử (seed 1–99), trước khi khóa giao thức.
