# Đường từ sự kiện đến cảnh báo đã chạy tới đâu?

**Kiểm của Engineer, 09-12-2026.** Dự án chưa có lần chạy nào trong đó cùng một luồng sự kiện đi qua đọc, quyết định do máy tự đưa ra, phát và hiển thị. Các đoạn đã chạy thật nằm thành ba "đảo" rời nhau. Trong đảo duy nhất chạy liền từ đầu tới cuối (dịch vụ cũ), bước quyết định là câu trả lời soạn sẵn. **Điểm đứt đầu tiên theo chiều dòng chảy là bước quyết định**: nơi quyết định do máy tạo ra thì chất lượng thấp và đầu ra chưa từng được đưa sang bước phát và hiển thị. Lần kiểm này chỉ đọc mã, log và kết quả đã có. Tôi không chạy lại test, không mở thực nghiệm và không viết mã.

Nguồn đọc: cây hiện hành trên nhánh `g3m` (đỉnh `fad3037` cộng các sửa tài liệu chưa commit); bản lưu trữ `archive/pre-reorg-2026-12-05` đọc bằng `git show` / `git ls-tree`; log trong `.local/runs/checks/`; hồ sơ kết quả EXP-001–009.

## 1. Từng đoạn của đường đi

| Đoạn | Đã chạy thật ở đâu | Đầu vào được cấp sẵn | Căn cứ |
|---|---|---|---|
| **1. Nhận sự kiện** (thêm, sửa, xóa, gửi trùng, giao muộn) | Dịch vụ cũ (luồng B): HTTP `POST /v1/conversations/{id}/events`, SQLite, receipt chống trùng. `simulator/replay.py` hiện hành: tick nguồn, tick khả dụng, tick giao, bỏ sự kiện, kiểm gửi trùng. | Sự kiện tổng hợp do đội soạn. Một bearer token tĩnh, chỉ lắng nghe ở loopback. | Bản lưu `src/safeguard/service/http.py`, `application.py`. [Bộ phát lại](../../simulator/replay.py). [EXP-001](../experiments/EXP-001-lifecycle-scoring/results.md): 78/78 lượt khớp, chạy lại giống từng byte. |
| **2. Đọc ảnh, PDF, âm thanh** | Bộ đọc của mã cũ: QR/VietQR có kiểm CRC, PDFium, OCR Tesseract tiếng Việt/Anh, FFmpeg, Whisper Tiny. Lượt kiểm `checks-2026-12-03T055051` chạy cả backend thật: `Ran 675 tests`, `OK`. Lượt `2026-12-04` bỏ qua 12 test backend (`OK (skipped=12)`). | Tệp mẫu tự soạn. Chưa đo chất lượng trên ảnh hay giọng nói tiếng Việt. | `.local/runs/checks/checks-2026-12-03T055051.911046Z/checks.log` |
| **3. Kích hoạt đánh giá** | Luồng B: mỗi sự kiện tạo một job đánh giá, nhóm worker 2 luồng. | Ở EXP-003/005/006/007, thời điểm đánh giá là các mốc soạn sẵn (EXP-006: 3 mốc mỗi ca, 252 tiền tố). Chưa lần chạy nào để hệ tự chọn lúc xét hay chọn hội thoại cần xét. | Bản lưu `service/application.py` (`AssessmentWorker`, `WorkerPool`). [EXP-006](../experiments/EXP-006-relation-extraction/results.md) |
| **4. Tìm căn cứ trong hội thoại** | EXP-002: E5 Small trên CPU, 120 ca, khoảng 215 ms p50. EXP-004: BM25 kèm cache, độc lập 48/48 cặp. | Câu truy vấn và đích được cấp theo từng ca. Luồng quan sát giữ cố định. | [EXP-002](../experiments/EXP-002-hybrid-retrieval/results.md) · [EXP-004](../experiments/EXP-004-assessment-independence/results.md) |
| **5. Trích quan hệ và quyết định** | EXP-006, chạy trên **tiền tố chữ thô và không cấp đích**: A (Jev trích, luật RC kết luận) 8/36 đúng hạn, 3/36 đủ căn cứ. C (Jev tự kết luận) 19/36 đúng hạn, 4/36 đủ căn cứ. A-cục bộ (Qwen3-8B) 3/36 đúng hạn và báo động nhầm 35/36 ca khó. Khi cấp quan hệ chuẩn, luật đúng trạng thái 252/252 nhưng chỉ 6/36 cảnh báo đủ chuỗi căn cứ. EXP-007/008/009 (model cục bộ) dừng ở lượt trích đầu hoặc 0/2 cặp. | Mốc đánh giá; bộ sinh ứng viên viết tay, đã sửa sau khi xem tập phát triển; khuôn mệnh đề dùng chung. EXP-007 cấp sẵn phạm vi đích. Mọi số trên là tập phát triển, lạc quan. | [EXP-006](../experiments/EXP-006-relation-extraction/results.md) · [EXP-007](../experiments/EXP-007-s1-text-diagnostic/results.md) |
| **6. Phát và vòng đời cảnh báo** | Luồng B chạy thật ngày 03-12 nhưng dùng `FixtureDecisions`: câu trả lời soạn sẵn, bật khi nội dung chứa chuỗi `fixture payment request`. Chuỗi đã chạy: sự kiện → job `supported_risk` → `created` trong feed → đính chính → `retracted`. EXP-001 chấm các chính sách giữ hoặc gỡ cảnh báo. | Toàn bộ quyết định nguy cơ được soạn sẵn. | Bản lưu `src/safeguard/service/fixture.py`, `service/__main__.py`. [Mô tả cũ, người dùng xác nhận là chưa chính xác](../legacy/current-system.md) |
| **7. Giao, hiển thị, người dùng phản ứng** | EXP-003: vòng kín tất định, 20/20 lượt công khai khớp; tập ẩn khớp 7/8 vết. | Ứng viên lấy từ cờ `candidate_signal` soạn sẵn ở mốc soạn sẵn (`loop.py`, hàm `propose`). Tick nền tảng nhận, hiển thị, người dùng thấy và cách phản ứng đều soạn sẵn. | [`experiments/exp003/loop.py`](../../experiments/exp003/loop.py) · [EXP-003](../experiments/EXP-003-closed-loop-minimal/results.md) |

