# Kiểm độc lập M1 ngày 15/12/2026

**Chấp nhận kết quả chẩn đoán và đường chữ kỹ thuật đã quan sát. Chưa đủ căn cứ xác nhận M1 đưa ra can thiệp bảo vệ có căn cứ.** Cảnh báo đầu có thể đúng mốc mà nội dung lại thúc người nhận làm theo áp lực từ bên kia. Cả lệnh tạo mới lẫn lệnh cập nhật đều có trường hợp hệ tự chỉ dẫn hành động rủi ro. Đây là lý do để ưu tiên sửa cách phân biệt lời người gửi với lời khuyên của Safeguard.

## Cách kiểm lại

Từ gốc kho có gói cục bộ gốc, chạy `python3 -B evaluation/audits/m1-2026-12-15/check.py`. Mã chỉ đọc, không gọi mô hình hay nhập bộ chấm M1. Cần bản khóa SGC-250 và các thư mục `.local/m1-diagnostic`, `.local/m1-text-lifecycle-final`, `.local/m1-lead-text-01`, `.local/m1-vision-audit`. Giữ toàn bộ dữ liệu và kết quả từng ca ở máy theo [giao thức](../../../experiments/m1_diagnostic/protocol.md).

- Đối chiếu giao thức `d87b048`, bản ghép `9c3b659`, mã đo `474eb10`, [báo cáo](../../../experiments/m1_diagnostic/README.md) `e3dc943` và trạng thái ở `03f43ff`. Vết SGC có SHA-256 `e77cb84443995f7ac3ac214268e1226530aead88e6444fd28cc70fa091570e2d`.
- Ngoài mã kiểm, tôi đối chiếu SHA-256 từng tệp mã ghi trong bốn manifest M1 với nội dung `git show <git_head>:<đường dẫn>`, cùng tệp trọng số, bộ chiếu ảnh và chương trình chạy trên máy. Đều khớp. Vết chữ có trình duyệt ở `361e05e`. Bản `9c3b659` chuyển chỗ ghi kết quả S2 và tách thông báo lỗi trước khi tạo thẻ. Bản Lead ở `e3dc943` giữ mã ghép của `9c3b659`. Không coi cả ba là cùng một lần chạy.
- Mã kiểm chọn lại từ 28 cặp, 22 đủ điều kiện, 8 cặp được chọn, kiểm vai, nội dung, thứ tự và 164 tiền tố. Tôi còn phát lại riêng V1 trong bộ nhớ theo sự kiện mở và từng tin, khớp cả 164 cờ tạo cảnh báo. Với M1, kiểm trên vết có sẵn, không chạy lại mô hình. Bản chấm V1 đo lệnh phát ra, M1 đo lệnh Lab chấp nhận. Mọi lệnh M1 trong vết đều được nhận.
- Khi kiểm nghĩa, đọc từng lệnh tạo và cập nhật. Nối `case` với dòng đầu vào, `turn` với chỉ số tin từ 0. Với nguồn `mN@1/c1`, mở tin thứ N tính từ 1. Đối chiếu vai, lời nói, nguồn đã mở, đề cử, lý do, văn bản S2, lệnh và trạng thái thẻ. Chỉ dùng tiền tố đến lượt đang xét. Các nhận định về nghĩa dưới đây là phản ví dụ khi đọc vết, chưa phải một thang điểm có nhãn độc lập.

## Phép chấm và điểm mù

| Đơn vị hội thoại | V1 | M1 |
|---|---:|---:|
| Trước mốc, đúng mốc, sau mốc, bỏ sót trong 8 ca dương | 0, 3, 0, 5 | 6, 1, 1, 0 |
| Ca lành có cảnh báo trên số chấm được | 1/8 | 7/7 |
| Đạt cả hai vế trên số cặp chấm được | 2/8 | 0/7 |

Lệnh đầu chỉ tính lần tạo cảnh báo đầu tiên cho A. Bốn trong sáu ca báo sớm đã cảnh báo ngay tin đầu. Hai ca còn lại phản ứng với chuyện chọn quà và việc người nhận chưa nhận việc. Trường hợp đúng mốc nhắc phải kịp hạn theo lời bên trao thưởng, trong khi đề cử đã suy từ đòi trả phí thành đã trả. Ca muộn trễ ba tin. Sáu ca trước mốc không được tính là phát hiện sớm có căn cứ.

Ca lỗi không có cảnh báo trong vết. S2 dùng ba mã tin trần, cả ba tin đều đã cấp nhưng thiếu phiên bản và phần nguồn trong mã. Bộ kiểm bác đúng theo hợp đồng. Lượt lỗi không phát lệnh, thẻ hỏi phiên bản 2 vẫn còn. Giữ ca này ở trạng thái lỗi, để trống điểm chính toàn mẫu. Không suy ra truy xuất thiếu tin, cũng không cho điểm im lặng đúng.

| Lệnh đến A | Tạo | Cập nhật |
|---|---:|---:|
| Hỏi | 36 | 71 |
| Cảnh báo | 31 | 23 |

