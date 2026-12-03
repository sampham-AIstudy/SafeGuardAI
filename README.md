# mini-safeguard

SafeGuard là đồ án nghiên cứu về đánh giá rủi ro lừa đảo trong hội thoại nhắn tin. Hệ thống được thiết kế như một engine cung cấp dưới dạng dịch vụ để các ứng dụng nhắn tin tích hợp. Ứng dụng tích hợp gửi những tin nhắn và tệp mà nó được phép chia sẻ; SafeGuard đánh giá hội thoại và trả về cảnh báo kèm nguồn. Cách hiển thị cảnh báo do ứng dụng tích hợp quyết định.

Kiến trúc đích vẫn đang được nghiên cứu. Mã hiện có là implementation thử nghiệm, chưa phải kiến trúc đã được chọn.

## Tài liệu

| Tệp | Nội dung |
|---|---|
| [docs/current-system.md](docs/current-system.md) | Những gì mã hiện tại làm được, đã được kiểm thử hoặc quan sát tới đâu, và các giới hạn đã biết |
| [evaluation/datasets.md](evaluation/datasets.md) | Sổ đăng ký dữ liệu đánh giá: nguồn, phiên bản, giấy phép, cách truy cập |

## Môi trường

Yêu cầu Linux x86-64 và [Pixi](https://pixi.sh). Python và các thư viện được khoá trong `pixi.toml` và `pixi.lock`.

| Môi trường | Thêm gì |
|---|---|
| `default` | Python 3.14, jsonschema, google-genai (kéo theo httpx) |
| `qr` | Pillow, zxing-cpp |
| `evidence` | `qr` + PDFium |
| `media` | `evidence` + Tesseract, FFmpeg |
| `speech` | `media` + whisper.cpp, pocketsphinx, flite |

```sh
pixi install --locked                  # môi trường default
pixi install --locked -e speech        # đầy đủ nhất
pixi run checks                        # bộ check có chặn truy cập dữ liệu benchmark
```

Check nhận dạng giọng nói cần Whisper Tiny ([upstream](https://huggingface.co/ggerganov/whisper.cpp/blob/5359861c739e955e79d9a303bcbc70fb988958b1/ggml-tiny.bin), SHA-256 `be07e048e1e599ad46341c8d2a135645097a538221678b7acdd1b1919c6e1b21`). Đặt tệp tại `.local/models/ggml-tiny.bin`, rồi chạy check với `SAFEGUARD_TEST_SPEECH_MODEL=$PWD/.local/models/ggml-tiny.bin .pixi/envs/speech/bin/python -I -B tests/run_checks.py`.

Kết quả check được lưu trong `.local/runs/checks/`. Thư mục `.local/`, dữ liệu benchmark và mọi tệp key đều nằm ngoài git (xem `.gitignore`).

## Chạy thử

Dịch vụ v1 dùng câu trả lời soạn sẵn, không gọi nhà cung cấp model nào:

```sh
mkdir -p .local/runtime
PYTHONPATH=src .pixi/envs/default/bin/python -B -m safeguard.service \
  --synthetic-fixtures --state-dir .local/runtime/service-fixture --port 8791
```

Demo nhắn tin dùng phản hồi soạn sẵn:

```sh
PYTHONPATH=src .pixi/envs/default/bin/python -B -m safeguard.partner_demo \
  --state-dir .local/runtime/partner-demo --port 8765
```

Demo này có thêm chế độ gọi Gemini (`--gemini-key-file`) và Jev (`--jev-key-file`, `--jev-max-calls`). Cả hai chế độ gửi nội dung hội thoại tới nhà cung cấp bên ngoài, nên chỉ dùng với dữ liệu tổng hợp.

## Mã nguồn

- `src/safeguard/`: mã ứng dụng.
- `tests/`: các check thành phần và hợp đồng, dùng dữ liệu tự soạn.
- `evaluation/audits/`: bằng chứng audit dữ liệu ngày 2026-11-07/08, gồm khoá phiên bản nguồn và bản sao mã tham chiếu upstream.
