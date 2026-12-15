# M3 · Đối chiếu Clef và Qwen Omni trong Lab

M3 dùng bốn ca chéo chữ–ảnh hư cấu đã có, theo cùng diễn tiến gửi bảng, gửi yêu cầu, thu quyền ảnh và cấp lại. Chế độ `both` dùng cùng nội dung, cùng thứ tự sự kiện, cùng phiên bản Qwen Omni và cùng giới hạn bốn phần nguồn, tối đa hai ảnh. Vết ghi SHA-256 của nội dung từng ca. Nhánh `control` chọn nguồn theo cách tìm của M1 với từ khóa lấy từ tin mới nhất. Nhánh `clef` bổ sung điểm cho các cặp chữ–ảnh, ưu tiên một nguồn ủng hộ và một nguồn trái chiều, rồi lấp chỗ trống theo cùng cách tìm. Bốn ca ngắn có thể mở cùng tập nguồn ở cả hai nhánh, nên chỉ dùng để kiểm tích hợp.

Mỗi liên hệ giữ toàn bộ tham chiếu gồm phiên Lab, bản tin, phần và lần giao. Sửa tin hoặc thu quyền xóa liên hệ và nhận định trước phụ thuộc vào nguồn cũ. Qwen đọc nguồn gốc và có thể xem lại nhận định trước nếu đủ phần nguồn của nhận định ấy trong lượt hiện tại. Điểm Clef chỉ ảnh hưởng chọn nguồn. Vết `s2` giữ nhận định, cách hiểu khác, căn cứ, phản chứng và đề xuất hành động. Lab hiển thị câu theo mẫu sau khi kiểm mã nguồn còn quyền. Thẻ cũ có thể vẫn hiện sau lỗi suy luận nếu các phần nguồn của nó vẫn còn quyền. Nếu nguồn thay đổi khi yêu cầu đã gửi, Lab loại kết quả muộn khi nhận lại.

## Lệnh chạy

Chạy từ gốc kho và dùng một thư mục đầu ra mới. Lệnh kiểm cục bộ dùng phản hồi mô phỏng và đọc trạng thái cửa sổ người nhận qua HTTP nội bộ.

```bash
python3 -m unittest experiments.m1.test_m1 experiments.m2.test_m2 experiments.m3.test_m3
python3 -m experiments.m3.run .local/m3-offline --mode both
```

Lead dùng hai lệnh dưới đây sau khi kiểm quyền GPU, hạn mức và dự toán với workspace thực. Dùng Modal CLI 1.7.0 và hồ sơ đã kiểm. Nhánh `clef` và `both` đọc `CLOUDFLARE_ACCOUNT_ID` và `CLOUDFLARE_API_TOKEN` từ môi trường cục bộ. `control` chỉ gọi Qwen Omni. Lượt chạy tạm thời dùng `modal run` và một container GPU; bước nạp CPU chạy riêng. Chương trình lưu `manifest.json`, `trace.jsonl` và `summary.json`, giữ vết dở nếu dịch vụ lỗi. Lượt chạy chỉ nhận bốn ca kỹ thuật này.

```bash
modal run -m experiments.m3.modal_app::cache
modal run -m experiments.m3.modal_app::main --mode both --output .local/m3-live-paired
```

## Phiên bản, tài nguyên và chi phí dự kiến

