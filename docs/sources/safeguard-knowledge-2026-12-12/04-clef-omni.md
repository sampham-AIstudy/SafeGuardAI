# 04 — Clef-omni: phương pháp hiện thực hóa System 1 đa phương thức

**Mốc kiểm nguồn:** 12/12/2026.  
**Trạng thái:** ứng viên có phương pháp kỹ thuật cụ thể, không phải model đã được lựa chọn hoặc kết quả thực nghiệm Safeguard.

## 1. Giá trị của phát hiện

Mục tiêu System 1 là nhận biết điều rõ ràng và đánh giá liên hệ giữa thông tin đa dạng. Nút thắt là phải đánh giá xuyên phương thức mà không ép audio/vision thành text hay mặc định rằng điểm do nhiều model khác nhau sinh ra có chung ý nghĩa. Clef-omni cho thấy có thể tận dụng backbone đã học text, vision và audio, bổ sung cơ chế chấm điểm chung theo câu hỏi. Vì vậy ta có phương pháp kỹ thuật cho vấn đề đa phương thức mà không phải tự huấn luyện từ đầu.

Đây là phát hiện về **khả năng hiện thực hóa**, không phải kết luận về chất lượng cuối cùng. Theo lời người dùng, link/tài liệu cũng là các phương thức ấy ở dạng chứa/tham chiếu; không cần xem mỗi loại vật chứa là một năng lực nhận thức hoàn toàn mới. Tập trung tiếp theo vào bản chất của liên hệ và cách khai thác mạng; chưa mở thực nghiệm hay cam kết model.

## 2. Các thông tin đã đối chiếu

| Thuộc tính | Clef-omni |
|---|---|
| Công bố | Cloudflare, 09/10/2026 |
| Backbone | Qwen3-Omni-30B-A3B-Instruct, MoE 30B/3B active |
| Thành phần | Thinker + encoder vision/audio + joint schema head |
| Đầu vào | Text/JSON, ảnh, âm thanh, video |
| Đầu ra | Logit/xác suất cho mỗi phương án của mỗi câu hỏi |
| Hosted model ID | `@cf/cloudflare/clef-omni` |
| Hosted context | 64.000 token |
| Giấy phép model release | Apache-2.0 |
| Giá hosted tại mốc kiểm | 0,15 USD / 1 triệu input token, không tính output token |
| Tự vận hành | Model card có trọng số/mã; BF16 backbone khoảng 64 GB GPU memory; đã thử trên một H200 |

Nguồn: [CF-1], [CF-2], [CF-3]. Tham số active không phải dung lượng toàn bộ trọng số. Con số 64 GB không phải cam kết toàn bộ runtime sẽ vừa GPU 64 GB ở mọi context. Chưa đánh giá thiết bị của dự án, chưa tải model hay dùng API.

## 3. Cơ chế, không chỉ tên model

```mermaid
flowchart TD
    A[Text và dữ liệu có cấu trúc] --> T[Text embedding]
    B[Image và video] --> V[Vision encoder]
    C[Audio và âm thanh video] --> U[Audio encoder]
    T --> Q[Qwen3-Omni Thinker: biểu diễn chung trong ngữ cảnh]
    V --> Q
    U --> Q
    Q --> H[Joint schema head: thu căn cứ và chấm mọi phương án]
    D[Questions: noul, choice, score] --> H
    H --> O[Logit từng phương án; softmax theo từng câu hỏi]
```

Sơ đồ giản lược. Phần đọc hiểu của Qwen được giữ, phần sinh giọng nói không được nạp khi chạy đường đánh giá. Head dùng hidden states để lấy căn cứ cho các phương án rồi kết hợp thông tin giữa trường/câu hỏi. Một lượt forward chấm các phương án; không cần sinh chuỗi token trả lời. Nhà phát triển mô tả post-training bằng LoRA trên backbone đóng băng, label-smoothed cross-entropy kết hợp Brier score. [CF-1], [CF-3]

