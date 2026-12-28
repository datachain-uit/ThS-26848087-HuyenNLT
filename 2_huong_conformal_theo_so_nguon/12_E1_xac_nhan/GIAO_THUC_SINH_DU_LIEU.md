# Giao thức sinh dữ liệu xác nhận E1 và huấn luyện lại SD-STGCN (QĐ38)

Viết ngày 27/12/2026, theo Mục 7.4 của Review 27/12/2026. Giao thức và script được push **trước khi chạy** (QĐ36). Script tự dừng nếu bản trên máy khác bản trên GitHub.

## 1. Phạm vi
**Được làm:** sinh dữ liệu SIR và LFR, huấn luyện lại 9 mô hình SD-STGCN, kiểm tính toàn vẹn.

**Không làm cho tới khi giao thức E1 được duyệt:**
- không chấm điểm nút trên bất kỳ thế giới nào, kể cả bằng mô hình vừa huấn luyện;
- không khớp bộ đoán k, F, w, μ hay bộ chấm điểm của khối LFR;
- không chạy phương pháp conformal nào, không tính độ phủ hay kích thước tập.

**Đơn vị độc lập là thế giới.** Mỗi cấu hình có 30 thế giới, đánh số 1–30. "10 thế giới đầu" trong QĐ40 là các thế giới 1–10. Không bỏ, không thay và không sinh thêm thế giới sau khi đã xem kết quả.

## 2. Khối SIR (9 cấu hình)
highSchool (774 nút), sfhh (403), bkFratB (58) × R0 ∈ {1–15, 11–25, 21–35}, γ ∈ [0,1; 0,4], k = 1..15.

| Vai trò | Số tệp mỗi cấu hình | Số mẫu mỗi tệp |
|---|---|---|
| Huấn luyện SD-STGCN | 1 | 21.200 (1.414 mẫu mỗi k, bỏ ngẫu nhiên 10) |
| Thế giới | 30 | 8.010 (534 mẫu mỗi k) |

**Bộ sinh:** `sinh_du_lieu_E1.py`, dùng bộ mô phỏng của Jian et al. (commit e861d51). Giữ nguyên đồ thị, cách bốc R0, γ và nguồn, điều kiện dài hơn 16 bước. Khác bản gốc hai điểm:

1. **Seed.** ndlib gọi `np.random.seed(None)` khi tạo mô hình lây nên seed 42 của bản gốc không có tác dụng. Ở đây mỗi lượt lây nhận một seed riêng.
2. **Phân tầng theo k.** Bản gốc bốc k đều rồi loại các lượt ngắn, nên số mẫu theo k bị lệch. Ở đây mỗi k có đúng số mẫu định trước.

**Bộ lọc "bùng phát" giữ hành vi thật của bản gốc.** Code gốc viết `sim.is_outbreak` thiếu dấu ngoặc nên không lọc gì. Giữ như vậy để cùng phân phối với dữ liệu dev trong từng k, và ghi rõ trong bài. Bằng chứng cho cả hai lỗi ở `bang_chung/2_bo_sinh/`.

**Khóa seed:** [50000, đồ thị, dải R0, vai trò, số thứ tự], đồ thị theo thứ tự (highSchool, sfhh, bkFratB), vai trò 0 = huấn luyện, 1 = thế giới, 2 = thử. Vai thử không dùng cho kết quả nào.

## 3. Khối LFR (4 cấu hình)
μ ∈ {0,1; 0,3} × cơ chế {SI với β = 0,3; IC với p = 0,2}, k = 1..15.

- **Mỗi thế giới một đồ thị mới** (`sinh_do_thi_LFR_E1.py`): 1.000 nút, bậc trung bình 10, bậc lớn nhất 50, cộng đồng 20–100 nút, τ₁ = 3, τ₂ = 1,5, giống đồ thị dev. Seed gốc 50000. SI và IC dùng chung đồ thị trong cùng một thế giới.
- **Mỗi thế giới ba mẻ lan truyền** (`sinh_lan_truyen_LFR_E1.py`), mỗi mẻ 8.010 mẫu (534 mẫu mỗi k), dừng khi số nút nhiễm bằng đúng 5% số nút. Mẻ 1 dành cho đánh giá; mẻ 2 và 3 chỉ để học mô hình. Khóa seed [50000, 0, 1, μ, cơ chế, thế giới, mẻ].
- μ là tham số đưa vào bộ sinh, không phải tỉ lệ cạnh liên cộng đồng đo được. Sổ ghi cả hai số.

## 4. Huấn luyện lại SD-STGCN
`huan_luyen_E1.py`, mỗi cấu hình **một lần**, siêu tham số theo `batch_process.sh` của tác giả:

