# Môi trường nhắn tin mô phỏng cần tái hiện và kiểm soát những gì để nghiên cứu, đánh giá và trình diễn Safeguard?

Tóm tắt: theo D7, nhóm nghiên cứu Safeguard trên một nền tảng nhắn tin mô phỏng (Simulated Messaging Platform) do nhóm kiểm soát. Môi trường này dùng để nghiên cứu, thực nghiệm, đánh giá và trình diễn. Nó là **đối tượng tích hợp**, không thuộc năng lực cốt lõi của Safeguard. Chưa có yêu cầu xây dựng (D7). Bài này ghi những gì đã biết về điều môi trường cần tái hiện, rút từ các chủ đề khác.
Bí danh: simulated messaging platform, simulator, mô phỏng, nền tảng mô phỏng, môi trường thử nghiệm, testbed, demo, trình diễn, mo phong, nen tang mo phong, moi truong thu nghiem
Rà soát lần cuối: 2026-12-04

## Vì sao quan trọng với Safeguard

- Giúp nghiên cứu không phụ thuộc vào việc nền tảng thực tế có cấp quyền hay không (D7).
- Cho phép chủ động kiểm soát thông tin đầu vào, sự kiện, quyền truy cập, điều kiện vận hành và các tình huống cần nghiên cứu.
- Là nền cho [đo lường](../evaluation/README.md): luồng sự kiện có thể phát lại, đúng như giao thức đo đang đề xuất.

## Ranh giới với Safeguard

- **Quyết định (D7).** Môi trường mô phỏng không thuộc năng lực cốt lõi của Safeguard.
- **Suy luận.** Vì vậy, Safeguard không nên biết mình đang chạy trên mô phỏng. Phần giao tiếp giữa hai bên đóng vai trò như một điểm tích hợp với nhà vận hành nền tảng. Đây vừa là phép thử cho định hướng Integration-oriented Design trong [tầm nhìn](../../vision.md), vừa giữ cho kết quả không phụ thuộc vào chi tiết của mô phỏng.

## Những gì môi trường có thể cần tái hiện (Suy luận, rút từ các chủ đề khác)

- **Biến đổi của thông tin:** tin mới, tin bị sửa, xóa, thay thế, chuyển tiếp, thông tin mất hiệu lực. Xem [vision.md](../../vision.md), mục 5.3.
- **Phạm vi quan sát và quyền truy cập, như các điều kiện có thể cấu hình:** đầy đủ như khi tích hợp với nhà vận hành, hoặc bị giới hạn như các nền tảng thực tế. Ví dụ: thiếu sự kiện xóa, cửa sổ gửi 24 giờ. Xem [tích hợp](../integration-privacy/README.md#so-sánh-các-mô-hình-tích-hợp).
- **Điều kiện vận hành:** sự kiện đến muộn, trùng, sai thứ tự, thiếu; đường dẫn tệp hết hạn; tải cao. Xem [tích hợp](../integration-privacy/README.md#hệ-quả-cho-các-chủ-đề-khác).
- **Hai trục thời gian:** lúc sự kiện xảy ra, và lúc Safeguard được phép thấy. Xem [ranh giới dữ kiện và diễn giải](../fact-vs-interpretation/README.md).
- **Đường trả cảnh báo:** giao, cập nhật, gỡ cảnh báo, và quan sát được việc người xem đã thấy hay chưa. Xem [vòng đời cảnh báo](../warning-lifecycle/README.md).
- **Kịch bản và nhãn:** hai lớp nhãn (hồi cứu, và theo thời điểm) cùng các ca có phản chứng. Xem [đo lường](../evaluation/temporal-evaluation.md).
- **Trình diễn:** cho người xem thấy cảnh báo, căn cứ của nó, và việc cập nhật hoặc thu hồi.

## Yêu cầu thực nghiệm đã rút ra (2026-12-05)

Nhiều chủ đề cần cùng một thứ: **luồng sự kiện có kiểm soát, phát lại được, có chú giải theo từng tiền tố (prefix) của hội thoại** (**Suy luận, tin cậy cao**). Đây là lý do môi trường mô phỏng và giao thức đo nên được thiết kế cùng nhau. Các yêu cầu đã nêu:

- **Ba mốc thời gian cho mỗi sự kiện:** lúc thông tin có hiệu lực, lúc Safeguard có thể biết, và lúc sinh ứng viên quan hệ. Nguồn: [mạng thông tin](../information-network/README.md#hệ-quả-cho-các-chủ-đề-khác), [ranh giới dữ kiện và diễn giải](../fact-vs-interpretation/README.md).
- **Các loại kịch bản cần có** ([suy luận](../reasoning/README.md#hệ-quả-cho-các-chủ-đề-khác)):
  - Thiếu dữ liệu.
  - Căn cứ được bổ sung, hoặc bị thu hồi.
  - Đính chính đến muộn.
  - Ca lạ nhưng lành tính.
  - Cùng một luồng nhưng với các lịch sử cảnh báo cũ khác nhau. Đây là phép thử HYP-005.
- **Kịch bản theo họ lừa đảo (family):** giữ lại cả họ để thử khả năng tổng quát; có ca bình thường khác miền. Có thể thay đổi thời điểm xuất hiện bằng chứng quyết định ([Q-006](../reasoning/README.md)).
- **Chú giải theo tiền tố:** quan hệ nào có căn cứ, và cảnh báo nào hợp lý, tại từng thời điểm ([đo lường](../evaluation/temporal-evaluation.md)).
- **Đo tách bạch:**
  - Độ phủ sinh ứng viên.
  - Chất lượng kiểm chứng.
  - Chi phí cập nhật.
  - Kết quả cảnh báo.
  - Các loại lỗi: không có căn cứ khả dụng, bỏ sót căn cứ có sẵn, suy ra sai.

## Câu hỏi và giả thuyết

### Q-016 — Môi trường mô phỏng cần độ trung thực tới đâu để kết quả nghiên cứu có giá trị với nền tảng thật?
Trạng thái: phác thảo

### Q-017 — Ranh giới giao tiếp giữa Safeguard và môi trường mô phỏng nên là gì, để Safeguard không phụ thuộc vào mô phỏng?
Trạng thái: phác thảo. Liên quan [tích hợp](../integration-privacy/README.md).

## Điều còn thiếu

- Khảo sát các môi trường mô phỏng hoặc testbed nhắn tin đã có, và cách các nghiên cứu khác mô phỏng hội thoại lừa đảo.
- Mã hiện có trên `g3m` có một ứng dụng nhắn tin demo và một HTTP API dịch vụ ([ghi chú](../../sources/g3m-codebase-2026-12-03.md)). Chưa đánh giá phần nào có thể dùng làm tham khảo.

## Lịch sử hiểu biết

- 2026-12-04: khởi tạo theo D7.
- 2026-12-05: tổng hợp yêu cầu thực nghiệm từ suy luận, mạng thông tin, ranh giới dữ kiện và đo lường.
