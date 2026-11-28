# BÁO CÁO ĐỒ ÁN: XÂY DỰNG DỮ LIỆU SONG SONG HÁN – VIỆT VĂN BẢN HÀNH CHÍNH

**Đề tài:** Dóng hàng Hán – Việt cấp câu cho sắc phong Hưng Yên (tập 1, 3), *Minh Mệnh chính yếu* (tập 4, 5, 6)
và *Tư trị thông giám* (quyển 128–130)

**Tên file nộp:** `24120374_24120128_22120167_24120467.zip` / `24120374_24120128_22120167_24120467_report.pdf`
<!-- TODO: xác nhận lại thứ tự MSSV trong tên file theo quy định của thầy -->

**Mã nguồn:** `source.zip` (repository `han-viet-alignment`)

---

## Thông tin thành viên và phân công

### Thành viên

| STT | Họ và tên | MSSV | Email sinh viên | Nhóm con | Vai trò |
| --- | --- | --- | --- | --- | --- |
| 1 | Hồ Văn Lực | 24120374 | 24120374@student.hcmus.edu.vn | B – Minh Mệnh | Nhóm trưởng |
| 2 | Vũ Minh Quang | 24120128 | 24120128@student.hcmus.edu.vn | B – Minh Mệnh | Thành viên |
| 3 | Mạnh Trọng Kiên | 22120167 | 22120167@student.hcmus.edu.vn | A – Sắc phong | Thành viên |
| 4 | Phạm Đức Toàn | 24120467 | 24120467@student.hcmus.edu.vn | A – Sắc phong | Thành viên |

### Phân công theo công đoạn

| Thành viên | Sách | Công đoạn chính |
| --- | --- | --- |
| Phạm Đức Toàn | R1001, R1003 | Trích ảnh PDF, phân tích bố cục, OCR Hán (PP-OCRv6) và Quốc ngữ (VietOCR), sinh `02_ocr_tho`, `03_text_sach` (`ocr_tho.py`, `sac_phong/`) |
| Mạnh Trọng Kiên | R1001, R1003, R1204–R1206, R13128–R13130 | Làm sạch, tách câu, dóng hàng Hán ↔ phiên âm ↔ dịch nghĩa cho sắc phong (`dong_hang.py`, `alignment/`); dóng hàng Hán ↔ dịch nghĩa cho Minh Mệnh (`dong_hang_minh_menh.py`, `minh_menh/`) và Tư trị thông giám (`dong_hang_song_ngu.py`, `song_ngu/`); xuất TSV/XLSX (`export/`) |
| Vũ Minh Quang | R1204, R1205, R1206 | Kiểm kê văn bản, gán 309 `doc_id` cho R1204 (`metadata/documents.tsv`), <!-- TODO --> |
| Hồ Văn Lực | R1204, R1205, R1206 | Quản lý repo, hợp đồng dữ liệu (`docs/contract.md`), review/merge PR, <!-- TODO --> |

### Phân công theo văn bản và số cặp

<!-- TODO: chia doc_id cho từng người rồi điền; số cặp hợp lệ = không chứa □ hoặc [...] (lấy từ bảng Thống kê) -->

| Thành viên | Sách | Văn bản (doc_id) | Số cặp | Số cặp hợp lệ |
| --- | --- | --- | --- | --- |
| Phạm Đức Toàn | R1001 / R1003 | | | |
| Mạnh Trọng Kiên | R1001 / R1003 / R13128–R13130 | | | |
| Vũ Minh Quang | R1204–R1206 | | | |
| Hồ Văn Lực | R1204–R1206 | | | |
| **Tổng** | | | **7.893** | **5.195** |

---

## 1. Giới thiệu

### 1.1. Mục tiêu đồ án
Xây dựng **dữ liệu song ngữ Hán văn – tiếng Việt ở cấp câu** từ sách văn bản hành chính và sử liệu, đúng định dạng
bàn giao của *Hướng dẫn thực hiện đồ án dóng hàng Hán – Việt văn bản hành chính* (gọi tắt **HD**). Dữ liệu được dùng
để huấn luyện mô hình dịch máy Hán → Việt, nên mỗi cặp phải đúng quan hệ dịch, bản dịch phải là bản dịch của sách
(không dùng LLM hay công cụ dịch để dịch bù hoặc viết lại).

### 1.2. Bài toán được giao
Đầu vào là sách PDF có bản Hán và bản dịch (một số sách có thêm phiên âm Hán-Việt). Đầu ra cho mỗi sách là file
`<MA_SACH>_parallel.tsv/.xlsx` 7 cột (`sent_id, doc_id, doc_type, han, phien_am, dich_nghia, ghi_chu`), mỗi dòng là
một cặp câu Hán ↔ Việt. Bài toán gồm ba bài toán con:
1. **Lấy text:** OCR bản Hán viết dọc (có ấn triện, hoa văn) và bản Quốc ngữ; hoặc trích text có sẵn.
2. **Tách câu và dóng hàng:** ghép từng câu Hán với câu dịch tương ứng (1–1, 1–n, n–1, hạn chế n–m).
3. **Kiểm tra chất lượng:** độ khớp âm ≥ 95% với sách có phiên âm; tỷ lệ lỗi ≤ 30% (mục tiêu ≤ 20%).

### 1.3. Phạm vi dữ liệu

| Mã sách | Tên sách | Dạng nguồn | Hán | Phiên âm | Dịch nghĩa |
| --- | --- | --- | --- | --- | --- |
| R1001 | Sắc phong trên địa bàn tỉnh Hưng Yên – tập 1 | PDF scan, 178 trang (xử lý trang 4–178) | OCR | OCR | OCR |
| R1003 | Sắc phong trên địa bàn tỉnh Hưng Yên – tập 3 | PDF scan, 252 trang (xử lý trang 5–252) | OCR | OCR | OCR |
| R1204 | Minh Mệnh chính yếu – tập 4 | PDF scan, 516 trang | OCR | Không có | Lớp text PDF |
| R1205 | Minh Mệnh chính yếu – tập 5 | PDF scan, 566 trang | OCR | Không có | Lớp text PDF |
| R1206 | Minh Mệnh chính yếu – tập 6 | PDF scan, 736 trang | OCR | Không có | Lớp text PDF |
| R13128 | Tư trị thông giám – quyển 128 | Text sạch, đã chia đoạn | Text | Không có | Text |
| R13129 | Tư trị thông giám – quyển 129 | Text sạch, đã chia đoạn | Text | Không có | Text |
| R13130 | Tư trị thông giám – quyển 130 | Text sạch, đã chia đoạn | Text | Không có | Text |

