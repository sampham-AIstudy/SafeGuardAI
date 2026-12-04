# Ghi chú nguồn: eRisk và chỉ số phát hiện sớm

Tóm tắt: eRisk 2017 dùng ERDE để tính đồng thời lỗi quyết định và phạt phát hiện đúng nhưng muộn. Báo cáo eRisk 2019 bổ sung F1 có trọng số theo độ trễ và công bố riêng trung vị độ trễ ở những ca phát hiện đúng.

Nguồn đã mở 2026-12-04. [Losada, Crestani và Parapar, bài tổng quan eRisk 2017, §2.5](https://tec.citius.usc.es/ir/pdf/eRisk2017.pdf), [giao thức eRisk 2017, mục Test](https://early.irlab.org/2017/task.html), [bài tổng quan eRisk 2019, §2.1](https://ceur-ws.org/Vol-2380/paper_248.pdf).

- **Dữ kiện.** eRisk 2017 phát dần bài viết theo thứ tự thời gian. Hệ thống có thể chờ hoặc quyết định nhị phân cho mỗi người. Sau một quyết định, giao thức bỏ qua các quyết định tiếp theo cho cùng người.
- **Dữ kiện.** ERDE gán chi phí cho dương tính giả và âm tính giả. Với dương tính thật, hàm phạt sigmoid tăng theo số bài đã xem. Âm tính thật không chịu phạt. ERDE5 và ERDE50 dùng các mốc khác nhau của hàm phạt. Báo cáo 2019 nêu hạn chế là hàm phạt tăng nhanh đến gần mức tối đa và cách phát theo lô tạo cơ hội quyết định khác nhau giữa những người có số bài mỗi lô khác nhau.
- **Dữ kiện.** Trong biến thể ở eRisk 2019, F1 có trọng số theo độ trễ bằng F1 của lớp dương nhân hệ số tốc độ. Hệ số bằng một trừ trung vị mức phạt trên các ca phát hiện đúng. Báo cáo cũng công bố riêng trung vị số bài đã đọc trước lúc phát hiện đúng. Hai số trung vị này không mô tả đuôi phân phối hay những ca bị bỏ sót. F1 còn tính cả độ bao phủ và độ chính xác.

Giới hạn phạm vi: nhãn rủi ro cuối cùng theo người, bài viết nối tiếp và một quyết định dùng để tính điểm. Giao thức được mở không chấm cập nhật hoặc thu hồi một cảnh báo.
