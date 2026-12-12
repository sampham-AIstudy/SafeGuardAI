# EXP-019 · Phân biệt lời xác nhận danh tính với lời thuật hoặc hỏi

[Đăng ký](../../docs/experiments/EXP-019-clarification/dang-ky.md). Bộ điều phối đọc S đúng một lần bằng EXP-018. Hai nhánh nhận hai bản sao của cùng bản ghi. Mỗi nhánh xuất vết thô và quyết định sau khi áp dụng ràng buộc về đích, bản tin và các vai đã biết.

Luật nhẹ xét đích và mệnh đề trước. Nó giữ nguyên khi thấy dấu hỏi, dấu hiệu hỏi gián tiếp, lời thuật, phỏng đoán, phủ định hoặc lựa chọn thuộc danh mục. Sau đó dùng lại cách nhận lời định danh của EXP-018, giữ nguyên các vai đã biết. Nếu cách cũ chưa điền người, luật tìm dấu hiệu người kể giải thích ý mình ở trước một cụm từ khớp vai, cho phép cụm được trích dẫn và có phần chỉ tin. Chỉ điền khi có đúng một cách nối cụm với vai và tên. Dấu hiệu được dò bằng mẫu chữ cục bộ. Phạm vi phủ định hay lời trích lồng nhau có thể làm việc dò trên toàn câu sai. Các mẫu và thứ tự nằm trong run.py. Không đọc S gốc ở bước cập nhật.

## Tái lập dev từ gốc kho

Chạy bằng Python 3.10 trở lên, chế độ thường (các phép kiểm dùng assert). Hai lô, đầu ra chuẩn và phiếu phát triển đều từ EXP-018. Bước kiểm sau khi chạy mới đọc phiếu đã mở. Hai nhánh dự đoán không truy cập phiếu.

```sh
d=$(mktemp -d)
a=/home/g3m/OpenBot/Shared/EXP-018-D18/lo-6760c72
python3 -m experiments.exp019.run --input experiments/exp018/dev.json --output "$d/dev.json"
python3 -m experiments.exp019.run --input "$a/input.json" --output "$d/open.json"
python3 -m experiments.exp019.check_dev "$a" "$d/dev.json" "$d/open.json"
```

Nhánh cũ tái lập đủ 29 bản đọc và vết cập nhật gốc. Luật mới điền đúng vai, người và hai nguồn trong sáu ca hồi quy cùng khuôn. Dấu băm SHA-256 của đầu ra dev chín ca là `f29de4353985f4546a70a8be62f32c19b0bf674f4a851a46f99575fb4dc81ee6`, của 20 ca đã mở là `990c10fec59cfa5b401c4f0caf5c953b204e942b8fb3909d8af0d1a9eda914ef`. Bốn lời trả lời độc lập còn niêm khi khóa mã; kết quả trên dev chỉ kiểm việc khôi phục hành vi đã biết.