- **Clef.** Workers AI dùng ID `@cf/cloudflare/clef-omni`. Trọng số công khai ở `Cloudflare/clef-omni`, giấy phép Apache 2.0. API công bố tên mô hình trên phản hồi và không cung cấp mã băm của bản đang phục vụ. Tài liệu ghi cửa sổ 64.000 token và tối đa 1.024 token mỗi ảnh. [Hợp đồng Workers AI](https://developers.cloudflare.com/workers-ai/models/clef-omni/) · [Giấy phép Clef](https://huggingface.co/Cloudflare/clef-omni/blob/main/LICENSE)
- **Qwen.** `Qwen/Qwen3-Omni-30B-A3B-Thinking` ghim `2f443cfc4c54b14a815c0e2bb9a9d6cbcd9a748b`, giấy phép Apache 2.0. Hub ghi 63,44 GB lưu trữ, khoảng 59,1 GiB. Bảng của tác giả ghi 68,74 GB cho clip 15 giây và 77,79 GB cho 30 giây với BF16 và FlashAttention 2. Các số đó không đo cấu hình chữ–ảnh này. Chọn một H200 141 GB để có dư địa cho BF16, vLLM, xử lý ảnh và bộ đệm sinh. Giới hạn thử là 8.192 token tổng, tối đa 2.048 token sinh, lô một mẫu, chỉ xuất chữ. Container ghi GPU, dung lượng GPU, thời gian nạp và thời gian xử lý khi có lượt thật. [Phiên bản Qwen](https://huggingface.co/Qwen/Qwen3-Omni-30B-A3B-Thinking/tree/2f443cfc4c54b14a815c0e2bb9a9d6cbcd9a748b) · [Số đo của tác giả](https://huggingface.co/Qwen/Qwen3-Omni-30B-A3B-Thinking#gpu-memory-requirements) · [API Transformers 4.57.1](https://huggingface.co/docs/transformers/v4.57.1/model_doc/qwen3_omni_moe) · [GPU Modal](https://modal.com/docs/guide/gpu)
- **Modal.** Mức niêm yết kiểm ngày 15/12/2026 là **0,001386 USD/giây H200**, **0,0000131 USD/giây mỗi lõi vật lý** và **0,00000222 USD/GiB/giây RAM**. Dự trù ban đầu trước khi đổi bộ chạy là **2,04 USD** cho 1.290 giây tài nguyên GPU, gồm 1.200 giây hạn chạy, 30 giây giữ container và 60 giây dự phòng hủy. Phép tính dùng trọn bốn lõi vật lý và 64 GiB RAM. Nạp trọng số một lần trên CPU có trần 900 giây thực thi, ước khoảng **0,04 USD**. Cộng lại dự trù **2,10 USD** tiền chạy và nạp, trước credit. Bảng giá Volume là **0,09 USD/GiB/tháng** ngoài phần miễn phí công bố; khoảng **5,33 USD/tháng** nếu toàn bộ 59,1 GiB chịu phí. Giá dự trù không phải trần hóa đơn của workspace. [Bảng giá Modal](https://modal.com/pricing)
- **Nạp, xếp hàng và chờ.** Nạp vào Volume chạy trên CPU trước, có dấu hoàn tất sau khi tải đúng bản. GPU chỉ nạp từ Volume. Khởi động container tối đa 480 giây, mỗi lần suy luận tối đa 90 giây, chờ một lần từ máy không quá 620 giây và chịu hạn chung 16 phút. Thời gian xếp hàng chưa cấp container được ghi trong thời gian chờ từ máy; dự trù tính bảo thủ toàn bộ khoảng chờ như tài nguyên đã cấp. Không đặt tự thử lại. Khi hết thời gian chờ, chương trình yêu cầu hủy và kết thúc container. Thời gian tải trọng số, nạp lên GPU, lịch cấp H200 và chi phí thực chưa được đo. [Thời hạn Modal](https://modal.com/docs/guide/timeouts) · [Khởi động và chi phí giữ container](https://modal.com/docs/guide/cold-start) · [Hủy lời gọi](https://modal.com/docs/sdk/py/latest/FunctionCall#cancel)
- **Cloudflare.** Dự kiến 12 lần chấm cặp cho bốn ca, trần chương trình 32 lần gọi và 160.000 token đầu vào (khoảng **2.182 neuron**, tương đương **0,024 USD** trước miễn phí). Mỗi lần gọi giữ dự phòng theo cửa sổ ngữ cảnh; dừng nếu thiếu số đo token. Mức công bố miễn phí là **10.000 neuron/ngày**, dùng chung trong tài khoản. Phần còn lại chưa xác nhận. [Giá và hạn mức Workers AI](https://developers.cloudflare.com/workers-ai/platform/pricing/)

## Lượt thật sau D47

Người dùng xác nhận hạn mức miễn phí. Lần đầu ở `.local/m3-live-paired` dùng Transformers trên H200, chạm hạn 90 giây ở lượt đầu. Vết giữ lỗi và lần chấm Clef đã thực hiện. Lần tiếp theo dùng thư mục mới `.local/m3-live-vllm`, [vLLM 0.14.1](https://docs.vllm.ai/en/v0.14.1/models/supported_models/), Transformers 4.57.6, BF16, nhiệt độ 0, seed 0, không đổi mô hình, ca, lời nhắc hoặc trần sinh. Giảm hạn chung xuống 960 giây. Thời gian tính từ khi vào hàm chính, gồm chờ nạp. GPU và bộ nhớ tính theo cách trên cho 1.050 giây kể cả dự phòng tương đương khoảng 1,66 USD credit.

Chạy `python3 -B -m experiments.m3.audit_pair .local/m3-live-vllm` để đếm vết có phản hồi và so ID nguồn từng cặp. Cùng ID chưa bảo đảm cùng nhận định trước. Nếu tất cả nguồn đều lọt trong giới hạn đọc, phép này không thể chứng minh Clef giúp chọn nguồn. Phép chẩn đoán riêng giới hạn một ảnh mới kiểm được khác biệt đó.
