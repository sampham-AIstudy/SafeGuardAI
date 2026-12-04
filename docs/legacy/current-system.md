> **Tài liệu cũ: chưa kiểm chứng, chỉ để tham khảo, không phải căn cứ.** Người dùng xác nhận ngày 2026-12-04 rằng tài liệu này không chính xác. Chuyển từ `docs/current-system.md` ngày 2026-12-04. Xem [docs/README.md](../README.md).

# Hệ thống hiện tại

Tài liệu ghi lại trạng thái mã tại commit `90da6e0` (2026-12-02), cập nhật ngày 2026-12-03. Đây là mô tả implementation, không phải kiến trúc đích.

Mỗi phát biểu gắn một nhãn mức bằng chứng:

- **Implemented** — có trong mã.
- **Tested** — có check tự động dùng dữ liệu tự soạn.
- **Observed** — đã chạy thật và ghi lại kết quả.
- **Unverified** — chưa kiểm.

## Tổng quan

Repo đang chứa hai stack độc lập (Implemented):

| | Stack v1 (dịch vụ hội thoại) | Stack demo cũ |
|---|---|---|
| Mã | `domain.py`, `decisions.py`, `engine/`, `service/`, `storage/conversations.py`, `providers/jev.py`, `processing*.py` | `adapters/`, `ingress/`, `memory/`, `detection/`, `warning.py`, `runtime.py`, `partner/`, `partner_demo.py`, `demo.py` |
| Cách đánh giá | `DecisionAgent`: pipeline cố định hỏi các câu có kiểu (Choice/Score/Noul/Box): chọn hướng xử lý → đề xuất claim → xác minh | Vòng lặp model + tool qua `AgentController` / `ExecutionHost` / `ModelAccess` |
| Nhà cung cấp model | `JevTransport` (TypeSafe Jev) và `FixtureDecisions` (câu trả lời soạn sẵn theo từ khoá) | Gemini, Jev (`detection/jev.py`), phản hồi soạn sẵn |
| Lệnh chạy | `python -m safeguard.service --synthetic-fixtures`. Chỉ dùng `FixtureDecisions`; chưa có lệnh nào chạy với Jev thật | `python -m safeguard.partner_demo`, `python -m safeguard.demo` |

Hai stack dùng chung các reader trong `detection/tools/` (UTF-8, QR/VietQR, PDF). `service/migration.py` chuyển kho dữ liệu của demo cũ sang kho của v1.

## Stack v1

### HTTP API (Implemented, Tested, Observed)

| Method và đường dẫn | Hành vi |
|---|---|
| `POST /v1/conversations/{id}/events` | Nhận event `upsert`, `delete` hoặc `resolve`. Event gửi lại giống hệt thì trả cùng receipt; cùng ID nhưng khác nội dung thì báo xung đột. Trả HTTP 202 kèm `status_path` |
| `GET /v1/conversations/{id}/jobs/{job_id}` | Trạng thái job đánh giá |
| `GET /v1/conversations/{id}/status` | Các mốc đã quan sát, đã xử lý xong và đã đánh giá |
| `GET /v1/conversations/{id}/warning-events?after=&limit=` | Luồng thay đổi cảnh báo có cursor; khi cursor quá cũ thì trả `reset` |
| `POST /v1/conversations/{id}/warning-ack` | Ghi nhận cursor đã áp dụng |
| `POST /v1/conversations/{id}/withdraw` | Rút hội thoại (`egress_only` true/false); cần quyền `withdraw` riêng |

Server fixture chỉ nghe ở loopback (`127.0.0.1`), dùng một bearer token tĩnh `safeguard-local-fixture`, tối đa 16 kết nối, lưu trữ bằng SQLite. Chưa có xác thực đối tác thật.

Luồng sau đã chạy thật ngày 2026-12-03 với Python hệ thống (Observed):

1. Gửi event và nhận 202.
2. Job hoàn tất với `supported_risk`.
3. Cảnh báo `created` xuất hiện trong feed.
4. Correction từ một actor khác có cùng mã đơn → cảnh báo `retracted`.
5. Gọi withdraw bằng token fixture → 403.
6. Mở lại cùng thư mục trạng thái → receipt và cursor vẫn còn.

### Đánh giá (Implemented)

- Có 4 luật claim: `credentials_request`, `off_platform_payment`, `recipient_mismatch` (cần ít nhất 2 nguồn) và `misrepresentation` (luật dự phòng). Mô tả luật viết bằng tiếng Anh.
- Kết quả của một lượt đánh giá là `evaluated`, `inconclusive` hoặc `unavailable`. Lỗi vận hành có trạng thái riêng, không bị coi là "không có rủi ro".
- Mỗi job có giới hạn: tối đa 3 lần gọi model và 12 giây.
- Ngưỡng mặc định: risk 0,7, support 0,6, `veto_floor` 0,5.
- Bước xác minh chỉ hoạt động như quyền phủ quyết: claim được giữ khi không lựa chọn nào trái với `supported` đạt từ 0,5 trở lên, kể cả khi bản thân `supported` có xác suất rất thấp.
- Các comment ghi lý do đổi ngưỡng (JEV-20, 31, 55, 67, 127) trỏ tới bản ghi không có trong repo (Unverified).