| Đồ thị | R0 | Ks | Kt | Số vòng | start |
|---|---|---|---|---|---|
| highSchool | 1–15; 11–25; 21–35 | 5; 5; 5 | 4; 2; 2 | 10 | 2; 1; 1 |
| sfhh | 1–15; 11–25; 21–35 | 4; 5; 6 | 3; 3; 4 | 15 | 2; 1; 1 |
| bkFratB | 1–15; 11–25; 21–35 | 6; 5; 5 | 3; 3; 4 | 15 | 2; 1; 1 |

Chung: lô 16, lr 0,001, RMSProp, pos_weight 5, 20.000 mẫu huấn luyện, 400 validation, 800 kiểm tra mô hình. Checkpoint chọn theo validation như code gốc. Seed 50000. Hai bản vá của code gốc ở `bang_chung/1_sd_stgcn/`.

- **Nơi chạy:** Colab (QĐ10). Cả 9 mô hình chạy trên cùng một loại máy, TensorFlow 2.18.1, NumPy 1.26.4. Đã chạy thử một mô hình bkFratB R0 1–15 trên dữ liệu **thử** ở Colab T4 ngày 27/12: 710 giây so với 7.162 giây trên CPU, trúng top-k 0,6473 (800 mẫu) so với 0,6511 (8.010 mẫu của một thế giới thử) (`bang_chung/1_sd_stgcn/`). Lượt chính chạy trên Colab T4 bằng `huan_luyen_tren_Colab.py`: sinh lại tệp huấn luyện từ seed đã khóa ngay trên Colab, SHA-256 phải trùng tệp sinh trên máy cá nhân.
- **Chỉ đánh giá** trên 800 mẫu kiểm tra của chính tệp huấn luyện, bằng tỉ lệ nguồn nằm trong k nút điểm cao nhất của vùng nhiễm.
- **Quy tắc dừng:** nếu tỉ lệ này thấp hơn mô hình của tác giả (đo trên tệp kiểm tra của tác giả, cùng cấu hình) quá 0,03 (khoảng ba lần sai số chuẩn với 800 mẫu) thì dừng, tìm lỗi code hoặc môi trường. Không huấn luyện lại bằng seed khác để lấy kết quả đẹp hơn. Nếu không tìm ra lỗi thì báo giảng viên quyết định, không tự chọn checkpoint khác. Mọi lượt huấn luyện đều được ghi lại, kể cả lượt hỏng.
- Huấn luyện trên GPU có thể không trùng từng bit giữa hai lần chạy. Vì vậy SHA-256 của checkpoint được ghi ngay, và mọi kết quả E1 tính từ đúng checkpoint đó.
- Kết luận của E1 là có điều kiện trên một mô hình nền cho mỗi cấu hình.

## 5. Kiểm tính toàn vẹn
`kiem_toan_ven_E1.py`, chỉ gồm: SHA-256 khớp sổ; số mẫu và số mẫu theo k; phân phối |I|; mọi nguồn thuộc I; số mẫu trùng hoàn toàn giữa các tệp. **Đạt** khi bốn mục đầu đúng ở mọi tệp. Số mẫu trùng chỉ báo: ở bkFratB (58 nút) với k = 1 và lây ngắn, hai mẫu trùng nhau là bình thường.

Nếu một tệp không đạt: tìm nguyên nhân, ghi `docs/DEVIATIONS.md`, sinh lại **đúng seed đó**, không đổi seed.

## 6. Sổ ghi và lưu trữ
- Sổ `SO_*.jsonl` ghi một dòng **ngay khi sinh xong mỗi tệp**: tên tệp, vai trò, thế giới, khóa seed, số mẫu, số lượt thử mỗi k, SHA-256, dung lượng, thời gian, phiên bản thư viện, commit.
- Sổ, log và `KIEM_TOAN_VEN.md` lên repo, ở `12_E1_xac_nhan/manifest/`. Dữ liệu và checkpoint không đưa lên repo, lưu trên Drive.

## 7. Chi phí ước tính

| Việc | Ước tính | Cơ sở |
|---|---|---|
| Sinh SIR | 11–14 CPU-giờ tùy máy, khoảng 4 GB sau nén | `bang_chung/3_chi_phi/` |
| Sinh LFR | Dưới 1 CPU-giờ, khoảng 0,2 GB | như trên; chưa gồm tính đặc trưng, việc này thuộc E1 |
| Huấn luyện 9 mô hình | Khoảng 5,4 GPU-giờ trên T4 | Đo ngày 27/12 với cấu hình R0 1–15 của ba đồ thị, nhân ba (`bang_chung/1_sd_stgcn/KET_QUA_GPU_COLAB_27_12.txt`) |

## 8. Lệnh chạy (sau khi push)
```
python chay_sinh_E1.py --ra=<thư mục dữ liệu, không đưa lên repo>
# trên Colab: dán huan_luyen_tren_Colab.py vào một ô, máy T4
python kiem_toan_ven_E1.py --sir=<…>/SIR --lfr=<…>/LFR_lan_truyen --ra=manifest
```
Bị ngắt thì chạy lại cùng lệnh; tệp đã xong và đúng SHA-256 được bỏ qua.
