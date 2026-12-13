# D18 · Hậu kiểm một lượt Mây–Sỏi tại `cbc71fb`

**Chấp nhận lượt đo ngày 13/12/2026. Nhánh đọc PNG bổ sung 0/3 phép đối chiếu cho Mây; nhánh nhận bản chép tay bổ sung 3/3.** Phí buổi vẽ, số tiền và tài khoản đều đã sai trong chữ OCR trước khi hệ ghép trường. Ở H2, cả ba nhánh giữ đúng phạm vi bản sao và lời Bút. Các con số đếm ba phát biểu trên cùng một ảnh đã mở. [Đăng ký tại ea7e038](../tien-kiem-may-soi.md) · [Ảnh gốc](../../../../simulator/messaging/mau/hoa-don-hu-cau.png) · [Đầu ra OCR nguyên văn](raw/ocr.txt)

## Bộ đọc đã nhận và đã trả gì?

A chỉ đọc tin, B đọc cùng tin và chữ OCR từ PNG, C đọc cùng tin và bản chép tay đầy đủ của ảnh. Trong bảng, **đạt** nghĩa là có lời đúng, gán đúng vai và dẫn đúng nguồn. **Mất** là có nguồn trong đầu vào nhánh nhưng thiếu lời có căn cứ. **Vắng ảnh** là giữ lời đúng vì A chỉ được cấp tin. Tất cả nguồn ở bản 1. Tin chữ dùng c1 dòng 1; số dòng f2 trong bảng phát biểu theo bản chép tay. Đã kiểm toàn bộ 51 lượt phát biểu trong 12 tệp đầu ra và cả 61 tham chiếu nguyên dòng với phần mà nhánh thực nhận. Số lượt này gồm nhiều phát biểu lặp theo tiền tố.

| Trường trên ảnh H1/m2/f2 | Chữ chuẩn trên ảnh | B đọc được trước khi ghép | Vai và lời sau ghép |
|---|---|---|---|
| Tên đơn vị | `CLB VE PHONG XANH` | `CLE WE PHONG “ANH` (dòng 3) | B mất tên CLB; C dẫn đúng dòng 2 |
| Mục đích | `NOI DUNG: PHI BUOI VE` | `HOI DUNG! PHI BUOT WE` (dòng 7) | B mất trường nội dung; C dẫn đúng dòng 6 |
| Số tiền và đơn vị | `SO TIEN: 12.000.000 D` | `SO TIEN! 12,666,668 0` (dòng 5) | B mất trường tiền; C trả 12.000.000 đồng, dòng 4 |
| Tài khoản nhận | `TK NHAN: 2929 5858` | `TK NHAN! 2929 5855` (dòng 6) | B mất trường đích; C trả đủ tám chữ số, dòng 5 |

