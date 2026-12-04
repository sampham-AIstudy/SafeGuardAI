# Ghi chú nguồn: căn chỉnh đa phương thức và gắn thuộc tính

Tóm tắt: ImageBind trình bày phép tìm chéo phương thức. Thí nghiệm khác với CLIP kiểm tra khi nào biểu diễn ảnh–chữ nhầm vai trò và quan hệ.

Nguồn đã mở ngày 2026-12-05.

- **Dữ kiện.** Girdhar và cộng sự, *ImageBind: One Embedding Space To Bind Them All* (CVPR 2023, bản arXiv tháng 5/2023), §3–4, huấn luyện không gian vector chung bằng các cặp có ảnh làm trung gian cho ảnh, chữ, âm thanh, độ sâu, nhiệt và dữ liệu quán tính. Các thử nghiệm gồm tìm chéo phương thức và phân loại zero-shot, tức phân loại các lớp đích mà không huấn luyện riêng trên chúng trong phép thử. §6 ghi giới hạn của việc huấn luyện ngoài tác vụ đích. [Girdhar và cộng sự, toàn văn](https://arxiv.org/html/2305.05665).
- **Dữ kiện.** Lewis và cộng sự, *Does CLIP Bind Concepts? Probing Compositionality in Large Image Models* (ACL, Findings of EACL, tháng 3/2024), §3–4, dùng ba bộ ảnh tổng hợp để kiểm độ nhạy với tổ hợp thuộc tính, sự gắn thuộc tính vào từng đối tượng và trật tự trong quan hệ. CLIP thực hiện được phép ghép ở điều kiện một đối tượng. Kết quả giảm mạnh trên các trường hợp đòi hỏi gắn đúng đối tượng hoặc vai trò, kể cả khi tập hạng mục trông tương tự. [Lewis và cộng sự, toàn văn](https://aclanthology.org/2024.findings-eacl.101.pdf).
- **Giới hạn.** Hai bài dùng phương pháp và tác vụ khác nhau. Chúng không đo việc bảo toàn số tài khoản, URI hay số tiền trong hội thoại, cũng không xác lập giới hạn chung cho mọi loại embedding.
