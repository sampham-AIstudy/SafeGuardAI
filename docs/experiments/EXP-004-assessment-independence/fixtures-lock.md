# EXP-004 — Chốt hiện vật tập chấm ẩn

Ngày chốt 2026-12-05. Kế hoạch và hợp đồng công khai ở `54012ce`. Tập chấm có 24 họ dữ liệu hư cấu, chia đều cho ba lát. Sáu họ dùng cặp `review/review` đổi trích dẫn. Tiền kiểm từ đặc tả xác nhận đủ họ kích hoạt cho cả ba đối chứng dương, gồm P-gián tiếp, và đủ tình huống sát top-3. Số thực đạt quanh top-3 được báo từ vết B sau khi khóa mã. [Kế hoạch](plan.md)

**SHA-256 của `MANIFEST.sha256`**

`66dd6d181fa66b3e9dd68cc5555a45d175c10dcab231740fe305ba77429f88a1`

Hiện vật gồm `cases.jsonl`, `labels.jsonl` và `expected.jsonl`, lưu ngoài repo dùng chung. Manifest ghi dạng đầu ra GNU `sha256sum` với đúng thứ tự ba tệp trên, mã hóa ASCII và xuống dòng LF. Sau khi khóa mã, xác minh hiện vật bằng các lệnh sau từ thư mục chứa bản được bàn giao.

```sh
sha256sum -c MANIFEST.sha256
sha256sum MANIFEST.sha256
```

So kết quả dòng cuối với dấu băm đã chốt ở trên. Tệp kỳ vọng chỉ dùng khi đối chiếu sau khi lưu vết. Trên mỗi dòng, `expected_by_variant` ánh xạ biến thể → chế độ cache → hai lượt theo thứ tự bản ghi cũ trong kế hoạch. Từng lượt ghi tình trạng cache, khóa đổi ưu tiên, thứ hạng, ngữ cảnh, đánh giá và căn cứ chấp nhận. Với B, đối chiếu cả các cặp bất biến; với các đối chứng dương, kiểm mặt thay đổi đã đăng ký trong nhãn.