Sơ đồ ba đảo rời nhau:

```mermaid
flowchart LR
  subgraph B["Đảo 1: dịch vụ cũ (chạy liền mạch)"]
    E1[Sự kiện HTTP] --> R1[Bộ đọc] --> J1[Job] --> D1["Quyết định soạn sẵn"] --> W1[Feed cảnh báo / gỡ]
  end
  subgraph X["Đảo 2: EXP-006 (máy tự quyết)"]
    P2[Tiền tố ở mốc soạn sẵn] --> C2[Ứng viên viết tay] --> M2[Jev hoặc Qwen] --> RC2[Luật RC + khuôn] --> O2["Quyết định mỗi tiền tố"]
  end
  subgraph Y["Đảo 3: EXP-001/003 (vòng đời và phản ứng)"]
    S3["candidate_signal soạn sẵn"] --> L3[Phát / hiển thị / thấy] --> U3[Người dùng mô phỏng]
  end
  O2 -. chưa từng nối .-> L3
  O2 -. chưa từng nối .-> W1
```

## 2. Điểm đứt đầu tiên

Theo chiều sự kiện → cảnh báo, đoạn 1–2 đã chạy thật trên tệp tự soạn. Đoạn 3 chỉ có quy tắc "mỗi sự kiện một job". **Đoạn 5 là chỗ đứt đầu tiên**, vì ba lẽ:

1. **Ở đảo chạy liền mạch, quyết định là soạn sẵn.** Mọi thứ sau bước quyết định của luồng B (feed, gỡ khi có đính chính, cursor) mới được kiểm với câu trả lời biết trước.
2. **Nơi máy tự quyết, chất lượng còn thấp trước khi tải kịp có vai trò.** Kết quả tốt nhất là 3–4/36 cảnh báo đủ căn cứ, và cần dịch vụ ngoài Jev. Nhánh chỉ dùng model cục bộ báo động nhầm 35/36 ca khó. Có cấp quan hệ chuẩn thì vẫn chỉ 6/36 đủ chuỗi căn cứ, tức phần luật và khuôn cũng hụt.
3. **Hai nửa chưa có giao diện chung.** EXP-006 nhận `observations` gồm `id/kind/source_id/text/available_at`. Luồng B nhận event có kiểu kèm câu hỏi Choice/Score/Noul. EXP-003 nhận cờ ứng viên kèm căn cứ có phiên bản. Chưa có bộ chuyển nào đưa `Decision` của EXP-006 vào hai nơi kia.

