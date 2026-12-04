# Ghi chú nguồn: vòng phản hồi trong hệ thống học máy

Tóm tắt: Sculley và cộng sự phân biệt trường hợp một hệ thống ảnh hưởng trực tiếp dữ liệu của chính nó và trường hợp nhiều hệ thống ảnh hưởng gián tiếp qua môi trường.

Nguồn đã mở 2026-12-04. [Sculley và cộng sự, Hidden Technical Debt in Machine Learning Systems, NeurIPS 2015, §3–4](https://proceedings.neurips.cc/paper_files/paper/2015/file/86df7dcfd896fcaf2674f757a2463eba-Paper.pdf).

- **Dữ kiện.** Trong vòng trực tiếp, mô hình có thể ảnh hưởng đến việc chọn dữ liệu huấn luyện sau đó. Trong vòng gián tiếp, tác động của một hệ thống làm thay đổi môi trường mà hệ thống khác quan sát. Tác giả cũng nêu rủi ro từ người dùng tín hiệu đầu ra mà bên phát không biết.
- **Giới hạn phạm vi.** Bài trình bày các dạng nợ kỹ thuật và ví dụ hệ thống học máy. Nó không thử một agent đánh giá hội thoại hoặc chứng minh cơ chế kiểm soát nào đủ cho trường hợp đó.
