# Hậu kiểm D18 · Biên cụm chỉ người tại S

**Chấp nhận kết quả phát triển tại `8c1af98`.** Trong 7 ô chính, cách thu hẹp xác định đúng **5/6 đoạn có chữ** và giữ rỗng đúng **1/1 ô không có cụm chỉ người**. Ba đoạn đúng mà cả hai đối chứng bỏ lỡ đáp ứng điều kiện đã đăng ký. Không thấy sai lệch làm thay đổi điểm hoặc phán quyết. Đây là kết quả về ranh giới đoạn chữ trên dữ liệu đã mở. [Đăng ký `644322b`](tien-kiem-bien-cum-S.md) · [Báo cáo được kiểm](ket-qua-bien-S.md) · [Vết dự đoán đã lưu](../../../experiments/exp018/bien_s/vet.json)

## Nguồn của bảng từ và mẫu số

Từ commit khóa `843c900`, Reviewer tách từ độc lập trên S của 9 ca dev EXP-018 và các sự kiện tin nhắn đọc được trong EXP-005 `development`. Chỉ giữ từ xuất hiện ngay sau “nhờ” và một đại từ thuộc danh sách công khai hoặc từ đầu của đại từ đó. Sáu từ tái tạo khớp chính xác danh sách trong vết. **Giữ** xuất hiện 6 lượt ở nguồn EXP-018; **chuyển, chọn, dùng, làm, xem** lần lượt xuất hiện 4, 2, 4, 2, 12 lượt ở EXP-005. Số lượt có thể gồm câu lặp. Mã lập bảng không dùng EXP-005 `development-v2`, EXP-006 hoặc 16 S chấm. Không có S chấm trùng toàn văn với văn bản nguồn lập bảng. Ca “nhờ bạn chuyển” dùng một cụm đã có trong nguồn, phù hợp với mục đích kiểm tái sử dụng. [Mã lập bảng và chọn nguồn](../../../experiments/exp018/bien_s/run_dev.py#L16) · [Chi tiết nguồn cho từng từ](/home/g3m/OpenBot/Shared/EXP-018-D18/bien-s-8c1af98/cham.json)

Đối chiếu 20 ca EXP-018 với phiếu cũ cho 16 S khác chữ. Các bản trùng có cùng bảng người, bản nguồn và nhãn tại S. Vết chứa đủ 16 S cùng đúng hai tin phụ theo mã ca và mã sự kiện. Hai tin phụ chỉ chấm vai phải, không có bảng người. Tin “Tổ ảnh” có mã quan sát O06; nguồn gốc không cấp số phiên bản và vết giữ giá trị null. Bảy ô chính gồm năm ô lạ trên năm S và hai ô phụ. Năm ô đầu cũng có mặt trong 32 ô của 16 S, nên hai mẫu số không cộng với nhau. Đã kiểm từng khoảng [đầu, cuối) bằng phép cắt nguyên văn Unicode. [Phiếu gốc EXP-018](/home/g3m/OpenBot/Shared/EXP-018-D18/lo-6760c72/gold.json) · [Tin phụ EXP-005](../../../experiments/fixtures/exp005/development-v2/cases.jsonl#L32) · [Tin phụ EXP-006](../../../experiments/fixtures/exp006/development/cases.jsonl#L42)

## Tái chấm

| Trên 7 ô chính | Giữ rỗng bên lạ | Lấy vùng thô | Thu hẹp |
|---|---:|---:|---:|
| Đoạn chính xác / 6 ô có cụm | 0 | 2 | 5 |
| Rỗng đúng / 1 ô không nêu người | 1 | 0 | 1 |
| Bỏ sót đoạn có chữ | 6 | 0 | 1 |
| Đoạn khẳng định lấn sang việc | 0 | 4 | 0 |
| Gán cả việc thành người ở ô không nêu người | 0 | 1 | 0 |
| Tổng quyết định đúng / 7 | **1** | **2** | **6** |

- **Biên trái.** Hai ô “người còn lại” ở vai người nhờ khớp [34,47) và [74,87) ngay từ vùng thô, nên không được tính là lợi ích riêng của bước thu hẹp.
- **Biên phải.** Hai ô “người còn lại” ở vai người được nhờ khớp [45,58) và [82,95) khi dừng trước chữ “giữ”. Ô “bạn” khớp [34,37) khi dừng trước “chuyển”. Đây là cả ba lần thắng đồng thời hai đối chứng. Bốn ô ở hai phía dùng cùng cách viết “người còn lại”.
- **Biết khi nào giữ ngỏ.** Với Loan, vùng [29,77) bao trọn đoạn chuẩn [29,55) nhưng gồm cả “cất những cái loa nhỏ”. “đi” và “cất” đều ngoài bảng. Không khẳng định đoạn là một lần bỏ sót theo phiếu; vẫn còn vùng cho bước sau xem xét. Với “Tổ ảnh nhờ để nguyên dấu giờ”, vùng [11,28) chỉ chứa việc. Thu hẹp giữ đoạn rỗng đúng. Cả sáu đoạn có người đều nằm trong vùng ứng viên. [Từng ô, khoảng chữ và loại lỗi](/home/g3m/OpenBot/Shared/EXP-018-D18/bien-s-8c1af98/cham.json)
- **Hồi quy và danh tính.** Trên 32 ô của 16 S, ba phương án lần lượt đúng 27, 29 và 31 đoạn. Cả ba giữ đủ 22/22 đoạn cũ đúng và lấy lại 5/5 đoạn quen. Không kéo người từ phần dẫn vào vai, không đảo hai vai của cặp chủ động/bị động, không thêm ID thiếu căn cứ. Cả ba có cùng 32/32 ID đúng, gồm **18 ID có người và 14 giá trị null**. Trường ID được lập chung trước khi thu hẹp. Bước thu hẹp không tạo thêm danh tính. [Mã hai phía và cách gán ID](../../../experiments/exp018/bien_s/read_s.py#L50)

## Điều có thể kết luận về tác nhân

Vết cho thấy ở câu do **Ngân gửi**, hệ có thể giữ **Loan** ở vai người nhờ và để ngỏ người được nhờ. Đây là dữ kiện dùng được nếu bước soạn thẻ về sau cần phân biệt người kể với người thực hiện. Cả ba phương án đã giữ được Loan. Riêng ba lần thu hẹp thắng hai đối chứng đều cải thiện vị trí cụm mà ID vẫn rỗng. Không có cảnh báo nào được sinh hoặc chấm trong phép này. Do đó chưa có số đo về gán đúng tác nhân trên thẻ, giảm báo nhầm hay hiểu một lời dặn là lời dặn. EXP-017 đã ghi nhận thẻ dẫn đúng tin mà vẫn trình bày sai hành vi; V1 lấy tên từ ứng viên và ghép vào câu “đề nghị”. Muốn kết luận về thẻ phải đối chiếu cả tác nhân **và** hành vi trên thẻ với nguồn, kể cả trường hợp người gửi đang thuật lời người khác. [Kết quả EXP-017](../EXP-017-integrated-v1/results.md#L23) · [Đường soạn thẻ V1](../../../experiments/integrated/v1.py#L252)

Mã khóa là commit cha trực tiếp của kết quả. Tệp vết có SHA-256 `5fdc775f52e59138ab70d8ad837f9042e83d50c5d48b5b331cbbabc2ba385950`. Hậu kiểm chỉ đọc các byte đã lưu, không nhập hay gọi bộ dự đoán. Con số 0,03 giây cho lượt chạy là số tác giả báo; vết JSON không có trường thời gian hay bộ đếm số lượt nên riêng vết không xác thực độc lập hai thông tin vận hành ấy. Không phát hiện sai lệch về nguồn hay điểm chấm.

Để tái kiểm từ hiện vật đã mở, chạy hai lệnh trong thư mục chứa [mã chấm độc lập](/home/g3m/OpenBot/Shared/EXP-018-D18/bien-s-8c1af98/cham_lai.py). Đầu ra đã đối chiếu trùng từng byte.

```sh
python3 -B cham_lai.py | cmp - cham.json
sha256sum cham.json
```

SHA-256 của điểm tái chấm là `c6e17c5755202f7b615af5a0b983bfc9f185ff775de94308fdf7f2b62d30a707`. **Phán quyết D18: chấp nhận trong phạm vi chẩn đoán dev.**
