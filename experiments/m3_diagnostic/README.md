# M3 · Bộ chạy chẩn đoán xét lại nhận định

Bộ chạy thực hiện [giao thức](protocol.md) trên gói `.local/m3-diagnostic/input-v2`. Mỗi yêu cầu phân biệt được gửi tối đa một lần, ghi vết ngay khi có kết quả, không tự thử lại. Bộ chạy chỉ đọc ba tệp đầu vào, giấy phép và 12 ảnh sau khi kiểm băm theo manifest, kể cả băm `protocol.md`. Tệp đáp án chỉ được `score.py` đọc tại máy. Lời nhắc chỉ chứa câu hỏi, nhận định trước, ID nguồn, nội dung nguồn và ảnh. Mã ca, mốc, tên tệp, nhánh và nhãn nằm trong vết cục bộ.

Tái dùng từ M3: hợp đồng sinh (`MAX_GENERATION` 2.048, `MAX_CONTEXT` 8.192), `final_json`, `ServiceError`, cách chặn chuyển hướng khi gọi Workers AI, Volume trọng số Omni `safeguard-m3-omni-weights` và ảnh nền Modal. Phần riêng gồm ba lớp GPU, vì lớp của M3 chỉ nhận hai ảnh và có hạn 90 giây; một Volume riêng cho Qwen3-4B và Qwen3-VL-4B-Instruct; và câu hỏi độ phủ trục của Clef.

| Tệp | Vai trò |
| --- | --- |
| `runner.py` | Kiểm gói, dựng 80 yêu cầu, giới hạn, ghi vết, nối tiếp, phản hồi mô phỏng, dự toán, client Clef |
| `modal_app.py` | Nạp trọng số đối chứng, ba lớp GPU, chờ có hạn và hủy, điểm vào cho Lead |
| `score.py` | Xuất bản mù, điểm cơ học theo đáp án cục bộ, so từng cặp nhánh |
| `template_check.py` | Áp mẫu chat và bộ xử lý ảnh thật của ba bản đã ghim, đếm token, không cần trọng số |
| `test_diagnostic.py` | 16 kiểm thử không mạng |

## Kế hoạch yêu cầu

| Phép so | Dịch vụ | Yêu cầu |
| --- | --- | ---: |
| Chữ, mô hình × cách đọc | Omni, Qwen3-4B (Thinking) | 2 mốc đầu dùng chung + 4 mốc sau, × 2 cách đọc = 6 × 2 mỗi mô hình |
| Chữ–ảnh, mô hình × cách đọc | Omni, Qwen3-VL-4B-Instruct | 4 cảnh × 2 mốc × 2 cách đọc = 16 mỗi mô hình |
| Chọn nguồn | Clef | 4 cảnh × 3 ảnh = 12 |
| Chọn nguồn | Omni, cách kiểm giả thuyết | ảnh mới nhất, ảnh Clef chọn, đủ ba ảnh = 12; dùng chung đáp án khi Clef chọn ảnh mới nhất |

Tổng trần 80: Omni 40, Qwen3-4B 12, Qwen3-VL-4B 16, Clef 12. Mốc sau nhận nhận định ngắn, trạng thái và ID căn cứ của chính nhánh ở mốc đầu. Mốc đầu lỗi thì truyền giá trị rỗng và ghi `prior_status`. Mốc đầu chưa chạy thì mốc sau bị bỏ qua để chạy khi nối tiếp. Nhánh ảnh Clef chờ đủ 3 lượt chấm Clef. Quy tắc chọn: P(full) cao nhất trong các ảnh mà full không thua partial và unrelated; hòa thì lấy ảnh mới hơn; không có ảnh đạt thì về ảnh mới nhất. Lượt đủ ba ảnh giữ thứ tự trước, cạnh, trên.

## Giới hạn