<!-- TODO: xác nhận R13128–R13130 thuộc danh sách sách được giao và ghi nguồn cung cấp text -->

### 1.4. Kết quả mong đợi
- Đủ chỉ tiêu cặp hợp lệ: 2.000 cặp/người với nguồn scan cần OCR, 3.000 cặp/người với nguồn text (HD mục 1).
- File đúng định dạng, qua `kiem_tra_du_lieu.py` không lỗi; độ khớp âm ≥ 95% cho R1001, R1003.
- Tỷ lệ lỗi trên mẫu kiểm tra ≤ 30%, mục tiêu ≤ 20%.
- Quy trình tái lập được: chạy lại từ đầu bằng các lệnh trong `USER_GUIDE.md`.

---

## 2. Nguồn tài liệu và công cụ

### 2.1. Tài nguyên được cung cấp
- Sách PDF (bảng ở mục 1.3) và text Tư trị thông giám.
- Từ điển âm Hán-Việt `QuocNgu_SinoNom_TongHop3.xlsx`: dùng làm mốc khi dóng hàng, sửa lỗi OCR và tính độ khớp âm.
- Từ điển chữ gần giống hình dạng `SinoNom_Similar_Dic_v2.xlsx`: sửa chữ Hán OCR sai.
- Dữ liệu mẫu `MAU_parallel.tsv/.xlsx` và script kiểm tra `kiem_tra_du_lieu.py`.

Chất lượng nguồn: <!-- TODO: số trang mờ/rách; xác nhận < 20% hoặc đã liên hệ người giao sách -->
Chỉnh sửa ảnh so với PDF gốc: không xoay hay làm nét; chỉ cắt ảnh theo văn bản (`<doc_id>_<k>.jpg`).
<!-- TODO: xác nhận; nếu có chỉnh ảnh thì nộp <MA_SACH>_updated.pdf -->

### 2.2. Công cụ, mô hình và môi trường

| Hạng mục | Công cụ / phiên bản |
| --- | --- |
| Ngôn ngữ, hệ điều hành | Python 3.12, Windows 11 <!-- TODO: máy nhóm B nếu khác --> |
| Phần cứng | <!-- TODO: CPU, RAM, GPU --> |
| OCR Hán | PP-OCRv6 medium (ONNX, HuggingFace `haotruong-hitlab/pp-ocrv6-medium-onnx`) chạy qua `rapidocr-onnxruntime` |
| OCR Quốc ngữ | Phát hiện dòng bằng RapidOCR, nhận dạng bằng VietOCR `vgg_transformer` |
| Bản dịch Minh Mệnh | Lớp text có sẵn trong PDF (`*_ocr.pdf`), giữ mốc `[tờ 12-a]` |
| Xử lý ảnh/PDF | `pypdf`, `opencv-python`, `Pillow`, `numpy` |
| Dữ liệu bảng | `pandas`, `openpyxl` |
| Nhận diện giản thể | `opencc-python-reimplemented`, chỉ tra để gắn cờ, không chuyển đổi |
| Dóng hàng | Tự viết: quy hoạch động kiểu Gale–Church + mốc âm Hán-Việt; edit distance có từ điển cho Hán ↔ phiên âm |
| Gán nhãn box | PPOCRLabel |

**Sử dụng LLM** (khai báo theo HD mục 9):

| Mục đích | Mô hình | Cách dùng | Không dùng để |
| --- | --- | --- | --- |
| Hỗ trợ viết mã | Claude (Anthropic) qua Claude Code <!-- TODO: ghi đúng phiên bản model từng thành viên đã dùng --> | Viết/sửa script Python theo mô tả của nhóm; nhóm chạy, kiểm tra và review qua PR | Sinh hay sửa nội dung dữ liệu |
| Chấm thử ranh giới Minh Mệnh | <!-- TODO: tên model --> | Đọc 140 khối Hán và các câu dịch kề trong `docs/danh_gia_minh_menh/*.md`, ghi nhãn điểm cắt vào `*.labels.json`. Nhãn dùng để chọn tham số thuật toán | Thay cho việc chấm tay tỷ lệ lỗi |

