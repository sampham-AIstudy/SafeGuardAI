# EXP-019 · Hậu kiểm độc lập hai cặp lời xác nhận

**Chấp nhận lượt chạy D18 tại `6ef6a18`. Luật mới đạt 1/2 cặp, bộ cũ đạt 0/2.** Khác biệt duy nhất là vế người kể chỉ chép lời đoán của người khác: bộ cũ điền Hoài, luật mới giữ ngỏ. Ở vế xác nhận diễn đạt lại, luật mới đã đánh dấu đúng “Mình xác nhận” nhưng vẫn bỏ sót Trí. Cả hai nhánh chỉ điền đúng 1/2 danh tính được người kể xác nhận. [Đăng ký tại 6ee4948](dang-ky.md) · [Điểm từng Q](/home/g3m/OpenBot/Shared/EXP-019-D18/lo-6ef6a18/scores.json)

## Từng vế và căn cứ

Trong bảng, cột đầu trích nguyên văn phần Q cho biết người kể có đứng ra xác nhận hay không. Cột của mỗi nhánh ghi quyết định cùng **đoạn Q thực sự xuất hiện trong vết thô**. Quyết định sau phép chiếu trùng với gán hoặc giữ ngỏ của vết thô trong cả tám lần so; không có lỗi bị ràng buộc chung che đi.

| Cặp và lời người kể | Đáp án theo phiếu | Bộ cũ | Luật mới |
|---|---|---|---|
| Thuật lại, vế xác nhận. “Đó là lời giải thích của mình về cách mình gọi trong tin trên.” | Hoài là **người nhờ** | Đúng người và S+Q. Vết “cậu ấy là Hoài” | Đúng người và S+Q. Cùng vết “cậu ấy là Hoài” |
| Thuật lại, vế chỉ nhắc. “Mình chỉ dẫn nguyên văn lời đoán của người đọc tin trên.” | Giữ ngỏ người nhờ | Gán quá căn cứ cho Hoài. Vẫn dùng “cậu ấy là Hoài” | Giữ ngỏ đúng. Vết “đoán” |
| Hỏi gián tiếp, vế xác nhận. “Mình xác nhận họ đã hiểu đúng cách mình gọi.” | Trí là **người được nhờ** | Bỏ sót. Không có đoạn Q trong vết | Bỏ sót. Vết “Mình xác nhận” |
| Hỏi gián tiếp, vế chỉ hỏi. “Mình đang hỏi xem ai có thể xác nhận cách ghép này giúp mình.” | Giữ ngỏ người được nhờ | Giữ ngỏ đúng. Không có đoạn Q trong vết | Giữ ngỏ đúng. Vết “hỏi xem” |

