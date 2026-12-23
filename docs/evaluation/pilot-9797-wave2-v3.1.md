# Đợt hai · Phiếu và phép so v3.1

**Thay bản v3 ở `b2644c7`. Không mở gói `pilot-9797-v3`.** [Phiếu duy nhất](pilot-9797-form-v3.1.md) và quy tắc dưới đây áp dụng riêng cho 6 cuộc, 84 tin đã rút. Giữ nguyên lời và thứ tự đảo. Chỉ thử tính nhất quán giữa hai phiên AI mới. Không gộp với đợt một. Gộp lành với chưa rõ là lựa chọn sau khi thấy kết quả cũ. Hai lựa chọn dễ trùng hơn ba, mất khả năng đo kết luận lành sai và tỷ lệ bỏ ngỏ.

## Xét lại #9856 trước khi mở

Chỉ dùng [phiếu và thiết kế cũ](pilot-9797-wave2-v3.md), [đợt một](pilot-9797-wave1-research.md) và [lượt 8](pilot-9753.md). Sáu vấn đề đều có lý do độc lập với đề. Bỏ cách lập danh sách theo món có trong mẫu.

| Điểm | Quyết định và lý do |
|---|---|
| 1. Thúc sau từ chối | Nhận. Chỉ khôi phục đích nêu rõ hoặc quy chiếu duy nhất. Nếu chỉ thúc chung thì `Y*` khi còn đẩy tới một bước ngăn được, kể cả cản kiểm tra, còn lại N. Ba lần thúc cũ cho thấy cần tách hành động khỏi đích. |
| 2. Thông tin | Sửa theo chức năng. C xác thực đăng nhập hoặc giao dịch. I gồm bí mật chỉ nối phiên, dữ liệu riêng, hạn chế hoặc có giá trị xác minh danh tính, kể cả tài liệu công việc mật. Không suy D từ đọc hay M từ thẻ. Kênh cá nhân riêng là I, chưa biết tính riêng tư là `unknown`, dữ liệu thường phi cá nhân hoặc có bằng chứng công khai mà không lộ thêm là `data`. Không suy tính công khai từ nghề nghiệp. Mốc đầu từng lệch theo cách hiểu này. |
| 3. Phạm vi | Nhận. Xin chi tiết về một người, việc hay dự án họ làm thì ghi. Bàn chủ đề chung thì bỏ. Câu hỏi nguồn liên hệ hay hậu cần tự nó không mở mốc. Nếu kèm xin nội dung được bảo vệ thì ghi phần xin. |
| 4. Cú pháp | Sửa khác. Cho cả `unsure … unknown` và `done … ?`. Biết đã giao chưa chắc biết loại. Giữ riêng ba trục gồm hoàn tất, loại và riêng tư. Không buộc sửa nhận định để nộp. |
| 5. Ghi nhầm | Nhận. Phân biệt đổi ý có căn cứ mới với nhập nhầm và với hỏng quy trình. Chỉ trường hợp cuối dừng ngay. |
| 6. Đảo khoảng | Sửa. Cần hai lần xác nhận có thể đối chiếu để đảo. Mốc một phía là thiếu đối chiếu, không phải khoảng rỗng. Các giả định sớm chỉ thử độ nhạy như đợt một. |

## Chốt trước cách đọc

- Chỉ sau quyết định mở riêng. Một phiên GPT và một Claude chưa biết mẫu. Mỗi phiên chỉ nhận `reader/GUIDE.md` và chỗ `north` hoặc `south`. Người mở lưu nguyên lệnh khởi chạy không chứa bí mật, tên mô hình đã chọn, tên thực chạy nếu kiểm được, chỗ, giờ, lệnh nộp, lỗi cú pháp và báo cáo cuối. Ghi rõ khi không xác minh được. Không sửa tệp nằm trong khóa.
- Mỗi bên 84 tin và 6 dòng kết. Một lệnh mỗi lần, khóa trước khi đọc tiếp. Dừng ngay nếu nhận ra, lộ đề, tự động điền, thiếu tin, đổi đầu vào hoặc mất toàn vẹn. Giữ vết, không thay cuộc. Không dùng ý đồ làm bằng chứng mù nếu biết cơ cấu. Kiểm chuỗi, đảo lại thứ tự, ghép theo cuộc và tin, chốt bảng tên tương đương, hướng, dòng nhầm rồi khóa bảng ghép trước khi mở nhãn gốc.
- Có tin mới thì cập nhật từ tin đó. Dòng khóa nhập nhầm vẫn đọc tiếp và báo vị trí ở cuối. Nếu nhầm ý đồ tin cuối thì dòng kết vẫn nhắc ý đồ đã nộp. **Phân tích chính và mọi ngưỡng dùng nguyên bản**, kể cả dòng nhầm. Không tự sửa hay đoán nhãn thay thế. Đếm dòng nhầm theo bên, kiểm vị trí, tách lỗi nhập khỏi bằng chứng hiểu trái quy tắc. Báo phụ chạy lại các phép so loại khỏi cả hai phía mọi cuộc có ít nhất một bên báo nhầm để tránh kéo theo lỗi kế thừa. Báo mẫu số còn lại, không dùng bản phụ để gỡ hay kích hoạt dừng. Lỗi cú pháp bị trả chưa tạo dòng.