## 3. Đối chiếu với phản biện về tải (seq 3413)

- **Tải chưa phải điểm đứt.** Mọi lần chạy đều xét từng ca hoặc từng tiền tố riêng, không có hội thoại nào tranh tài nguyên. Theo cách tính `K` đã sửa (làm tròn xuống ở từng khe), thứ tự chỉ quan trọng khi `N > K`. Một lát cắt đầu–cuối trên một hội thoại sẽ không chạm điều kiện đó. Phân tích tải giữ vai trò đặc tả cho bước sau, không quyết định lát cắt đầu. [Phân tích tài nguyên, đã sửa theo phản biện](../topics/design-space/candidates/allocation-capacity.md)
- **Giả định kỹ thuật của luồng B không hợp với model cục bộ.** `AgentLimits` mặc định cho mỗi job tối đa 3 lần gọi model, 12 giây và tối đa 32 câu hỏi một lô. Ghi chú trong mã cho thấy các ngưỡng được chỉnh theo Jev (JEV-31, 55, 67). Trên máy dự án, một lượt gọi model cục bộ mất khoảng 10–22 giây, nên một lần gọi đã có thể vượt 12 giây. Hợp đồng nhà cung cấp của luồng B cũng đòi xác suất trên từng phương án. Model sinh văn bản cục bộ chưa từng được chạy theo hợp đồng đó; việc dùng logprob của llama.cpp cho mục này chưa kiểm. *Suy luận từ mã và số đo; chưa chạy.* Nguồn: `git show archive/pre-reorg-2026-12-05:src/safeguard/engine/agent.py`, lớp `AgentLimits`.
- **Chi phí chấm so với tần suất tin đến** (điểm 2 của phản biện) đúng cho cả luồng B: mỗi sự kiện tạo một job. Nếu job gọi model cục bộ ở mọi tin, tổng công `λ·(s₀ + p·S)` của chính luồng B đã là giới hạn khi có nhiều hội thoại, trước khi xét tới E3.

## 4. Phần tái dùng được cho lát cắt tối thiểu

| Phần | Lấy từ | Dùng nguyên hay cần chuyển |
|---|---|---|
| Luồng sự kiện có tick, giao muộn, xóa | `simulator/replay.py`, bộ chấm EXP-001 | Dùng nguyên |
| Vòng phát → hiển thị → thấy → phản ứng | `experiments/exp003/loop.py` | Cần thay `propose()` bằng đầu vào từ một bộ quyết định thật |
| Quyết định trên tiền tố chữ | `experiments/exp006/` (`candidates.py`, `relations.py`, `branches.py`, `local.py`) | Cần bộ chuyển `Decision` → ứng viên có căn cứ và phiên bản |
| Ngữ nghĩa vòng đời và đính chính | Luồng B trong bản lưu (`engine/correction.py`, `storage/conversations.py`) | Chỉ tham khảo; kéo cả cụm sẽ kéo theo hợp đồng Jev và giới hạn 12 giây |
| Bộ đọc ảnh, PDF, âm thanh | Bản lưu (`detection/tools/`, `processing*.py`), môi trường `.pixi` | Chưa cần cho lát chữ. Cần chạy lại kiểm khi đưa vào |

**Đề xuất (chưa phải lựa chọn được duyệt).** Ghép lát cắt trên cây hiện hành, gồm replay, vòng EXP-003, bộ quyết định EXP-006 và bộ chấm EXP-001. Luồng B chỉ dùng làm tham chiếu ngữ nghĩa. Lát cắt này chỉ thêm một bộ chuyển nhỏ, không đòi phục hồi HTTP, SQLite hay hợp đồng Jev.

## 5. Đối chứng rẻ

**Đính chính của Research Lead sau đối chiếu EXP-006.** Nhánh O nhận dữ kiện chuẩn nhưng chỉ 6/36 cảnh báo qua kiểm cấu trúc căn cứ. Mục 1 bên dưới là đề xuất ban đầu; muốn đo riêng phần giao nhận phải cấp lời đã kiểm nghĩa. Nhánh O chỉ giúp kiểm cách dùng dữ kiện. Kết quả thấp của một model cục bộ vẫn có giá trị chẩn đoán và chưa tạo nhu cầu dùng thêm Jev. [Phép so đã tách hai đầu vào](vision-to-evidence.md)

Cả hai đối chứng dùng cùng bộ ca, cùng tick và cùng bộ chấm với lát cắt.

