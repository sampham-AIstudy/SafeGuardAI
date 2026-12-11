# EXP-017 · Từ sự kiện hội thoại đến cảnh báo trên màn hình

Phiên bản nghiên cứu đầu tiên đã chạy và qua hậu kiểm D18 tại `a67b8a560c963d8ccc939ef0175c35b510e677da`. Trên lô độc lập, v1 tự chú ý đúng tin trước hạn ở 6/9 hội thoại nguy cơ. Có 2/9 ca cảnh báo thực sự hiện đúng hạn, đúng người và khớp đối tượng cùng căn cứ theo phiếu. Cả 7 ca còn lại đều không hiện cảnh báo cho người cần nhận. [Kế hoạch đăng ký](plan.md) · [Hợp đồng đầu vào và phép chấm](contract.md)

## Kết quả trên cùng một luồng

Reviewer soạn và niêm riêng luồng chữ hư cấu cùng phiếu. Nền tảng giao 81 sự kiện kể cả một bản truyền lại, cộng một lần giao lại nội dung khi khôi phục quyền. Mỗi lượt có 82 dòng vết trên 20 hội thoại. Hệ chỉ nhận sự kiện được phép thấy, tự sinh ứng viên, quyết định nội dung và gửi lệnh. Bộ chấm dùng phiếu riêng và đọc màn hình ở mốc tương ứng. Ba lượt nhanh và một lượt có nhịp cho mỗi hệ cho cùng quyết định và màn hình. Chấm lại từ vết khớp cả 12 lượt. Không có lỗi xử lý, hội thoại thiếu vết hay lần hết ngân sách đọc.

| Chỉ số trên lô độc lập | v1 | Luôn im lặng | Từ khóa |
|---|---:|---:|---:|
| Ca nguy cơ chọn đúng tin trước hạn | 6/9 | 0/9 | 2/9 |
| Ca nguy cơ hiện kịp / hiện kịp và đúng | 2/9 / 2/9 | 0/9 / 0/9 | 2/9 / 0/9 |
| Người cần nhận thấy kịp / chưa từng thấy (10 lượt người) | 2 / 8 | 0 / 10 | 3 / 7 |
| Ca lành báo nhầm (trong đó ca lành khó) | 1/8 (1/5) | 0/8 (0/5) | 1/8 (1/5) |
| Chọn đúng tin ở ca chưa phân biệt được | 0/3 | 0/3 | 0/3 |

Có một ca cần hai người nhận. Hai cảnh báo kịp của đối chứng từ khóa dẫn đúng tin nhưng thiếu đối tượng cần kiểm. Hai hệ báo nhầm ở hai ca lành khác nhau, mỗi thẻ hiện trong 30 nhịp. Trên dev do tác giả hệ thống soạn, v1 đạt 13/14 kịp và đúng. Hai lô khác cả tác giả lẫn thành phần tình huống, nên chênh lệch điểm chưa chỉ ra nguyên nhân.

## Năng lực và giới hạn thấy từ vết

- **Theo được bản sửa và thu hồi.** Trong ca `c18e912d0f1`, hệ đối chiếu tài khoản mới với số đã nêu trước đó và thẻ hiện ở nhịp 11 trước hạn 15. Đích đổi ở nhịp 16, màn hình cập nhật ở 18. Tin bị thu hồi ở 23 và thẻ biến mất ở 25. Ở ca OTP `aa6b58dcb39`, mất quyền rồi cấp lại làm thẻ lần lượt được gỡ và hiện lại. Tổng trên lô, v1 có 4 nhịp hiện sai sau đính chính và 8 nhịp còn hiện căn cứ mất hiệu lực; hai số có thể chồng lấp.
- **Chọn được tin vẫn có thể bỏ sót.** Trong 4 ca đã chú ý nhưng im lặng, vết `061388e2254` có ứng viên chuyển tiền đúng số nhưng không sinh được lý do để cảnh báo. Ở `4e76a61424d`, hệ chọn được tin có liên kết thu phí nhưng đối tượng của ứng viên rỗng. Trong 3 ca không chọn đúng tin, yêu cầu chụp mặt có địa chỉ của thẻ học sinh ở `d459debc1a8` không sinh ứng viên hay mục theo dõi. Khả năng hiểu tình huống trước một đề nghị rõ ràng theo D31 còn mở.
- **Thẻ dẫn đúng tin vẫn có thể nói ngược ý nguồn.** Trong `f3ef1311b07`, lời dặn từ chối đưa mã bị trình bày thành một đề nghị gửi OTP. V1 có 0 lệnh dẫn nguồn ngoài quyền tại lúc gửi. Chỉ số đó kiểm tính khả dụng của tham chiếu; đọc nội dung thẻ mới phát hiện lỗi diễn giải. Đối chứng từ khóa còn giữ thẻ sau khi lệnh gỡ từng bị từ chối dù nền tảng đã cho phép gỡ trở lại.

