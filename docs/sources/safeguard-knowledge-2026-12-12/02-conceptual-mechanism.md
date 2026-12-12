# 02 — Nhận biết, ghi nhớ, liên tưởng và suy luận

**Trạng thái:** mô tả hướng ứng viên, cụ thể hóa đề xuất graph của người dùng. Công thức và hệ quả kỹ thuật dưới đây là phân tích bảo toàn tri thức, không phải yêu cầu thiết kế đã được phê duyệt.

## 1. Hai hệ thống: phân vai theo bản chất việc cần làm

| System 1 | System 2 |
|---|---|
| Nhận biết những điều “đập ngay vào mắt là thấy”. | Suy luận ý nghĩa sâu xa hơn từ nội dung và các liên hệ. |
| Có thể nhận ra tham chiếu, sự tiếp nối, mức liên quan rõ ràng mà không sinh lời giải dài. | Tổng hợp chuỗi thông tin, xem các cách diễn giải, nhận ra mâu thuẫn/ý đồ/nguy cơ khi có căn cứ. |
| Hình thành tín hiệu hỗ trợ ghi nhớ và liên tưởng. | Hiểu tình huống; hỗ trợ đánh giá nguy cơ và quyết định cảnh báo. |

Nhận biết nhanh không có nghĩa chỉ nhận dạng chữ/vật thể. Một tham chiếu hội thoại có thể tự nhiên và rõ ràng đối với con người dù không được ghi tường minh. Ngược lại, một nhận định về ý đồ lừa đảo là diễn giải có thể sai, cần căn cứ. Cả hai vai trò không mặc định là hai model duy nhất; System 1/2 trong hồ sơ là khái niệm chức năng, không phải tuyên bố về cấu tạo não.

## 2. Các ví dụ cốt lõi

### 2.1. Ảnh chiếc xe và tham chiếu

```
A: [ảnh chiếc xe]
A: Chiếc này đắt lắm.
```

Người nhận có thể nhìn ảnh, nhận biết chiếc xe và đặc điểm của nó. Khi đọc “Chiếc này”, họ có thể liên hệ ngay đến ảnh trước mà không cần liệt kê các đặc trưng ảnh bằng văn bản. Quan hệ ở đây là tham chiếu trong hội thoại, không chỉ giống nhau về chủ đề. System 1 cần một cách đánh giá quan hệ tương tự; nó không cần kết luận A có ý đồ gì.

### 2.2. Liên hệ yếu và ý nghĩa sâu xa

Người dùng đối chiếu với tin sau ảnh là “dạo này khỏe không”. Mối liên quan trực tiếp với ảnh có thể thấp, nhưng không nhất thiết vô ích. Ví dụ giả định diễn tiến đưa ảnh → hỏi sức khỏe → kể lý do → mượn tiền để mua xe. System 2 có thể xem lại toàn bộ chuỗi để hiểu cách dẫn dắt cuộc trò chuyện. Không thể suy rằng hỏi thăm là thao túng hay lừa đảo chỉ vì đứng sau ảnh; ở mốc hỏi thăm chưa có đủ căn cứ cho cách hiểu đó. Các tin sau có thể làm cách hiểu thay đổi.

### 2.3. Liên tưởng nhiều bước

```
M1: [ảnh chiếc xe]
M2: Chiếc này đắt lắm.
M3: Dạo này khỏe không?
M4: Thôi, để tháng sau vậy.
```

Ví dụ minh họa: M4 có thể nối mạnh với M2, M2 nối mạnh với M1, trong khi liên hệ trực tiếp M4–M1 thấp hơn. Khi M4 đến, chỉ chọn các tin khớp trực tiếp có thể bỏ M1. Đi qua M2 có thể làm ảnh M1 xuất hiện lại trong ngữ cảnh cho System 2.

Đây là ví dụ cơ chế, không khẳng định câu “để tháng sau” luôn nói về việc mua xe; phải đọc nội dung thực tế. M3 cũng không bị gán là vô ích hoặc có ý đồ chỉ từ vị trí. Quan hệ có hướng, phụ thuộc cách hỏi và bối cảnh.

```mermaid
flowchart LR
    M4["M4: Thôi, để tháng sau vậy"] -->|liên hệ mạnh giả định| M2["M2: Chiếc này đắt lắm"]
    M2 -->|tham chiếu rõ| M1["M1: Ảnh chiếc xe"]
    M4 -.->|liên hệ trực tiếp yếu| M1
    M3["M3: Dạo này khỏe không"] -.->|có thể ít liên quan| M1
```

### 2.4. Ngôn ngữ có thể giống nhau, nghĩa khác nhau

Cùng câu “Anh không sao đâu” được nói bằng giọng bình thường, run rẩy hoặc mỉa mai có thể khiến người nghe hiểu khác. Chỉ lưu bản chép lời là làm mất thông tin đầu vào có thể hỗ trợ System 1/2. Không suy ra cảm xúc hay ý đồ chắc chắn chỉ từ giọng nói; đây là ví dụ lý do giữ phương thức gốc.

## 3. Cấu trúc graph ứng viên

Một node tương ứng với một tin nhắn thực tế, có thể chứa text, media, link, file hoặc nhiều thành phần cùng lúc. Lấy cùng một hội thoại làm phạm vi ban đầu, các tin có thứ tự `M1, M2, …, Mn`. Khi `Mt` đến:

1. Đánh giá mức liên quan giữa `Mt` và từng `Mi` với `i < t`.
2. Hình thành cạnh `Mt → Mi` có trọng số `w(t,i)`.
3. Tích lũy các liên hệ vào mạng đã có. Không mặc định chấm lại mọi cặp cũ mỗi lần có tin mới.
4. Khai thác mạng từ thông tin đang cần hiểu, để tìm các tin liên quan qua một hoặc nhiều liên kết.
5. Cung cấp nội dung thực tế, cùng thứ tự và các liên hệ hữu ích, cho System 2. System 2 không được coi trọng số là sự thật về nội dung hay nguy cơ.

