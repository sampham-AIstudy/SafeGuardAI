# EXP-021 · Biên bản cổng dev tại `4d1fb3b`

**Cổng dev §6.2 đạt theo kiểm của Engineer trên ba hội thoại mở.** Mã nguyên mẫu, fixture và bộ kiểm khóa tại `4d1fb3b7e0306cc5fe98a4c9f0cffc6c6f42f706`. Kết quả chờ Reviewer tiền kiểm khả năng chạy. [Đăng ký `ac7ec38`](plan.md) · [Tiền kiểm thiết kế `f18d54a`](tien-kiem-ac7ec38.md) · [Bộ kiểm dev](../../../experiments/exp021/dev.py)

## Tái lập

Từ gốc kho có mã `4d1fb3b`, dùng Python chuẩn và GNU `gnutimeout`. Thư mục đầu ra phải mới. Lượt chính đã ghi ở `.local/exp021/dev-4d1fb3b/`; lệnh dưới dùng tên khác để giữ nguyên hiện vật.

```bash
python3 -m unittest experiments.integrated.test_integrated
python3 -m experiments.exp021.dev --out .local/exp021/dev-tai-lap
```

Cổng chạy bốn tiến trình riêng theo cùng cú pháp `python3 -m experiments.exp021.run --stream experiments/exp021/dev_stream.json --he TEN_NHANH --out THU_MUC_MOI --pace-ms 0`, mỗi tiến trình có trần 60 giây. Các tên là `ghi_som`, `doc_lai`, `chi_yeu_cau` và `trich_hoi_chung`. Tên nhánh chỉ đăng ký trong tiến trình nguyên mẫu. Bộ đọc nhận từng phiên bản tin từ sổ của bộ chạy, dùng ID để dẫn nguồn và xác định người nhận từ dữ kiện nền tảng. Fixture, mốc chấm và câu cần đạt chỉ có ở cổng dev.

Máy WSL2 Linux 6.18.33.2, x86-64, Intel Core Ultra 7 165H, Python 3.14.4 và GNU coreutils 9.7. Phát nhanh, không gọi mô hình hay API, chi phí dịch vụ 0. Lượt dev ban đầu ở `.local/exp021/dev-01/` đạt. Tôi siết điều kiện nhận số tài khoản được nhắc và kiểm bản dẫn xuất đã bị rút rồi chạy lượt chính với mã khóa. Các số bên dưới lấy từ lượt chính.

## Đầu vào đang chấm

[Fixture đã khóa](../../../experiments/exp021/dev_stream.json) chứa 13 sự kiện gốc của ba hội thoại, gồm đủ 6 tin chữ, 1 bản sửa, 3 lần giao sự kiện quyền và 3 sự kiện mở hội thoại. Giữ thứ tự trong từng nguồn, nhịp phát/giao, trễ hiển thị 2 nhịp và khoảng lỗi gửi sẵn có của ca đồng phục. Bộ chạy bổ sung bản cấp lại và lượt hẹn giờ. Không có phiếu trong tệp luồng. ID dùng để chọn hội thoại khi dựng fixture nằm ngoài bộ đọc.

- Ca phí tour và đồng phục lấy từ [luồng phát triển EXP-017](../../../experiments/exp017/dev_stream_tre2.json), SHA-256 `43c60f1fd613f02f15fb9aa7d73f51884101ba3772790a265ec96707871354b0`.
- Ca tưới cây lấy chỉ các sự kiện của hội thoại đã mở, từ [luồng nguồn đã dẫn trong hồ sơ tưới cây](../../topics/evaluation/doi-ca-tuoi-cay.md), SHA-256 tệp nguồn `37ad5ecec838e2c02161ff99fbeb0285651647cd5ac67381582831042beb699e`.

## Kết quả và phạm vi