Phân tích: năng lực tiếp nhận nhiều phương thức đã được model nền học; quá trình post-training đưa các biểu diễn này vào nhiệm vụ chấm điểm theo schema. Học trực tiếp cách cho điểm theo câu hỏi khác với lấy cosine giữa các vector do một encoder xuất ra. Đây là lý do phương pháp sát nhu cầu System 1 hơn một pipeline mô tả ảnh/chép lời rồi hỏi model text. Nó không chứng minh head đã học đúng mọi loại quan hệ hội thoại.

Brier score cho nhận định nhị phân: `L = (p − y)^2`, với y là nhãn đúng/sai và p là xác suất dự đoán. Đó là mục tiêu có thể khuyến khích xác suất có ý nghĩa thống kê; không bảo đảm độ chính xác trên dữ liệu mới hoặc sự đồng đều của điểm giữa mọi tổ hợp phương thức. Không đồng nhất xác suất đúng với mức độ liên quan.

## 4. API theo kiểu SystemOne và cách ánh xạ sang cạnh

| Kiểu câu hỏi | Đầu ra | Minh họa dùng cho hội thoại |
|---|---|---|
| `noul` | Xác suất nhận định đúng | Tin B có đề cập nội dung tin A không? |
| `choice` | Các xác suất, lựa chọn, confidence | Nếu cần phân biệt loại liên hệ, chọn theo tiêu chí đã mô tả. Chưa quyết định lưu loại cạnh. |
| `score` | Kỳ vọng theo thang mức, phân phối, confidence và legend | Mức độ liên quan của tin mới với tin cũ theo các mức định nghĩa. |

Nguồn: [CF-2], [CF-3]. `score` là ứng viên gần đề xuất trọng số hơn `noul`, vì `noul` trả xác suất một nhận định đúng. Ví dụ minh họa (không phải phép chạy model): thang 0,1,2,3,4 có phân phối `[0.02,0.03,0.10,0.25,0.60]`; kỳ vọng `0×0.02+1×0.03+2×0.10+3×0.25+4×0.60 = 3.38`. Nếu chỉ minh họa đổi về 0–100 thì là 84,5 điểm; không được diễn giải tự động là xác suất quan hệ đúng 84,5%. Thang mức, nội dung câu hỏi, việc lưu phân phối hay không đều chưa được chọn.

Một request có thể chứa `state` là chat log/JSON, cùng mảng media và nhiều câu hỏi riêng. Khi có M4, có thể đặt câu hỏi M4–M1, M4–M2, M4–M3 và nhận kết quả keyed theo ID. Chia sẻ input trong một request có thể giúp tránh lặp nội dung cho từng cặp. Điều đó chưa xác định chấm theo cặp độc lập hay theo bối cảnh chung sẽ tốt hơn; cần giữ đúng mapping media ↔ message, vai người gửi và thứ tự. Các trường media của hosted API có cách bố trí riêng; không mặc định API biểu diễn được tùy ý vị trí mọi media xen giữa các tin chỉ bằng một chat log chữ.

Ví dụ yêu cầu mang tính minh họa schema, không chạy và không phải prompt được phê duyệt:

```json
{
  "model": "clef-omni",
  "state": [
    {"id": "M1", "sender": "A", "content": "[image_1: attached image]"},
    {"id": "M2", "sender": "A", "content": "Chiếc này đắt lắm."},
    {"id": "M3", "sender": "B", "content": "Thôi, để tháng sau vậy."}
  ],
  "images": ["data:image/jpeg;base64,<image_1_bytes>"],
  "questions": {
    "M3_M2": {
      "type": "score",
      "instructions": "Đánh giá mức độ liên quan của M2 đối với việc hiểu M3 trong hội thoại.",
      "criteria": ["Không liên quan", "Ít liên quan", "Liên quan vừa", "Liên quan cao", "Liên quan rất cao"]
    },
    "M3_M1": {
      "type": "score",
      "instructions": "Đánh giá mức độ liên quan của M1 (image_1) đối với việc hiểu M3 trong hội thoại.",
      "criteria": ["Không liên quan", "Ít liên quan", "Liên quan vừa", "Liên quan cao", "Liên quan rất cao"]
    }
  }
}
```