| Mục | Giá trị |
| --- | --- |
| Sinh | Tham lam, seed 0, tối đa 2.048 token kể cả Thinking, tổng 8.192 |
| Ảnh | Tối đa 3 ảnh/yêu cầu, 1 MB, 1.048.576 điểm ảnh; PNG gốc, chuyển RGB, bộ xử lý mặc định của mô hình |
| Omni | H200, 4 lõi, 64 GiB; khởi động ≤ 900 s, mỗi lượt ≤ 300 s, pha mặc định 3.600 s (trần 7.200) |
| Đối chứng 4B | A10, 2 lõi, 16 GiB; khởi động ≤ 480 s, mỗi lượt ≤ 150 s, pha mặc định 1.800 s (trần 2.400) |
| Clef | Gọi trực tiếp, không Gateway; 45 s/lượt, ngân sách 24.000 token đầu vào, giữ chỗ 2.000/lượt |
| Dừng sớm | Hết lượt, hết giờ pha, hết ngân sách token hoặc 2 lỗi dịch vụ liên tiếp; yêu cầu còn lại ghi `skipped` |
| Container | `max_containers=1`, `retries=0`, `scaledown_window=30`; quá hạn chờ thì hủy và kết thúc container |

## Lệnh

Kiểm tại máy, không gọi dịch vụ:

```bash
python3 -B -m unittest experiments.m3_diagnostic.test_diagnostic
python3 -B -m experiments.m3_diagnostic.runner .local/m3-diagnostic/offline-02
python3 -B -m experiments.m3_diagnostic.score .local/m3-diagnostic/offline-02
python3 -B -m experiments.m3_diagnostic.runner --estimate [--engine hf] [--speed-from .local/m3-live-paired/trace.jsonl]
# Cần môi trường có transformers và Modal client; chỉ dùng tệp cấu hình, không dùng trọng số.
pixi run --manifest-path .local/m3d-template-env/pixi.toml \
  python -B -m experiments.m3_diagnostic.template_check .local/m3d-template-env/hf
```

Lead chạy dịch vụ từ gốc kho. Engine chọn bằng `M3D_ENGINE` (mặc định `vllm`, hoặc `hf`) và dùng chung cho cả ba mô hình. Trọng số Omni phải đã có trong Volume qua bước nạp của M3. Nhánh Clef đọc `CLOUDFLARE_ACCOUNT_ID` và `CLOUDFLARE_API_TOKEN` từ môi trường. Có thể chạy theo đợt rồi nối tiếp: yêu cầu đã gửi, kể cả lỗi, không gửi lại.

```bash
modal run -m experiments.m3_diagnostic.modal_app::cache          # nạp ~15,8 GiB trọng số đối chứng bằng CPU
M3D_ENGINE=vllm modal run -m experiments.m3_diagnostic.modal_app::main \
  --output .local/m3-diagnostic/live-01 --only clef,omni
M3D_ENGINE=vllm modal run -m experiments.m3_diagnostic.modal_app::main \
  --output .local/m3-diagnostic/live-01 --resume --only qwen3_4b,qwen3_vl_4b
python3 -B -m experiments.m3_diagnostic.score .local/m3-diagnostic/live-01
```

`--omni-seconds` và `--control-seconds` chỉnh hạn pha trong trần. Nối tiếp phải dùng cùng engine; manifest ghi từng đợt chạy.

## Dự toán

Giá niêm yết Modal kiểm ngày 15/12/2026: H200 0,001386 USD/s, A10 0,000275 USD/s, 0,0000131 USD/lõi/s, 0,00000222 USD/GiB/s. Volume miễn phí đến 1 TiB/tháng nên thêm ~15,8 GiB đối chứng không phát sinh phí lưu trữ theo bảng giá. Tốc độ sinh và thời gian nạp dưới đây là giả định chưa đo; kỳ vọng dùng 1.500 token đầu ra cho mô hình Thinking và 400 cho Qwen3-VL Instruct. Trần tính theo hạn pha mặc định cộng 90 s giữ và hủy container.

| Engine | Omni kỳ vọng | Đối chứng kỳ vọng | Tổng kỳ vọng | Trần theo hạn pha |
| --- | ---: | ---: | ---: | ---: |
| vLLM (80 và 60 token/s, nạp 600 và 180 s) | 2,50 USD | 0,32 USD | **2,82 USD** | **7,11 USD** |
| transformers (15 và 30 token/s, nạp 300 và 90 s) | 5,83 USD, hết hạn pha trước khi xong 40 lượt | 0,40 USD | 6,23 USD | 7,11 USD |

