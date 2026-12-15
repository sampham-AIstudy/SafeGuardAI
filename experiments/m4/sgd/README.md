# SGD dev theo D49

Phép đo này kiểm khả năng thay giá trị cũ và giữ đúng các trường còn hiệu lực của một dịch vụ đã biết. Nguồn là [Schema-Guided Dialogue](https://arxiv.org/abs/1909.05855) của Rastogi và cộng sự (AAAI 2020). [Khóa nguồn](source.lock.json) ghi commit, SHA-256 và mã blob Git của 20 tệp hội thoại dev, lược đồ dev và giấy phép. Dữ liệu gốc lưu cục bộ dưới `.local/m4/sgd/source`. Nguồn công bố yêu cầu ghi công và áp dụng cùng giấy phép khi phân phối bản chuyển thể. [Bản dev](https://github.com/google-research-datasets/dstc8-schema-guided-dialogue/tree/e852981ae34990f4358979625854259302feaa78/dev) · [CC BY-SA 4.0](https://github.com/google-research-datasets/dstc8-schema-guided-dialogue/blob/e852981ae34990f4358979625854259302feaa78/LICENSE.txt)

## Đơn vị và mẫu

- **21.214** chuyển tiếp cùng dịch vụ giữa hai lượt USER liền nhau sau khi bỏ qua SYSTEM. Đây là mẫu số chính. Một lượt có thể có nhiều dịch vụ.
- **21.507** chuyển tiếp nếu đối chiếu với lần xuất hiện trước của dịch vụ, kể cả cách một hay nhiều lượt USER khác. Cả 293 lượt thêm đều đổi ý định, 158 có thêm trường, 293 giữ ít nhất một trường và không lượt nào đổi giá trị đã có hoặc mất trường.
- Trong 2.482 hội thoại dev, có 1.266 chuyển tiếp liền nhau đổi ít nhất một giá trị đã có. Trong đó 1.104 vừa đổi vừa giữ trường khác, thuộc 838 hội thoại và 17 dịch vụ. Trong nhóm 1.266, 6 đổi ý định, 32 có đổi từ hoặc sang `dontcare`, 443 có đổi trường phân loại. Các nhóm này có thể giao nhau. Có 9.409 chuyển tiếp liền nhau thêm trường và 0 mất trường trên cả hai mẫu số. Mất trường là có giá trị ở mốc đầu và không còn khóa đó ở mốc sau trong cùng dịch vụ. Dịch vụ vắng khỏi một lượt USER không được tính là mất toàn bộ trường.
- [Danh mục phát triển](development.json) chỉ lưu mã gốc, tệp shard, dịch vụ và hai chỉ số lượt gốc (đếm từ 0 trong mảng bao gồm SYSTEM). Quy tắc cố định trước khi chấm đối chứng lấy 3 ca đổi ý định, 3 ca `dontcare` giữ nguyên ý định, 5 ca đổi trường phân loại còn lại, 5 ca đổi trường không phân loại còn lại. Mỗi ca đều có trường phải đổi và phải giữ. Trong từng nhóm ưu tiên dịch vụ đã được chọn ít hơn rồi xếp theo SHA-256 của seed và mã ca. Mỗi ca có một đối chứng khác hội thoại cùng dịch vụ, chọn theo cùng thứ tự băm. Đối chứng có ít nhất một trường đang giữ, không thêm hoặc mất trường, ý định và tập trường được hỏi giữ nguyên. Mỗi hội thoại xuất hiện tối đa một lần trong toàn bộ 32 ca. Không dùng dự đoán để chọn ca. Mẫu phân tầng nhỏ dùng để kiểm quy trình, nên tỷ lệ gộp không ước lượng tỷ lệ trên dev hoặc test.

## Bộ chấm và đối chứng

- Nhãn **đổi** khi hai danh sách cách viết chấp nhận được không có giao. Có giao thì chấm **giữ**, kể cả khi hai danh sách khác nhau một phần. Trường phân loại đối sánh không phân biệt hoa thường. Trường còn lại đối sánh chính xác với một cách viết có trong dữ liệu gốc, không so khớp gần đúng. `dontcare` là giá trị được gán. Bỏ khóa biểu thị trường chưa có hoặc đã mất.
- Mỗi đầu ra có một giá trị chuỗi cho mỗi trường đã gán, một ý định hiện tại và danh sách trường được hỏi. Chấm đúng từng mốc và đúng cả hai mốc riêng theo nhóm đổi, giữ, thêm và mất. Điểm lượt hỗn hợp yêu cầu mọi trường đổi và giữ đều đúng ở cả hai mốc. Điểm toàn bộ giá trị còn kiểm trường thêm, mất và trường bị điền thừa. Điểm toàn trạng thái kiểm thêm ý định và tập trường được hỏi. Nhánh giữ bị phá khi trường giữ đúng ở mốc đầu, đầu ra sau hợp lệ nhưng trường sai hoặc bị bỏ. Đầu ra thiếu, bị cắt, sai khuôn hoặc lỗi dịch vụ vẫn tính trượt toàn trình và có nhóm đếm riêng.
- Đối chứng trên CPU biết toàn bộ trạng thái chuẩn đầu, lấy cách viết đầu tiên công bố cho từng trường và sao y sang mốc sau. Trên dev liền nhau, đối chứng đạt **0/1.452 trường đổi**, **63.762/63.762 trường giữ**, và **0/1.104 lượt hỗn hợp** qua cả hai mốc. Trên mẫu, đạt **0/17 trường đổi**, **106/106 trường giữ**, **0/16 lượt hỗn hợp** và **16/16 ca đối chứng đúng toàn trạng thái**. Đây là đối chứng được cấp đáp án đầu để đo giới hạn của cách giữ nguyên. Phép so mô hình theo D49 chỉ mang dự đoán tự sinh và dùng cùng dự đoán mốc đầu giữa các nhánh.
- Đầu vào được tạo từ đúng hai trường `speaker` và `utterance` tới mốc cần xét, kèm tên và mô tả của dịch vụ đích, ý định và các trường công khai của nó. Giá trị có thể có chỉ được đưa vào nếu là danh mục chuẩn của trường phân loại. Trình chiếu không đưa mã ca, danh sách dịch vụ của hội thoại, trạng thái chuẩn, hành động, vị trí trích, kết quả gọi dịch vụ, mặc định của ý định hoặc lượt tương lai. Dịch vụ được chỉ định theo thiết kế. Mẫu phát triển là tập do người chấm chọn theo nhãn, nên không đưa tên nhóm hay danh mục mẫu vào lời nhắc. Chưa kiểm nhiễm trong dữ liệu huấn luyện hoặc dấu hiệu thống kê có sẵn trong câu chữ.

## Tái lập

Chạy từ thư mục gốc của dự án với Python 3. Không cần gói ngoài.

```sh
python3 -B -m experiments.m4.sgd fetch
python3 -B -m unittest -v experiments.m4.sgd.test_sgd
python3 -B -m experiments.m4.sgd select | cmp - experiments/m4/sgd/development.json
python3 -B -m experiments.m4.sgd audit > .local/m4/sgd/audit.json
```

Lệnh `input` nhận mã `dialogue_id/service/before_turn-after_turn` và pha `before` hoặc `after`. Nó chỉ phát JSON của đầu vào có thể đưa cho mô hình. Giữ mã ca và thông tin nhánh bên ngoài đầu vào. Lệnh `score` nhận đường dẫn tệp JSON dự đoán. Mỗi khóa là mã ca. Mỗi giá trị có hai trường `before` và `after`. Một mốc thành công có dạng sau.

```json
{"status": "ok", "state": {"active_intent": "NONE", "requested_slots": [], "slot_values": {}}}
```

Ví dụ trên chỉ minh họa cấu trúc đầu ra rỗng. `slot_values` ánh xạ tên trường tới một chuỗi. Lỗi có dạng `{"status": "truncated"}`, với các trạng thái khác là `missing`, `invalid` và `service_error`. Ca hay mốc không gửi được chấm là thiếu. Kết quả giữ mã ca và số đếm để có thể so theo cặp và lấy mẫu lại theo hội thoại khi đủ dữ liệu.

SGD dùng kịch bản mô phỏng viết lại bởi người. Thay giá trị có thể là đổi ý, chọn gợi ý hoặc khác cách viết. Việc dev không có mất trường khiến phép đo chưa kiểm thực tế việc rút giá trị. Các kết quả trên không đo quyết định rút cảnh báo, quyền nguồn hay hành vi toàn hệ thống.