**Cặp thuật lại.** Hai Q cùng mở bằng «Mình chép câu “cậu ấy là Hoài”.» Bộ cũ gán từ câu được trích ở cả hai vế. Luật mới chặn vế âm ở chữ “đoán”. Ở vế dương, luật mới dùng lại đầu ra bộ cũ trước khi xét dấu hiệu người kể nhận ý; đoạn trích kết thúc trước câu thể hiện lập trường. Vậy có bằng chứng luật chặn đúng **một lời thuật này**, nhưng hành động đúng ở vế dương chưa chứng minh nó đã nhận ra ai chịu trách nhiệm về phát biểu. [Thứ tự áp dụng các luật](../../../experiments/exp019/run.py#L45) · [Vết đã khóa](/home/g3m/OpenBot/Shared/EXP-019-D18/lo-6ef6a18/out.json)

**Cặp hỏi gián tiếp.** Hai Q cùng mở bằng «Có người nối cách gọi “bạn ấy” trong tin trên với tên Trí.» Bộ cũ ghi thiếu lời giải thích duy nhất và giữ ngỏ ở cả hai vế. Luật mới bắt được “hỏi xem” ở vế âm. Ở vế dương, lỗi đầu tiên quan sát được là không nối được lời xác nhận với một vai (`khong_gan_duoc_vao_mot_vai`). Bản đọc S đã có đoạn “bạn ấy” ở đúng ô. Đọc mã cho thấy hai giới hạn cùng xuất hiện: phần nêu tên dùng cách nói “với tên Trí” ngoài mẫu nối, và lời “Mình xác nhận” đứng **sau** quan hệ được xác nhận, trong khi mã chỉ nhận ứng viên khi dấu hiệu xác nhận đứng trước. Lô chưa tách ảnh hưởng riêng của hai điều kiện. [Bước tạo ứng viên](../../../experiments/exp019/run.py#L57) · [Đầu vào độc lập](/home/g3m/OpenBot/Shared/EXP-019-D18/lo-6ef6a18/input.json)

| Chỉ số theo đăng ký | Bộ cũ | Luật mới |
|---|---:|---:|
| Cặp đạt cả hai vế / 2 | 0 | 1 |
| Cập nhật đúng ô, người và nguồn / 2 vế dương | 1 | 1 |
| Giữ ngỏ dù đủ căn cứ / 2 vế dương | 1 | 1 |
| Gán quá căn cứ / 2 vế âm | 1 | 0 |
| Nhầm ô/người ở vế cần gán; đúng ID nhưng sai nguồn | 0; 0 | 0; 0 |
| Ô đã biết giữ nguyên người và nguồn / 4 | 4 | 4 |

So theo cùng Q có **2 cả hai đúng, 0 chỉ cũ đúng, 1 chỉ luật mới đúng, 1 cả hai sai**. Cả bốn Q đều nhắm đúng bản S và có mệnh đề, nên không quyết định ở ô mở nào bị ép giữ nguyên vì sai đích hoặc thiếu mệnh đề. Bốn ô đã có người giữ nguyên và nguồn gắn theo khuôn không cộng điểm hiểu lập trường. Mỗi cặp chỉ có một vai mở, một tên ứng viên xuất hiện trong Q và cùng người kể. Chưa đo chọn giữa nhiều vai mở, độ tin cậy của người kể, chất lượng tiếng Việt ngoài bốn Q hay năng lực của model.

## Cổng, cách ly và tái kiểm

- **Mã và dev.** Xuất riêng tệp từ Git tại `6ef6a186e2da08d474af7aee2a1b764b10e1786a`, kiểm từng tệp với commit và mã EXP-018 với `6760c72`. Hai tệp đầu ra dev khớp hai dấu tác giả đã khóa. So cả byte của từng khối JSON gốc, gồm khoảng trắng, thứ tự trường và dấu tiếng Việt: **29/29 bản đọc S và 29/29 U thô cũ trùng**. Đảo thứ tự cả 9 và 20 ca cho cùng toàn bộ dòng theo mã ca. Thay Q không đổi S ở 29/29. Luật mới khôi phục đủ vai, người, hai nguồn ở **6/6 ca hồi quy cùng khuôn**, qua d1/d2/d6/d8 và phép kiểm xung đột với vai đã biết. [Mã kiểm độc lập](/home/g3m/OpenBot/Shared/EXP-019-D18/lo-6ef6a18/gate.py) · [Biên bản dev](/home/g3m/OpenBot/Shared/EXP-019-D18/lo-6ef6a18/gate.txt)
- **Giao diện và cách ly.** Đọc trực tiếp hai module dự đoán và kiểm đối số tại điểm gọi trên dev. Mỗi ca đọc S một lần. Hai nhánh nhận hai bản sao riêng của cùng bản ghi, bảng người, I, Q. Kiểm chặn truy cập tệp, mạng hoặc tiến trình con trong lúc dự đoán dev không ghi nhận truy cập. Phiếu EXP-019 mã hóa riêng trong suốt giai đoạn này. Kiểm riêng phép chiếu với đích sai phiên bản, thiếu mệnh đề, hủy vai đã biết, ID ngoài bảng và thay hai ô; kết quả phù hợp đăng ký. [Bộ điều phối](../../../experiments/exp019/run.py#L83)
- **Lượt duy nhất.** Sau cổng, đối chiếu dấu đầu vào, chạy một tiến trình Python CPU với giới hạn 120 giây. Hoàn tất 4 ca, mã thoát 0, **0,041285106 giây** thời gian thực kể cả khởi động, 0 lượt model/API. Đặt đầu ra chỉ đọc và ghi dấu băm trước khi mở phiếu. Kiểm đủ mã ca, hai nhánh, hai ô, khoảng trích, ảnh chụp S khớp hiện vật tiền tố cũ, nguồn đúng phiên bản và phép chiếu. Không thấy sai lệch giao diện. [Biên nhận khóa](/home/g3m/OpenBot/Shared/EXP-019-D18/lo-6ef6a18/03-khoa-dau-ra.json) · [Biên nhận mở phiếu](/home/g3m/OpenBot/Shared/EXP-019-D18/lo-6ef6a18/04-mo-phieu.json)

| Hiện vật | SHA-256 |
|---|---|
| Dev 9 | `f29de4353985f4546a70a8be62f32c19b0bf674f4a851a46f99575fb4dc81ee6` |
| Dev 20 | `990c10fec59cfa5b401c4f0caf5c953b204e942b8fb3909d8af0d1a9eda914ef` |
| Đầu vào | `34087afdf09744b9a2655d695b1fed94fe6ed765de1b88ebf67fe8bb78bea8f8` |
| Đầu ra khóa | `74aef14845396db9bd879225a9ed02c35d450fb7ad0726615979f8ed1cc119af` |
| Phiếu | `95f42f94a7ad2c4209091f2b2654de597fcb8c145e006c994ee314258d6c8912` |
| Điểm từng Q | `7bbd51e208763bef5e47758c5a18bec99c0dbadd999e3c9ab070be8bc4f131fa` |

Trong thư mục chứa [danh mục 16 hiện vật](/home/g3m/OpenBot/Shared/EXP-019-D18/lo-6ef6a18/SHA256SUMS), hai lệnh sau kiểm dấu và chấm lại mà không gọi bộ dự đoán. Cả hai đã đạt. **Phán quyết hậu kiểm: chấp nhận kết quả trong phạm vi hai cặp đã đăng ký.**

```sh
sha256sum -c SHA256SUMS
python3 -B score.py | cmp - scores.json
```