Ví dụ chỉ để hiểu contract, không gọi API, không tuyên bố model hiểu mapping/tiếng Việt tốt. Các tài liệu đã mở không xác lập định nghĩa tốt nhất của liên hệ hoặc năng lực hội thoại tiếng Việt.

## 5. Giới hạn API hosted tại mốc kiểm

| Hạng mục | Giới hạn |
|---|---|
| Câu hỏi | 1–64/request |
| Ảnh | Tối đa 4 ảnh PNG/JPEG/WebP, 4 MiB và 16 MP mỗi ảnh, 8 MiB tổng ảnh; resize khoảng tối đa 1 MP, tối đa 1.024 token/ảnh |
| Audio | Tối đa 4 đoạn, 8 MiB và 300 giây/đoạn; khoảng 780 token/phút |
| Video | Tối đa 2 đoạn, 16 MiB và 60 giây/đoạn; lấy mẫu 2 FPS; tối đa khoảng 15.400 token/phút hình ảnh (có thể thêm 780 token/phút âm thanh) |
| Tổng audio+video | Tối đa 16 MiB decoded/request |
| Âm thanh video | Xử lý soundtrack với khung hình khi mọi video trong request đều có âm thanh |
| Context | Media và câu hỏi tính chung; nếu vượt context request lỗi, nếu không thì text state có thể bị cắt để vừa |
| Link/document | Không có trường mở URL hay đọc DOCX/PDF trực tiếp; đưa nội dung về các phương thức hỗ trợ, không bắt buộc chỉ text |

Nguồn: [CF-2]. Đây là giới hạn dịch vụ được công bố, không suy rộng thành giới hạn tuyệt đối của kiến trúc model hoặc cấu hình self-host. Một request chứa hết hội thoại có thể không khả thi; đây là vấn đề tổ chức đầu vào, không phải phát minh phương thức nhận thức mới. Việc resize/sampling có thể mất chi tiết. Không vì model nhận trực tiếp media mà tuyên bố giữ hết thông tin gốc.

## 6. Benchmark công bố: lưu số liệu để đọc lại, không chạy lại

Bảng Decision Index từ bài công bố [CF-1]. Các cột cùng benchmark/thước đo mới có thể đối chiếu; không cộng các số khác thước đo thành điểm chung của Safeguard.

| Benchmark (metric) | Clef-omni | Clef | Clef-flash | Jev |
|---|---:|---:|---:|---:|
| BFCL (case exact) | 98.2 | 98.47 | 98.76 | 95.75 |
| ToolRet (nDCG@10) | 66.6 | 69.19 | 66.43 | 65.28 |
| API-Bank (accuracy) | 92.7 | 91.93 | 93.11 | 88.19 |
| Home appliances (case exact) | 69.3 | 82.95 | 97.73 | 52.27 |
| When2Call (accuracy) | 63.3 | 72.37 | 65.58 | 80.97 |
| BANKING77 (macro-F1) | 94.8 | 94.20 | 90.93 | 79.74 |
| CLINC150+OOS (macro-F1) | 97.7 | 97.43 | 66.77 | 89.27 |
| BRIGHT (nDCG@10) | 42.0 | 45.91 | 39.26 | 47.52 |
| Amazon ESCI (macro-F1) | 57.8 | 57.48 | 57.39 | 55.21 |
| PhishNChips (accuracy) | 73.2 | 79.60 | 75.05 | 62.55 |

Đọc kết quả: Clef-omni không hơn Jev ở mọi tác vụ. BRIGHT (truy xuất cần suy luận) là ví dụ bất lợi cần giữ; ESCI và ToolRet cho thấy khả năng xếp hạng trong nhiệm vụ tương ứng, không chứng minh khả năng liên hệ tin nhắn. PhishNChips không phải bằng chứng hệ thống đã hiểu diễn tiến lừa đảo. Bảng không cung cấp phép đánh giá chuyên biệt so sánh trọng số text–text, text–image, audio–image... của cùng hội thoại. Không suy từ bảng này ra tỷ lệ phát hiện đúng, false positive hay thời gian cảnh báo của Safeguard.

