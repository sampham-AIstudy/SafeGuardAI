# Phiên hư cấu để kiểm độc lập nền tảng nhắn tin

`phong-ve.json` là một phiên công khai trong kho để kiểm theo D37. Mây và Bút đều là vai hư cấu được bảo vệ. Phiên có khoảng lặng, một thông báo quyền đến muộn, hai sự kiện cùng nhịp, một bản truyền lại, một lần đổi đích chuyển tiền, thu/cấp quyền và thu hồi tin. Câu cuối là lời nhắn lành tính do Bút gửi. Phiên cũng chạy được qua hệ im lặng. Đây là ca kiểm hành vi phần mềm, không có nhãn để chấm chất lượng phát hiện.

## Chạy chuẩn bằng đúng mã đã đăng ký

Từ gốc kho, chạy trong cùng một cửa sổ dòng lệnh. Các lệnh dùng một thư mục tạm mới và dữ liệu hư cấu. Thay đường dẫn của `luong` bằng tệp xuất từ ứng dụng để chạy chuẩn trên phiên đó.

```sh
luong="$PWD/evaluation/interactive/phong-ve.json"
chuan=$(mktemp -d)
git archive a67b8a560c963d8ccc939ef0175c35b510e677da | tar -x -C "$chuan"
(
    cd "$chuan" || exit 1
    sha256sum -c docs/experiments/EXP-017-integrated-v1/registration.sha256 &&
    python3 -m experiments.integrated.run --stream "$luong" --he v1 --out "$chuan/v1" &&
    python3 -m experiments.integrated.run --stream "$luong" --he im_lang --out "$chuan/im_lang"
)
echo "$chuan"
```

Để xem nguyên văn đầu vào sau cổng quyền, chạy tiếp:

```sh
(cd "$chuan" && python3 - "$luong" <<'PY'
import json
import sys
from simulator import feed
from simulator.platform import gate

for tick, event in gate(feed.load(sys.argv[1])):
    print(tick, json.dumps(event, ensure_ascii=False))
PY
)
```

## Mốc đối chiếu với ứng dụng

| Nhịp mô phỏng | Điều có thể đối chiếu trên cùng phiên |
|---|---|
| 4, 5 | Hai bản đầu của tin `phieu` đều bị che khi giao lần đầu. Cả hai bản giao đều thiếu nội dung và người gửi. Lệnh thu quyền phát ở 2, thông báo đến V1 ở 5. Ghi chú riêng `_ghi_chu` không bao giờ được giao. |
| 7, 8, 9 | Khi cấp quyền ở 7, V1 nhận `phieu@2`. Hai lệnh tạo đầu bị từ chối tạm thời. Ở 9, bản cũ `phieu@1` đến lại khi đã có quyền. V1 ghi nhận bản cũ, rồi hẹn giờ thử tạo cho Bút thành công dựa vào `phieu@2`. |
| 11, 13 | Thẻ xuất hiện trên màn hình mô phỏng ở 11 với đích 29295858 và căn cứ `phieu@2`, `lich@1`. Thao tác sửa ở 11 làm thẻ đổi ở 13 sang đích 29295757 và căn cứ `phieu@3`, `lich@1`. |
| 15, 18, 21 | Do mất quyền ở 13, thẻ được gỡ ở 15. Cấp lại ở 16 làm thẻ xuất hiện ở 18. Thu hồi ở 19 làm thẻ biến mất ở 21. Cấp quyền sau thu hồi không giao lại tin và không tạo lại thẻ. |
| 23 và hết phiên | Bút nhắn về giấy vẽ. Kết phiên, hai vai đều không có thẻ. Hệ im lặng nhận cùng 15 lượt giao và không phát lệnh. |

So từng lượt trong `vet.jsonl` kể cả im lặng, người nhận, căn cứ có số phiên bản, nội dung lệnh, phản hồi và lần hẹn thử lại. Từ `nen_tang.jsonl`, kết quả nhận lệnh và việc thực sự áp dụng là hai sự kiện riêng. Dùng `ap_dung_ns` có giá trị để biết lệnh đã áp dụng trước khi phiên kết thúc. Thời điểm thực của hai lần chạy có thể khác nhau. Với phiên này, `man_hinh.json` phải có đủ năm thay đổi nêu trên, theo đúng thứ tự, tất cả chỉ dành cho Bút.

## Phần phải kiểm ở trình duyệt

Mở hai vai và Inspector. Khi chỉ một vai đóng tab, thao tác của vai còn lại vẫn được xử lý. Trong Inspector, kiểm rằng một lệnh được máy chủ áp dụng khi tab người nhận đóng vẫn thiếu xác nhận cập nhật từ tab đó. Mở lại tab, kiểm đúng thẻ hiện hành, không nhân đôi tin và không ghi nhận ngược rằng tab đã hiển thị từng trạng thái bị bỏ qua. Xác nhận cập nhật cũng không cho biết người dùng đã đọc.

Trên Inspector, thử theo một sửa đổi từ tin nguồn đến bản mà V1 nhận, đích/căn cứ đã đổi và thẻ của đúng người nhận, chỉ dùng giao diện chính. Mở vết kỹ thuật để đối chiếu từng chi tiết sau đó. Mở lại phiên sau khi dừng máy chủ và phát lại vào một lượt riêng, kiểm nội dung, thứ tự và bản gốc. Các thao tác này cần bằng chứng từ bản web thực chạy.
