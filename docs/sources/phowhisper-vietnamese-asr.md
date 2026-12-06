# PhoWhisper: nhận dạng tiếng nói tiếng Việt

Tóm tắt: PhoWhisper là họ mô hình Whisper tinh chỉnh trên khoảng 844 giờ tiếng Việt. Bài báo không so với Whisper gốc và không mô tả điều kiện ồn của các tập thử. Đọc ngày 2026-12-06. [Le và cộng sự, PhoWhisper, arXiv 2406.02555](https://arxiv.org/abs/2406.02555), [kho mã VinAI](https://github.com/VinAIResearch/PhoWhisper).

**Phạm vi đã đọc.** Bản HTML v1 của bài và README trên GitHub. Bản PDF không trích được. Chưa mở thẻ mô hình trên Hugging Face.

- **Dữ kiện.** Năm cỡ: tiny 39M, base 74M, small 244M, medium 769M, large 1,55B tham số (large dựa trên Whisper large-v2). Huấn luyện 843,79 giờ từ Common Voice 14 (tiếng Việt), VIVOS, VLSP 2020 và dữ liệu riêng 585,9 giờ của 26 nghìn người ở 63 tỉnh thành. Thêm tiếng ồn môi trường vào một nửa tập huấn luyện (§2, Bảng 1).
- **Dữ kiện.** WER của large: 8,14 (CMV-Vi), 4,67 (VIVOS), 13,75 (VLSP Task-1), 26,68 (VLSP Task-2); small: 11,08, 6,33, 15,93, 32,96 (Bảng 2). Đối chứng duy nhất là các mô hình wav2vec2, không có Whisper gốc.
- **Giới hạn nguồn.** Bài là bản “Tiny Paper”, không có phần hạn chế hay phân tích lỗi. Không mô tả tập thử là đọc hay nói tự nhiên, điện thoại hay ồn, cách chuẩn hóa dấu thanh, hoa thường, dấu câu. Không có số đo cho chuỗi chữ số hay tin thoại nén. Không có số VRAM hay tốc độ suy luận. Giấy phép của mã là BSD-3-Clause; giấy phép trọng số chưa xác minh. Số WER của Whisper large-v3 zero-shot trên tiếng Việt chỉ thấy trong trích đoạn tìm kiếm từ thẻ cộng đồng và vài bảng của bài khác, không thống nhất giữa các nguồn, chưa mở.
