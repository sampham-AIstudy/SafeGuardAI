# Mô hình embedding công khai và bằng chứng truy xuất tiếng Việt

Tóm tắt: checkpoint, giấy phép và kết quả công bố cho ba bộ mã hóa văn bản. Đọc ngày 2026-12-05. [Áp dụng và phép đo CPU](../topics/representation/exp002-technical-options.md)

## Multilingual E5 Small

- [Model card của intfloat](https://huggingface.co/intfloat/multilingual-e5-small) ghi MIT, 12 tầng, 384 chiều, cắt đầu vào tại 512 token. Với truy xuất bất đối xứng, dùng tiền tố `query: ` và `passage: ` cả cho đầu vào ngoài tiếng Anh. Ví dụ gốc lấy trung bình theo attention mask và chuẩn hóa L2.
- [Báo cáo kỹ thuật của Wang và cộng sự, 2024](https://arxiv.org/abs/2402.05672) mô tả học đối sánh đa ngôn ngữ. Bảng Mr. TyDi trên model card không có cột tiếng Việt. Bằng chứng đo riêng tiếng Việt trong bài này đến từ VN-MTEB.
- [Các tệp ONNX ở revision đã ghim](https://huggingface.co/intfloat/multilingual-e5-small/tree/8d923955b027282ba975c0a4c825486c9ca4c490/onnx) và [SHA-256 của ONNX FP32 do Hub công bố](https://huggingface.co/intfloat/multilingual-e5-small/blob/main/onnx/model.onnx). Tệp FP32 470.268.510 byte. Hub cũng liệt kê bản INT8 tối ưu cho AVX512-VNNI cỡ 118 MB. [Cài ONNX Runtime CPU](https://onnxruntime.ai/docs/install/#install-onnx-runtime-cpu)

## BKAI Vietnamese Bi Encoder

- [Model card BKAI](https://huggingface.co/bkai-foundation-models/vietnamese-bi-encoder) ghi Apache-2.0, 768 chiều và yêu cầu tách từ trước khi dùng thư viện Sentence Transformers. Tác giả mô tả huấn luyện từ PhoBERT-base-v2 với MS MARCO và SQuAD dịch sang tiếng Việt cùng dữ liệu pháp lý Zalo. Kết quả nội bộ của model card là trên phần giữ lại của tập huấn luyện thử thách pháp lý, khác với VN-MTEB.
- [Safetensors công khai](https://huggingface.co/bkai-foundation-models/vietnamese-bi-encoder/blob/main/model.safetensors) 540.015.464 byte. [Cấu hình encoder](https://huggingface.co/bkai-foundation-models/vietnamese-bi-encoder/blob/main/config.json) và [giới hạn 256 token của Sentence Transformers](https://huggingface.co/bkai-foundation-models/vietnamese-bi-encoder/blob/main/sentence_bert_config.json). [Chọn wheel PyTorch CPU](https://pytorch.org/get-started/locally/)

## BGE-M3

- [Model card BAAI](https://huggingface.co/BAAI/bge-m3) ghi MIT, 1.024 chiều, tối đa 8.192 token và ba chế độ dense, sparse, nhiều vector. [Cấu hình](https://huggingface.co/BAAI/bge-m3/blob/main/config.json) ghi 24 tầng và chiều ẩn 1.024. [Tệp trọng số PyTorch](https://huggingface.co/BAAI/bge-m3/blob/main/pytorch_model.bin) 2.271.145.830 byte. [Mã và đường cài FlagEmbedding](https://github.com/FlagOpen/FlagEmbedding)

## Benchmark tiếng Việt

- [VN-MTEB, Findings of EACL 2026](https://aclanthology.org/2026.findings-eacl.86/) dịch các tập MTEB sang tiếng Việt. Bảng 3 công bố cột truy xuất tổng hợp trên 15 tập với E5 Small 34,12, BKAI 25,37 và BGE-M3 39,84. Bảng 18 nối tên mô hình rút gọn với checkpoint. Chỉ số tổng hợp được báo theo thang phần trăm của benchmark.
- [ViRE, Findings of EACL 2026](https://aclanthology.org/2026.findings-eacl.110/) so sánh truy xuất từ vựng, dense và kết hợp trên 10 tập thuộc sáu miền tiếng Việt. Có BKAI và BGE-M3. Giới hạn của bài gồm truy xuất văn bản chủ yếu một bước và lượng nội dung rất nhiễu còn ít. Nguồn này mô tả truy xuất hỏi đáp và tài liệu, không có phép đo đối chiếu bên nhận thanh toán hoặc hiệu lực của bản đã thay thế.