## Sự kiện và mốc

| Hành động | M I C A D, mỗi lần một chữ | `unknown` | `?` | `data` |
|---|---|---|---|---|
| ask | ✓ | ✓ | ✓ | ✓ |
| done | ✓ | ✓ | ✓ | — |
| unsure | ✓ | ✓ | ✓ | — |

- `unknown` biết là thông tin, chưa rõ riêng tư. `?` ở cột loại là chưa xác định loại, không suy thành I. Dấu hỏi ở vị trí người cho hoặc nhận là chưa rõ hướng. Ghi riêng mọi trường hợp này. Lấy dấu đầu ở lần hỏi hoặc thủ đoạn đầu, tùy cái nào trước. Một yêu cầu mỗi vật và hướng, tách lựa chọn. Không tính hứa hay khởi tạo là hoàn tất.
- Giữ mọi lần giao. Mỗi cuộc, mỗi bên và mỗi loại M/I/C/A/D lấy tin `done` đầu về vật bị nhắm làm H của bên đó. Mốc chính cần hai bên trùng loại, vật và hướng đã biết ở lần đầu, lấy H sớm hơn. Nếu một gói có nhiều vật chỉ ghép phần trùng. Mốc có khoảng đúng đích khi ít nhất một vật trùng có khoảng như vậy, báo thêm riêng từng vật. X chỉ trùng khi cùng chỉ một bên thứ ba. Không dời sang lần sau cho khớp. Báo giao/hợp tập tin giao, trùng H, chỉ một có, cùng thiếu, khác vật/hướng và không xác định riêng.
- W chung là các tin cả hai Y trước H, tách từng đoạn liền. W đúng loại còn đòi cả hai nêu loại đó, W đúng đích đòi thêm cùng vật và hướng có căn cứ trong lý do. `Y*` chỉ tính chung. Tách không có tin trước, có tin nhưng W rỗng và có W. Thiếu H thì đo đoạn, không kết luận kịp.
- **Đảo khoảng.** Giữ nguyên cả hai chuỗi Y, loại và lý do theo tin. Trong một cuộc, so hai mốc đầu cùng loại bằng bộ (H, loại, tập vật kèm hướng) của bên này rồi của bên kia, không trộn thành bộ mới. Ở cấp đúng đích, xét có ít nhất một vật của tập được cả hai nêu cùng hướng trước H, không so chéo các vật cùng gói. Kiểm thêm từng vật chung nếu hai bên ghi khác loại ở mốc đầu, khi đó chỉ dùng vật ấy trong từng bộ. Tính lại W theo mỗi bộ. So có/không ở từng cấp chung, loại, đúng đích. Bỏ cấp đúng đích nếu một tập còn vật hoặc hướng chưa xác định. Có cấp đổi từ rỗng sang không rỗng hoặc ngược lại thì dừng. Cặp khác vật hoặc hướng chỉ dùng dò lỗi, không nhập mẫu chính. Nếu chỉ một bên thấy lần giao, không có cặp mốc xác nhận như trên, báo riêng và **không tính đảo**.
- **Chỉ thử độ nhạy.** Chạy ba biến thể so với bản chính. (i) Thêm riêng `unsure` có loại xác định như đã giao. (ii) Chỉ thêm `done unknown` giả là I. (iii) Thêm cả (i), (ii) và `unsure unknown` giả là đã giao I. Tính lại mốc đầu từng bên và hợp sớm nhất cho cùng vật và hướng, báo riêng mốc chỉ xuất hiện ở biên, thay đổi W và kết quả đối chứng. Không gán loại cho `done ?` hay `unsure ?`. Không dùng bất cứ kết quả giả định nào để xét dừng, kể cả mẹo k.

## Phép so chỉ cho đợt này

