# Thăm dò giao ảnh và tiếng theo quyền của từng phần

Theo D42, đường phát lại dưới đây tạo đầu vào cho bộ đọc đa phương thức từ bản xuất Lab. Nó dùng chung trạng thái nền tảng và cổng quyền với Lab. V1 tiếp tục dùng phép chiếu văn bản hiện hành. [Quyết định mở nghiên cứu](../decisions.md#d42-mở-nghiên-cứu-và-thực-nghiệm-tích-hợp-safeguard) · [Cặp ảnh thăm dò](tham-do-pham-vi-anh.md)

## Giao diện

- Phát lại theo thứ tự trong bản xuất, với giờ giao bằng giờ phát như bản xuất Lab. Luồng giao trễ bị từ chối trước khi phát lại. Một quyền đặt trước lúc gửi được áp trước khi phát bản đầu tiên. Các phần bị che chỉ lộ mã phần.
- Địa chỉ của căn cứ gồm phiên, hội thoại, tin, bản, phần và lần giao. Khi mất quyền, adapter báo tham chiếu mất hiệu lực. Cấp lại quyền sinh địa chỉ mới dù bản tin giữ nguyên. Khi tin đổi bản, các địa chỉ bản cũ hết hiệu lực kể cả khi byte tệp giữ nguyên. Khi nguồn thu hồi, mọi địa chỉ đang dùng của tin đều hết hiệu lực.
- Trình đọc gọi `read(ref)` tại mốc hiện hành để nhận chữ hoặc byte đã kiểm băm, cỡ và kiểu. Dùng `is_current(ref)` trên tất cả căn cứ đã dùng trước khi chấp nhận kết quả đến muộn. Phần đã lấy khỏi adapter vẫn nằm trong phạm vi quản lý của trình gọi. Chỉ đưa phần đang có quyền vào lượt đọc và hủy đầu ra đã dựa vào phần mất hiệu lực.
- Bản xuất chứa sự thật nền tảng gồm cả dữ liệu đã bị che. Giữ bản xuất ở phía điều phối. Giao cho bộ đọc chỉ khung của hội thoại đang xử lý cùng nội dung mở qua tham chiếu. Gói phát lại này chưa đưa quan hệ trả lời, chuyển tiếp và biên nhận vào bộ đọc. Quyền phần của bản chuyển tiếp vẫn tính theo chính bản sao.

## Tái lập

```sh
python3 -B -m simulator.messaging.observations luong-nen-tang.json
python3 -B -m unittest -v simulator.messaging.test_observations
```

Lệnh đầu in JSONL, gồm phần vừa giao, tham chiếu bị rút và mã phần bị che. Phần tệp trong JSONL là metadata. Byte được lấy qua `read` trong cùng tiến trình. Các kiểm thử dựng phiên từ Lab và xuất luồng trực tiếp, không đòi dịch vụ hoặc dữ liệu tải thêm.

## Kết quả thăm dò

Trên hai vế hư cấu hoán đổi vị trí A và B trong bảng phí, đã mở đúng byte ở **4/4** lượt được phép. Hai lượt thu quyền làm cả hai địa chỉ ảnh hết hiệu lực. Sau hai lượt cấp lại, địa chỉ cũ vẫn hết hiệu lực và địa chỉ mới đọc đúng byte. Mỗi vế phát năm khung và cho JSONL trùng từng byte khi chạy lại trên cùng bản xuất. Cả hai lần thu và hai lần cấp quyền riêng ảnh đều phát 0 sự kiện sang V1. Kiểm hồi quy còn bao phủ chữ sửa, thu hồi tin, byte thiếu, tham chiếu nhầm phiên và cùng byte tiếng ở bản sao được phép trong khi nguồn bị chặn.

Kết quả này xác nhận đường giao trong **phát lại cục bộ**. Chưa có số liệu về nhận biết của Clef, Qwen, hiệu quả cảnh báo trên màn hình hay việc kiểm quyền giữa một lượt gọi model đang chạy và lệnh hiển thị trong Lab trực tiếp.

[Mã phát lại](../../simulator/messaging/observations.py) · [Kiểm thử](../../simulator/messaging/test_observations.py)
