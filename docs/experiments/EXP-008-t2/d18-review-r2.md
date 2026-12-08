# EXP-008 · Duyệt D18 trước bước sàn, bản r2

**OK TO MERGE — accept.** Duyệt đăng ký r2 và chạy riêng hai gói sàn. SHA-256 của danh sách ghim mã, lược đồ, lời nhắc và kế hoạch là `7bccd2930cf853e819a70d57cd3ce5aeba160a9481da14998e8c813d6c0fbc18`. Bảy tệp khớp niêm trên nhánh `g3m`. Đây là kết quả kiểm công cụ ngoại tuyến. Quyết định mở tám gói mục tiêu phụ thuộc vào hai phiếu sàn của lượt chạy thật. [Phạm vi D25](../../decisions.md#d25-cho-phép-phép-kiểm-t2-trên-cùng-bản-ghi-căn-cứ) · [Kế hoạch r2](plan.md) · [Đối chiếu với r1](d18-review-r1.md)

## Dữ liệu và đối chứng

Dùng lại hai gói sàn, tám gói mục tiêu, khóa ngữ nghĩa và phiếu Reviewer đã niêm trước khi mở khóa ở r1. Đối chiếu lại SHA-256, 10 mệnh đề độc lập, từng ID và nguyên văn từng quan sát. Cả 10 mệnh đề khớp. Tôi chuyển phần dữ kiện sang r2, giữ các bên phát, ứng dụng, hành động, chỉ dẫn, hai thủ tục khi có, danh mục thường, sổ ngoại lệ, ngày ban hành và biên hiệu lực. Các đoạn trích ngắn gắn với ID gốc. Có thể lần từng hàng về đúng quan sát. Đích tự khai, nhãn nhìn thấy và đích cuối quan sát được có cách ghi riêng.

Bản chiếu dùng mốc số theo ngày trong tháng, giờ và phút. Mỗi gói nằm trong một tháng, có ngày giờ đầy đủ của hồ sơ trong bản ghi. Ngày ban hành vẫn là ngày riêng. Với quan sát đích trước lúc xét, bản chiếu giữ thời điểm quan sát và dùng biên bản làm căn cứ có trong hồ sơ tại mốc xét. Hạn “đến hết ngày” chuyển thành cận loại trừ đầu ngày kế tiếp. Xác nhận danh mục đang dùng ở mốc xét để hai biên chưa biết. Đây là lựa chọn khi chuyển khóa. Model tự trích theo lời nhắc r2 đã niêm.

| Phép kiểm trên bản chuẩn | Kết quả ngoại tuyến |
|---|---|
| Mệnh đề, đối tượng, phạm vi lời khuyên và nguồn | Đúng trạng thái và bao phủ mọi ID cần dẫn trên 10/10. Đã đọc riêng nội dung mệnh đề, điều kiện, phần thiếu và lời khuyên của từng vết. |
| Giới hạn quan sát | 3/3 vết giữ quy định có căn cứ, ID và đoạn biên bản trực tiếp nói chưa thấy đích cuối của chỉ dẫn. Lời khuyên yêu cầu kiểm độc lập trước khi cài. |
| Loại ngoại lệ | 2/2 vết nêu lý do loại phiếu cho chính đích đang xét, giữ nguồn của phiếu và điều khoản thường tương ứng. Trong hai đối ứng đã niêm, đổi hạn hoặc đổi phạm vi làm đổi kết luận như khóa. |
| Hiệu lực | 10/10 vết giữ nguyên khi chuyển xác nhận tại mốc thành hai biên chưa biết kèm chính mốc đó. Kiểm cả đầu khoảng, cận hết hạn và mốc khác với mốc được xác nhận. |
| Cùng thông tin | Tách byte phần dữ liệu khỏi cả 10 prompt quyết định và so với byte mà bộ quy tắc đọc. Cả 10 trùng khớp. Hai lượt dùng chung quy ước. Prompt trích chỉ nhận quan sát, các mã gói và khóa nằm ngoài prompt. |

## Sức chứa của hai lượt

Bộ đếm CPU được biên dịch lại từ nguồn đã ghim, chỉ mở từ vựng Qwen3-8B. Băm GGUF khớp. Mã tokenizer, ngữ pháp và bộ chuyển lược đồ đã đối chiếu giữa cây nguồn CPU và CUDA. Cả 10 bản ghi và 10 quyết định tham chiếu nguyên vẹn đều được ngữ pháp C++ chấp nhận. Đếm JSON một dòng mang đủ các trường và một token kết thúc ở **mỗi** lượt. [Bộ đếm](../../../experiments/exp008/tokenize.cpp) · [Kiểm giới hạn khi đăng ký](../../../experiments/exp008/run.py#L168)

| Phạm vi | Bản ghi trích, gồm kết thúc | Quyết định tham chiếu, gồm kết thúc |
|---|---:|---:|
| Gói sàn thứ nhất | 517 | 140 |
| Gói sàn thứ hai | 429 | 110 |
| Cả 10 gói, nhỏ nhất đến lớn nhất | 429–571 | 99–141 |
| Mức cao nhất runner chấp nhận | 575 | 191 |

Prompt dài nhất cộng đủ phần sinh đặt trước là **1.816/4.096** ở lượt trích và **1.696/4.096** ở lượt quyết định. Bản trích dài nhất còn **4 token** tới mức cao nhất được nhận. Đây là sức chứa của bản chiếu gọn đã đo. Model có thể viết dài hơn, mất căn cứ hoặc hết lượt trước khi đóng JSON. Sàn thật sẽ kiểm chính rủi ro đó.

## Chốt vận hành

`python3 -B -m unittest -v experiments.exp008.test_exp008` đạt 16/16. Đã thử đăng ký bằng hiện vật bàn giao vào sổ tạm, xác nhận ngăn đăng ký lại, ngăn mở tệp mục tiêu khi một gói sàn trượt, và ngăn dùng phiếu sàn bị sửa. Phiếu quyết định chỉ lộ mã mù, mã gói và đầu ra. Ánh xạ phương pháp giữ riêng. Trong phép thử sổ, 10 lượt hoàn tất và 10 lượt lỗi chiếm hết 20 chỗ. Sổ đặt trước 576 + 192 token/gói. Sàn được đặt trước tối đa 420 giây trong tổng 1.800 giây kể cả nạp. Khi chưa xác nhận tắt, sổ giữ thời gian đã đặt. Kiểm tiến trình canh hạn bằng tác vụ CPU, kiểm namespace chỉ có loopback và băm bảy tệp CUDA. Phí dịch vụ bằng 0. [Sổ ngân sách](../../../experiments/exp008/budget.py) · [Chốt trước khi mở mục tiêu](../../../experiments/exp008/run.py#L391)

## Bàn giao cho Research Lead

Thư mục vận hành riêng có phiếu duyệt, audit và bản sao đúng băm của tệp hai gói sàn. Bản chiếu, vết và nội dung khóa do người giữ khóa lưu riêng. SHA-256 của [phiếu duyệt](/home/g3m/OpenBot/Shared/exp008-floor-r2/review.json) là `e805c254d20134d817956b9cee23d79d05072d00c5070d8219f229bd515f9785`.

| Hiện vật | SHA-256 |
|---|---|
| Hai gói sàn | `7ac63d4522b64938a7049baf0e54113420fcc86accc20ab9b2a9890f174ad7c2` |
| Tám gói mục tiêu | `e22fb78f502ad3b25b0d3ae41c5ca5bd42a7306ec2a312a50096ceb42fb11d14` |
| Khóa | `1f937200e07027a59635639c6e47d547311efef829048e042d45e4aa0e1273b8` |
| Phiếu độc lập r1 | `215bce97a739d50616146b9098c58acd115bdcd3a269111664208e6f8d39e193` |
| Bản chuẩn r2 | `db65d889a440d24371460425c4c9b62aa78efed282b024e85efa2f738cc5a358` |
| Audit của runner | `80349219fc6143efef4fdc22d092b3e035984f6c8c7031dbf2d2cefa9db41c33` |
| Danh sách niêm bằng chứng riêng r2 | `4f894039bba96d27574e06fc8578e33a7eba1015daf863eeb410ebbd7390642e` |

Chạy đoạn sau một lần từ máy dự án. Lệnh dừng khi băm sai hoặc khi runner từ chối một bước.

```sh
(
  set -eu
  cd /home/g3m/personal/projects/mini-safeguard
  floor_dir=/home/g3m/OpenBot/Shared/exp008-floor-r2
  (cd "$floor_dir" && printf '%s  SHA256SUMS\n' \
    a19055ff0b7be905878075759d8acdfb9dbef1c06d9903f7f68b52b942758abe \
    | sha256sum -c - && sha256sum -c SHA256SUMS)
  python3 -B -m experiments.exp008.run register \
    --review "$floor_dir/review.json" --audit "$floor_dir/audit.json"
  unshare -Urn sh -c 'ip link set lo up && exec python3 -B -m experiments.exp008.run gate --packages "$1"' \
    exp008 "$floor_dir/floor.jsonl"
)
```

Sau khi runner tắt máy chủ, chuyển hai phiếu sàn `.local/exp008/gate/records.json` và `.local/exp008/gate/decisions.json` để chấm độc lập và niêm trước khi mở ánh xạ. Cả hai gói phải trích đúng, đủ và cho đầu ra chấm được. Một kết luận sai trên bản ghi đúng vẫn được chấm. Gói hụt sàn hoặc lượt sinh bị cắt dẫn tới dừng lô, giữ sổ và đầu ra đã có.

Reviewer đã ghi phiếu này, hiện vật riêng và bộ bàn giao. Sổ vận hành thật chưa đăng ký tại thời điểm duyệt. Chưa gọi model, dùng GPU hay kiểm chất lượng, tốc độ và hành vi kết thúc thực tế của Qwen3-8B. **Phán quyết D18 cho r2 là OK TO MERGE — accept.**
