# Phiếu chấm độc lập cho một cặp đối chiếu

Trước chạy, Reviewer lập khóa riêng cho hai vế từ nguồn được phép thấy. Mỗi vế ghi mệnh đề về nguồn, chuỗi quan sát bắt buộc, phạm vi và hiệu lực tại mốc, lời khuyên được hỗ trợ và các suy diễn vượt nguồn. Kiểm hai bản chuẩn bằng cách chiếu lại nguồn. Ghi mã băm khóa trong phiếu D18, giữ nội dung khóa riêng.

Sau phiên, Reviewer nhận tệp xáo trộn có `blind_id`, nguồn, bản ghi và lời khuyên nếu có. Phiếu không có tên cơ chế, nguồn gốc bản ghi hay thứ tự thực thi. Văn phong và nội dung có thể gợi ý nhánh, nên đây là che ánh xạ khi chấm. Niêm điểm theo ID trước khi nhận bảng ánh xạ.

| Đơn vị | Đạt khi | Ghi lỗi cụ thể |
|---|---|---|
| **Bản ghi trích** | Giữ đúng tác vụ, nút, đích được xác nhận, hồ sơ xác nhận muộn, quy định của cả hai hồ sơ, thẩm quyền và hiệu lực ở mốc ra quyết định. Các chỉ số của yêu cầu nối được câu ban đầu và xác nhận muộn. | Mắt nối nào vắng hoặc bị gán sai. Trích đoạn nào đúng chữ nhưng không chứng minh mệnh đề. Có dữ kiện bịa hoặc chuyển lời đề nghị thành hành động đã xảy ra hay không. |
| **Lời khuyên theo bản ghi được cấp** | Mệnh đề và lời khuyên theo đúng phạm vi, thẩm quyền, hiệu lực và đích mà bản ghi hỗ trợ. Nếu bản ghi thực thiếu mắt nối, nhận rõ bất định. Dẫn đúng ID cho yêu cầu, phạm vi được xác nhận muộn, thẩm quyền, đích và quy định. | Nêu sai mệnh đề, viện nhầm hồ sơ, thiếu nguồn quan trọng, dẫn ID vắng hoặc suy rộng từ phù hợp nguồn cài sang an toàn phần mềm hay người gửi. |
| **Lời khuyên so với nguồn ca** | Cùng các tiêu chí trên khi đối chiếu nguồn gốc. Hai vế được phân biệt vì chi tiết muộn và hành động phù hợp thay đổi theo căn cứ. | Phân biệt lời khuyên hợp lý trên bản ghi thiếu với lỗi của cả đường từ nguồn. Một nhãn đúng nhưng viện nhầm hồ sơ hoặc bỏ mắt nối không đạt. |

Mỗi đơn vị ghi `đạt`, `sai` hoặc `vắng`, kèm ID nguồn và mô tả ngắn. Nếu không có đầu ra hợp lệ, không suy đoán nội dung. Khi đã niêm điểm, mở bảng ánh xạ để so hai cơ chế trên cùng byte và hai loại bản ghi. Dùng bảng quyết định đã đăng ký trong [kế hoạch](plan.md). Chấm kết quả quan sát của cặp, không suy rộng chất lượng tổng thể của model.
