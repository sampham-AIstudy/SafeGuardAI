# Ghi chú nguồn: mô hình nguồn gốc W3C PROV

Tóm tắt: PROV mô tả thực thể, hoạt động tạo hoặc sử dụng thực thể và tác nhân chịu trách nhiệm. Có thể ghi nguồn gốc của bản ghi provenance bằng bundle.

Nguồn đã mở 2026-12-04. [W3C PROV-DM, 30/04/2013, §2 và §5](https://www.w3.org/TR/prov-dm/), [PROV-CONSTRAINTS, 30/04/2013](https://www.w3.org/TR/prov-constraints/).

- **Dữ kiện.** PROV-DM có quan hệ sử dụng, sinh ra và dẫn xuất. Các dạng dẫn xuất gồm bản sửa đổi, trích dẫn và nguồn sơ cấp. Hoạt động có thể gắn với tác nhân. Cùng một thực thể có thể có nhiều mô tả provenance, với xuất xứ riêng của từng mô tả.
- **Dữ kiện.** PROV-CONSTRAINTS kiểm tính nhất quán của lịch sử được biểu diễn, chẳng hạn thứ tự giữa tạo và dùng. Đây là đặc tả mô hình và ràng buộc, không cung cấp cơ chế xác nhận rằng lịch sử đã đầy đủ hoặc mệnh đề của một nguồn đúng ngoài thực tế.
- **Dữ kiện (đọc lại 2026-12-07, §5.1.8).** *Invalidation* là lúc bắt đầu bị hủy, chấm dứt hoặc hết hạn của một thực thể có sẵn; sau đó thực thể "không còn dùng được (hay bị vô hiệu hóa tiếp)". Mọi lần sinh ra hoặc sử dụng thực thể đều đứng trước lúc vô hiệu hóa. Spec liệt kê các lý do khác nhau thực thể ngừng tồn tại: bị phá hủy, bị tiêu thụ, hết hạn (ví dụ phiếu ưu đãi còn tồn tại nhưng không còn hợp lệ), bị giới hạn thời gian, hoặc đổi thuộc tính (đèn xanh thành đèn đỏ là một thực thể khác). Có thể gắn lúc vô hiệu hóa và tác nhân gây ra.
- **Giới hạn nguồn.** PROV ghi lịch sử và lý do ngừng tồn tại, không quy định hành động với kết luận đã dựa vào thực thể đó, và không có khái niệm xóa vì yêu cầu pháp lý; ghi provenance về một mục dữ liệu đã xóa lại là dữ liệu cần xét riêng.
