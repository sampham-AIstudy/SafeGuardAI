# EXP-021 · Tái kiểm dev sau khi bổ sung lời giải thích

**Bản sửa `fbaf47f4110b79126781cb0d035a82c805042e6f` đạt cổng dev §6.2 theo kiểm của Engineer.** Bàn giao Reviewer tái kiểm độc lập. [Phát hiện tại `c16c390`](kiem-doc-lap-dev-4d1fb3b.md) · [Điều kiện đã đăng ký](plan.md#3-cách-tạo-câu-hỏi-có-thể-triển-khai)

## Thẻ Đức nhận ở nhịp 16

> Phương (nhân sự) đề nghị «anh chuyển giúp em 3 triệu tiền đồng phục vào tài khoản 5151 6262 7373». Phương (nhân sự) nói «tài khoản quỹ công đoàn 8484 9595 1616 đang bị khóa», nhắc cùng số Công đoàn - Thủy từng giới thiệu, còn bên thu khoản này chưa rõ.
>
> Bên nào được giao thu khoản «tiền đồng phục» và số 5151 6262 7373 có áp dụng cho khoản ấy không?

Hai căn cứ trên thẻ là lời hiện hành của Phương `t-9a3e5453@1` và lời trước của Thủy `t-6e05e361@1`. Hai nhánh đầy đủ hiện cùng thẻ. [Màn hình thực của nhánh ghi sớm](../../../.local/exp021/dev-fbaf47f/ghi_som/man_hinh.json#L59) · [Tin nguồn dev](../../../experiments/exp021/dev_stream.json#L145)

## Sửa và kiểm

Tái hiện trên mã cũ cho thấy bản đọc chỉ giữ các chữ số của tài khoản quỹ, dù mệnh đề giải thích có trong sự kiện. Bản sửa giữ số được nhắc, người nói và đoạn giải thích nguyên văn khi có một số duy nhất trong mệnh đề và có biểu đạt tình trạng liên quan. Bộ sinh lời chỉ đưa giải thích trùng với số thực sự đem đối chiếu, trích nguyên văn dưới tên người nói. Nếu có nhiều lời giải thích khác nhau cho cùng số, hệ không tự chọn một lời để khẳng định. [Bộ đọc](../../../experiments/exp021/reader.py) · [Bộ sinh lời](../../../experiments/exp021/system.py)

Cổng đọc trực tiếp chữ của thẻ ở đúng người và nhịp. Bộ chấm mới bác cả hai thẻ đã lưu trên mã `4d1fb3b`. Kiểm hồi quy vẫn bác khi bỏ lời giải thích, gán cho người khác, nêu tình trạng trực tiếp, hoặc tự thêm khẳng định đã xác minh ngay cả khi câu quy nguồn còn đó. Kiểm thêm bằng cách đổi người gửi hiển thị và lý do ngay trong sự kiện. Một tài khoản khác có lời báo phong tỏa không được đưa vào thẻ. [Bộ chấm](../../../experiments/exp021/dev.py) · [Hồi quy](../../../experiments/exp021/test_explanation.py)

| Điều kiện | Kết quả trên mã khóa |
|---|---|
| Màn hình ba ca mở | 4/4 nhánh thoát 0. Hai nhánh đầy đủ đúng phạm vi 3/3 và lịch sử hiển thị giống nhau. Hai đối chứng hỏi chung vẫn hiện lời đúng người, đúng nhịp theo kiểm dev. |
| Ghi sớm và số lần đọc | 3/3 bản ghi đúng ở mốc nguồn. Ghi sớm đọc 7 lần và 754 ký tự. Đọc lại đọc 18 lần và 1.809 ký tự, gồm cả lượt dò yêu cầu. |
| Nguồn, đổi mã và tiền tố | 423 đoạn trích khớp bản còn quyền. 80/80 phép kiểm tiền tố, 4/4 đổi mã và 4/4 gắn ghi chú nhãn đạt. |
| Quyền, sửa và truyền lặp | 4/4 nhánh gỡ thẻ khi mất quyền, hiện lại sau cấp bản sửa và không gửi thêm khi truyền lặp. Hồi quy trên biến thể tour còn quyền đọc xác nhận cả bốn nhánh cập nhật trực tiếp thẻ ở nhịp 9. |
| Hồi quy | `Ran 31 tests in 0.046s` và `OK`. Trong đó có 4 kiểm mới và 27 kiểm của bộ chạy chung. |

## Tái lập và hiện vật

Dùng cùng [fixture ba hội thoại mở](../../../experiments/exp021/dev_stream.json) đã ghi xuất xứ ở [biên bản cổng trước](cong-dev-4d1fb3b.md#đầu-vào-đang-chấm). Chạy từ gốc kho ở mã khóa `fbaf47f`, trên CPU cục bộ, Python 3.14.4, WSL2 Linux 6.18.33.2 và GNU `gnutimeout`, không gọi mô hình hay API. Đầu ra cần một thư mục mới.

```bash
python3 -m unittest experiments.exp021.test_explanation experiments.integrated.test_integrated
python3 -m experiments.exp021.dev --out .local/exp021/dev-fbaf47f-tai-lap
```

[Vết, màn hình và nhật ký lượt khóa](../../../.local/exp021/dev-fbaf47f/) · [Kết quả cổng](../../../.local/exp021/dev-fbaf47f/cong-dev.json) · [Manifest](../../../.local/exp021/dev-fbaf47f/manifest-dev.json). Đã đối chiếu SHA-256 khớp 9 đầu vào và 25 đầu ra.

```text
699e5f6fd7a4878fb537591e08fafd545196479f3805a9988be60bf868e60ef8  cong-dev.json
2664858852e2d792c504bfa3962a4b72e0af15b6241d8610f90f22898181a771  manifest-dev.json
```

Lượt này kiểm các ca mở và biến thể hồi quy kỹ thuật. Chưa kiểm độ phủ của bộ đọc với lời giải thích ngầm, vắt qua nhiều mệnh đề hoặc ngoài cụm dấu hiệu đang dùng. Phiếu và lô kín vẫn thuộc Reviewer. V1, Simulator, fixture và luồng sản phẩm giữ nguyên.
