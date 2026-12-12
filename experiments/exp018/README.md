# Bộ đọc và bộ cập nhật vai của EXP-018

[Bản đăng ký độc lập](../../docs/experiments/EXP-018-contextual-memory/dang-ky-vai.md) xác định đầu vào, đầu ra, phép can thiệp và giới hạn diễn giải. Bộ đọc chỉ xét một lời nhờ có hai cụm chỉ người. Các cấu trúc được nhận diện là “A [có/đã] nhờ B” và “B được A nhờ”. A và B có thể là tên hiển thị, đại từ tự xưng hoặc một trong các cách gọi trong danh sách công khai ở run.py. Nhiều cấu trúc khớp hoặc không khớp cấu trúc nào đều khiến bộ đọc giữ ngỏ cả mệnh đề. Đây là giới hạn của bộ đọc, kể cả khi người đọc tiếng Việt hiểu được.

So khớp trực tiếp trên chữ gốc có dấu, không phân biệt hoa thường, cho phép nhiều khoảng trắng giữa các từ. Khoảng ký tự lấy từ chính lần khớp. Khi so hai cụm, chuẩn hóa Unicode NFC, hoa thường và khoảng trắng. Bộ đọc của EXP-015 xử lý vai của mã hoặc ngày trong chứng từ và dùng bản bỏ dấu. Ở đây hai vai là người, và giữ dấu giúp phân biệt tên riêng. Các ví dụ đã công bố ở đăng ký dùng lại làm dev.

Bộ cập nhật chỉ dùng lời giải thích trả lời đích danh đúng bản S. I được nhận theo giao diện nhưng không bổ sung căn cứ. Q có thể nói thẳng vai hoặc giải thích một cụm chữ còn khớp duy nhất. Một danh tính đã đủ căn cứ ở S giữ nguồn S; khi Q bổ sung danh tính thì dẫn cả S và Q. Câu hỏi, lời lựa chọn và một số dấu phủ định hoặc phỏng đoán khiến bộ cập nhật giữ nguyên. Khi có một lời giải thích khẳng định xung đột với người đã biết, ô ấy trở về chưa rõ. Các danh sách từ và mẫu đều nằm trong run.py; cách nói ngoài mẫu có thể bị bỏ sót hoặc bị hiểu sai.

## Tái lập trên dev

Chạy từ gốc kho với Python 3, dùng đường dẫn đầu ra mới. Lệnh kiểm dùng chín ca hư cấu công khai. Phép kiểm xét hai mốc, nguồn của từng vai, bản chụp mỗi nhánh, một cặp trùng sau khi bỏ đoạn và việc thay đích Q không đổi bản đọc S.

```sh
python3 -m unittest -v experiments.exp018.test_run
python3 -m experiments.exp018.run --input experiments/exp018/dev.json --output /tmp/exp018-dev-new.json
sha256sum /tmp/exp018-dev-new.json
```

SHA-256 đầu ra dev tại lần khóa là `7d55db58e1a0986b87684536879ccb10d7409d7b47c11fcb278baebdbe6a4893`. Chưa mở lô độc lập khi khóa mã.
