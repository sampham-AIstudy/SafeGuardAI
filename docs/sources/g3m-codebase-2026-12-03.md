# Ghi chú nguồn: mã nguồn hiện có trên nhánh `g3m`

Tóm tắt: mã trên `g3m` tại commit `36ef91a` (2026-12-03) có hai luồng xử lý song song, không thống nhất. Luồng mới hơn chỉ chạy với quyết định soạn sẵn, nên chưa phải phát hiện lừa đảo thật. Chưa có lần đo chất lượng nào. Theo D1, mã này chỉ là tài liệu tham khảo. Ghi chú chỉ nêu điều Research Lead đã quan sát trực tiếp, không đánh giá mã có hợp với Safeguard hay không.
Bí danh: mã hiện có, existing code, codebase, legacy code, ma nguon g3m
Người kiểm và ngày: Research Lead, 2026-12-04. Đọc mã, lịch sử git và chạy test. Không đọc tài liệu cũ.

## Đã quan sát (Dữ kiện)

- **Quy mô:** khoảng 16.000 dòng Python trong `src/safeguard`, 60 tệp test.
- **Lịch sử:** nhánh `g3m` có 65 commit chưa có trên `main`. Nhánh `main` là một codebase cũ khác hẳn.
- **Luồng A, bản demo cho đối tác** (`detection/`, `runtime.py`, `warning.py`, `partner/`, `partner_demo.py`):
  - Agent do mô hình điều khiển, gọi Gemini hoặc JEV.
  - Công cụ đọc QR (kể cả VietQR), PDF và tệp đính kèm.
  - Lưu trữ SQLite, giao diện web demo chạy cục bộ.
- **Luồng B, dịch vụ mới hơn** (`engine/agent.py`, `decisions.py`, `service/`, `storage/conversations.py`, `providers/jev.py`, `processing*.py`):
  - Agent hỏi mô hình bằng các câu hỏi có kiểu cố định, kiểm claim, có bước tìm phản chứng.
  - HTTP API có phiên bản.
  - Xử lý media: OCR, FFmpeg, chuyển giọng nói thành văn bản, giải mã tệp trong sandbox Linux.
  - Lệnh chạy chỉ dùng `FixtureDecisions` (`src/safeguard/service/fixture.py`), là quyết định soạn sẵn dò theo cụm từ cố định.
- **Chỗ nối hai luồng:** chỉ ở `service/migration.py`.
- **Test:** `pixi run checks` ngày 2026-12-04 cho 662 test và 1.846 trường hợp con đều đạt, 12 test bị bỏ qua vì thiếu thư viện tùy chọn.
- **Đo lường:** không có lần chạy nào cho hệ thống xử lý benchmark để sinh dự đoán.

## Chưa kiểm

- Chưa gọi thật Gemini hay JEV.
- Chưa chạy các môi trường media và speech, chưa chạy giao diện demo.
- Chưa đọc từng dòng logic.
