# Bằng chứng cho các khẳng định mới của thiết kế v2 (Mục 7.2, Review 27/12/2026)

Tập hợp ngày 27/12/2026. Mọi thứ ở đây chạy trên dữ liệu **thử**; không dùng seed của dữ liệu xác nhận.

| # | Khẳng định (thiết kế v2; mục 3 ở nháp giao thức E1) | Tệp | Kiểm lại | Trạng thái |
|---|---|---|---|---|
| 1 | SD-STGCN chạy được trên môi trường mới; trúng top-k 0,6511 so với 0,6510 của mô hình tác giả; 119 phút | `1_sd_stgcn/`: hai bản vá `.diff`, `log_…_23_12.txt`, `KQ_…_23_12.json`, `moi_truong_27_12.txt`, `THU_BA_DO_THI_27_12.jsonl`, `thu_GPU_Colab_27_12.py`, `KET_QUA_GPU_COLAB_27_12.txt` | 7.161,7 giây và 0,6511 / 0,6510 có trong tệp KQ. Chạy lại ngắn (1 vòng) trên cả ba đồ thị ngày 27/12 không lỗi; lượt ngắn chỉ cho biết code chạy được và tốc độ, chất lượng mô hình sau 1 vòng chưa hơn xếp ngẫu nhiên; huấn luyện lại trọn 15 vòng trên GPU T4, cùng tệp dữ liệu (trùng SHA-256): 710 giây, trúng top-k 0,6473 ± 0,0080 (sai số chuẩn, 800 mẫu) | Giữ, **sửa phiên bản Python** (xem dưới) |
| 2 | Seed của bộ sinh gốc không có tác dụng; bộ lọc "bùng phát" không lọc | `2_bo_sinh/`: `tai_hien_loi_seed.py`, `KET_QUA_TAI_HIEN_LOI_SEED.txt`, `so_sanh_bo_sinh_goc_va_sua.diff` | Bản gốc chạy hai lần cho hai tệp khác nhau (1/60 mẫu trùng nguồn, là mẫu đầu). Bản sửa cho cùng SHA-256, kể cả trên hai máy khác nhau | Giữ. Hành vi của bộ lọc giữ nguyên |
| 3 | 12 đồ thị LFR sinh thử tái lập được, tỉ lệ cạnh liên cộng đồng tương đương đồ thị dev | `2_bo_sinh/SO_DO_THI_LFR_THU.jsonl` | Sinh hai lần, 12/12 đồ thị trùng SHA-256 | Giữ |
| 4 | Chi phí sinh dữ liệu SIR khoảng 14 CPU-giờ | `3_chi_phi/`: `do_chi_phi.py`, `KET_QUA_CHI_PHI.md`; `1_sd_stgcn/SO_DU_LIEU_THU_23_12.jsonl` | Đo lại: 10,7 CPU-giờ ở máy đo ngày 27/12 | Sửa thành 11–14 CPU-giờ tùy máy |
| 5 | Mô phỏng khối LFR khoảng 12–16 CPU-giờ | như trên, và `log_danh_gia_thu_LFR_23_12.txt` | Riêng mô phỏng chỉ 0,16 CPU-giờ. Cả mô phỏng, đặc trưng và khớp bộ chấm điểm: 141–152 giây mỗi thế giới (hai thế giới thử), tức khoảng 5 CPU-giờ cho 120 lượt | **Rút số 12–16**, thay bằng số đo này |
| 6 | Phương pháp hợp lệ trượt H1 khoảng 25% khi B = 10, W = 30 | `4_xac_suat_truot_H1/`: nháp giao thức E1, `do_manh_H1.py`, `KET_QUA_do_manh_H1.txt` | Chạy lại cho P(mọi cặp đạt) = 0,755; với B = 20, W = 30 là 1,000 | Giữ. Phép tính coi 585 cặp độc lập và phủ thật đúng 0,90 |
| 7 | Bản cài thứ hai của PIc-FC trùng ở 450 bài, 25.188 ứng viên | `../../8_kiem_tra_doc_lap/`: `cai_lai_picfc.py`, `CAI_LAI_DOC_LAP.md`, `KET_QUA_CAI_LAI_450_BAI.txt` | Chạy lại đủ 450 bài ngày 27/12 | Giữ. 0/450 bài lệch, 25.188 ứng viên trùng θ̂ |
| 8 | Bộ Digg 2.392 chuỗi có 1–8 nguồn (M = 20) | `../../../du_lieu_that/`: `dung_digg.py`, `kiem_cheo_digg.py`, `KIEM_CHEO_DIGG.txt`, `MANIFEST_DIGG.json`, `HO_SO_DIGG.md` | Kiểm chéo toàn bộ chuỗi ở M = 20, 30, 40: 0 lỗi | Giữ làm bằng chứng cho **quy trình dựng**. Số chính thức phải tính lại trên bản gốc (QĐ39) |

## Chỗ phải sửa trong thiết kế v2.1
- **Phiên bản Python của mục 1.** Thiết kế v2 ghi Python 3.12 cho lần chạy thử. Log của lượt 119 phút ghi `python3.10`, và lượt đó không ghi phiên bản TensorFlow. Lượt ngắn ngày 27/12 dùng Python 3.12, TensorFlow 2.18.1, NumPy 1.26.4 và có ghi lại. Từ nay `huan_luyen_E1.py` ghi mọi phiên bản vào tệp kết quả.
- **Chi phí khối LFR** (mục 5) và khoảng chi phí SIR (mục 4).
- **Đã có số đo trên GPU.** Tối 27/12 chạy trên Colab T4: bkFratB đủ 15 vòng 710 giây (CPU: 7.162 giây); sfhh và highSchool đo 1 vòng trên 4.500 mẫu rồi suy ra 0,73 và 0,89 giờ mỗi mô hình. Cả chín mô hình khoảng **5,4 GPU-giờ**, thay cho 10–20. Ước tính này lấy cấu hình R0 1–15 của mỗi đồ thị nhân ba; sáu cấu hình kia có Ks, Kt khác nên thời gian có thể lệch.

## Ghi chú
- `log_bkFratB_R1-15_23_12.txt`: chỉ rút gọn đường dẫn máy thành `.../`, không đổi nội dung nào khác. Log này do `thu_quy_trinh_23_12.py` sinh ra; script đó sau được tách thành `sinh_du_lieu_E1.py` và `huan_luyen_E1.py`. Bộ sinh mới cho đúng SHA-256 của hai tệp dữ liệu thử ngày 23/12.
- `log_danh_gia_thu_*_23_12.txt`: chạy thử trọn quy trình đánh giá trên thế giới thử với B = 2, để đo thời gian. Không phải kết quả.
- Code gốc của Jian et al. không đưa lên repo; các bản vá áp vào commit e861d51.
