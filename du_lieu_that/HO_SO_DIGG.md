# Hồ sơ bộ Digg nhiều nguồn (25/12/2026)

Chỉ dựng dữ liệu và đếm số nguồn. Chưa chạy phương pháp nào.

> **Cập nhật 27/12/2026 (QĐ39):** Digg được nhận làm khối kiểm tra độ bền với điều kiện dùng **bản gốc** từ trang chính thức. Mọi con số dưới đây tính trên bản sao topolstm, chỉ để kiểm quy trình dựng, và phải tính lại khi có bản gốc. Dữ liệu không đưa lên repo; SHA-256 ở `MANIFEST_DIGG.json`.

## Bản gốc (29/12/2026): dùng cho E1
- Đường tải trên trang chính thức của Lerman không còn hoạt động, nên lấy qua Netzschleuder `digg_votes` (từ chính trang đó, bản lưu 26/11/2013). Đủ 3.553 tin, 3.018.197 lượt bầu, 139.409 người, 1.731.658 liên kết.
- Khớp bản sao topolstm: ghép được 3.553/3.553 tin theo dãy mốc giờ; 81.431 người dùng ánh xạ không mâu thuẫn; 100% trong 1.229.604 liên kết so được đều có trong bản gốc.
- Dựng bằng `dung_digg_goc.py`, kiểm chéo bằng `kiem_cheo_digg_goc.py` (cách tính viết riêng): 16.628 chuỗi, 0 lỗi. SHA-256 ở `MANIFEST_DIGG_GOC.json`.
- Bản gốc có ngày tạo liên kết. Bản **theo giờ** chỉ tính liên kết đã có khi người sau bầu, vì liên kết tạo sau thì không thể truyền tin. Bản **tĩnh** dùng mọi liên kết như bản sao, để xem độ nhạy. Chọn theo lý do này khi chưa chạy phương pháp nào.

| Bản | Số chuỗi | Số chuỗi theo k = 1..10 | Nguồn chắc chắn | Tương quan hạng với k | Đoán đúng k nhiều nhất (k = 1–8) |
|---|---|---|---|---|---|
| **M = 20, theo giờ (chính)** | 2.810 | 67, 220, 341, 417, 391, 337, 230, 175, 130, 98 | 63% | 0,94 | 48% |
| M = 20, tĩnh | 2.810 | 98, 265, 401, 461, 375, 297, 180, 158, 121, 86 | 63% | 0,94 | 55% |
| M = 30, theo giờ | 2.789 | 16, 77, 140, 240, 282, 319, 289, 244, 203, 182 | 70% | 0,96 | 44% |
| M = 40, theo giờ | 2.715 | 7, 28, 59, 127, 166, 203, 239, 248, 234, 198 | 74% | 0,96 | 44% |

Mọi con số ở các phần dưới tính trên bản sao topolstm, chỉ để tra cứu.

## Nguồn gốc
- Gốc: Digg 2009, Lerman & Ghosh, "Information Contagion: An Empirical Study of the Spread of News on Digg and Twitter Social Networks", ICWSM 2010, DOI 10.1609/icwsm.v4i1.14021. Điều khoản: chỉ dùng cho nghiên cứu, phải trích bài này, phải chấp nhận điều khoản trước khi tải.
- Bản đang dùng: repo GitHub `vwz/topolstm`, commit 518b7894 (Wang et al., ICDM 2017). SHA-256 (16 ký tự): graph.txt 38a734003fd532ec, train.txt cbbd1a3ab8467878, test.txt 350e2c981d5d7667. Repo không có tệp LICENSE.
- **Khác bản gốc:** 3.553 tin như bản gốc, nhưng còn 82.815 người bầu (gốc 139.409) và 2.486.021 lượt bầu (gốc 3.018.197); người không có liên kết bạn bè nào đã bị bỏ. Người đăng tin không có mốc giờ. Muốn đủ thì phải tải bản gốc.

## Chiều cạnh: đã xác nhận
"u v" nghĩa là u theo dõi v, tin đi từ v sang u. Hai bằng chứng: (1) mô tả bản gốc ghi `user_id` theo dõi `friend_id`; (2) trong 845.086 cạnh một chiều, 100% người ở cột 1 có đi bầu (bản gốc chỉ lấy danh sách bạn của người bầu), còn cột 2 chỉ 24,8%.

## Cách dựng (`dung_digg.py`)
- Ảnh chụp = M người bầu đầu tiên của mỗi tin, M = 20, 30, 40. Số người nhiễm luôn bằng M nên **kích thước không làm lộ k**.
- Nguồn = người bầu khi chưa có ai mà họ theo dõi bầu trước đó (cách chọn seed của Bakshy et al., WSDM 2011).
- Bỏ tin đã tăng vọt trước người thứ M (dấu hiệu lên trang nhất): bỏ 673, 712, 816 tin.

| M | Số chuỗi | Số chuỗi theo k = 1..15 | Số mức k có ≥ 100 chuỗi |
|---|---|---|---|
| **20** | 2.880 | 194, 371, 494, 444, 345, 270, 141, 133, 97, 59, 54, 40, 33, 33, 27 | **8 (k = 1–8)** |
| 30 | 2.841 | 73, 184, 294, 350, 362, 295, 242, 182, 152, 120, 84, 74, 54, 52, 34 | 9 (k = 2–10) |
| 40 | 2.737 | 34, 86, 180, 231, 240, 290, 267, 229, 178, 160, 117, 97, 85, 62, 63 | 9 (k = 3–11) |

Kiểm chéo bằng `kiem_cheo_digg.py` (cách tính viết riêng) trên toàn bộ chuỗi: 0 lỗi (`KIEM_CHEO_DIGG.txt`). Đề xuất: M = 20, k = 1–8 (2.392 chuỗi); M = 30, 40 để xem độ nhạy.

## Hạn chế phải ghi trong bài
1. **Nguồn là suy ra, không phải sự thật quan sát được.** Người thấy tin qua trang chờ duyệt cũng bị tính là nguồn.
2. **k chỉ ẩn một phần.** Người không theo dõi ai trong ảnh chụp thì chắc chắn là nguồn. Số người này chiếm trung bình 56% số nguồn (M = 20) và tương quan hạng với k là 0,94. Chỉ dựa vào nó thì đoán đúng k nhiều nhất 51% số chuỗi. Phải báo con số này.
3. **Lọc theo bước tăng vọt là quy ước tự đặt,** vì dữ liệu không ghi giờ lên trang nhất.
4. Dữ liệu năm 2009, một mạng, một tháng.
5. Mỗi k từ 133 tới 494 chuỗi, chia ba phần thì CI của phủ từng k rộng. Dùng để kiểm độ bền, không thay phép kiểm chính.