1. **Quyết định chuẩn (cận trên ở bước quyết định).** Thay bộ quyết định bằng quyết định suy từ quan hệ chuẩn (nhánh O của EXP-006). Phần tổn thất còn lại cho thấy riêng đoạn phát, hạn và hiển thị làm mất bao nhiêu. Nếu cả cận trên này cũng ít khi đưa được lời khuyên đủ căn cứ kịp hạn, nút thắt nằm ở chuỗi căn cứ và khuôn lời khuyên, không ở model.
2. **Lời nhắc hẹp tại lời yêu cầu.** Một quy tắc tất định: khi tiền tố có yêu cầu chuyển tiền hoặc gửi mã tới một đích chưa từng xác nhận, nhắc "đối chiếu bên nhận qua kênh đã biết", không kết luận lừa đảo. Đối chứng này đo phần lợi riêng của đọc sâu so với một lời nhắc rẻ, đúng câu hỏi T4 đã nêu. Nó khác đối chứng từ khóa K của EXP-005, vốn bị chấm như một cảnh báo có kết luận.

So hai đối chứng với bộ quyết định thật theo **nội dung lời khuyên giúp người dùng quyết định**, không chỉ theo số lời khuyên kịp hạn (điểm 3 của phản biện seq 3413).

## 6. Điều có thể làm lựa chọn đổi

- **Cần số đo độ trễ thật hoặc nhiều hội thoại cùng lúc.** Tick logic không đo thời gian đồng hồ. Khi đó HTTP, worker và hàng đợi của luồng B, hoặc đồng hồ công trong phân tích tài nguyên, trở nên cần thiết.
- **Cần ảnh, QR hay âm thanh trong lát đầu.** Khi đó phải đưa bộ đọc của bản lưu vào và chạy lại kiểm backend; lượt gần nhất đã bỏ qua 12 test này.
- **Phương án cục bộ tại mốc khảo sát.** Nhánh cục bộ đã báo động nhầm 35/36 ca khó, nên lát cắt đề nghị chỉ đo với quyết định chuẩn hoặc lời nhắc hẹp. Quyền dùng Jev khi đó giới hạn theo D12.
- **Đối chứng 1 cho kết quả kém.** Nếu quyết định chuẩn vẫn hiếm khi thành lời khuyên đủ căn cứ, ưu tiên chuyển sang chuỗi căn cứ và khuôn lời khuyên, trước cả việc ghép lát.
- **Đối chứng 2 ngang bộ quyết định thật về nội dung.** Khi đó đọc sâu chưa tạo giá trị trên bộ ca này, và câu hỏi chuyển sang ca nào chỉ đọc sâu mới giúp được.

## 7. Chưa kiểm

- Không chạy lại bộ test của bản lưu. Kết quả 675/662 test là log cũ có băm mã khớp theo [khảo sát kho](repository-survey.md).
- Chưa kiểm luồng B có chạy được với Python và môi trường hiện tại hay không.
- Chưa kiểm khả năng lấy logprob theo phương án từ llama.cpp.
- Tài liệu mô tả luồng B đã được người dùng xác nhận là chưa chính xác. Các phát biểu trên luồng B ở đây dựa vào mã trong bản lưu và log kiểm, không dựa vào tài liệu đó.

## 8. Từ một chứng từ mới về đúng khoản đã cảnh báo

**Kiểm bổ sung trên bản lưu.** Trong `archive/pre-reorg-2026-12-05:src/safeguard/`, `engine/context.py:102` lấy cả nguồn lời cũ viện dẫn, quan hệ trả lời và các đoạn khớp từ khóa; `storage/conversations.py:507` giới hạn phép đọc ở phạm vi của tác vụ. Tin mới trong hội thoại khác có thể kích hoạt việc ở hội thoại của nó, nhưng đường này không cho đọc lời cũ bên kia. Log kiểm ngày 04/12 ghi đạt cho `test_reply_binds_a_correction_without_an_identifier` và `test_service_retracts_only_a_bound_confirmation_from_another_participant`. Đây là vết của ca có bộ trả lời soạn sẵn. Nhánh `engine/correction.py` xét xác nhận hủy; chưa có căn cứ dùng vết đó để kết luận hệ áp được giấy ủy quyền cho đúng khoản. [Khảo sát bản lưu](repository-survey.md)

