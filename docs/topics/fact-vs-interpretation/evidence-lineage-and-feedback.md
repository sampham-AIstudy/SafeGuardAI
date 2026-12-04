# Truy nguồn căn cứ và kiểm tra vòng tự củng cố

Tóm tắt: **Đề xuất.** Lưu lịch sử đủ để trả lời ba câu hỏi. Hệ thống đã quan sát điều gì, mệnh đề nào được suy ra bằng cách nào, và mệnh đề đó đủ điều kiện làm căn cứ ở thời điểm nào? Sau đó kiểm bằng hai lần phát lại cùng quan sát với hai lịch sử đánh giá khác nhau. Đây là phương án nghiên cứu cho [Q-001, HYP-001, Q-015 và HYP-005](README.md#câu-hỏi-và-giả-thuyết).

## Phân tầng theo vai trò

**Đề xuất, tin cậy trung bình.** Phân biệt bốn vai trò lôgic dưới đây. Đây là cách phân vai trong xử lý căn cứ, có thể dùng cho nhiều loại thông tin và nhiều thiết kế triển khai. [PROV](../../sources/w3c-prov-data-model.md), [nguồn gốc giá trị và kết quả truy vấn](../../sources/buneman-database-provenance-2001.md), [NIST SP 800-86](../../sources/nist-forensic-process-sp800-86.md).

| Vai trò | Ví dụ tổng hợp | Điều cần kiểm khi dùng |
|---|---|---|
| Hiện vật quan sát | Phiên bản ảnh nhận được qua một tài khoản được cấp quyền, hoặc sự kiện đã nhận từ nền tảng. | Nguồn tiếp nhận, phạm vi của mã định danh, phiên bản, thời điểm, độ phủ và quyền dùng. Ghi đây là bản chuyển tiếp nếu biết. Kiểm toàn vẹn bản lưu giúp phát hiện thay đổi sau khi thu. |
| Mệnh đề do nguồn hoặc bộ chuyển đổi đưa ra | Nền tảng báo một mã người gửi. Văn bản trong ảnh tuyên bố một đơn vị đã phê duyệt. OCR đọc ra hai khả năng ở một ký tự. | Ghi ai đưa ra mệnh đề và mệnh đề nói về đâu. Với trích xuất, ghi vị trí, phiên bản phép biến đổi và độ không chắc chắn nếu có. Phân biệt “nguồn nói X” với “X đã được xác nhận”. |
| Liên kết suy diễn dùng chung | Hai tài liệu có thể đề cập cùng thực thể, hoặc một đoạn âm thanh có thể khớp văn bản theo một phép đối chiếu. | Lưu cạnh dưới dạng nhận định có căn cứ và phạm vi. Ghi cả phương án cạnh tranh nếu còn hợp lý. Chỉ đưa vào tập dùng chung khi có thể xét lại và phép tạo không dựa vào kết luận đánh giá cũ. |
| Đánh giá theo lần chạy | Một cách diễn giải rủi ro, kết luận hoặc hành động cảnh báo, kèm các căn cứ và phản chứng. | Ghi thời điểm, tập đầu vào thực tế, căn cứ và điều còn thiếu để kiểm toán. Dùng lịch sử đầu ra cho việc giải trình và điều phối vòng đời cảnh báo sau đánh giá. |

**Suy luận, tin cậy cao.** Một mệnh đề có thể có nhiều đường dẫn xuất. Ví dụ, OCR và tóm tắt của cùng một ảnh là hai phép xử lý nhưng có gốc chung. Nên giữ các nhóm gốc và chỉ xét chúng là hỗ trợ độc lập khi có căn cứ. Điểm tin cậy của OCR nói về kết quả đọc, còn độ đáng tin của nguồn và hiệu lực của nội dung là các thuộc tính riêng.

## Hiệu lực và phạm vi quan sát

**Dữ kiện từ nguồn.** Mô hình hai trục tách thời gian một mệnh đề có hiệu lực trong miền được mô hình hóa và thời gian nó được ghi trong cơ sở dữ liệu. Ví dụ Db2 có thể truy vấn cả hai trục. Thời gian `SYSTEM_TIME` của bảng system-versioned trong SQL Server lấy từ giao dịch, nên nhãn cột `ValidFrom` trong ví dụ tài liệu vẫn biểu thị trục ghi hệ thống. [Thuật ngữ cơ sở dữ liệu thời gian](../../sources/temporal-database-jensen-1992.md), [tài liệu IBM Db2](https://www.ibm.com/docs/en/db2/12.1.x?topic=bt-querying), [tài liệu SQL Server](https://learn.microsoft.com/en-us/sql/relational-databases/tables/temporal/overview?view=sql-server-ver17).

**Đề xuất.** Ghi khoảng hiệu lực *theo nguồn hoặc nhận định đã nêu*, thời điểm sự kiện xảy ra nếu có, khi hệ thống nhận, và khi thông tin thực sự khả dụng cho lần đánh giá. Nếu trễ giữa tiếp nhận và lập chỉ mục, mốc giao dịch trong kho và mốc người đánh giá có thể dùng thông tin cần phân biệt. Lưu cả độ chính xác của mốc giờ và phạm vi quyền tại lần đọc.

**Ví dụ tổng hợp.** Bản v1 được nhận lúc mốc 2. Nguồn sửa thành v2 tại mốc 4, nhưng Safeguard chỉ nhận và thấy v2 lúc mốc 7. Lần đánh giá ở mốc 5 chỉ được dùng v1 và phần lịch sử đã khả dụng. Sau mốc 7, khi nhìn lại mốc 5 theo thông tin mới, v2 đã có hiệu lực từ mốc 4 nếu nguồn xác nhận điều đó. Hai truy vấn phục vụ hai mục đích khác nhau. Dữ liệu bài chấm hồi cứu cần chọn đúng mốc cắt để tránh cho hệ thống biết trước bản sửa. [Bitemporal History, Fowler, 2021](https://martinfowler.com/articles/bitemporal-history.html), [giao thức đo thời gian](../evaluation/temporal-evaluation.md).

**Đề xuất.** Tách các trạng thái chưa quan sát, thấy bản sửa/xóa, không tải được, hết quyền đọc và quá hạn kiểm lại. Một bản đã dùng ở lần trước có thể không đủ điều kiện cho đánh giá mới. Khi mất một căn cứ, kiểm lại các đường hỗ trợ còn lại. Có thể lưu lý do ngừng sử dụng hoặc tham chiếu tối thiểu nếu được phép. Thời gian lưu và cơ chế xóa thực tế còn phụ thuộc quyền và yêu cầu riêng tư. [Giới hạn tích hợp](../integration-privacy/README.md#hệ-quả-cho-các-chủ-đề-khác), [thách thức lưu sự kiện](../../sources/fowler-event-sourcing.md), [Doyle, IJCAI 1979](https://ijcai.org/proceedings/1979/51).

## Tái tạo và kiểm tra tính độc lập

**Dữ kiện từ nguồn.** National Academies mô tả khả năng tái tạo tính toán bằng việc thu được kết quả nhất quán từ cùng dữ liệu, bước và điều kiện tính toán. Fowler chỉ ra rằng phát lại một hoạt động có truy vấn bên ngoài cần dùng phản hồi tại thời điểm cũ. [National Academies, 2019, chương 4](https://www.nationalacademies.org/read/25303/chapter/7), [Event Sourcing](../../sources/fowler-event-sourcing.md).

**Đề xuất.** Với nhận định quan trọng, ghi phiên bản hiện vật và đoạn nguồn, hoạt động thực sự dùng dữ liệu nào, mã hoặc phiên bản mô hình, cấu hình, từ điển, chỉ mục, phản hồi ngoài và phiên bản chính sách đủ dùng. Ghi cả quy tắc đã chọn ứng viên hoặc loại bỏ dữ liệu. Nếu chỉ có mã phiên bản do bên cung cấp công bố hoặc không còn đầu vào được phép giữ, ghi giới hạn và mức có thể kiểm. Tái tạo có thể là khớp chính xác, hoặc khớp về trường ngữ nghĩa trong dung sai đã định khi phép biến đổi ngẫu nhiên.

| Phép kiểm | Dấu hiệu đạt hoặc lỗi |
|---|---|
| Toàn vẹn và truy nguyên | Từ một mệnh đề, xác định được nguồn và phiên bản, vị trí, ai hoặc quá trình nào đã tạo, cùng dữ liệu và cấu hình thật sự dùng. Các mắt xích chưa biết cần hiện rõ. |
| Tái tạo | Giữ đầu vào và điều kiện chạy, rồi so kết quả. Kết quả giống nhau có thể bảo toàn cả một lỗi hoặc một cấu hình chọn theo kết luận trước. |
| Độc lập với kết luận đánh giá | Giữ các điều kiện được phép và đổi riêng kết luận cũ. Kiểm xem đường ghi, dữ liệu được truy xuất, thứ tự ngữ cảnh hoặc biểu diễn dùng chung có đổi. Đây là phép thử có phạm vi cụ thể, dựa trên ý tưởng kiểm ảnh hưởng giữa hai nhóm đầu vào. [Goguen và Meseguer, IEEE 1982](https://www.cs.purdue.edu/homes/ninghui/readings/AccessControl/goguen_meseguer_82.pdf). |

## Ngăn vòng tự củng cố

**Dữ kiện từ nguồn.** Sculley và cộng sự phân biệt vòng phản hồi trực tiếp qua việc chọn dữ liệu và gián tiếp qua thế giới bên ngoài. Perdomo và cộng sự chỉ ra dự báo dùng để hành động có thể làm đổi chính kết quả được dự báo. Với LLM, Huang và cộng sự quan sát thấy tự sửa khi thiếu phản hồi ngoài có thể làm giảm điểm trên các bài thử của họ. Wu và cộng sự báo cáo cải thiện trên các bài thử với một cách nhắc kiểm điều kiện then chốt. Các kết quả này xét cách mô hình sửa câu trả lời, chưa xác minh căn cứ độc lập cho Safeguard. [Sculley và cộng sự, NeurIPS 2015, §4](../../sources/sculley-ml-feedback-2015.md), [Perdomo và cộng sự, ICML 2020](https://proceedings.mlr.press/v119/perdomo20a.html), [Huang và cộng sự, ICLR 2024](https://proceedings.iclr.cc/paper_files/paper/2024/file/8b4add8b0aa8749d80a34ca5d941c355-Paper-Conference.pdf), [Wu và cộng sự, EMNLP 2024](https://aclanthology.org/2024.emnlp-main.714/).

**Đề xuất cho Q-015, tin cậy trung bình.**

1. **Giới hạn đường ghi và đầu vào.** Phân biệt đầu ra quan sát, trích xuất, suy diễn dùng chung và đánh giá theo lần chạy. Chỉ chấp nhận mệnh đề vào tập bằng chứng theo vai trò, nguồn gốc, thời điểm và quyền. Kiểm ở nơi ghi và ở nơi dựng ngữ cảnh. Chuỗi dẫn xuất từ kết luận cũ vẫn mang dấu phụ thuộc khi qua bản tóm tắt, embedding hoặc đổi tên trường. Nếu thiếu dấu vết trọng yếu, đưa mục vào diện cần xem lại. Một quy ước ghi nhãn chỉ hữu ích nếu các đường lấy dữ liệu thực thi nó.
2. **Tách lý do đi tìm khỏi nguồn của kết quả.** Một giả thuyết hiện tại có thể gợi ý tra một nguồn được phép. Ghi lý do và truy vấn đã chọn. Nếu nguồn bên ngoài đưa ra quan sát có thể xác thực độc lập, ghi quan sát và bối cảnh thu thập riêng. Xem xét liệu câu hỏi dẫn dắt hoặc cảnh báo trước đã ảnh hưởng phản hồi. Khi nhiều nhánh đều bắt nguồn từ cùng câu trả lời hoặc cùng hiện vật, ghi mối liên hệ đó. Thiếu kết quả do phạm vi tìm hẹp chỉ có giá trị trong chính phạm vi ấy.
3. **Dựng lại đánh giá từ căn cứ còn hiệu lực.** Tạo ngữ cảnh từ ảnh chụp đầu vào theo mốc đánh giá và cấu hình được phép. Kiểm bộ nhớ hội thoại, cache, chỉ mục, xếp hạng và gợi ý truy vấn. Có thể so các cách giải thích và chủ động tìm phản chứng trong lần chạy, rồi đánh giá theo căn cứ phân biệt. Sau khi có kết luận mới, lớp điều phối có thể đọc cảnh báo cũ để xác định cần phát, cập nhật hay thu hồi. [ACH và giới hạn thực nghiệm](../../sources/analysis-of-competing-hypotheses.md).
4. **So các cách thực thi.** Bộ lọc cạnh ghi và cạnh đọc có thể hoạt động trong cùng tiến trình hoặc cùng kho, dễ thử nhưng cần bảo đảm mọi đường truy cập đi qua bộ lọc. Tách view, quyền hoặc kho có thể giảm nhầm lẫn, song tăng chi phí phối hợp và chưa xử lý được phụ thuộc qua dịch vụ trung gian. Kiểm nguồn gốc xuyên phép biến đổi giúp bắt phụ thuộc gián tiếp, đổi lại cần quan sát đủ các đầu vào và đường thực thi.

### Phép thử đề xuất

- Phát lại một luồng tổng hợp trong hai điều kiện. Giữ nguyên sự kiện đầu vào, phạm vi quyền, mốc quan sát, phiên bản mô hình và các chính sách được phép. Gieo hai kết luận trước khác nhau, rồi đối chiếu bản ghi dùng chung, ứng viên truy xuất, đoạn đưa vào ngữ cảnh và kết luận mới. Với mô hình bất định, cố định seed nếu có thể hoặc chạy lặp và so chênh lệch với biến thiên nền.
- Dùng đối chứng có đường rò chủ ý, ví dụ đặt nhãn kết luận trong bản tóm tắt dùng để xếp hạng trên dữ liệu mẫu. Phép thử cần phát hiện được ảnh hưởng đó. Thử thêm lượt cache nóng, bản sửa đến muộn, cùng bằng chứng xuất hiện qua hai nguồn sao chép và đánh giá sau khi quyền đọc thay đổi.
- Thử riêng trường hợp giả thuyết gợi ý một truy vấn tạo ra **quan sát mới**. Ghi cả nhánh nào được kiểm và nguồn nào trả dữ liệu. So với tìm kiếm ít phụ thuộc giả thuyết, rồi đo thay đổi về căn cứ và phản chứng thu được. Phép thử độc lập ở trên giữ tập quan sát cố định, còn phép thử này kiểm thiên lệch do chọn điều cần quan sát.

## Phạm vi kiểm chứng

Đã mở các nguồn công khai được dẫn và đọc các phần liên quan ngày 2026-12-04. Các nhận định về cơ chế dựa trên đặc tả, bài báo hoặc báo cáo gốc đã mở. Không dùng trích đoạn tìm kiếm làm căn cứ. Chưa thử phát lại trên triển khai của Safeguard, chưa xác nhận khả năng quan sát biến đổi ở nền tảng và chưa đánh giá chi phí ghi dấu vết ở các mức chi tiết.
