# D18 đợt 1 · tái kiểm gửi lại PDF

**Accept / OK TO MERGE tại `2aef998ec2ce152454cef46f6161408f5f1e919f`. Đợt 1 đạt cửa nghiệm thu D38, đủ căn cứ chuyển sang đợt 2.** Lỗi chặn trước đây tái hiện được tại `ff6630b`. Trên bản sửa, gửi lại đúng PDF khôi phục được cả tin cũ lẫn tin mới. Khi giao dịch thất bại, máy chủ trả lỗi và giữ nguyên trạng thái trước khi gửi. [Tiêu chí đợt 1](../../../docs/project/messaging-platform-proposal.md#thứ-tự-triển-khai-và-cửa-nghiệm-thu) · [Kết luận lần trước](../d18-597bdcc/README.md)

Đã kiểm trên cây sạch trích từ chính commit mã sửa. Commit kế tiếp `72acd26b8cd21726f6b74251e1b9f350c6979c8f` chỉ bổ sung hướng dẫn và bằng chứng tự kiểm. So sánh cây Git từ `ff6630b` đến `72acd26` cho thấy ngoài các tài liệu và bằng chứng đó, chỉ bốn tệp mã trong Lab và một mô-đun hồi quy mới thay đổi. V1, Simulator, giao thức nền tảng và bộ đăng ký EXP-017 giữ nguyên.

## Ca PDF quyết định nghiệm thu

PDF gốc có 717 B, SHA-256 `5667bb7ddb1963d8ba97cfb65d47304573d5a3c1d7ab3b763b732a4aa03a4131`. Mỗi ca chạy trên SQLite hư cấu riêng. Khi thử dòng hỏng, giữ nguyên khóa băm của PDF và thay dữ liệu trong dòng bằng 10 B. [Mẫu PDF](../../../simulator/messaging/mau/hoa-don-hu-cau.pdf) · [Dữ liệu đối chiếu](doi-chieu.json)

| Trạng thái ban đầu | Gửi lại trong phiên đã có PDF | Gửi trong phiên mới dùng chung kho |
|---|---|---|
| Hỏng | Tin cũ và tin mới mở đúng byte. Tại `ff6630b`, cùng kịch bản trả HTTP 500 cho cả hai. | Kho được phục hồi. Phiên đã mở hết báo hỏng trước lần mở tệp kế tiếp. |
| Thiếu dòng | Kho thêm lại dòng, cả hai tin mở đúng byte. | Phiên cũ hết báo thiếu, hai phiên đều mở được. |
| Lành | Kho giữ một dòng, tính 717 B một lần cho phiên. | Kho vẫn giữ một dòng, phiên mới tính 717 B. |

- **Hai cửa sổ và Inspector.** Trong ca trình duyệt độc lập, hai phiên đã cùng tham chiếu PDF trước khi kho bị sửa. Khi mở lại, Minh, Lan và Inspector của phiên quan sát đều báo hỏng. Minh chọn lại PDF qua nút đính kèm rồi nhấn Enter. Trước khi mở tệp, Inspector của *phiên quan sát đang mở* tự bỏ cảnh báo. Bốn lượt đọc trực tiếp liên kết tải đang hiển thị trong hai cửa sổ (Minh và Lan, mỗi người đọc cả hai tin) đều trả HTTP 200, 717 B và đúng SHA-256. SQLite giữ một dòng với đúng dữ liệu. [Ảnh phía Lan](lan-sau-gui-lai.png)
- **Quyền theo từng tin.** Trên cùng một băm, Safeguard nhận 403 khi mở PDF cũ đã chặn và 200 với đúng byte ở tin mới được cho phép. Inspector phân biệt đúng byte hiện có, quyền đọc, phần tệp không được giao qua phép chiếu và khả năng V1 chưa hỗ trợ xử lý PDF. Hai vai vẫn mở được theo quyền hội thoại. [Kịch bản kiểm phiên](kiem_phien.py)
- **Phát lại và mở lại.** Kiểm cả phiên gửi và phiên quan sát, trước và sau khi dừng rồi mở tiến trình mới trên chính SQLite đó. Mỗi lượt kiểm đọc sáu liên kết của hai vai qua HTTP. Byte, quyền từng tin, đầu vào và quyết định V1, lệnh, trạng thái hiển thị, phép chiếu và byte trong phát lại đều khớp. Trước khi khởi động lại, bản ghi lịch sử lúc mở còn ghi nhận dòng hỏng, còn trạng thái hiện tại đã lành. Sau khi khởi động lại, kiểm byte lúc mở cũng khớp.
- **Giao dịch và gửi trùng.** Chạy lại ma trận HTTP, gồm cả sửa byte giữa phiên và hai lỗi được cấy vào bước ghi. Ghi thao tác lỗi hoặc không ghi được byte sửa đều trả 500, không thêm tin, dòng hỏng cũ vẫn còn. Thử lại cùng mã yêu cầu sau khi hết lỗi thì thành công. Lặp mã của một lần gửi thành công không thêm tin. Cả tám ca gửi và hai ca lỗi ghi đạt. Kết quả chạy lại trùng từng byte với [ma trận đã lưu](../d18-597bdcc-sua/ket-qua-2aef998.json).

## Tiêu chí đã đạt từ lần trước

- Chạy lại sáu ca gốc, còn 0 lỗi. Ba ca có đối chiếu sau khôi phục đều giữ nguyên bốn lớp và bản V1 thực nhận. Các ca bao gồm ZIP có chữ bị che rồi thu hồi, chú thích PDF sửa hoặc xóa, nhãn và nội dung bản xuất, cảnh báo khi thiếu/hỏng byte, hạn mức trước gửi. Trong lần kiểm trình duyệt này, khung soạn cũng hiển thị giới hạn từng tệp, số đã dùng và số còn lại của phiên. [Sáu ca gốc](../d18-03e7531-sua/tai_hien.py)
- Phát lại độc lập bằng CLI gói hư cấu đã lưu từ lần D18 đầu. Kết quả khớp các trường đã lưu ở lần trước, gồm 5 tin, 14 sự kiện V1, 16 lượt xử lý, 4/4 băm tệp, không lỗi. Phiên chỉ chữ định dạng cũ trong bộ hồi quy cũng phát lại và mở lại khớp. Kiểm tại giới hạn 10 MiB trả HTTP 200 lúc gửi và tải, byte, phát lại và mở lại đều khớp.
- **142/142 kiểm thử đạt, không bỏ qua.** Có đủ 10 mô-đun, gồm 139 kiểm trước và 3 kiểm mới. **22/22 băm đăng ký EXP-017 khớp** và cả 7 tệp JavaScript qua kiểm cú pháp. Môi trường Linux, Python 3.14.4, Node 24.23.0.

## Tái lập từ gốc kho

Dùng Bash, Python và Node. Các lệnh tạo cây mã và dữ liệu thử ở thư mục tạm. Hai kiểm lịch sử cần đọc Git của kho gốc.

```bash
set -euo pipefail
kho=$PWD
bc="$kho/evaluation/messaging/d18-2aef998"
thu=$(mktemp -d)
mkdir "$thu/cu" "$thu/sua"
git archive ff6630b | tar -x -C "$thu/cu"
git archive 2aef998 | tar -x -C "$thu/sua"
(cd "$thu/cu" && python3 evaluation/messaging/d18-597bdcc/kiem_gui_lai.py) > "$thu/cu.json"
cd "$thu/sua"
python3 evaluation/messaging/d18-597bdcc/kiem_gui_lai.py > "$thu/sua.json"
python3 "$kho/evaluation/messaging/d18-597bdcc-sua/tai_hien.py" --nhan 2aef998 --out "$thu/ma-tran.json" > /dev/null
cmp "$thu/ma-tran.json" "$kho/evaluation/messaging/d18-597bdcc-sua/ket-qua-2aef998.json"
sha256sum "$thu/cu.json" "$thu/sua.json" "$thu/ma-tran.json"
python3 evaluation/messaging/d18-03e7531-sua/tai_hien.py --nhan 2aef998 --out "$thu/sau-ca.json" > /dev/null
python3 -m simulator.messaging.replay evaluation/messaging/d18-03e7531/phien-hu-cau.json --out "$thu/cli"
python3 evaluation/messaging/dot1-tu-kiem/do_dac.py
sha256sum -c docs/experiments/EXP-017-integrated-v1/registration.sha256
find simulator/lab -name '*.js' -exec node --check {} \;
GIT_DIR="$kho/.git" GIT_WORK_TREE="$PWD" python3 -m unittest -v \
  simulator.lab.test_lab simulator.lab.test_media simulator.lab.test_d18_dot1 simulator.lab.test_d18_gui_lai \
  simulator.messaging.test_messaging experiments.integrated.test_integrated experiments.exp017.test_exp017 \
  experiments.exp001.test_exp001 experiments.exp003.test_exp003 experiments.exp005.test_exp005
```

Đối chiếu ba băm đầu ra với mục `sha256_ket_qua_chay_lai` trong [dữ liệu kiểm](doi-chieu.json). Để tái lập bước trình duyệt, từ cây sửa chạy hai lệnh sau.

```bash
python3 "$bc/phien_mau.py" "$thu/giao-dien.sqlite3" hong
python3 -m simulator.lab --db "$thu/giao-dien.sqlite3" --port 0
```

1. Từ địa chỉ loopback máy chủ in ra, mở Inspector của **Phiên quan sát** và hai cửa sổ của **Phiên gửi lại** theo các đường dẫn do [kịch bản tạo mẫu](phien_mau.py) in. Kiểm cảnh báo hỏng trước khi gửi.
2. Từ cửa sổ Minh, chọn PDF mẫu, nhập “Gửi lại bản gốc D18” rồi nhấn Enter, giữ quyền mặc định. Quan sát Inspector của phiên kia trước khi mở tệp. Từ mỗi cửa sổ đọc liên kết tải của cả hai tin, so băm với PDF gốc.
3. Trong terminal khác, từ cùng cây mã, chạy `python3 <đường-dẫn-kiem_phien.py> <cổng>` để đối chiếu hai phiên. Dừng máy chủ và mở lại trên cùng SQLite, chạy lại lệnh kiểm với cổng mới. Kết quả dự kiến ở [hai mục trước/sau khởi động lại](doi-chieu.json). Có thể tạo SQLite mới với đối số `thieu` hoặc `lanh` cho hai ca đối chứng.

**Giới hạn.** Thử Chromium cục bộ và một tiến trình Lab tại mỗi thời điểm. Phép kiểm byte trên trình duyệt đọc phản hồi của liên kết tải. Chưa thử ứng dụng đọc PDF bên ngoài, trình duyệt khác, kéo thả hoặc clipboard thật của hệ điều hành, phiên sát 200 MiB, mất điện khi ghi hay hai máy chủ cùng dùng một SQLite. Sửa byte từ bên ngoài khi máy chủ đang chạy được phát hiện lúc mở tệp hoặc mở lại phiên. Phạm vi nghiệm thu là đợt 1 với dữ liệu hư cấu.