Clef: kỳ vọng ~13.200 token (~180 neuron), trần 24.000 token (~327 neuron), dưới 10.000 neuron miễn phí/ngày; tỷ lệ neuron lấy theo dự toán M3. Chưa gồm dựng ảnh container, CPU nạp trọng số đối chứng (tối đa ~0,04 USD với trần 900 s) và lượt kiểm kỹ thuật. Chạy lại `--estimate --speed-from` với vết thật của lượt ghép M3 trước khi gửi.

## Định dạng kết quả

Thư mục đầu ra là mới, quyền chỉ chủ sở hữu.

- `manifest.json`: schema `m3-diagnostic-run-v1`, cờ mô phỏng, băm giao thức, băm manifest và tệp của gói, mô hình kèm revision, trần lượt và hạn pha, cấu hình sinh, cấu hình Clef, lời nhắc hệ thống của từng họ × cách đọc, băm mã, và danh sách `runs` (giờ bắt đầu, git HEAD, `only`, hạn pha, engine, pin, phần cứng).
- `trace.jsonl`: một dòng mỗi khóa yêu cầu `<dịch vụ>|<text|image|rank>|<direct|hypothesis|coverage>|<ca hoặc nhóm>|<mốc>`. Trường chính: `status` (`ok`, `format_error`, `model_error`, `service_error`, `skipped`, `reused`), `request` đúng như đã gửi với ảnh thay bằng SHA-256 và cỡ, `request_sha256`, `prior` và `prior_status`, `raw` nguyên văn kể cả phần suy nghĩ, `answer` đã kiểm khuôn, `unknown_ids`, `error`, `usage` (token vào/ra, thời gian sinh, `wall_ms`, lần đầu có thời gian nạp, GPU, phiên bản gói, `finish_reason` với vLLM), `selection` cho nhánh Clef, `result` gồm `choice` và ba xác suất cho Clef.
- `summary.json`: theo dịch vụ, số trạng thái, số yêu cầu đã gửi, token, giây thực, giây sinh, giây nạp, ước tính USD theo giá niêm yết của thời gian chờ thực, neuron Clef.
- `score.py` thêm `blind.jsonl` (thứ tự xáo, không có mô hình hay cách đọc), `blind-key.local.json` để ghép sau khi chốt chú giải, và `scores.local.json`: điểm trạng thái, hành động và ID dẫn phần chữ; đạt theo cặp; điểm từng trục, diễn tiến (sửa đúng, giữ đúng, giữ sai, đảo kết luận đúng) và điều kiện dẫn I1, I2 ở mốc sau; độ phủ ảnh đã chọn, đúng tình cờ khi thiếu góc; số tốt hơn/ngang/kém hơn cho từng phép so. Giải thích đích, vai, giá trị, phạm vi và căn cứ tương đương cần chú giải người trên bản mù.

## Chênh cấu hình đã biết

- Giao thức chỉ nêu ký hiệu `+/-/0/?`. Lời nhắc ảnh thêm chiều dấu: tâm vật được hỏi so với tâm vật mốc. Lời nhắc chữ thêm nghĩa ba trạng thái theo đúng thứ tự câu hỏi. Chỉ dẫn Clef thêm quy ước màu trục giống Omni.
- Omni và Qwen3-VL cùng ra 484 token mỗi ảnh 720×720 với bộ xử lý mặc định; lời nhắc dài nhất 1.767 token. Bộ xử lý ảnh nhanh được nạp mặc định ở transformers 4.57.
- Qwen3-4B ở đây dùng BF16 bản `Qwen/Qwen3-4B` `1cfa9a72…`, khác GGUF Q4_K_M của M1/M2. Qwen3-VL-4B-Instruct dùng `ebb281ec…`. Omni chạy H200, đối chứng chạy A10; độ chính xác BF16 cho cả ba.
- Pin vLLM lấy theo hướng Lead đang thử ở M3 (`vllm==0.14.1`, `transformers==4.57.6`); pin transformers giữ bản M3 đã commit. Cả hai được ghim riêng tại đây.

## Chưa kiểm

Chưa nạp trọng số hay sinh trên GPU, chưa dựng ảnh container, chưa gọi Clef với câu hỏi độ phủ. Đường vLLM chỉ kiểm bằng mô-đun giả; đường transformers lặp lại cách của M3 mà lượt ghép đầu đã lỗi dịch vụ chưa rõ nguyên nhân. Tốc độ, thời gian nạp, số token Clef mỗi ảnh và chi phí thực chờ lượt thật.