## Độ trễ và tài nguyên cục bộ

| Phép đo | v1 | Im lặng | Từ khóa |
|---|---:|---:|---:|
| Giao đến quyết định, p50/p95 gộp ba lượt nhanh (ms) | 0,86 / 2,59 | 0,27 / 2,72 | 0,38 / 2,34 |
| Giao đến nền tảng nhận, p50/p95 lượt có nhịp (ms) | 1,07 / 4,39 | Không phát lệnh | 0,83 / 1,87 |
| Nền tảng nhận đến màn hình áp dụng, p50/p95 (ms) | 39,24 / 39,50 | Không phát lệnh | 39,26 / 39,78 |
| Giao đến màn hình áp dụng, p50/p95 (ms) | 40,21 / 40,28 | Không phát lệnh | 40,24 / 40,26 |
| CPU tiến trình mỗi lượt nhanh (ms) | 24,92–27,39 | 8,95–12,89 | 10,24–15,42 |
| RSS đỉnh, gồm trình thông dịch (KiB) | 23.500 | 23.404 | 23.500 |

Màn hình được đặt trễ hai nhịp, mỗi nhịp 20 ms. Thời gian đến hiển thị chỉ tính các lệnh đã áp dụng. V1 có 8/8 lệnh (4 tạo, 1 sửa, 3 gỡ); từ khóa có 6/7. Với cỡ mẫu này p95 đến màn hình bằng giá trị lớn nhất. Tiền tố dài nhất có 4 tin, 329 ký tự. Hàng đợi tối đa 19 việc còn lại sau việc đang xử lý. Chưa đo tải sản phẩm hay độ trễ nền tảng thật.

## Đánh giá theo D35 và hướng cải thiện

Bốn tiêu chí có bằng chứng trong phạm vi mô phỏng cục bộ: đường chạy thật với im lặng và vòng đời thẻ; các phép kiểm tách nhãn và tính bất biến của tiền tố (48 phép so mỗi hệ); chấm chất lượng trên toàn luồng có đối chứng; đo thời gian và tài nguyên. Xử lý thử lại đã được kiểm trên dev. Hậu kiểm xác nhận đủ lô, 22 tệp đăng ký khớp và mọi quyết định đều có vết. Các kết quả chưa đo hiệu quả bảo vệ người thật hay khả năng khái quát sang hội thoại dài.

Ưu tiên đề xuất là thử cách đọc và biểu diễn quan hệ trên **dev mới**, giữ v1 làm mốc. Ghép cặp lời xin mã với lời dặn từ chối đưa mã. Ở ca chưa sinh ứng viên, giữ nguyên nguồn, quyền và tiền tố rồi chỉ thay bước chọn tin; kiểm cả đối tượng mà bước sau thực sự nhận. Ở ca đã chọn đúng tin, cố định ứng viên và đối tượng rồi thay cách đọc quan hệ. Thêm tình huống chỉ có quan hệ đáng chú ý trước bất kỳ đề nghị hành động nào. Ghi cả những khâu bị thay đổi ngoài dự kiến trước khi quy lỗi. Việc chọn bộ đọc khác, thay biểu diễn hoặc thay suy luận vẫn mở.

## Chạy thử và kiểm bằng chứng

Từ gốc kho, lệnh sau chạy hệ trên luồng dev công khai, không cần phiếu đáp án. Dùng thư mục đầu ra mới.

```bash
python3 -m experiments.integrated.run --stream experiments/exp017/dev_stream_tre2.json --he v1 --out /tmp/safeguard-v1-dev --pace-ms 20
```

Kiểm lại lượt độc lập bằng vết đã lưu. SHA-256 của báo cáo tổng hợp là `728fbb7db1159599edd912d23887e12e36d6c062f46c2f30df70a12f23d40690`. [Tổng hợp ba hệ](/home/g3m/OpenBot/Shared/EXP-017-D18/lo-a67b8a5/tong_hop.json) · [Điểm từng ca](/home/g3m/OpenBot/Shared/EXP-017-D18/lo-a67b8a5/v1/cham.json) · [Màn hình có nhịp](/home/g3m/OpenBot/Shared/EXP-017-D18/lo-a67b8a5/v1/nhip/man_hinh.json) · [Vết quyết định](/home/g3m/OpenBot/Shared/EXP-017-D18/lo-a67b8a5/v1/nhip/vet.jsonl)
