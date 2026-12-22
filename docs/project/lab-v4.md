# Kiểm từng nhận định trong Messaging Lab

Từ thư mục dự án, dùng cây làm việc có đủ [móc máy chủ V3/V4](../experiments/v4-lab.md) và các mô-đun V3. Chỉ dùng dữ liệu hư cấu. Không gửi phiên cũ.

## Xem bản ghi không gọi mô hình

Chạy `python3 -B -m simulator.lab --port 8767`, mở địa chỉ máy chủ in ra, chọn **Xem 6 mốc bản ghi hư cấu** hoặc xem [bản ghi](../../simulator/lab/fixtures/v4-example.json). Bản ghi công khai trong Lab chứa sáu ảnh chụp trạng thái V4 theo thứ tự của `.local/v4/probe/local-3.log`, tách từ trường `view`. Các mốc trước vẫn xem lại được vì đây là ví dụ cố định. Không đưa phiên thật vào tệp này.

1. Bắt đầu ở mốc 2. Chọn mã nguồn của c2 để xem câu gốc, chọn c2 dưới nguồn để quay lại. Bộ kiểm đồng ý nhưng chi tiết trích không khớp nguyên văn. C3 phụ thuộc vào c2 nên cũng không đạt. Kiểm c5 để thấy điều còn thiếu.
2. Mở phần liên hệ, truy xuất, đầu vào từng lượt và đối chứng. Cả hai nguồn đã xuất hiện từ đầu. Nhánh xem toàn bộ có thể kết luận khác dù không trích thêm nguồn. Không dùng kết quả đó để tính công tìm thêm.
3. Chọn mốc 3, mở **So với lượt trước**. Tìm m2.v1.c1 trong phần cũ và m2.v2.c1 trong nguồn hiện tại. So nghĩa hai câu dù mức đánh giá giống nhau. Ghép theo nguồn có thể nhầm ý.
4. Mốc 4 ẩn ảnh và chữ của sổ cũ, còn tin hủy. Đề xuất chưa thấy dấu hiệu bị hạ về chưa đủ căn cứ vì sổ trống. Mốc 5 thu hồi tin, hết nguồn. Mốc 6 có ảnh trở lại, tin đã thu hồi vẫn vắng.

## Tạo phiên mới với mô hình cục bộ

Dùng cấu hình thử của Engineer. Chạy lần lượt trong môi trường dự án.

```sh
python3 -B -m simulator.lab.v4_runtime start
LAB_V4_MODEL='Qwen3-VL-4B' python3 -B -m simulator.lab --port 8767
```

1. Mở đúng địa chỉ in ra. Kiểm nhãn **Suy luận cục bộ**. Tên mô hình do máy chủ khai báo. **Phát lại phản hồi** chỉ tái dùng đầu ra đã ghi. Khi V4 tắt chỉ có liên kết bản ghi trong phần V4.
2. Điền mẫu, chọn **Tạo phiên V4 theo mẫu bên dưới** ở đầu trang. Giữ thẻ Inspector. Mở chat B, gửi ảnh `simulator/messaging/mau/hoa-don-hu-cau.png` cho A, quay về Inspector và chờ kết quả. Trả lời ảnh bằng câu yêu cầu ở mốc 2. Chờ sau mỗi thao tác để có sổ trước khi so.
3. Trong menu tin gửi, chọn **Sửa**, đổi thành câu hủy. Ở menu ảnh bỏ quyền trong **Nghiên cứu · Safeguard được đọc**. Thu hồi tin chữ rồi cấp lại quyền ảnh. Đối chiếu như trên. Kiểm hội thoại còn lại vẫn trống nếu chưa gửi tin. Không kỳ vọng mô hình lặp đúng câu chữ của bản ghi.
4. Nếu lượt lỗi, xem bước lỗi trong đầu vào, kiểm cấu hình và gửi tin mới. Khi không xác nhận được quyền, Inspector xóa kết quả và cho kiểm tra lại. Mở phiên mới nếu đã khởi động lại máy chủ. Nút tạo phiên V2 và Inspector gốc vẫn độc lập.

## Phạm vi kiểm

V3 đặt trọng tâm ở kết luận chung. V4 đặt từng ý bên cạnh nguồn để phân biệt sai trích dẫn, thiếu tiền đề và suy đoán. Màn hình hẹp xếp nguồn sau nhận định, nút mã chuyển tiêu điểm hai chiều. Phản chứng do mô hình nêu có thể sai hoặc thiếu. Việc chưa nêu phản chứng không chứng minh không có phản chứng. Hệ nền tảng quyết định can thiệp.

Inspector dùng hình chiếu V4, không đọc toàn bộ nhật ký nền tảng. Chỉ có thay đổi nguồn do lõi báo, không có danh mục đầy đủ các tệp bị chặn. Ảnh chỉ hiện khi khớp SHA-256 trong vết. Thẻ ẩn xóa kết quả phiên, mở lại sẽ hỏi máy chủ. Thẻ hiện kiểm lại sau mỗi 900 ms kể từ phản hồi, thời hạn yêu cầu 3,5 giây. Có độ trễ trước khi nhận thay đổi quyền. Không thể thu hồi nội dung người xem đã sao chép.

Kiểm kỹ thuật bằng máy chủ tạm, phiên mới và Replay của local-3. Kiểm thêm hiển thị phản chứng bằng cách nạp riêng trạng thái hóa đơn local-1 vào bộ nhớ máy chủ thử vì phản hồi cũ không khớp lời nhắc mới. Không tính phép thử này là chạy lại suy luận. Chưa kiểm xuyên suốt bằng mô hình trực tiếp hoặc đo cải thiện phát hiện lừa đảo.