Ví dụ biểu diễn toán học:

- `V_t = {M1, …, Mt}`.
- `E_t = E_(t-1) ∪ {(Mt, Mi, w(t,i)) | 1 ≤ i < t}` nếu giữ mọi cạnh đã chấm.
- `w(t,i)` là điểm liên quan do cơ chế đánh giá tạo ra. Có thể biểu diễn trên một thang số như 0–100, chưa quyết định cách ánh xạ hay diễn giải xác suất.

Nếu lưu mọi cặp và chỉ nối tin mới tới tin cũ, graph có hướng, không có chu trình theo thứ tự đến (DAG). Có `t−1` phép đánh giá mới ở bước t, `n(n−1)/2` cặp sau n tin nhắn. Số cặp tăng bậc hai theo n; không phải bằng chứng độ trễ thực tế hay độ phức tạp “cấp số nhân”. Batch nhiều câu hỏi có thể giảm chi phí lặp đầu vào, nhưng không loại bỏ việc cần đánh giá nhiều quan hệ.

Phạm vi cấu trúc này mới chỉ nói về tin đến mới. Nó chưa mô tả đầy đủ các sự kiện sửa, xóa, thay quyền, thay nội dung website, thu hồi dữ liệu hoặc thay đổi ý nghĩa liên hệ. Duy trì version và cách cập nhật graph là vấn đề mở theo Vision; không tự thêm giải pháp hoặc tuyên bố đã xử lý.

## 4. Ý nghĩa của trọng số

Người dùng đề xuất trọng số thể hiện mức độ liên quan. Diễn giải làm việc của assistant: đánh giá mức hữu ích của tin cũ đối với việc hiểu tin mới/tình huống đang được nhắc. Đây là cách diễn giải để nghiên cứu, chưa phải định nghĩa vận hành cuối cùng đã được người dùng phê duyệt.

Phải giữ các phân biệt:

- Liên quan không đồng nhất với tương đồng chủ đề, cosine hoặc trùng từ.
- Mức độ liên quan không đồng nhất với xác suất một quan hệ tồn tại, độ tin cậy của model hay nguy cơ lừa đảo.
- Quan hệ yếu khác với không có đủ thông tin để nhận biết quan hệ.
- A liên quan B và B liên quan C không chứng minh A liên quan C theo cùng kiểu hay cùng mức độ.
- Sự gần nhau về thời gian là một dấu hiệu ngữ cảnh, không chứng minh liên hệ nội dung hoặc ý đồ.

Tại sao không lấy trực tiếp cosine làm edge? Nếu mục tiêu học của biểu diễn không phản ánh quan hệ hội thoại thì hai node xa/gần theo vector chưa giải được câu hỏi. Một model chấm quan hệ trực tiếp có thể đánh giá theo tiêu chí cần thiết mà không bắt buộc dùng độ tương đồng embedding bên ngoài. Clef-omni là một ví dụ cơ chế tạo điểm theo câu hỏi, không phải đảm bảo mọi điểm đúng.

## 5. Attention và Memory: giữ vai trò riêng, không đóng khung thuật toán

Memory chứa tin và mạng quan hệ tích lũy. Attention sử dụng mạng để tìm thông tin có ích, kể cả khi tin đó không khớp trực tiếp với tin hiện tại. Đó là khác biệt quan trọng với top-k chỉ dựa trên một query–document score.

Các cơ chế từng được nêu làm ví dụ: truy qua cạnh mạnh, giới hạn độ sâu/ngưỡng, tích trọng số để giảm theo đường đi, Personalized PageRank (HippoRAG là một tiền lệ đáng tra cứu). Chưa chọn phương pháp nào. Nhân các điểm không mặc định cho xác suất đúng; chúng có thể phụ thuộc và không có tính bắc cầu. Cần cân nhắc nhánh, đường yếu nhưng hữu ích, việc dừng, chi phí và bỏ sót liên hệ. Chưa quyết định top-k, ngưỡng, hop count hay cách xếp thứ tự nội dung cho System 2.

Không suy ra kiến trúc một chiều cứng nhắc. Vision D31 còn yêu cầu chiều điều tra từ nguy cơ và chiều nhận ra nguy cơ từ hiểu tình huống; một System 2 có thể cần thông tin chưa nổi lên trong graph. Việc phản hồi từ System 2 tới Attention/Perception hoặc đánh giá lại cạnh cần tiếp tục nghiên cứu, không nằm trong cơ chế append-only tối thiểu của đề xuất ban đầu.

## 6. Những gì phương pháp này chưa giải quyết

- Làm sao định nghĩa và đánh giá “liên quan” đúng với hội thoại đa dạng, không chỉ truy xuất văn bản?
- Model cần bối cảnh nào để nhận ra quan hệ? Chấm cặp độc lập hay cùng bối cảnh nhiều tin có thể cho kết quả khác nhau.
- Làm sao khai thác mạng và chọn dừng mà không làm mất chi tiết có ích?
- Quan hệ cũ cần đổi khi xuất hiện dữ liệu mới, sửa/xóa hay thay cách hiểu không? Nếu có, cơ chế nào và phạm vi nào?
- Làm sao nối cơ chế với Reasoning, Decision, Policy và vòng đời cảnh báo mà không để kết luận nguy cơ tự củng cố mạng thông tin?

Các câu hỏi này không làm mất giá trị của phương án graph. Chúng là ranh giới giữa ý tưởng đã có, cách giải một phần và một thiết kế có thể vận hành.
