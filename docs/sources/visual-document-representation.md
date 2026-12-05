# Ghi chú nguồn: đọc và tìm trang tài liệu bằng thông tin thị giác

Tóm tắt: DocVQA thử trả lời về tài liệu ảnh. ColPali thử truy xuất trang theo truy vấn.

Nguồn đã mở ngày 2026-12-05. Reviewer đối chiếu lại ColPali ngày 2026-12-05; bản PDF DocVQA trên CVF trả lỗi 403 ở lần đối chiếu đó, nên nhận định về DocVQA chưa được kiểm lại độc lập.

- **Dữ kiện.** Mathew, Karatzas và Jawahar, *DocVQA: A Dataset for VQA on Document Images* (IEEE/CVF, WACV 2021, tháng 1/2021), §1 và §4–5, mô tả tác vụ trả lời câu hỏi về ảnh tài liệu. Bộ thử gồm câu hỏi cần khai thác cấu trúc, như bố cục. Các đối chứng có khoảng cách với kết quả của người và yếu ở nhóm cần hiểu cấu trúc tài liệu. [Mathew và cộng sự, bài hội nghị](https://openaccess.thecvf.com/content/WACV2021/papers/Mathew_DocVQA_A_Dataset_for_VQA_on_Document_Images_WACV_2021_paper.pdf#page=1).
- **Dữ kiện.** Faysse và cộng sự, *ColPali: Efficient Document Retrieval with Vision Language Models* (ICLR 2025, bản arXiv đầu tiên ngày 27/06/2024), dùng nhiều vector định vị theo vùng ảnh trang và so chúng với vector của truy vấn khi tìm. Bài báo cáo kết quả truy xuất trang tốt hơn các đối chứng đã thử trên ViDoRe, bộ đánh giá do chính nhóm tác giả xây dựng, cùng chi phí lưu vector mỗi trang cao hơn ở cấu hình tác giả so sánh: §5.2 ghi khoảng 257,5 KB mỗi trang vì cần một vector cho mỗi mảnh ảnh (§5 và Phụ lục B.3). Đích đánh giá là truy xuất trang phù hợp. [Faysse và cộng sự, toàn văn](https://arxiv.org/html/2407.01449).
- **Giới hạn.** Trả lời về tài liệu và tìm đúng trang là hai đích khác nhau. Các nghiên cứu không đo xác minh quan hệ, định danh hay rủi ro trong hội thoại.
