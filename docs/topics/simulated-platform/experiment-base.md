# Nền thực nghiệm chung: mô tả nghiên cứu

Tóm tắt: các chủ đề đo lường, suy luận, mạng thông tin, ranh giới dữ kiện và vòng đời cảnh báo đều cần cùng một nền thực nghiệm: **luồng sự kiện có kiểm soát, phát lại được, có chú giải theo từng tiền tố (prefix) của hội thoại** (**Suy luận, tin cậy cao**). Tài liệu mô tả các phần, trách nhiệm và phép thử của nền thực nghiệm ở mức nghiên cứu. Mục 5 lưu đề xuất ban đầu cho EXP-001. [Kết quả EXP-001](../../experiments/EXP-001-lifecycle-scoring/results.md)
Bí danh: experiment base, testbed, harness, nền thực nghiệm, bộ thử, replay, phát lại, vòng kín, closed loop, nen thuc nghiem, bo thu, phat lai
Rà soát lần cuối: 2026-12-05

## 1. Các phần và trách nhiệm

| Phần | Trách nhiệm | Không làm | Căn cứ |
|---|---|---|---|
| **Bộ kịch bản** | Sinh hoặc lưu kịch bản hội thoại hư cấu; giữ nhãn hồi cứu và nhãn theo tiền tố | Không đưa nhãn hay đáp án vào luồng mà Safeguard thấy | [Q-017](README.md), [Q-012](../evaluation/README.md) |
| **Nền tảng mô phỏng** | Phát sự kiện theo điều kiện đã cấu hình: phạm vi quan sát, mức nhìn thấy nội dung, quyền, trễ, thiếu hoặc trùng sự kiện. Nhận ý định cảnh báo và ghi lại điều người xem thấy | Không đánh giá nguy cơ; không thuộc lõi Safeguard (D7) | [D7](../../decisions.md#d7-hướng-tích-hợp-với-nhà-vận-hành-nền-tảng-nghiên-cứu-trên-một-nền-tảng-nhắn-tin-mô-phỏng), [Q-016](README.md) |
| **Ranh giới tích hợp** | Định nghĩa *nghĩa* của sự kiện, quyền và kết quả cảnh báo. Adapter chuyển đổi cho từng nguồn | Không mang chi tiết riêng của mô phỏng vào Safeguard | [Q-017](README.md) |
| **Hệ thống được thử** | Lúc đầu là các baseline đơn giản. Sau này là các phương án Safeguard | — | [Q-006](../reasoning/README.md) |
| **Bộ chấm** | So kết quả với nhãn; tính các chỉ số đã chốt trước | Không phản hồi gì vào hệ thống được thử trong lúc chạy | [Giao thức đo](../evaluation/temporal-evaluation.md) |

## 2. Nghĩa của một sự kiện (mức khái niệm)

Mỗi sự kiện mà nền tảng mô phỏng phát ra cần mang đủ thông tin để các phép thử sau này kiểm được:

- **Loại:** tin mới, sửa, xóa, thay thế, chuyển tiếp, mất hiệu lực, đổi quyền.
- **Ba mốc thời gian:** lúc thông tin có hiệu lực; lúc Safeguard được phép biết; và, phía bộ chấm, lúc hệ thống sinh ứng viên quan hệ ([mạng thông tin](../information-network/README.md)).
- **Phạm vi và quyền:** ai thấy được gì; Safeguard có quyền gửi hay gỡ cảnh báo không, tới khi nào.
- **Mức nhìn thấy nội dung:** bản rõ; chỉ metadata; chỉ phần được báo cáo hoặc chuyển tiếp ([hệ quả E2EE](../integration-privacy/README.md#hệ-quả-của-mã-hóa-đầu-cuối-đối-với-d7-2026-12-05)).
- **Nguồn gốc:** sự kiện thuộc hội thoại nào, bản gốc hay bản chuyển tiếp ([ranh giới dữ kiện](../fact-vs-interpretation/README.md)).

## 3. Hai chế độ chạy

- **Vòng hở (phát lại):** luồng cố định, cảnh báo không làm đổi hội thoại. Dùng để kiểm logic, so sánh phương án trên cùng đầu vào, và chạy phép thử HYP-005. Cho kết quả lặp lại được.
- **Vòng kín:** kịch bản phản ứng với cảnh báo, ví dụ kẻ gian đổi chiến thuật hoặc người dùng dừng lại. Cần để đo xác suất "xảy ra về sau" và tác động thật của cảnh báo. Chưa có phương pháp gắn nhãn cho chế độ này; đây là câu hỏi mở.

## 4. Phép thử nào cần phần nào

| Phép thử | Câu hỏi hoặc giả thuyết | Cần |
|---|---|---|
| Vòng đời cảnh báo khi thiếu sự kiện xóa | HYP-004 | Kịch bản có sửa/xóa; điều kiện tắt sự kiện xóa; bộ chấm vòng đời |
| Độc lập giữa các lần đánh giá | HYP-005 | Phát lại cùng luồng với các lịch sử cảnh báo cũ khác nhau |
| Dữ kiện có kiểu, vector, hay kết hợp | HYP-002 | Ca chỉ khác một chi tiết; ca dễ gộp nhầm; căn cứ hết hiệu lực |
| Hiệu chỉnh và kiểu lừa đảo chưa thấy | Q-005, Q-006 | Họ kịch bản giữ lại; ngưỡng chốt trước; nhãn độc lập |
| Độ trung thực và thay nguồn | Q-016, Q-017 | Cùng ca, cùng quyền, chỉ đổi nguồn hoặc một điều kiện |
| Riêng tư và quyền | Q-011 | Dữ liệu hư cấu; thử mất quyền, xóa, hạn lưu, gửi ra ngoài |

<a id="5-đề-xuất-lát-code-thực-nghiệm-đầu-tiên-đang-chờ-người-dùng-duyệt"></a>

## 5. Đề xuất ban đầu cho EXP-001

Phạm vi dưới đây thuộc đề xuất đã dẫn đến [D9](../../decisions.md#d9-cho-phép-thực-nghiệm-đầu-tiên-exp-001). Xem [D41](../../decisions.md#d41-quyền-vận-hành-và-thực-nghiệm-nghiên-cứu) để xác định quyền cho công việc mới.

**Mục đích:** kiểm chính giao thức đo và nền thực nghiệm *trước khi* có Safeguard. Nếu bộ chấm và luồng phát lại sai, mọi kết quả về sau đều sai.

**Câu hỏi cần trả lời:**
1. Các nhãn theo tiền tố và bộ chỉ số vòng đời có tính được và phân biệt được các hành vi khác nhau không? (Q-012, Q-013)
2. HYP-004: trong vòng hở, tắt sự kiện xóa có làm cảnh báo lỗi thời tồn tại lâu hơn không, đo trên các baseline đơn giản?

**Phạm vi đề xuất:**
- `experiments/`: bộ phát lại vòng hở, khoảng 10–20 kịch bản hư cấu nhỏ có sửa, xóa và phản chứng, nhãn theo tiền tố, bộ chấm vòng đời cảnh báo.
- `simulator/`: chỉ phần lõi phát sự kiện, quyền và mức nhìn thấy, không có giao diện người dùng.
- Hệ thống được thử: hai hoặc ba baseline quy tắc rất đơn giản. Không mô hình ngôn ngữ, không gọi dịch vụ ngoài, không dùng dữ liệu thật.

**Ngoài phạm vi:** lõi Safeguard; giao diện demo; vòng kín; chọn công nghệ lâu dài; đụng tới mã cũ.

**Quan hệ với tổ chức lại repository:** lát này chỉ *thêm* thư mục mới, không di chuyển hay xóa mã cũ. Vì vậy nó độc lập với quyết định dọn cây ([khảo sát](../../project/repository-survey.md)).

**Kết quả dự kiến:** một báo cáo thực nghiệm EXP-001 trong `docs/experiments/` gồm kế hoạch chốt trước, nhật ký và kết quả; cùng phản hồi về chỗ thiếu của giao thức đo.

## Lịch sử hiểu biết

- 2026-12-05: khởi tạo từ các yêu cầu đã gom ở [README](README.md) và kết quả kiểm chéo của Reviewer.
