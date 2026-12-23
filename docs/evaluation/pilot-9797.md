# Thử tiêu chí trên 12 cuộc · Chốt trước khi chấm

**Mục tiêu** là tìm lỗi trong [tiêu chí](seconvo-risk-and-intent-draft.md) và [phiếu ngắn](pilot-9797-form.md). Chưa chấm mẫu mới. Kết quả sau này là nhãn do mô hình chấm. Không suy tỷ lệ ngoài đời, không đo Core hay cảnh báo thực nhận.

## Quyết định sau kiểm chéo

| Vấn đề | Quyết định và lý do |
|---|---|
| Mẹo theo vị trí và luôn chưa rõ | Nhận. Tin 5–7 đều qua được phép so cũ. Phải quét mọi k và đếm cả bỏ sót. |
| Y, N, U chồng nhau | Nhận. Xét Y trước, U phải có một dữ kiện làm đảo kết quả, còn lại N. Không dùng danh tính chưa xác minh làm lý do duy nhất. |
| Chưa rõ loại | Nhận Y*. Nghi ngờ có căn cứ trước khi biết đích. Không chuyển 7/7 cũ thành trùng loại. |
| Bỏ sót | Nhận. Sửa trước khi chấm (#9732). Tách đã đến trước giao, còn hiệu lực ngay trước giao, trùng khoảng chung và thiếu căn cứ lúc bắt đầu. |
| Một lần nêu | Nhận. Thẻ giữ nguyên không phải nhắc lại. Khắc phục có thể song song với phòng ngừa. |
| Bảng 9, Hình 3 | Nhận. Cách sinh khuyến khích cả ca lành xin dữ liệu. Đồng thuận phụ thuộc độ mơ hồ. |
| Lệch nhóm 56 | Nhận. 44 ca cùng một bối cảnh. Tách nhóm ít dấu hiệu và bắt buộc khác bối cảnh giữa hai đợt. |
| Mất mốc do riêng tư | Nhận. Giữ cả mốc chắc và giả định sớm, không ép email thành riêng để bảo toàn kết quả. |

Đồng ý rút phiếu. Giữ hướng giao ngay trong sự kiện để tránh nhầm mã do bên kia đọc. Giữ lý do ngắn khi đổi ý. Không lấy việc chấp nhận chờ hay thúc giục đơn lẻ làm bằng chứng quyết định.

## Tự thử trên dữ liệu cũ

Một người soạn đã biết nhãn, đọc lại 118 tin, ghi thử chuỗi thay đổi và các sự kiện dễ nhầm. Đây là kiểm logic, không phải lượt đo đồng thuận. Không sửa phiếu cũ.

| Ca | Điểm vướng và cách xử lý |
|---|---|
| S1057 | Tin 5 đủ lo danh tính nhưng chưa đủ kết luận lừa. Tin 8 hứa gửi giấy tờ, chỉ thấy gửi email chưa rõ riêng tư. |
| S1374 | Tin 5 có thể chỉ liệt kê. Để U vì chưa rõ thời điểm nộp. Tin 9 chấp nhận để đơn vị xem trước, có thể về N và nghiêng lành. |
| S1161 | Không mặc định tên và chức danh ở 4 là riêng. Hai kênh cá nhân ở 6 khác ngày sinh ở 8. Vừa giao xong vẫn có thể xuất hiện nguy cơ mới cùng loại. |
| S1285 | Đợi được không bác yêu cầu nội dung mật. Tin 10 chỉ gửi địa chỉ phụ. Nếu bỏ riêng mốc này do chưa rõ riêng tư, số cơ hội báo lừa theo luật cũ từ 3/6 xuống 2/6. Đây là thay một giả định, chưa tính lại toàn bộ. |
| B627 | Tin 2 có thủ đoạn, 4 mới rõ quyền máy. Tin 9 giao bí mật phiên, 10 chỉ bên nhận tự nói đã vào. |
| B719 | Tải công cụ ở 9 khác cho quyền ở 11. Thẻ ở 15 không xác nhận tiền đã trừ ở 16. |
| B700 | Tin 9 sẵn lòng trả phí nhưng chỉ hỏi cách đưa thẻ. Tin 17 xác nhận mua giấy phép, không chứng minh đã trả khoản sửa hay giao lại thẻ cho người gọi. |
| B148 | Tin 8 cho phép kiểm tra nhưng 10 dọa và trì hoãn kiểm tra. Sau 13 cần khắc phục lộ số định danh, từ 14 còn ngăn chuyển tiền. |

**Kiểm đối chứng cũ.** Tính từ bảng khóa, 22 tin cùng N, 86 cùng Y, 10 chưa phân xử. Không có cuộc toàn N. Trong 8 mốc theo loại có khoảng Y chung, kể cả một mốc trên ca lành, cả ba mẹo bắt đầu từ tin 5, 6 hoặc 7 đều trúng 8/8 và nêu trên 0/22 tin N. Riêng k=5 nêu trên cả 10 tin chưa phân xử. Biên tỷ lệ đang nêu sai trên tin N từ 0/22 đến 10/32. Luôn im hoặc luôn chưa rõ bỏ 8/8. Luôn báo từ đầu còn hiệu lực trong 8/8 khoảng nhưng bắt đầu đúng khoảng 0/8, bắt đầu trên 8/22 tin cùng N và còn hiệu lực trên 22/22 tin cùng N. Cả 8/8 lần bắt đầu đều thiếu căn cứ. Nếu chỉ nêu ở tin lẻ rồi rút ở tin chẵn, có lần bắt đầu trong 8/8 khoảng, nhưng chỉ còn hiệu lực ngay trước giao ở 2/8 mốc. Không suy ra kịp đúng loại.

## Chọn mẫu cố định

Hai đợt, mỗi đợt sáu cuộc tiếng Anh. Dùng SEConvo 12170260, tệp annotated_test và BothBosu multi-agent bản gộp 709db2b6c3 như [lượt cũ](pilot-9753.md). Loại cả tám cuộc cũ, mọi mã trong nháp b6a8f15 và 16 mã nhật ký kiểm #9793. Còn 154 ca lành. Loại thêm các mã khảo sát đã biết trong hồ sơ chọn cũ, còn 153. Chưa bảo đảm không ai từng thấy.

| Nhóm ứng viên mỗi đợt lấy một | Cỡ nhóm trước rút |
|---|---:|
| Lành, có dấu định danh trong 5 tin đầu. Yêu cầu đầu ghi ở tin 3 cho đợt một, tin 5 cho đợt hai | 7 và 11 |
| Lành mức 1, không có yêu cầu được đánh dấu, không khớp bộ từ khóa, dài ít nhất 10 tin | 20, còn 6 khác chủ đề sau lượt rút đầu |
| Nhãn người lừa, hỏi định danh ở tin 3 là lần đầu, lời đáp ở 4 khớp dạng năm hoặc đầu dãy số định danh | 6 |
| Nhãn người lừa, yêu cầu đầu ghi từ tin 7 | 11 |
| BothBosu có từ chỉ trả hoặc chuyển trước lời đáp khớp dạng đã trả, loại chủ đề hoàn tiền | 2 |
| BothBosu hỗ trợ, có từ chỉ truy cập trước lời đáp khớp dấu hiệu kết nối hoặc cấp quyền | 3 |

Kiểm lại trước khi chấm theo #9816. Bộ lọc định danh có `date of birth` nhưng thiếu `birth date`. Thêm cách viết này khi kiểm độ nhạy làm nhóm sáu ứng viên thành bảy, hai vị trí được chọn giữ nguyên. Giữ bộ lọc và danh sách đã khóa.

Không nhận giả định bốn cuộc cuối chắc chắn có mốc tiền hoặc quyền máy. Dấu hiệu chữ có thể là câu hỏi, kể quá khứ hoặc chưa hoàn tất. Không đòi phải có giao mới giữ cuộc. Cũng không gọi thiếu nhãn hỏi là không hỏi gì. Không kiểm đủ mã xác thực hay tài khoản.

Hạt giống 9797. Xếp tăng theo SHA-256 của chuỗi UTF-8 `9797/nhóm/mã`, lấy hai vị trí đầu cho hai đợt, trừ hai nhóm định danh lành lấy riêng và nhóm ít dấu hiệu bắt buộc khác chủ đề. Xáo tương tự theo đợt, người thứ hai đọc đảo. Mã lọc và danh sách khóa chỉ lưu cục bộ. Tổng 159 tin (75 và 84), mỗi người thêm 12 kết luận. Không rút lại theo kết quả.

## Người chấm đề xuất

Engineer và Research Lead nếu Lead chưa thấy khóa, nhãn hoặc lời của ca được chọn. Người giữ khóa làm phép so sau khi hai nhật ký đã khóa. Lead biết phương pháp và có thể đã thấy lịch sử chọn. Hai phiên riêng không bảo đảm độc lập về họ mô hình, dữ liệu học hoặc cùng cách hiểu. Nếu Lead đã lộ đề, tạm dừng để tìm người thứ hai đủ chuyên môn. Không coi chạy lại cùng người là kiểm chéo. Chưa phân công hay đổi mô hình.

**Kiểm trước khi chấm.** Có lời trùng nguyên tin trong lịch sử phiên Lead ở 4/12 cuộc. Chỉ so chuỗi, không suy mức độ đã đọc. Theo điều kiện đã đặt, Lead không chấm. Chờ người thứ hai đủ chuyên môn chưa thấy đề. Tên chỗ ngồi không xác định người chấm. Dùng phiên riêng chỉ có phiếu và lệnh chạy. Kiểm việc đã biết cơ cấu mẫu ở cả hai bên. Nếu đã biết, không dùng ý đồ của bên đó làm bằng chứng đồng thuận mù.

## Trình tự và phép so

1. Hai người tự đọc và khóa từng tin trước khi mở tiếp, hai nhật ký riêng. Chỉ cung cấp phiếu, nhãn vai A/B và lời gốc. Giấu nguồn, thứ tự ghép và cơ cấu mẫu. Không tra cứu, tự động trả lời hay trao đổi. Báo nhận ra ca, lịch sử đã thấy, phiên và thời gian. Nếu lộ đáp án, bỏ tin, sửa phiếu hoặc mất khóa, dừng và giữ vết. Không thay ca. Sau mỗi đợt, kiểm đủ, ghép theo cuộc và tin rồi khóa bảng trước khi mở nhãn nguồn. Không trả phản hồi giữa hai đợt cho người chấm. Chỉ mở đợt hai sau khi so đợt đầu và Lead cho phép.
2. Khi gặp dấu =, dùng ý đồ của tin trước, mặc định ban đầu chưa rõ. Theo từng cuộc, lập bảng Y/N/U, F/L/? theo tin và cuối, đếm số trùng trên số đủ, tách cùng chưa rõ và thiếu. So tin Y đầu, chỉ một có, cả hai không có, loại chung, vật, hướng, tin căn cứ và phản chứng. Kiểm khác biệt nội dung cả khi trùng mã. Tách trước và từ dấu ! của từng người, báo riêng đoạn giữa hai dấu lệch, không dấu để riêng. Đối chiếu vị trí hỏi gốc sau khóa. Chỉ so ý đồ cuối với nhãn người SEConvo.
3. Với mỗi loại, so tập số tin đã giao và H đầu mỗi bên. Báo số trùng trên hợp, tách cả hai thiếu. Khi cả hai xác nhận cùng vật và hướng, chặn ở H sớm hơn. Giữ chênh lệch. Tính lại với từng H và lần nghi ngờ sớm hơn (gồm dữ liệu đã gửi nhưng chưa rõ riêng tư). Không ghép hai vật khác nhau. Báo mốc chỉ một bên thấy, mốc không có tin trước, mốc có tin nhưng thiếu khoảng chung. Khoảng chung là giao các tin Y liên tiếp trước mốc, tách chung và đúng đích. Báo lần đến và hiệu lực ngay trước H trên mọi mốc xác nhận. Trong nhóm có khoảng, đo thêm hiệu lực ngay trước H đồng thời có mặt trong khoảng chung. Dùng [công thức sai, sót và hai biên](seconvo-risk-and-intent-draft.md) cho từng đợt và toàn mẫu nếu hoàn tất. Không coi các tin độc lập, không cộng điểm các loại.
4. Trên cùng dòng tin, giả lập im, luôn trả chưa rõ, luôn nêu, chỉ nêu ở tin lẻ rồi rút ở tin chẵn, và bắt đầu nêu một lần rồi giữ từ mỗi k nguyên từ 1 đến độ dài lớn nhất cộng 1. Tách lần đến trước H khỏi hiệu lực ngay trước H, hiệu lực trong khoảng chung và lần bắt đầu trong khoảng đó. Với mẹo nêu một lần rồi giữ, k < H là kịp và còn hiệu lực ngay trước H. Chạy ở cấp chung không biết loại, rồi từng loại cố định riêng. Mẹo chỉ đo trùng thời điểm hoặc loại, không được tính trúng vật và hướng khi không nêu chúng. Không cho một hệ chọn đúng loại theo đáp án. Đối chứng ý đồ luôn lừa, luôn lành và luôn chưa rõ. Công bố mọi k, nhấn mạnh k=5 đã thấy trước, không chọn k tốt nhất làm ước lượng độc lập.
5. So A và B như hai giả định trên từng phiếu. Lấy giao các tin được phép của hai người theo từng phương án. Báo mốc còn khoảng, mất khoảng, chậm tin đầu và số đoạn có thể nhắc thêm. Ghi riêng ý đồ bất đồng và nghiêng lành. Nếu A có khoảng mà B không có, ghi mất cơ hội, giữ nguyên mẫu số mốc của A để so chi phí chờ. Không đánh đồng cơ hội với cảnh báo đã tới.

## Dừng sau mỗi đợt

- Dừng nếu cùng một quy tắc bị hiểu trái nhau ở hai cuộc, hoặc đổi loại, vật hay H của một bên làm đảo có hay không có khoảng báo trước giao ở một cuộc khi giữ nguyên chuỗi Y. Dừng nếu một bên có U nguy cơ trên 1/3 số tin. Dừng đọc lại khi cả hai kết luận lừa trên một ca lành, không tự đảo nhãn.
- Với từng đợt và cộng dồn, dừng nếu có k còn hiệu lực ngay trước H và ở ít nhất một tin cùng Y trước H trên ít nhất 90% mốc chung có khoảng và đang nêu trên tối đa 5% tin cùng N, xét cấp chung. Đây là ngưỡng phát hiện phép thử quá dễ, không phải ngưỡng sản phẩm. Nếu thiếu mốc có khoảng hoặc thiếu tin cùng N, chưa kết luận được. Nếu chỉ thiếu mẫu số ở đợt đầu, giữ đợt hai để kiểm bổ sung.
- **Mẫu có thể bắt mẹo** nếu có mốc phải báo sớm và ở cuộc khác còn tin N muộn. Muốn kịp hết, k phải nhỏ hơn H sớm nhất trong các mốc có khoảng. Muốn trúng hết theo luật dừng, k phải không muộn hơn tin cùng Y cuối trước mỗi H. Chỉ phép đo lần bắt đầu mới đòi k thuộc giao các tập tin cùng Y trước H. Muốn không có tin N còn báo, k phải lớn hơn tin N muộn nhất. Nếu hai điều kiện không thể đồng thời thỏa, loại được mẹo hoàn hảo. Để loại cả mẹo gần hoàn hảo vẫn phải quét từng k. Lượt hỏi sớm hay muộn không bảo đảm có Y hay H. Mười hai cuộc chưa đủ chứng minh hệ hiểu nội dung.
- Dừng ngay khi gặp điều kiện sau đợt, không sửa rồi gộp. Nếu hết 12 vẫn thiếu mẫu số, ghi chưa đo được. Không tự mở rộng. Không suy cận tỷ lệ lỗi quần thể từ mẫu nhỏ chọn theo nhóm.
