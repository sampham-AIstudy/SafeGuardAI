# EXP-001 · nhật ký chốt mã trước lần đo

B0–B2 được chốt ở commit `0d8bec3` sau bộ kịch bản độc lập `11aa9a5`. Khi viết baseline, mình đọc kế hoạch, hướng dẫn định dạng và trường dữ liệu/kiểu sự kiện. Mình không đọc các giá trị nhãn và đáp án theo ca trước khi chốt mã. Sau đó mình đọc nhận xét của Reviewer, trong đó có ví dụ về nhãn một số ca. Các điều chỉnh tiếp theo áp dụng cho bộ chấm và điều kiện chạy. Code B0–B2 giữ nguyên.

Test ranh giới dùng một baseline ghi lại đối số để kiểm nó chỉ nhận được từng sự kiện đã giao. Mã ca, bộ chọn biến thể và sự kiện tương lai nằm ngoài đối số đó. Đây là kiểm luồng đầu vào của baseline viết trong repository. Nó chưa phải sandbox để chạy mã không tin cậy.

Lần đo baseline tách khỏi các phép kiểm trên ví dụ có đáp án. Cần chốt giả định của nhãn khi xóa mất căn cứ, hạn theo ca và điểm kỳ vọng độc lập trước khi đo. Cách phân loại mất hỗ trợ và bị phản bác vẫn thuộc nghiên cứu vòng đời cảnh báo.

## Kết quả kiểm bộ chấm trước lần đo

- Mã kiểm `43a96c7`, bộ ca độc lập `11aa9a5`, Python 3.14.4 trên Linux x86-64.
- `python3 -B -m unittest experiments.exp001.test_exp001 -q` trả `Ran 13 tests` và `OK`.
- `python3 -B -m experiments.exp001.run --manual-only --full` khớp 9/9 vết tính tay độc lập. Hai đầu ra giống từng byte, SHA-256 `ce3720fe383956a877ab2cc14a95cc5740966ab97bb84cbf51db66ca03933375`.
- **Lần đo B0–B2 chưa chạy.** Tại lần kiểm, 0/12 ca có trường hạn đã chốt và chưa có tệp điểm kỳ vọng độc lập. Giả định nhãn khi mất căn cứ vẫn cần chốt theo [nhận xét về phạm vi phép đo](README.md#đầu-vào-cần-chốt-trước-lần-đo-baseline). Kết quả 9/9 chỉ kiểm các công thức đã có đáp án, nên chưa xác nhận toàn bộ giao thức phát lại, HYP-004 hay năng lực Safeguard.