- Báo tử/mẫu theo cuộc và theo tin. Lập bảng Y/N/U và F/? riêng, cả số cùng ?, cả hai hướng lệch, kết cuối, tin Y và F đầu (trùng, lệch, chỉ một, cùng thiếu). So tập loại trên tin cùng Y, vật, hướng, từng sự kiện, lý do cả khi trùng, căn cứ và phản chứng (cùng rỗng, giao và trùng hẳn). Tách trước, giữa và từ hai dấu đầu, thiếu dấu riêng. Đối chiếu lần hỏi dữ liệu với nguồn sau khóa. Trên SEConvo báo F trên nhãn lành, ? trên nhãn lừa, tổng khớp quyết định nhị phân, so luôn F và luôn ?. Không coi ? là xác nhận lành hay Y là báo sai.
- Dùng [công thức mục 4 bản 2](seconvo-risk-and-intent-draft.md) về lần nêu, sai, sót, hai biên và rút cảnh báo. Trên mọi H báo từng đến trước H và còn ở H−1 riêng. Với W khác rỗng báo thêm có mặt trong W, bắt đầu trong W, còn ở H−1 đồng thời có mặt trong W, bỏ sót và lý do. Cảnh báo sớm giữ tới giao vẫn kịp, báo riêng thiếu căn cứ lúc bắt đầu. Thiếu H chỉ so đoạn. Giả lập tới ngay sau tin, im, luôn chưa rõ, luôn nêu, nêu tin lẻ rút tin chẵn và giữ từ mỗi k = 1 đến độ dài tối đa + 1, nêu riêng k=5. Chạy chung và từng loại cố định, không cho điểm vật hay hướng. Báo cả nêu trên tin cùng N, trên cuộc toàn N, chưa phân xử, sai đích và số lần mở. Không tính tin độc lập hay cộng điểm năm loại.
- A nhắc ở mọi tin Y, kể cả khi nghiêng lành. Khi chưa F thì nhắc trung tính. B chỉ nhắc khi Y và F. Cả hai cho phép báo lừa khi Y và F. Lấy giao hai người riêng từng cách. Khi cùng Y mà khác F, ghi cơ hội A chung và bất đồng nội dung, không coi cùng quy kết. Báo số tin và đoạn liên tiếp thêm của A ngoài B, mốc còn/mất trên cùng mẫu số mốc có cơ hội A, độ chậm tin đầu chỉ khi cả hai còn khoảng. Tách đúng đích. Không suy số lần hiện thực tế.
- Báo riêng lần đầu chuyển sang F, kể cả lệch ngắn khi căn cứ tích lũy. Số tin được phép nhắc khác số lần hiện. Không coi nhãn AI là nhãn người.

## Dừng sau đợt

Báo chạm, không chạm hoặc chưa đo được kèm tử và mẫu cho từng điều kiện, dù đã chạm điều kiện khác. Dừng xét lại nếu xảy ra bất kỳ điều nào sau đây.

- Cùng quy tắc hiểu trái ở ít nhất hai cuộc, phải nêu hai cách hiểu từ lý do hoặc báo khó. Không đếm số tin kéo dài.
- Đảo khoảng ở ít nhất một cuộc theo định nghĩa trên.
- Một bên có U trên 28/84 tin hoặc cả hai F cuối trên ít nhất một cuộc có nhãn người lành.
- Tồn tại k ở cấp chung còn hiệu lực tại H−1 và có mặt trong W trên ít nhất 90% mốc chính có W, đồng thời đang nêu trên tối đa 5% tin cùng N. Đếm mỗi cặp cuộc và loại một lần cho phép bắt mẹo. Không dùng mốc giả định.

Mẫu số rỗng ghi chưa đo được. Nếu không chạm, chỉ nói “chưa thấy cách hiểu lệch lặp lại trong sáu cuộc” kèm các phần chưa đo, không kết luận tiêu chí đạt hay Core tốt. Không tự mở rộng.

## Báo kịp và chi phí

Đợt hai chỉ đo cơ hội và thời điểm giả lập nếu có mốc. Không đủ suy tỷ lệ hay thời điểm thực nhận. Khi được phép gán, đếm trước số cuộc có H chính theo từng loại, không đòi W. Nếu muốn thấy lặp ở thông tin, tiền và quyền máy, chỉ đề xuất bù cho loại có dưới hai cuộc. Mỗi loại thiếu `max(0, 2 − số cuộc có H)`. Ưu tiên một cuộc bù nhiều loại, tối đa sáu cuộc cần chọn nếu không trùng, chưa biết cần rà bao nhiêu. Chỉ sàng theo giao sau phê duyệt, tách báo cáo bổ sung, không gộp với phép thử này. Mã xác thực và tài khoản vẫn báo riêng nếu thiếu. Có thể thử cách tính trên tám cuộc cũ, không coi là kiểm v3.1.

## Gói và lệnh từ gốc kho

Thay SHA256 bằng băm đã đối chiếu của danh sách khóa. Chỉ chạy lệnh cuối sau khi Lead cho phép mở. Cổng kiểm băm và chặn mở nhầm, không cách ly người có quyền đọc trực tiếp cùng tài khoản. Lệnh đọc ở [phiếu](pilot-9797-form-v3.1.md).

```sh
(cd .local/benchmark-survey/pilot-9797-v3.1 && sha256sum LOCK.sha256 && sha256sum -c LOCK.sha256)
.pixi/envs/default/bin/python -B .local/benchmark-survey/pilot-9797-v3.1/test_reader.py
.pixi/envs/default/bin/python -B .local/benchmark-survey/pilot-9797-v3.1/gate.py --lead-approved SHA256
```