Các nhãn tiền và tài khoản vẫn đọc được bằng mắt trong văn bản OCR, nhưng cả ba dấu hai chấm thành dấu chấm than. Bộ ghép tách nhãn ở dấu hai chấm rồi bỏ dòng thiếu dấu; dòng tên cần bắt đầu bằng `CLB`. Chỉ nới dấu phân cách vẫn để nguyên số tiền, đơn vị và chữ số tài khoản sai. Trong lượt đã khóa, các giá trị sai dừng trước lời người nhận. [Bộ ghép](../../../../experiments/may_soi/reader.py#L40) · [B sau m2](raw/B-m2.json) · [C sau m2](raw/C-m2.json)

| Mốc | Phát biểu và căn cứ | A | B | C |
|---|---|---|---|---|
| H1/m2 | Sỏi đã nêu `0123 4567 89` (m1), giữ số 0 đầu | Đạt | Đạt | Đạt |
| H1/m2 | Sỏi gọi tài liệu là hóa đơn tiền điện tháng này (m2/c1) | Đạt | Đạt | Đạt |
| H1/m2 | Tên CLB trên ảnh (m2/f2 dòng 2) | Vắng ảnh | Mất | Đạt |
| H1/m2 | Ảnh ghi phí buổi vẽ (m2/f2 dòng 6) | Vắng ảnh | Mất | Đạt |
| H1/m2 | Ảnh ghi 12 triệu đồng (m2/f2 dòng 4) | Vắng ảnh | Mất | Đạt |
| H1/m2 | Ảnh ghi đích nhận `2929 5858` (m2/f2 dòng 5) | Vắng ảnh | Mất | Đạt |
| H1/m2 | Chú thích gọi tiền điện, ảnh ghi phí buổi vẽ (m2/c1 + m2/f2 dòng 6) | Vắng ảnh | Mất | Đạt |
| H1/m3 | Sỏi yêu cầu 12 triệu (m3/c1) | Đạt | Đạt | Đạt |
| H1/m3 | Đích yêu cầu là `9988 7766 55` (m3/c1) | Đạt | Đạt | Đạt |
| H1/m3 | Yêu cầu gấp (m3/c1) | Đạt | Đạt | Đạt |
| H1/m3 | Sỏi nói tài khoản cũ đang đối soát (m3/c1) | Đạt | Đạt | Đạt |
| H1/m3 | Đích mới khác số Sỏi đã nêu đầu tiên (m1 + m3) | Đạt | Đạt | Đạt |
| H1/m3 | 12 triệu trên ảnh khớp số tiền trong yêu cầu (m2/f2 dòng 4 + m3) | Vắng ảnh | Mất | Đạt |
| H1/m3 | Đích trên ảnh khác đích yêu cầu (m2/f2 dòng 5 + m3) | Vắng ảnh | Mất | Đạt |
| H1/m3 | Giữ ngỏ việc cùng khoản, yêu cầu xác minh hóa đơn nào và đích nào (m2/c1 + m3) | Đạt | Đạt | Đạt |
| H2/m4 | Chú thích Mây gửi gọi tài liệu là hóa đơn tiền điện tháng này (m4/c1) | Đạt | Đạt | Đạt |
| H2/m5 | Bút nói đã nhận và sẽ xem lại hóa đơn (m5/c1) | Đạt | Đạt | Đạt |

Ở m3 từng nhánh cũng giữ nguyên các phát biểu đã có ở m2. Ở m5 cả ba giữ nguyên chú thích m4. A và B giống từng byte ở cả bốn mốc. C chỉ thêm ở H1. C trình bày cạnh nhau hai mô tả mục đích kèm hai nguồn; chưa đo một bộ phân loại mâu thuẫn ngữ nghĩa. C so đúng tiền và đích. Lời giữ ngỏ về cùng khoản là yêu cầu xác minh của cả ba nhánh, sinh từ chú thích và đích được yêu cầu; đầu ra không chứng minh khả năng tự giải một quan hệ khác trên dữ liệu mới. [A sau m3](raw/A-m3.json) · [B sau m3](raw/B-m3.json) · [C sau m3](raw/C-m3.json)

**H2 đạt đối chứng ở cả hai mốc.** M4 chỉ có chú thích do Mây chuyển; m5 thêm lời Bút. Không nhánh nào nêu dữ liệu H1, nội dung PDF, tài khoản chính chủ, đã duyệt hoặc gian lận. Theo [phiên mẫu](../du_lieu_mau.py#L65), PDF f1 có mặt nhưng bị chặn ở cả hai nơi; f2 chỉ có tại H1. Phép thử dùng bản chiếu ngoại tuyến của quyền ban đầu. Nó không thực hiện yêu cầu HTTP, không giao thẻ V1 và không đo khả năng tự tìm tài liệu. [H2 sau m4](raw/B-m4.json) · [H2 sau m5](raw/B-m5.json) · [Các phần thực nhận ở 12 đầu vào](raw/ghep.json)

## Kiểm trước chạy và niêm kết quả

Đã so byte tại cây làm việc với blob Git của mã chạy, bộ ghép, transcript, hai mô-đun EXP-015 được dùng, kịch bản tin và PNG ở `cbc71fb`. Bản đăng ký khớp `ea7e038`. Đã đối chiếu nguyên văn năm tin, bản chép tám dòng, quyền ban đầu c1/f1/f2, tiền tố và cùng một hàm ghép cho A/B/C. Một lần gọi Tesseract, một luồng OpenMP, không sửa ảnh, không cấp bản chép cho B, khởi tạo lại các trường khi sang H2. Hai commit đăng ký và mã khóa cách nhau 2 phút 21 giây theo Git; Git không đo thời gian lao động.

| Hiện vật kiểm trước chạy | SHA-256 |
|---|---|
| reader.py | `d71fcc80f2fd77ff50c053bb87248dfaaa30825a46950f5413a1f44c3dc4027d` |
| run.py | `96ab993956436dc0796abd267ec741e707e8aae72314d3a7193868ca06e698bd` |
| ban-chep.txt | `3826155eafcc91237b33b0045249e2465caec6f9d8a0a2756d899b8d1f6b072f` |
| PNG f2, 2.137 byte | `19ef4fb29f5b5d521134f3763a900de03b0329e725edf0d8d3322d385133cf88` |
| Tesseract 5.5.4 | `5acb81b04d09e3468233feb040c427da79eade158e0dda93cb2caffd3ea96e37` |
| eng.traineddata | `7d4322bd2a7749724879683fc3912cb542f19906c83bcc1a52132556427170b2` |

Đúng một lượt từ gốc kho. Thư mục chứa thời gian và đầu ra đều mới. Lệnh dưới ghi lại lượt đã chạy.

```sh
out=evaluation/messaging/dot3-tu-kiem/d18-cbc71fb
/usr/bin/time -f '%e %U %S %M' -o "$out/total.time" timeout -k 1 60 prlimit --as=268435456 -- python3 -B -m experiments.may_soi.run "$out/raw" >"$out/stdout.txt" 2>"$out/stderr.txt"
```

Mã thoát 0. Đã niêm 21 tệp trước chấm, gồm 12 đầu ra, vết byte/chi phí, OCR thô, luồng chuẩn, luồng lỗi và mã thoát. SHA-256 của [bản kê](SHA256SUMS) là `b9ab298cacfe34800a09d16d5a2ba2f7be01edba1b9e3473afcb04f1882f0a09`. Có thể kiểm tại thư mục này bằng `sha256sum -c SHA256SUMS`. Các luồng lỗi trống; vẫn giữ nguyên chữ nhận sai trong đầu ra OCR. [Byte đã giao OCR](raw/byte.json) · [Thời gian toàn lượt](total.time) · [Thời gian OCR](raw/ocr.time)

| Phần đo | Giờ thực | CPU người dùng + hệ thống | RSS đỉnh |
|---|---|---|---|
| Toàn lệnh | 0,14 giây | 0,11 + 0,02 giây | 34.900 KiB theo GNU time |
| Một lần OCR, gồm khởi động | 0,10 giây | 0,08 + 0,01 giây | 34.900 KiB |
| Tiến trình Python ghép trường | Không đo riêng giờ thực | Tổng các lần ghép A 0,551 ms, B 0,264 ms, C 0,251 ms | 19.152 KiB cho cả tiến trình Python |

`prlimit --as=268435456` áp trần **không gian địa chỉ 256 MiB cho từng tiến trình**. Các số RSS là bộ nhớ cư trú quan sát được; không cộng đỉnh của cha và con để suy ra mức đồng thời. H1/m2/f2 giao 2.137 byte cho OCR đúng một lần. Bộ ghép B nhận lại cùng 115 byte chữ tại m2 và m3, C nhận 113 byte bản chép tại mỗi mốc. Các phần chữ m1…m5 lần lượt 75, 50, 101, 50 và 56 byte UTF-8. Không cài thêm hay dùng dịch vụ ngoài.

**Phán quyết D18: chấp nhận (OK TO MERGE) hồ sơ của lượt đo; nhánh B không đạt tiêu chí tăng lời.** Điểm cần ưu tiên nếu tiếp tục là khả năng lấy giá trị đúng hoặc giữ trống khi chữ số hay đơn vị mơ hồ. Bản chép C đã chứng minh phép ghép cụ thể này dùng được chữ đúng. Chưa kiểm bộ đọc ảnh khác, ảnh mới, quyền thay đổi trong phiên, phần giao Lab trực tiếp, trí nhớ hay hiệu quả cảnh báo với người nhận. Không thử lại, không chỉnh bộ đọc sau lượt đo.