Prompt chấm ranh giới: <!-- TODO: dán prompt đã dùng (nội dung mẫu đưa vào nằm trong docs/danh_gia_minh_menh/*.md) -->

Không dùng LLM hay công cụ dịch để dịch, viết lại hay sửa văn phong bản dịch.

Công cụ OCR Kim Hán Nôm (kimhannom.fit.hcmus.edu.vn) đã được thử: CER thấp nhất trên mẫu 6 trang (12,1%) nhưng tỷ lệ
cặp hợp lệ không tăng và bị giới hạn số lượt gọi, nên OCR hàng loạt dùng PP-OCRv6 chạy cục bộ (xem mục 7.2).

---

## 3. Quy trình thực hiện

### 3.1. Tóm tắt
Ba nhóm sách có dạng nguồn khác nhau, nên nhóm xây dựng ba nhánh xử lý. Các nhánh dùng chung phần làm sạch, từ điển,
xuất file và kiểm tra:

```text
Sắc phong (scan, có phiên âm)
  PDF ─► trích ảnh ─► cắt theo văn bản ─► OCR Hán + OCR Việt ─► làm sạch ─► tách câu phiên âm/dịch
      ─► dóng phiên âm ↔ dịch (câu) + Hán ↔ phiên âm (chữ–âm tiết) ─► sửa OCR theo bằng chứng ─► hiệu đính

Minh Mệnh chính yếu (Hán scan, dịch có lớp text, không phiên âm)
  PDF ─► OCR Hán theo trang ─► gom cột thành đoạn ─► trích bản dịch + mốc tờ ─► tách câu dịch
      ─► dóng theo quyển/mặt tờ ─► dóng toàn cục cấp chữ ─► gộp câu mơ hồ ─► lọc cặp kém tin cậy

Tư trị thông giám (text sạch, không phiên âm)
  2 file .txt ─► tách tiêu đề dính Hán-Việt ─► dóng đoạn ↔ đoạn ─► dóng câu (mỗi câu dịch ↔ các vế Hán)

                                   ─► xuất TSV/XLSX 7 cột ─► kiem_tra_du_lieu.py ─► chấm mẫu tỷ lệ lỗi
```

Lệnh chạy từng nhánh nằm trong `USER_GUIDE.md`: `ocr_tho.py`, `dong_hang.py`, `dong_hang_minh_menh.py`,
`dong_hang_song_ngu.py`.

### 3.2. Nhánh A – Sắc phong (R1001, R1003)

**Bước 1 – Trích ảnh** (`sac_phong/pdf_extractor.py`): lấy thẳng luồng JPEG nhúng trong PDF, giữ độ phân giải scan
gốc (3312×2336), không nén lại.

**Bước 2 – Phân tích bố cục, cắt theo văn bản** (`sac_phong/layout_parser.py`): phân loại trang theo độ sáng điểm ảnh.
*Layout A* có một sắc phong/trang (ảnh Hán ở trên, phiên âm và dịch ở dưới); *Layout B* có hai sắc phong/trang (hai
ảnh Hán bên trái, hai khối Quốc ngữ bên phải). Mỗi văn bản được gán `doc_id` và lưu `han/<doc_id>_1.jpg`,
`viet/<doc_id>_1.jpg`.

**Bước 3 – OCR** (`sac_phong/ocr_pipeline.py`): chữ Hán dùng PP-OCRv6 medium, chữ Quốc ngữ dùng RapidOCR + VietOCR.
Phiên âm và dịch nghĩa được tách theo tiêu đề khối. Kết quả thô lưu ở `02_ocr_tho/{han,viet}/<doc_id>.txt` cùng
`Label.txt` dạng PPOCRLabel (mỗi box 4 điểm; Hán theo cột phải → trái; Việt trên → dưới), không sửa tay.

**Bước 4 – Làm sạch** (`alignment/cleaning.py`, `alignment/han_filter.py`): bỏ tiêu đề trang, số trang, chỉ mục chú
thích; ghép âm tiết bị OCR tách đôi khi từ điển xác nhận (*Hù ng* → *Hùng*). Cột chữ Hán rác (hoa văn, ấn triện)
bị loại khi điểm nhận dạng thấp **và** khớp âm với phiên âm thấp. Dòng bị loại được ghi ở
`workspace/R1001/han_dong_bi_loai.tsv`.

**Bước 5 – Tách câu** (`alignment/segment.py`): phiên âm tách tại `. ! ?`, dịch nghĩa tại `. ! ? ;`. Có thêm điểm tách
theo công thức cố định của sắc phong (*Hướng lai*, *Tứ kim*, *Khâm tai*, *Ngày … tháng …*) khi OCR làm mất dấu câu.
Mảnh quá ngắn (*Sắc.*) được gộp vào câu kề.

**Bước 6 – Dóng hàng và sửa OCR** (`alignment/pa_dn.py`, `han_pa.py`, `correction.py`):
1. *Phiên âm ↔ dịch nghĩa* (cấp câu): quy hoạch động Gale–Church. Chi phí có thêm các mốc: từ chung (tên riêng, chức
   danh, niên hiệu), *Khâm tai* ↔ *Kính thay*, dòng niên đại ↔ *Ngày … năm … (19xx)*.
2. *Hán ↔ phiên âm* (cấp chữ – âm tiết): edit distance có từ điển, trong đó chữ khớp âm có chi phí 0. Ranh giới câu
   phiên âm được chiếu sang bản Hán, bảo đảm số chữ Hán (kể cả □) bằng số âm tiết.
3. *Sửa OCR có bằng chứng*, theo thứ tự:
   - sửa âm tiết OCR hỏng theo chữ Hán;
   - sửa dấu thanh;
   - thay chữ Hán gần giống hình dạng có đúng âm (S1 ∩ S2, chỉ nhận chữ đã xuất hiện trong sách);
   - dùng bộ nhớ cụm từ đã khớp trong sách;
   - không có bằng chứng thì ghi □ và nêu lý do ở `ghi_chu`.
4. Câu chỉ kết thúc ở `; : . ! ?`, **không cắt ở dấu phẩy**. Cặp câu dài được tách tiếp tại `; :` khi hai vế tương
   ứng rõ. Dữ liệu đã hiệu đính ở dạng mệnh đề cũ (cắt cả dấu phẩy) được chuyển bằng `--gop-theo-cau`: chỉ gộp các
   dòng nối nhau ở dấu phẩy, giữ nguyên nội dung và ghi chú.
5. Dòng có số chữ Hán khác số âm tiết: dóng chữ–âm tiết để tìm ô □ OCR sinh thừa (bỏ, ghi `ghi_chu`), chữ lặp
   (禮隆登秩秩 → 禮隆登秩) và chỗ OCR sót chữ (chèn □). Chữ thật chỉ bị bỏ khi là chữ lặp liền kề.

**Bước 7 – Hiệu đính:** `workspace/<MA_SACH>/review.tsv` liệt kê dòng có cờ (`LECH_SO_CHU`, `KHOP_AM_DUOI_95`,
`GIAN_THE`, `THIEU_DICH`…). Người hiệu đính đối chiếu ảnh, sửa trên XLSX rồi chạy `dong_hang.py --sync xlsx`.

### 3.3. Nhánh B – Minh Mệnh chính yếu (R1204, R1205, R1206)

Sách không có phiên âm. Bản Hán ở phần riêng, không chấm câu. Bản dịch có lớp text OCR sẵn trong PDF, kèm mốc mặt tờ
`[tờ 12-a]` trỏ về bản Hán.

**Bước 1 – Đọc OCR Hán** (`minh_menh/han_ocr.py`): mỗi trang PDF là một mặt tờ. Từ dòng 明命政要卷之… xác định quyển và
số tờ (1a, 1b…). Chữ lề (tên sách, số quyển, số tờ, kể cả các dạng OCR đọc sai) bị lọc. Các cột được gom thành đoạn:
cột ngắn hơn cột đầy là hết đoạn. Dòng bị lọc ghi ở `workspace/<MA_SACH>/han_bi_loai.tsv`.

**Bước 2 – Bản dịch** (`minh_menh/viet_text.py`): tách câu bản dịch đã chia văn bản (`03_text_sach/dich_nghia.txt`,
309 văn bản cho R1204). Vị trí từng mốc tờ được tìm lại bằng cách so chuỗi 4 từ sau mốc. Mốc OCR sai bị bỏ nếu không
tăng dần hợp lý. Dòng niên hiệu (*NĂM MINH-MỆNH THỨ SÁU (1825)*) được nhận riêng để ghép với 明命六年.

**Bước 3 – Dóng hàng** (`minh_menh/align.py`):
1. Dóng thô theo quyển: quy hoạch động chọn cặp (a đoạn Hán : b câu dịch). Chi phí gồm lệch độ dài, ràng buộc cùng
   mặt tờ (neo chính) và thưởng cặp âm Hán-Việt chung (乾元 ↔ Càn-nguyên, 兵部 ↔ Bộ Binh).
2. Dóng toàn cục cấp chữ: tìm điểm cắt trong chuỗi chữ Hán cho từng câu dịch. Có thưởng ranh giới tự nhiên (đầu
   đoạn/cột, 也, 矣, 帝曰…) và khớp mép (3 chữ quanh điểm cắt ↔ âm tiết đầu/cuối câu, cụm quen *Vua dụ rằng* ↔
   帝諭…曰). Trọng số được chọn trên 354 điểm cắt có nhãn: cắt đúng trong ±2 chữ tăng từ 82,5% lên 88,7%.
3. Gộp câu mơ hồ: điểm cắt có biên độ dưới ngưỡng `--nguong-gop` (R1204, R1205: 1,25; R1206: 1,75) thì hai câu dịch
   kề nhau được gộp vào một cặp. Gộp vẫn đúng nghĩa, còn cắt sai thì hỏng cả hai cặp.
4. Lọc cặp kém tin cậy (`--loc-tin-cay`): cặp có tỷ lệ âm tiết/chữ lệch xa tỷ lệ của quyển bị chuyển sang
   `workspace/<MA_SACH>/cap_bi_loai.tsv` để sửa tay. Số cặp bị lọc: R1204 783, R1205 486, R1206 1.087.

### 3.4. Nhánh C – Tư trị thông giám (R13128–R13130)

Nguồn là hai file text sạch (`*.han.txt`, `*.viet.txt`), mỗi dòng một đoạn, có dấu câu ở cả hai bên
(`dong_hang_song_ngu.py`, `song_ngu/align.py`).

1. **Tách tiêu đề dính:** dòng tiêu đề năm trong bản dịch chứa cả chữ Hán lẫn Quốc ngữ (`二年Năm Hiếu Kiến thứ 2`),
   còn bản Hán không có dòng tương ứng. Dòng này được tách thành một cặp riêng, có ghi chú.
2. **Dóng đoạn ↔ đoạn:** quy hoạch động với các kiểu 1:1, 1:2, 2:1, 1:3, 3:1, 2:2. Chi phí = |log(âm tiết Việt /
   (tỷ lệ × chữ Hán))| + phạt gộp − log(1 + số mốc). Mốc là bigram âm Hán-Việt trùng với bigram âm tiết bản dịch
   (臧質 ↔ Tang Chất, 己亥 ↔ Kỷ Hợi, 刺史 ↔ thứ sử).
3. **Dóng câu (sentence alignment) trong mỗi nhóm đoạn.** Câu chỉ kết thúc ở `. ? ! ; :` (bên Hán `。？！；：`),
   **không cắt ở dấu phẩy**:
   - Câu Việt cắt sau `. ! ?` khi sau đó là chữ hoa (không cắt số kiểu `1.000`), và sau `; :`. Lời dẫn dài `“…”`
     cũng được cắt theo từng câu.
   - Câu Hán cắt sau `。！？；：`, kể cả bên trong `「…」`; không cắt ở `，`, `、`.
   - Quy hoạch động gom câu Hán liên tiếp cho khớp từng câu dịch. Gộp 2–3 câu dịch vào một cặp bị phạt 2 cho mỗi
     câu thêm, nên chỉ xảy ra khi không tách được.
   - Khi người dịch tách một câu Hán (chỉ có dấu phẩy bên trong) thành hai câu Việt, cặp giữ nguyên câu Hán và ghép
     cả hai câu dịch (kiểu 1–2, cờ `GOP_2_CAU_DICH`). Vd `質於義宣爲內兄，旣至江陵，卽稱名拜義宣。` ↔ "Tang Chất là
     anh họ bên ngoại của Nghĩa Tuyên. Sau khi đến Giang Lăng, ông ta lập tức xưng tên rồi bái kiến Nghĩa Tuyên."

### 3.5. Nguyên tắc chung
- Giữ nguyên bản dịch của sách; chỉ sửa lỗi OCR. Không tự chuyển giản ↔ phồn.
- Chữ không đọc được ghi □ (mỗi chữ một ký hiệu, ở cả `han` và `phien_am`); lý do ghi ở `ghi_chu`.
- Mọi file đặt tên theo `doc_id` để truy vết câu → văn bản → ảnh → OCR thô.
- Script không ghi đè `04_dong_hang` đã có dữ liệu nếu không có `--force`, để tránh mất bản sửa tay.

---

## 4. Thống kê

Số liệu lấy từ `kiem_tra_du_lieu.py` trên file `04_dong_hang` hiện tại (ngày 28/11/2026).

| Chỉ số | R1001 | R1003 | R1204 | R1205 | R1206 | R13128 | R13129 | R13130 | **Tổng** |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Số văn bản (`doc_id`) | 253 | 402 | 303 | 351 | 508 | 122 | 162 | 72 | 2.173 |
| Số dòng Hán (`03_text_sach`) | 257 | 402 | — ¹ | — ¹ | — ¹ | 119 | 157 | 72 | |
| Số dòng Việt (`03_text_sach`) | 257 | 402 | 309 | 463 | 580 | 122 | 162 | 72 | |
| Số chữ Hán trong file dóng hàng | 17.416 | 24.396 | 37.414 | 44.489 | 40.406 | 8.827 | 7.027 | 5.992 | 185.967 |
| Số cặp | 1.305 | 1.959 | 1.226 | 734 | 1.155 | 590 | 522 | 402 | 7.893 |
| Số cặp có □ hoặc [...] | 994 | 1.704 | 0 | 0 | 0 | 0 | 0 | 0 | 2.698 |
| **Số cặp hợp lệ** | **311** | **255** | **1.226** | **734** | **1.155** | **590** | **522** | **402** | **5.195** |
| Dòng khớp số chữ = số âm tiết | 99,8% | 100% | KAD | KAD | KAD | KAD | KAD | KAD | |
| **Độ khớp âm (≥ 95%)** | **98,96%** | **99,52%** | KAD | KAD | KAD | KAD | KAD | KAD | |
| Lỗi định dạng (checker) | 0 | 0 | 0 | 0 | 0 | 1 ² | 0 | 3 ² | 4 |

KAD = không áp dụng: sách không có phiên âm nên không tính độ khớp âm.
¹ Bản Hán Minh Mệnh là OCR theo trang (`02_ocr_tho/han/<MA_SACH>_han_ppocrv6.md`), chưa chia văn bản trong `03_text_sach`.
² Ký tự `……` (R13128.034.6) và `‧` (R13130.031.3, .032.1, .065.2) có trong bản Hán gốc nhưng ngoài tập dấu câu checker
chấp nhận. Cần quyết định bỏ (ghi `ghi_chu`) hay giữ trước khi nộp.

**Phân bố kiểu dóng hàng** (số câu Hán : số câu dịch trong một cặp):

| Sách | 1–1 | 1–n | n–1 | n–n | Tiêu đề tách riêng |
| --- | --- | --- | --- | --- | --- |
| R1204 | 940 | 286 (gộp 2–6 câu dịch) | — | — | |
| R1205 | 528 | 206 | — | — | |
| R1206 | 700 | 455 | — | — | |
| R13128 | 455 | 129 | 2 | 1 | 3 |
| R13129 | 415 | 100 | 0 | 2 | 5 |
| R13130 | 350 | 49 | 2 | 1 | 0 |

Với Tư trị thông giám, câu tính theo dấu `. ? ! ; :`; kiểu 1–n là một câu Hán (chỉ có dấu phẩy bên trong) được người
dịch tách thành n câu.

Với Minh Mệnh, bản Hán không có dấu câu nên "1 câu Hán" là đoạn chữ Hán ứng với các câu dịch đã gộp.
<!-- TODO: R1001/R1003 – thêm phân bố kiểu từ review/tach_menh_de_map nếu cần -->

**So với chỉ tiêu:** nhóm có 5.195 cặp hợp lệ (nguồn scan 3.681 + nguồn text 1.514), **chưa đạt** chỉ tiêu 8.000 cặp
hợp lệ. Nguyên nhân được phân tích ở mục 6.3.

---

## 5. Ví dụ minh họa kết quả

Trích nguyên văn từ các file `04_dong_hang` (cột `doc_id`, `doc_type` lược bớt).

**Sắc phong – Hán / phiên âm / dịch nghĩa (R1001, R1003)**

| sent_id | han | phien_am | dich_nghia | ghi_chu |
| --- | --- | --- | --- | --- |
| R1001.001.7 | 嗣德柒年拾月拾壹日 | Tự Đức thất niên thập nguyệt thập nhất nhật | Ngày 11 tháng 10 năm Tự Đức thứ 7 (1854). | |
| R1001.003.5 | 仍準興安省金洞縣安武社依舊奉事神其相佑保我黎民 | Nhưng chuần Hưng Yên tỉnh, Kim Động huyện, An Vũ xã y cựu phụng sự, thần kì tương hựu bảo ngã lê dân. | Lại chuẩn cho xã An Vũ, huyện Kim Động, tỉnh Hưng Yên thờ thần như cũ, mong thân hãy phủ hộ cho dân của ta | Sửa chữ Hán OCR theo phiên âm (chữ gần giống/cụm từ lặp): 休→依 (y), 本→奉 (phụng), 鉴→黎 (lê). |
| R1003.007.3 | 肆今丕膺耿命綿念神庥可加贈 | Tứ kim phi ưng cảnh mệnh, miên niệm thần hưu khả gia tặng: | Nay trẳm kế nối mệnh lớn, nghĩ tới công lao tốt đep của thân, nên tặng thêm cho thần là: | |
| R1001.002.2 | □□城往靈扶之神 | Bản cảnh Thành hoàng Linh phù chi thần. | Bản cảnh Thành hoàng Linh phù chi thần. | 2 chữ Hán không đọc được (OCR hoặc nguồn khuyết), ghi □. Sửa chữ Hán OCR theo phiên âm (chữ gần giống/cụm từ lặp): 至→靈 (Linh). |

Dòng R1001.002.2 có □ nên không tính vào chỉ tiêu. Dòng R1003.007.3 còn lỗi OCR tiếng Việt (*trẳm*, *đep*, *thân*)
cần sửa khi hiệu đính.

**Minh Mệnh chính yếu – Hán / dịch nghĩa (R1204)**

| sent_id | han | dich_nghia |
| --- | --- | --- |
| R1204.012.2 | 北城臣奏言在城五軍五戟奇兵多缺請各裁省中奇名號 | Quan cai trị Bắc-thành tâu xin, những cơ bình thuộc đội ngũ-quân, ngũ-kích ở thành ấy, phần nhiều thiếu hụt, xin xét bất cơ-binh các tỉnh thay vào. |
| R1204.013.1 | 明命六年 | NĂM MINH-MỆNH THỨ SÁU (1825) |

**Tư trị thông giám – Hán / dịch nghĩa (R13128)**

| sent_id | han | dich_nghia | kiểu |
| --- | --- | --- | --- |
| R13128.006.1 | 丙子，立皇子子業爲太子。 | Ngày Bính Tý, lập hoàng tử Tử Nghiệp làm Thái tử. | 1–1 |
| R13128.007.1 | 初，江州刺史臧質，自謂人才足爲一世英雄； | Trước kia, Giang Châu thứ sử Tang Chất tự cho mình tài năng đủ làm anh hùng một thời. | 1–1, câu Hán kết thúc ở `；` |
| R13128.007.3 | 質於義宣爲內兄，旣至江陵，卽稱名拜義宣。 | Tang Chất là anh họ bên ngoại của Nghĩa Tuyên. Sau khi đến Giang Lăng, ông ta lập tức xưng tên rồi bái kiến Nghĩa Tuyên. | 1–2, không cắt ở `，` |
| R13128.007.5 | 質曰： | Tang Chất nói: | 1–1, câu kết thúc ở `：` |
| R13128.007.6 | 「事中宜然。」 | “Trong tình thế này, làm như vậy là thích hợp.” | 1–1 |
| R13128.009.9 | 夫不可留者年也，不可失者時也。 | Điều không thể giữ lại là năm tháng, điều không thể để mất là thời cơ. | 1–1, câu giữa lời dẫn |
| R13128.045.1 | 二年 | Năm Hiếu Kiến thứ 2 | tiêu đề |

---

## 6. Đánh giá và thảo luận

### 6.1. Phương pháp đánh giá
1. **Kiểm tra định dạng và độ khớp âm** bằng `kiem_tra_du_lieu.py` (HD mục 8). Script kiểm tra 7 cột, `sent_id`,
   NFC/LF, sheet `DONG_HANG`, ký tự hợp lệ trong `han`, và với sách có phiên âm thì tính
   *Độ khớp âm = số chữ Hán có âm khớp âm tiết / tổng số chữ Hán* (tra `QuocNgu_SinoNom_TongHop3.xlsx`, bỏ ô □).
   Các script dóng hàng tự gọi checker sau mỗi lần chạy.
2. **Tỷ lệ lỗi** (HD mục 6–8): *Tỷ lệ lỗi = số cặp lỗi / số cặp được kiểm tra hợp lệ*. Mỗi sách lấy ngẫu nhiên
   50 cặp hợp lệ (seed 2026), lưu ở `workspace/danh_gia/mau_<MA_SACH>.tsv`. Người chấm đánh giá từng cặp theo 8 tiêu
   chí của HD mục 6 và ghi loại lỗi OMISSION / ADDITION / MISSING.
3. **Cờ cảnh báo tự động** để khoanh vùng rà soát: `review.tsv` (sắc phong), `review_minh_menh.tsv`,
   `review_song_ngu.tsv`. Ví dụ: `KHONG_MOC` (cặp dài không có mốc âm chung), `LECH_DO_DAI`, `RANH_GIOI_SAT_NGUONG`.

### 6.2. Kết quả đạt được

**Định dạng:** R1001, R1003, R1204–R1206, R13129 không lỗi. R13128 và R13130 còn 4 lỗi ký tự (mục 4, chú thích ²).

**Độ khớp âm:** R1001 đạt **98,96%** (17.259/17.441 chữ), R1003 đạt **99,52%** (24.342/24.459), cả hai trên ngưỡng 95%.
R1001 còn 2 dòng lệch số chữ/âm tiết (R1001.012.5, R1001.013.4): phiên âm của sách thiếu dòng ngày tháng hoặc câu
tương ứng với phần chữ Hán. 43 dòng lệch khác đã sửa (bỏ ô □ OCR sinh thừa, bỏ chữ lặp 秩, chèn □ chỗ OCR sót chữ,
tách phiên âm dính chữ *trậtứng*).

**Tỷ lệ lỗi trên mẫu chấm tay:**

<!-- TODO: chấm 50 cặp/sách trong workspace/danh_gia/mau_<MA_SACH>.tsv rồi điền -->

| Sách | Số cặp kiểm tra | OMISSION | ADDITION | MISSING | Số cặp lỗi | Tỷ lệ lỗi (≤ 30%, mục tiêu ≤ 20%) |
| --- | --- | --- | --- | --- | --- | --- |
| R1001 | 50 | | | | | |
| R1003 | 50 | | | | | |
| R1204 | 50 | | | | | |
| R1205 | 50 | | | | | |
| R1206 | 50 | | | | | |
| R13128 | 50 | | | | | |
| R13129 | 50 | | | | | |
| R13130 | 50 | | | | | |

**Số liệu đánh giá sơ bộ đã có** (chưa phải kết quả chấm tay):
- Minh Mệnh: lỗi ranh giới ước lượng ~23% (ngưỡng gộp 1,25) và ~10% (ngưỡng 1,75). Ước lượng này dựa trên nhãn ranh
  giới do LLM gán cho 140 khối mẫu (`docs/danh_gia_minh_menh/`), chưa tính tác động của bước lọc `--loc-tin-cay`.
  Trên các nhãn đó, tỷ lệ cắt đúng trong ±2 chữ là 88,7%.
- Tư trị thông giám: chưa có tỷ lệ lỗi đo được (mẫu chưa chấm). 320/1.514 cặp có cờ (R13128 147/590, R13129
  109/522, R13130 64/402). Phần lớn là `GOP_n_CAU_DICH` (282 cặp: một câu Hán ghép 2–3 câu dịch vì không cắt ở dấu
  phẩy) và `KHONG_MOC` (68 cặp, câu dài không có tên riêng làm mốc). Cờ là dấu hiệu cần rà, không phải lỗi.

### 6.3. Vấn đề gặp phải và nguyên nhân

**1. Sắc phong: tỷ lệ cặp hợp lệ thấp (311/1.305 ở R1001; 255/1.959 ở R1003).**
- *Nguyên nhân chính là OCR chữ Hán, không phải bước dóng hàng.* Phần lớn □ đã có sẵn trong `03_text_sach/han.txt`
  trước khi dóng: nhiều trang OCR Hán thất bại cả trang, ra 9.091 □ ở R1001 và 17.725 □ ở R1003. Thêm 1.071 và 5.000
  □ do OCR sót chữ.
- Ấn triện đỏ đè chữ, hoa văn viền và chữ viết tay khiến PP-OCRv6 nhận sai hoặc bỏ cột.
- Nhóm đã thử thêm phương pháp S1 ∩ S2 (chữ gần giống hình dạng ∩ chữ có âm tương ứng) để thay □. Kết quả: số cặp hợp
  lệ không tăng. Với gần như mọi vị trí □, tập S1 ∩ S2 rỗng, còn mở rộng sang từ điển khác chỉ thêm 18 ứng viên và đa
  số sai (加→咖, 寶→贗).
- Theo quy định, chữ không có bằng chứng phải ghi □ và không được đoán, nên các dòng này không tính vào chỉ tiêu.
- Câu chỉ cắt ở `; : . ! ?` (không cắt ở dấu phẩy) nên mỗi cặp dài hơn bản cắt theo mệnh đề trước đây: một □ loại
  cả câu. Số cặp hợp lệ vì thế giảm từ 572 xuống 311 (R1001) và từ 574 xuống 255 (R1003).

**2. Sắc phong: lỗi OCR tiếng Việt còn sót** (*trẳm*, *thân* thay *thần*, *đằng* thay *đẳng*). Phiên âm được sửa tự
động theo chữ Hán, nhưng dịch nghĩa không có đối chiếu nên phải sửa tay.

**3. Minh Mệnh: bản Hán không có dấu câu và không có phiên âm.**
- Không chiếu được ranh giới câu bằng cách đếm âm tiết như sắc phong. Điểm cắt phải suy từ độ dài, mốc tờ và vài cặp
  âm chung.
- Có những chỗ cắt lệch vài chữ, vd R1204.013.2 bắt đầu bằng 平之世…, phần đầu câu nằm ở cặp trước.
- Mốc tờ OCR trong bản dịch hay sai (`6.8`, `1ì-a`, `SLa`) nên phải lọc mốc không tăng dần.
- Để giữ tỷ lệ lỗi thấp, nhóm chọn gộp câu ở chỗ mơ hồ và lọc 2.356 cặp kém tin cậy sang `cap_bi_loai.tsv`. Đánh đổi
  là giảm số cặp và tăng tỷ lệ cặp 1–n.

**4. Minh Mệnh: lỗi OCR trong lớp text bản dịch** (*Bộ-biỉnh*, *Tbanh-bóa*, *khỏng*). Phần này chưa sửa hết, cần
hiệu đính.

**5. Tư trị thông giám:**
- Dòng tiêu đề năm bị dính Hán + Việt; đã xử lý bằng cách tách riêng.
- Người dịch hay tách một câu Hán dài thành hai câu Việt. Bản đầu ghép 1 câu Hán ↔ 2 câu Việt (≈ 15% số cặp) và giữ
  trọn lời dẫn dài (cặp dài nhất 305 chữ Hán). Đã chuyển sang dóng theo câu, câu kết thúc ở `. ? ! ; :` ở cả hai
  bên và không cắt ở dấu phẩy: số cặp nguồn text tăng từ 1.006 lên 1.514, cặp dài nhất còn 64 chữ Hán. Câu Hán bị
  người dịch tách đôi vẫn ghép 1–n (278 cặp).
- Ký tự `……`, `‧` của bản gốc không qua checker.

**6. Tổ chức:** mỗi nhánh sách cần một thuật toán riêng do khác dạng nguồn. Phần lớn thời gian dồn vào OCR và dóng
hàng tự động, nên khâu hiệu đính tay và chấm mẫu chưa làm đủ.

---

## 7. Kết luận

### 7.1. Đã hoàn thành
- Pipeline tự động từ PDF/text đến file bàn giao cho cả ba dạng nguồn, chạy lại được bằng một lệnh mỗi sách
  (`USER_GUIDE.md`), có test (`tests/`).
- 8 sách, 2.173 văn bản, **7.893 cặp**, trong đó **5.195 cặp hợp lệ**. File đúng định dạng 7 cột TSV + XLSX.
- Độ khớp âm đạt yêu cầu: R1001 98,96%, R1003 99,52%.
- Cơ chế sửa OCR có bằng chứng và ghi chú truy vết. Sinh danh sách cờ cảnh báo để hiệu đính có trọng tâm.

### 7.2. Hạn chế
- **Số cặp hợp lệ chưa đạt chỉ tiêu 8.000.** Điểm nghẽn là OCR chữ Hán của sắc phong, không phải thuật toán dóng
  hàng: 2.698 cặp chứa □ vì OCR thất bại cả trang hoặc sót chữ dưới ấn triện, hoa văn.
- **Nhóm đã thử nhiều cách để giảm □, nhưng tỷ lệ cặp hợp lệ không tăng:**
  - Công cụ OCR **Kim Hán Nôm** (kimhannom.fit.hcmus.edu.vn) cho CER thấp nhất trên mẫu 6 trang (12,1%, so với 16,3%
    của PaddleOCR-VL và 21,1% của PP-OCRv6). Tuy vậy, khi áp vào dữ liệu, tỷ lệ cặp hợp lệ không tăng; công cụ còn bị
    giới hạn số lượt gọi nên không chạy được cho cả sách.
  - **PaddleOCR-VL** chậm, ước tính 10–17 giờ mỗi tập.
  - Phương pháp sửa chữ **S1 ∩ S2** (chữ gần giống hình dạng ∩ chữ có âm tương ứng) không tìm được ứng viên ở hầu hết
    vị trí □.

  Các thử nghiệm này cho thấy chỉ thay mô hình OCR là chưa đủ: chữ bị ấn triện đè hoặc mờ hẳn thì mô hình nào cũng
  không đọc được.
- **Thứ tự đọc chú thích song hành (Minh Mệnh):** PP-OCRv6 nhận đúng phần lớn chữ (lỗi theo túi ký tự 11,8%) nhưng xếp
  sai thứ tự hai hàng chữ nhỏ, làm điểm cắt câu khi dóng hàng lệch theo.
- **Bản Hán không có dấu câu và phiên âm (Minh Mệnh):** ranh giới câu phải suy từ độ dài, mốc tờ và mốc âm Hán-Việt.
  Để giữ chất lượng, nhóm gộp câu ở chỗ mơ hồ và lọc 2.356 cặp kém tin cậy, đánh đổi số lượng lấy độ đúng.
- **Lỗi OCR tiếng Việt** trong dịch nghĩa sắc phong và Minh Mệnh: dịch nghĩa không có văn bản thứ hai để đối chiếu
  tự động như phiên âm.

### 7.3. Đề xuất cải tiến công nghệ

**a) OCR chữ Hán, hướng tăng cặp hợp lệ nhiều nhất**
1. **Tách ấn triện theo màu trước khi OCR:** ấn triện sắc phong màu đỏ, chữ màu đen. Chuyển ảnh sang không gian HSV,
   tạo mặt nạ vùng đỏ rồi làm nhạt vùng đó (hoặc chỉ giữ kênh màu tương phản tốt nhất với mực đen). Bước này xử lý
   đúng nguyên nhân mà thay mô hình OCR không giải quyết được.
2. **Dùng phiên âm để ràng buộc giải mã OCR:** sắc phong có phiên âm, nên ở mỗi vị trí đã biết âm tiết. Thay vì chỉ
   lấy chữ có xác suất cao nhất, lấy top-k ứng viên của bộ nhận dạng rồi chọn ứng viên có âm đúng. Cách này khác
   S1 ∩ S2 ở chỗ dùng chính xác suất của mô hình trên ảnh, không dựa vào từ điển hình dạng.
3. **Tinh chỉnh (fine-tune) PP-OCRv6 trên dữ liệu của chính sách:** hơn 40.000 chữ sắc phong đã khớp âm với phiên âm
   có thể làm nhãn huấn luyện tự động cho bộ nhận dạng. Sau đó OCR lại các trang lỗi, lặp lại vài vòng
   (self-training).
4. **Kết hợp nhiều mô hình có chọn lọc:** chạy PP-OCRv6 cho cả sách, chỉ gửi các cột có điểm tin cậy thấp sang
   PaddleOCR-VL hoặc Kim Hán Nôm rồi bầu chọn theo từng chữ. Cách này giữ độ chính xác của mô hình mạnh mà không tốn
   10–17 giờ mỗi tập hay vượt giới hạn lượt gọi.
5. **Phân tích bố cục chú thích song hành:** phát hiện cột chữ nhỏ (chiều rộng ký tự khoảng một nửa cột thường), tách
   thành hai cột con và đọc phải → trái trước khi ghép dòng. Theo mẫu 6 trang, bước này có thể đưa CER của PP-OCRv6
   từ 21,1% về gần mức lỗi theo túi 11,8%.

**b) Dóng hàng**
1. **Kết hợp embedding câu đa ngữ** (LaBSE, Bertalign, SentAlign) với mốc âm Hán-Việt hiện có. Điểm tương đồng ngữ
   nghĩa giúp những câu không có tên riêng (cờ `KHONG_MOC`), còn mốc âm giữ chính xác ở tên người, địa danh, niên
   hiệu.
2. **Mô hình chấm điểm cặp tự học:** dùng các cặp đã dóng chắc chắn (1–1, nhiều mốc) để huấn luyện mô hình phân loại
   cặp đúng/sai, rồi dùng nó chấm lại 2.356 cặp Minh Mệnh đang bị lọc và các điểm cắt mơ hồ.
3. **Học thứ tự đọc từ mốc tờ:** dùng mốc `[tờ 12-a]` của bản dịch làm tín hiệu giám sát để hiệu chỉnh tự động thứ tự
   cột OCR trong từng mặt tờ.

**c) Hiệu đính và kiểm soát chất lượng**
1. **Giao diện hiệu đính có ảnh:** mỗi dòng hiển thị kèm vùng ảnh gốc đã cắt theo box OCR. Dòng được ưu tiên theo cờ
   cảnh báo và điểm tin cậy, để thời gian sửa tay dồn vào chỗ có khả năng sai cao nhất.
2. **Sửa lỗi OCR tiếng Việt có kiểm soát:** chỉ sửa ở mức ký tự/dấu thanh. Mỗi sửa đổi phải biến một âm tiết không
   hợp lệ thành âm tiết hợp lệ trong từ điển tiếng Việt, và được ghi vào `ghi_chu`. Không viết lại câu, đúng quy định
   giữ nguyên bản dịch của sách.
3. **Kiểm tra tự động trong CI:** chạy `kiem_tra_du_lieu.py` và lấy mẫu chấm lỗi định kỳ mỗi khi file `04_dong_hang`
   thay đổi.

---

## Tài liệu tham khảo

1. Hướng dẫn thực hiện đồ án xây dựng dữ liệu song song Hán Nôm và Quốc ngữ.
2. Hướng dẫn thực hiện đồ án dóng hàng Hán – Việt văn bản hành chính.
3. PaddleOCR / PP-OCR – https://github.com/PaddlePaddle/PaddleOCR
4. RapidOCR – https://github.com/RapidAI/RapidOCR
5. VietOCR – https://github.com/pbcquoc/vietocr
6. W. A. Gale, K. W. Church. *A Program for Aligning Sentences in Bilingual Corpora*. Computational Linguistics, 19(1), 1993.
7. PPOCRLabel – https://github.com/PFCCLab/PPOCRLabel

---

## Phụ lục – Ảnh chụp file XLSX

<!-- TODO: chụp màn hình mỗi file mở bằng Excel (sheet DONG_HANG), thấy rõ chữ Hán và tiếng Việt không lỗi font -->

### A. R1001_parallel.xlsx
*Hình A. `R1001/04_dong_hang/R1001_parallel.xlsx`, sheet `DONG_HANG`, mở bằng Excel.*

### B. R1003_parallel.xlsx
*Hình B.*

### C. R1204_parallel.xlsx (tương tự R1205, R1206)
*Hình C.*

### D. R13128_parallel.xlsx (tương tự R13129, R13130)
*Hình D.*

### E. Trang Hán và trang Quốc ngữ mở bằng PPOCRLabel
*Hình E. `R1001/02_ocr_tho/han/R1001.00x_1.jpg` và `viet/R1001.00x_1.jpg`: box theo cột phải → trái / dòng trên → dưới.*