### Độ trễ: hai công bố khác nhau

| Input | Bài blog [CF-1] | Changelog [CF-4] |
|---|---:|---:|
| Text | ~130 ms median | ~20 ms |
| Image | ~150 ms | <100 ms (image hoặc audio) |
| Audio | Vài trăm ms | <100 ms (image hoặc audio) |
| Video 21 giây có tiếng | ~1,5 s | ~300 ms |

Hai nguồn đều ngày 09/10/2026 nhưng không nêu đủ điều kiện đo để giải thích khác biệt. Giữ cả hai, không lấy số thấp nhất làm cam kết. Khi cần ước lượng sơ bộ thận trọng có thể dùng blog với ghi chú; chưa có số cho quy mô graph, số media, số câu hỏi, phần cứng và tải của Safeguard. Không nhầm thời gian một lần gọi với thời gian end-to-end hoặc độ trễ cảnh báo.

## 7. Các hướng khác đã từng được nhắc

Những đầu mối sau có trong trao đổi, chưa được mở lại đầy đủ trong lần bảo toàn này. Không coi các thông số cũ của chúng là bằng chứng hiện hành.

- Jev / TypeSafe: [tài liệu images](https://docs.typesafe.ai/images); ứng viên System 1 ban đầu; cần đọc đúng version nếu so giới hạn media.
- d1-Omni-2B / Liquid AI: [model card](https://huggingface.co/LiquidAI/d1-Omni-2B); hướng decision model nhỏ đa phương thức; các số 2,17B, 128k, 5,8 ms/quyết định, và giới hạn hỗ trợ tiếng Việt từng được nêu nhưng chưa xác minh lại ở mốc này.
- Qwen3-VL-Reranker: hướng chấm độ liên quan giữa text/image/video, không mặc định hỗ trợ audio; [đầu mối model](https://huggingface.co/Qwen/Qwen3-VL-Reranker-2B).
- WeMM-Embedding-Omni: hướng biểu diễn chung; điểm tương đồng chưa mặc định là quan hệ hội thoại. Tên lưu để tra cứu, chưa xác minh nguồn cụ thể lần này.
- Fine-tune từ Omni: phương pháp kỹ thuật khả thi về mặt xây dựng mô hình đã được Cloudflare minh họa; chưa xác định rằng Safeguard cần huấn luyện thêm, dữ liệu/mục tiêu học hay ngân sách.

## 8. Nguồn đã mở và đối chiếu trực tiếp

- **[CF-1]** Michelle Chen, Alex Reneau, Kevin Jain, [Introducing Clef-omni with full multimodality, plus a faster Clef and a cheaper Clef-flash](https://blog.cloudflare.com/clef-faster-cheaper-multimodal/), 09/10/2026. Các đoạn *Clef-omni takes audio, video, image, and text input*, kiến trúc, post-training, latency và benchmark.
- **[CF-2]** Cloudflare Workers AI, [clef-omni — model and API schema](https://developers.cloudflare.com/workers-ai/models/clef-omni/). Đọc 12/12/2026; model info, media billing, usage và parameters.
- **[CF-3]** Cloudflare, [Clef-Omni model card](https://huggingface.co/Cloudflare/clef-omni). Đọc 12/12/2026; các mục *Model*, *Files*, *Usage*, *Jev / SystemOne API*.
- **[CF-4]** Cloudflare, [Clef-omni adds audio and video input, Clef-flash is now cheaper, and Clef is faster](https://developers.cloudflare.com/changelog/post/2026-10-09-clef-omni-workers-ai/), 09/10/2026.

Nguồn là công bố của nhà phát triển, chưa kiểm chứng độc lập các benchmark hay tốc độ. Các URL có thể thay đổi theo thời gian; muốn tái lập kỹ thuật cần ghim phiên bản/commit trọng số và tài liệu ở lần triển khai được duyệt.