### Vòng đời cảnh báo (Implemented, Tested)

- Một lượt đánh giá sau không tìm thấy rủi ro **không** gỡ cảnh báo cũ. Cảnh báo chỉ bị gỡ khi có phản chứng (correction) hoặc khi hội thoại bị withdraw.
- Điều kiện để correction được ghép với cảnh báo: tin đến từ một actor khác actor bị cảnh báo, và có mã định danh trùng (mã đơn, hoặc số dài từ 8 chữ số trở lên). Sau đó model phân loại trạng thái của tin. Trường `actor` chỉ là metadata, không được xác thực.
- Correction mang một mã đơn khác thì bị loại mà không có mã chẩn đoán. Mã `correction_binding_unresolved` chỉ xuất hiện khi tin không có mã nào (Observed).

### Xử lý media (Implemented; Tested một phần)

- Đã có: QR/VietQR (kiểm CRC), văn bản và ảnh trang PDF, chuẩn hoá ảnh, OCR tiếng Anh và tiếng Việt (Tesseract), audio từ WAV/Ogg Opus/MP4, khung hình video, nhận dạng giọng nói bằng Whisper Tiny (tối đa 8 giây).
- Có thể chạy decoder trong Linux namespace (bwrap) và trong cgroup tạm thời qua user systemd.
- Các check của những phần này bị bỏ qua khi thiếu môi trường Pixi tương ứng. Profile cô lập mới được kiểm trên WSL2, theo ghi chép cũ (Unverified).
- Văn bản lấy từ giọng nói chỉ mang tính tham khảo, không được dùng làm trích dẫn cho cảnh báo.

## Stack demo cũ

- Chỉ tin đến (incoming) mới kích hoạt đánh giá; nội dung gửi đi được giữ lại cục bộ.
- Kết quả là `scam`, `no_scam_evidence` hoặc `insufficient_evidence`.
- Hệ thống chỉ kiểm vị trí trích dẫn, không kiểm trích dẫn có thực sự hỗ trợ kết luận hay không.
- Ba lỗi đã tái hiện ngày 2026-12-03 bằng phản hồi soạn sẵn (Observed):
  1. Một tin vô hại vẫn bị cảnh báo khi phản hồi trích một nguồn có thật nhưng không liên quan.
  2. Kết quả `no_scam_evidence` không gỡ được cảnh báo cũ.
  3. Một JPEG hỏng mới hơn khiến JPEG hợp lệ trước đó không còn được gửi cho model.
- `python -m safeguard.demo` cần `httpx`; chạy bằng Python hệ thống thì lỗi.
- Các adapter benchmark trong `src/safeguard/evaluation/` (ICFD, BABILong, PhishRewrite) chỉ chuyển dữ liệu sang định dạng đầu vào của stack này. Chúng không đọc tệp, không chạy model và không chấm điểm.

## Kiểm thử

Kết quả `tests/run_checks.py` ngày 2026-12-03 (Observed):

| Môi trường | Test | Lỗi | Bỏ qua |
|---|---|---|---|
| Pixi `default` | 662 | 0 | 12 (media, PDF, QR, speech, cô lập) |
| Pixi `speech`, có `SAFEGUARD_TEST_SPEECH_MODEL` | 675 | 0 | 3 |

Ba check còn bị bỏ qua cần quyền tạo Linux namespace (`SAFEGUARD_TEST_ISOLATION=1`) và quyền dùng user systemd manager (`SAFEGUARD_TEST_MANAGED_MEDIA=1`). Môi trường chạy agent không có hai quyền này.

`tests/gemini_sdk_checks.py` đạt 0 lỗi, không có lần truy cập mạng nào. `python -m safeguard.demo` chạy được trong môi trường `default`.

Mọi check đều dùng dữ liệu tự soạn và câu trả lời soạn sẵn.

## Chưa có

- Kết quả đo chất lượng đánh giá trên bất kỳ bộ dữ liệu nào.
- Runner đưa dữ liệu benchmark vào stack v1, và scorer.
- Telemetry theo job: thời gian, số lần gọi, token, chi phí.
- Bộ sinh tải, cùng các phép đo độ trễ, thông lượng và dung lượng lưu trữ.
- Provider cho model khác Jev trên stack v1.
- Xác thực đối tác, chính sách lưu giữ và xoá dữ liệu.