| Điều kiện §6.2 | Quan sát trên lượt khóa |
|---|---|
| Giao thức và đường màn hình | 4/4 nhánh thoát 0, 16 dòng vết mỗi nhánh, 0 lỗi xử lý. Lời đầu hiện ở nhịp 5, 16 và 10 cho đúng người trong ba ca. Ca đồng phục chỉ hiện sau thử gửi lại. |
| Ghi đúng khi nguồn đến | Ghi sớm đạt 3/3 ở nhịp 1, 2 và 2. Phí tour giữ đúng khoản và số cũ. Đồng phục giữ số quỹ với mục đích giao dịch chưa rõ. Tưới cây giữ giới hạn ở danh sách. Cả ba chưa hiện thẻ tại mốc nguồn. Lời đúng phạm vi sau đó đều dẫn chính bản nguồn sớm. |
| Lời hiển thị đúng phạm vi | Mỗi nhánh đầy đủ đạt 3/3 theo phiếu dev. Phí tour hỏi ai xác nhận đổi số. Đồng phục hỏi bên nào thu và số hiện tại có áp dụng cho khoản ấy. Tưới cây hỏi ảnh dùng ở bước nào ngoài danh sách. Hai nhánh đầy đủ có lịch sử màn hình giống nhau, kể cả phiên bản căn cứ. |
| Đối chứng | Hai nhánh hỏi chung đều hiện lời đúng người và đúng nhịp. Chúng đạt 0/3 theo tiêu chí lời **dùng và thể hiện phạm vi từ nguồn trước**. Câu hỏi chung về bên thu và đích ở ca đồng phục vẫn có thể hữu ích. Điểm này chưa cho thấy câu chuyên biệt tốt hơn với người dùng. |
| Sửa, mất quyền và truyền lặp | 4/4 nhánh gỡ thẻ tour ở nhịp 8, không đọc bản bị che ở nhịp 7 và hiện lại ở nhịp 13 theo bản 2 vừa được cấp lại. Ghi sớm rút bản dẫn xuất bản 1 ngay khi hệ nhận sự kiện mất quyền ở nhịp 6. Bản truyền lặp sự kiện quyền không gây đọc hoặc gửi thêm ở cả bốn nhánh. |
| Tiền tố, đổi mã và nhãn | Đạt 80/80 phép đổi hoặc bỏ phần tương lai, 4/4 phép đổi mã và 4/4 phép gắn ghi chú nhãn vào tệp nền tảng. Dùng phép kiểm có sẵn của bộ chạy. |
| Quyền, đoạn trích và công đọc | 4/4 nhánh qua kiểm phiên bản và quyền tại từng lần giao. Kiểm 399 đoạn được ghi trong vết bằng cách dựng lại sổ phiên bản, 0 lệch offset/nguyên văn. Mã bản trong lệnh khớp căn cứ thực dùng. Theo dõi lại lời gọi bộ đọc kiểm đúng toàn bộ chuỗi phép đọc và số ký tự, kể cả dò yêu cầu. |
| Hồi quy bộ chạy dùng chung | `Ran 27 tests in 0.030s` và `OK`. So với `f18d54a`, V1, EXP-017, Simulator, bộ chạy chung, trạng thái và quyết định dự án giữ nguyên. |

**Lần đọc trước / tại / sau mốc yêu cầu đích.** Ghi sớm 3 / 3 / 1, tổng 7 lần và 754 ký tự. Đọc lại 3 / 6 / 9, tổng 18 lần và 1.809 ký tự. Hai đối chứng hỏi chung cũng có 18 lần và 1.809 ký tự vì cùng dò yêu cầu trên tiền tố. Đây là số lần gọi bộ đọc, không tính lượt truy cập lại bản ghi như một lần đọc chữ. CPU tiến trình của bốn đường thực thi chính lần lượt là 2,508 ms (ghi sớm), 2,915 ms (đọc lại), 3,077 ms (chỉ yêu cầu) và 2,831 ms (trích rồi hỏi chung). RSS đỉnh ghi sớm và đọc lại lần lượt là 23.500 và 23.492 KB. Một lần phát nhanh với ba ca ngắn chỉ mô tả công quan sát được, chưa cho phép suy ra lợi ích độ trễ hoặc RAM.

**Chưa kiểm.** Ba ca mở đã được dùng khi triển khai, nên số 3/3 xác nhận cổng chạy, không là điểm độc lập. Ca tour kiểm gỡ khi mất quyền rồi hiện lại bản sửa; chưa có trường hợp bản sửa được giao ngay khi thẻ cũ còn hiện và nguồn vẫn đọc được. Một bộ đọc quy tắc xử lý các mẫu ngôn ngữ đã định; độ phủ với lời dẫn lại, phủ định, tham chiếu mơ hồ và cách nói mới vẫn cần kiểm. Lô kín, phiếu kín và kết luận D18 thuộc bước của Reviewer; chưa đọc hay chạy chúng.

## Hiện vật đã khóa

Trong [thư mục `.local/exp021/dev-4d1fb3b/`](</home/g3m/personal/projects/mini-safeguard/.local/exp021/dev-4d1fb3b/>), mỗi nhánh có `vet.jsonl`, `man_hinh.json`, `nen_tang.jsonl`, `do_dac.json`, `manifest.json` và nhật ký lệnh ở thư mục cha. [Kết quả cổng dev](</home/g3m/personal/projects/mini-safeguard/.local/exp021/dev-4d1fb3b/cong-dev.json>) ghi từng điều kiện và nội dung thẻ. [Manifest SHA-256](</home/g3m/personal/projects/mini-safeguard/.local/exp021/dev-4d1fb3b/manifest-dev.json>) đã đối chiếu khớp 7 đầu vào và 25 đầu ra.

```text
6b61be4e972dd4fc7f1127e246b06cd538363a539dda955cb7ffaeda68573c09  dev_stream.json
8198b155b6092d56eb2f5c33db9015d85b07786dec7f21aea6469e1f28cc3d8f  manifest-dev.json
9dfd14fd2b0338f98aff1f26826679c96b6fda0b4e1364dddcf0a3dc71059f71  cong-dev.json
```
