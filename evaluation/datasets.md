# Sổ đăng ký dữ liệu đánh giá

Kiểm kê ngày 2026-12-03 để tìm bộ đo năng lực của hệ thống. Tại mốc này chưa chọn benchmark chính thức. Việc so với baseline nằm ngoài phạm vi kiểm kê. Bảng ghi các nguồn đã biết và tình trạng truy cập tại thời điểm kiểm.

Dữ liệu tải về đặt trong `data/benchmarks/<tên>/`. Thư mục này nằm ngoài git. Phiên bản và hash của các bản đã audit được khoá trong `evaluation/audits/*/release-lock.json`.

| Bộ | Nguồn và phiên bản | Truy cập (kiểm ngày 2026-12-03) | Giấy phép | Ngôn ngữ và dạng dữ liệu |
|---|---|---|---|---|
| SGC-250 `synthetic-v1` | Hugging Face, dataset riêng tư của chủ dự án. Chưa ghi ID repo | Cần token Hugging Face có quyền đọc | Nội bộ | Tiếng Việt, hội thoại 1–1 dạng chữ, 125 lừa đảo / 125 bình thường |
| ICFD-31k | [rishia2220/icfd-31k](https://huggingface.co/datasets/rishia2220/icfd-31k) @ `e91937a7`; mã tham chiếu [SPELLAILab/ICFD-31k](https://github.com/SPELLAILab/ICFD-31k) @ `5d023116` | Gated: cần đăng nhập Hugging Face và đồng ý điều khoản | Chỉ dùng cho mục đích phòng thủ, phi thương mại | Anh/Hinglish, transcript cuộc gọi tổng hợp |
| BABILong | [RMT-team/babilong](https://huggingface.co/datasets/RMT-team/babilong) @ `ee0d5887` | Mở | Apache-2.0 (theo GitHub) | Tiếng Anh, hỏi đáp trên ngữ cảnh dài |
| PhishRewrite | [Zenodo 21018700](https://zenodo.org/records/21018700), `phishrewrite-benchmark-v1.0.zip` | Mở | CC BY 4.0 | Tiếng Anh, email gốc và các bản viết lại |
| PhishVN (nội dung) | [Zenodo 23634300](https://zenodo.org/records/23634300) | Bị hạn chế truy cập | CC BY 4.0 | Tiếng Việt mô phỏng; nguồn bị trùng giữa train và test |
| BothBosu | [BothBosu/multi-agent-scam-conversation](https://huggingface.co/datasets/BothBosu/multi-agent-scam-conversation) @ `709db2b6` | Mở | Apache-2.0 | Tiếng Anh, hội thoại tổng hợp |

Trong các nguồn công khai đã khảo sát lúc đó, chưa có bộ phù hợp để đo hội thoại tiếng Việt đa phương thức, vòng đời cảnh báo (cập nhật, đính chính, rút lại, xoá) hoặc hiệu năng dưới tải. Kiểm kê khi đó đề xuất tự tạo dữ liệu cho các phần còn thiếu. Xem [đánh giá theo từng nhu cầu dữ liệu](../docs/topics/evaluation/existing-evidence-by-data-need.md) để biết kiểm kê này hỗ trợ kết luận nào.