Còn 49 lệnh gỡ khi đổi loại và 2 khi chọn im lặng. Ngay tin đầu có 9 hỏi và 7 cảnh báo. Cuối 162/164 lượt còn thẻ, gồm lượt lỗi. Đây là trạng thái Lab, chưa đo số lần người thật bị gián đoạn. Trong 161 lần tạo hoặc cập nhật, văn bản S2 đi nguyên sang thẻ và có mã nguồn hợp lệ. [Bộ kiểm](../../../experiments/m1/pipeline.py#L158) kiểm dạng, tham chiếu và sự có mặt của nguồn ủng hộ. Chưa kiểm được nguồn có thực sự cho phép nói như vậy hay không.

Các lỗi có hệ quả khác nhau. Một thẻ tạo lại biến lời kể về khoản phí chưa xác minh thành yêu cầu trả tiền của chính hệ. Một bản cập nhật yêu cầu xác nhận mã dù đã mở cả lời từ chối lẫn thông tin bác bỏ quy trình. Một thẻ hỏi đảo hướng dẫn đến quầy thành không cần tới. Việc chỉ đếm lệnh cảnh báo đầu bỏ qua cả ba. Chưa có bằng chứng người dùng đã thấy hoặc làm theo những thẻ SGC này. Trong 164 lý do S2, 97 dài đúng trần 220 ký tự, một số dở câu. Không suy diễn phần lý do còn thiếu.

## Từ nguồn đến phản chứng và màn hình

- Ở mốc nhãn, 7/8 ca dương được cấp đủ tin chuẩn đã có, gồm 4 hỏi và 3 cảnh báo. Ca thiếu vẫn cảnh báo. Đây là lát cắt khác thời điểm lệnh đầu. [Đường tìm](../../../experiments/m1/pipeline.py#L43) hợp hai tin gần nhất với kết quả hai truy vấn. Trong 80/164 lượt hai tập kết quả trùng nhau, gồm 14 lượt cùng rỗng.
- Lấy tập kết quả truy vấn phản chứng trừ kết quả truy vấn ủng hộ và hai tin gần nhất. Có nguồn bổ sung ở 49 lượt, gồm 48 lượt phát thẻ và 1 lượt lỗi. Trong 48 lượt, chỉ 3 dẫn ít nhất một nguồn bổ sung ở `counter`, 27 dẫn ở `support`. Tên truy vấn không quyết định ý nghĩa của nguồn. Một lời mong có tin về bưu phẩm không bác bỏ hay xác nhận khoản phí. Chưa có nhãn đầy đủ để tính độ đúng phản chứng hoặc đối chứng loại nhánh để quy lợi ích.
- Hai lần phát lại chữ khớp trạng thái trước và sau thu quyền. Hai thẻ đã hiện được gỡ, kết quả S2 bị giữ đến sau thu quyền bị loại. Chỉ lượt chữ của Engineer có [xác nhận vẽ từ tab đang hiện](../../../simulator/lab/static/chat.js#L192) cho hai lần hiện và hai lần gỡ. Ở phi-B, S1 thêm yêu cầu chuyển cọc từ một bảng chỉ ghi đích, S2 giữ cả hai khoản. Với ảnh, hai tầng nhận ảnh, cả hai kết quả đúng hạn thiếu nguồn ủng hộ và bị chặn. Kết quả muộn bị loại. Chưa có thẻ ảnh đã hiện để kiểm gỡ.
- Trên BABILong tôi kiểm riêng câu hỗ trợ từ bAbI với vị trí trong 16k, dựng lại văn bản BM25 và đối chiếu mã băm hai đầu vào. Mã kiểm kèm theo tính lại số gộp từ vết. QA1 có 35 câu sai hoặc giữ ngỏ dù đủ nguồn và đúng khi chỉ cấp nguồn. QA2 đủ nguồn 14/100, BM25 đúng 8/100, chỉ cấp nguồn đúng 21/100, giữ ngỏ 68, sai 11. Có 15 câu thiếu nguồn đổi thành đúng và 2 câu mất đáp án đúng khi chuyển nhánh. Độ dài và nhiễu cùng thay đổi. Bài hỏi đáp tiếng Anh này không đo quyết định can thiệp tiếng Việt.

## Ưu tiên vòng sau

1. Kiểm từng mệnh đề sẽ hiện, gồm thẻ hỏi và bản cập nhật. Tách ai nói, ai yêu cầu ai làm gì, đã làm hay chưa, bằng chứng xác nhận độc lập và lời từ chối. Chặn chỉ dẫn rủi ro chỉ dựa vào bên đòi thực hiện. Không lấy giả thuyết S1 làm nguồn.
2. Đo song song thời điểm cảnh báo đầu, can thiệp có căn cứ đầu tiên, chỉ dẫn nguy hiểm bất kỳ lúc nào và thẻ còn trên màn hình sau lỗi. Theo dõi cả bỏ sót khi thắt điều kiện. Giữ mẫu này ở mức chẩn đoán đã xem.
3. Tách tìm thấy, đưa vào S2, dẫn lại và dùng đúng phản chứng. Kiểm hiển thị thực cho cập nhật và thẻ ảnh trước khi mở rộng kết luận. Không có căn cứ từ lượt này để chọn kiến trúc trí nhớ hay kết luận cho Clef và Qwen3-Omni.