**Mức phân biệt cần có.** `_publish` lưu một cảnh báo hiện hành theo phạm vi nhưng cảnh báo chứa nhiều nhận định; `_invalidate` đã có thể giữ lại một phần khi nguồn đổi. Điểm mất thông tin cụ thể nằm ở `engine/agent.py:717`: hai yêu cầu có cùng nội dung chuẩn hóa, cùng người phát và cùng quy tắc cho cùng khóa nhận định. Một văn bản cảnh báo chung vẫn là phương án nếu nó chỉ rõ từng khoản và cập nhật đúng phần. Hai cảnh báo riêng cũng là phương án. Mã của tin đủ phân biệt hai lần gửi trong phạm vi của nó; biết tin nào vẫn chưa cho biết khoản nào. Nếu liên kết trả lời mất và không còn dữ kiện phân biệt, cả hai cách đều phải giữ bất định. Ghi có điều kiện trong `finish` bảo vệ phiên bản ở kho; việc bản nào đã hiển thị cần bằng chứng ở phía nền tảng.

### Phạm vi trình duyệt sau phản biện

**Câu hỏi.** Khi một chứng từ đến, lưu trước câu hỏi về quyền thu có giúp hệ tìm đúng khoản trong ngân sách mà cách đọc ngược trực tiếp bị hụt không? Cùng một chứng từ kích hoạt cả hai cách. Cách đọc trực tiếp được dùng cả liên kết trả lời lẫn nguồn mà lời cũ đã viện dẫn. Cả hai dùng cùng chỉ mục, bộ đọc tất định, quyền và lịch việc xen ngang. Tính cả công đọc sớm, lưu, tra, mở nhầm và kiểm lại. [Căn cứ và ca hai khoản](../topics/design-space/complementary-checks.md)

**Bốn vết, tối đa tám lượt chấm.** Một hội thoại chữ hư cấu có hai yêu cầu cùng người gửi và cùng nội dung. Hai vết hoán đổi liên kết giữa yêu cầu và đợt thanh toán. Vết thứ ba bỏ mọi dấu phân biệt; vết cuối cho chứng từ đến sau hạn. Cấp sẵn hội thoại, hai lời nhắc hẹp gắn với từng yêu cầu, thời điểm kích hoạt và giả định nguồn có thẩm quyền. Hai cách tự tìm yêu cầu và đoạn nguồn. Giữ riêng đáp án, khóa đợt đã chuẩn hóa và phần lời cần sửa. Phép kiểm chỉ đo tìm ngược trong hội thoại đã chọn với cách diễn đạt tường minh.

**Chấm ở thời điểm nội dung sửa sẵn sàng.** Cặp hoán đổi chỉ đạt khi phần được nới đổi theo đúng yêu cầu, tin tiến độ và điều khoản, đồng thời vẫn giữ bước kiểm đích QR. Phân biệt mở nhầm để đọc, nới sai khoản và bỏ lỡ cơ hội nới đúng. Khi thiếu dấu phân biệt, giữ lời xác minh cho cả hai. Khi chứng từ đến muộn, hai tiền tố giống nhau phải cho cùng xử lý trước hạn. Ghi lượt đọc, công bị dời và thời điểm sẵn sàng. Hiển thị và phản ứng người dùng thuộc phép kiểm riêng.

**Giới hạn và phương án lúc lập đề cương.** Một lô cục bộ, 0 USD phí dịch vụ, không gọi model, tối đa bốn giờ công cộng dồn. Dừng khi hết trần hoặc lộ đáp án. Không điều chỉnh rồi chấm lại cùng lô. Nếu đọc trực tiếp đạt cả cặp đúng hạn với công bằng hoặc thấp hơn, giữ cách đó cho điều kiện đã thử. Chỉ theo đuổi lợi thế của lưu câu hỏi khi vết thao tác chỉ ra công tiết kiệm sau khi tính cả chi phí chuẩn bị, đồng thời giữ bất định đúng chỗ. Thiếu đoạn thì xét truy xuất. Đủ đoạn mà nới nhầm thì xét cách áp căn cứ. Reviewer đã phản biện đề cương. Ở chặng D34, nếu đội chọn chạy thì phải chốt bộ ca, khóa chấm, quy tắc và ngân sách thao tác trước khi Reviewer duyệt kế hoạch theo D18. Chưa chạy thực nghiệm. Xem [D41](../decisions.md#d41-quyền-vận-hành-và-thực-nghiệm-nghiên-cứu) cho công việc mới.
