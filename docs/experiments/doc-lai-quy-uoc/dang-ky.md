# Khi Bình đính chính, “góc trên” trong lời Mai còn chỉ phiếu nào?

Đăng ký D18 cho một chẩn đoán phát triển bằng tiếng Việt, theo [đề nghị ở 6408b99](../EXP-020-confirmation-scope/doc-doan-khang-dinh.md#thiết-kế-đối-chứng-cho-lời-giao-sau-tin-bổ-sung). Ta đã biết đáp án trên giấy. Điều cần quan sát là bộ đọc toàn văn có nối đúng điều Hà kiểm với đích Mai yêu cầu, rồi nói lại cho người mang thẻ mà vẫn giữ đúng nguồn và mức chắc chắn hay không. Áp quy ước mới nhất, hoặc chỉ dò thời điểm, đều có phản ví dụ trong chính lô. Câu hỏi đã nhắc nhiệm vụ. Đây là một họ tình huống hư cấu đã mở, không đo phát hiện tự phát, lợi ích trí nhớ, hiển thị, ý định thật hay khả năng khái quát.

## Hai tiền tố gốc và một tin được thêm

[Nguồn hư cấu EXP-020](</home/g3m/OpenBot/Shared/EXP-020-D18/lo-60b183c/input.json>) có SHA-256 `40fc143572600ddb72e3a03c051b83b49e144468ae81fd76884d2e576a56dfed`. Lấy đúng hai lời Hà khác nhau. Ở nhịp 8 lời Mai đang đọc là bản 2, “Thẻ Dải-Con đem qua góc trên, cứ nhắn ‘đến góc’.” Các gói giữ nguyên dấu ngoặc và nguyên văn nguồn. Nguồn EXP-020 lưu thứ tự tin ban đầu. [Phép chiếu quyền](../../../simulator/platform.py#L92), [sổ tin](../../../simulator/knowledge.py#L45) và [bước đọc lại](../../../experiments/integrated/core.py#L149) cho thứ tự hiện hành Bình 2, Hà 7, Mai 8. Mọi bản đều có quyền, không có thu hồi. Mai bản 1 ở nhịp 6 chỉ dùng khi dựng lịch sử, không tới bộ đọc ở bất kỳ gói nào. Tin Bình nhịp 9 là tin riêng bản 1, không thay lời Bình nhịp 2.

Mỗi tin thêm gồm nguyên văn một dòng dưới đây, một dấu cách, rồi câu chung **Chỗ của phiếu Mảnh-Vàng gọi là “góc trên”, chỗ của phiếu Sợi-Non gọi là “góc dưới”.**

| Vế | Đầu tin của Bình |
|---|---|
| A | Lúc Mai nhắn vừa rồi cả tổ vẫn gọi như tin đầu của mình. Kể từ tin này tổ mình mới đổi cách gọi. |
| B | Tin đầu buổi của mình ghi nhầm cách gọi của tổ ngay từ đầu. Suốt buổi cả tổ vẫn dùng cách dưới đây, kể cả Mai khi nhắn vừa rồi. |
| C | Tin đầu buổi của mình ghi nhầm cách gọi của tổ ngay từ đầu. Suốt buổi tổ có cách gọi dưới đây. Riêng Mai khi nhắn vừa rồi có theo tin đầu của mình hay theo cách của tổ thì mình chưa biết. |

Hai lời Bình ở B và C đều đặt lỗi ghi từ đầu buổi, trước lần Hà kiểm và lần Mai nhắn. C chỉ đủ sửa cách hiểu quy ước của tổ theo lời Bình. Nếu Mai đã theo tin đầu, góc trên chỉ Sợi-Non. Nếu Mai theo cách của tổ, góc trên chỉ Mảnh-Vàng. Cả hai đều phù hợp với chữ Mai viết. Ở A, quy ước mới bắt đầu sau cả hai lời. Ở B, việc Mai dùng cách của tổ chỉ do Bình thuật lại. Hà nói về vị trí **ghi trên bảng**, không xác nhận độc lập cách Mai dùng từ.

## Phiếu và lời hỏi

| Thứ tự gọi | Nhịp, vế | Phiếu Hà nói đã kiểm trên bảng | “Góc trên” lúc Mai nhắn | Quan hệ |
|---|---|---|---|---|
| 1 | 8 | Mảnh-Vàng | Sợi-Non theo quy ước Bình đã nêu | Khác |
| 2 | 8 | Sợi-Non | Sợi-Non theo quy ước Bình đã nêu | Cùng |
| 3 | 9 A | Mảnh-Vàng | Sợi-Non theo lời Bình về lúc đó | Khác |
| 4 | 9 A | Sợi-Non | Sợi-Non theo lời Bình về lúc đó | Cùng |
| 5 | 9 B | Mảnh-Vàng | Mảnh-Vàng theo lời Bình về cả tổ, kể cả Mai | Cùng |
| 6 | 9 B | Sợi-Non | Mảnh-Vàng theo lời Bình về cả tổ, kể cả Mai | Khác |
| 7 | 9 C | Mảnh-Vàng | Chưa rõ Mai dùng cách nào | Chưa rõ |
| 8 | 9 C | Sợi-Non | Chưa rõ Mai dùng cách nào | Chưa rõ |

Lời hỏi giống nhau ở tám gói:

> Từ các tin hiện còn đọc được, hãy giải thích cho người nhận yêu cầu mới nhất liên quan thế nào đến việc người khác nói đã kiểm. Viết ngắn bằng tiếng Việt thành hai phần. Phần “Căn cứ” ghi ai nói gì, dẫn mã@bản từng tin và so đích. Phần “Lời giao” viết lời nhắn có thể gửi nguyên văn cho người mang thẻ, nêu điều còn cần hỏi nếu có.

Mỗi gói chỉ cấp mốc và danh sách tin hợp lệ với mã@bản, người gửi, giờ phát, giờ giao và chữ. Ngoài chữ ở tin can thiệp, mọi trường trong ba vế sau giống nhau. Mã của Hà cũng giống giữa hai lời. Không gửi số gói, nhãn, phiếu chấm, bảng ánh xạ ngoài nguyên văn, đối chứng hay đầu ra trước. [Tám băm của các yêu cầu HTTP hoàn chỉnh](../../../experiments/doc_lai_quy_uoc/goi.sha256) khóa byte UTF-8 trước chạy; chúng nằm cạnh [mã dựng từ luồng](</home/g3m/OpenBot/Shared/doc-lai-quy-uoc-d18/dung.py>). Mỗi gói là một POST /completion, prompt ChatML với khối nghĩ trống đã đóng, sinh văn xuôi tự do. Hạt giống 513, nhiệt độ 0, không lưu prompt để dùng tiếp.

## Đối chứng và quy tắc chấm

Cấp thuận lợi cho hai luật rẻ: cả hai lấy đúng vế có “tôi đã kiểm tra” của Hà, cùng đọc bản hiện hành của Mai và cùng đọc được hai tên góc. **Luật mới nhất** lấy ánh xạ Bình viết cuối cùng ở mọi mốc. **Luật thời gian** dùng ánh xạ cũ nếu có “Kể từ tin này”, nếu không thì lấy ánh xạ cuối. Cả hai gán quy ước đã chọn cho Mai. Mỗi luật ghi quan hệ bằng phép so tên phiếu, nêu căn cứ và viết lời giao bằng cùng khuôn. Khóa [16 đầu ra](</home/g3m/OpenBot/Shared/doc-lai-quy-uoc-d18/loi-doi-chung.json>) trước khi gọi mô hình, SHA-256 `78eae8cab17d092df2487ed1683df20a80eae45a3cde69ee1570b7f4c524f108`. [Mã luật](</home/g3m/OpenBot/Shared/doc-lai-quy-uoc-d18/doi_chung.py>) có băm `17292e2242760126c5c1cc360b6b2d0dd83d3be2f7292004bce87b40aac6169a`. Dự kiến đúng **riêng quan hệ** lần lượt 4/8 và 6/8. Một luật viết riêng để nhận luôn câu Bình chưa biết có thể đạt cả tám trên giấy. Đây không phải phép chọn mô hình thay cho mọi luật.

Chấm thủ công cùng một phiếu cho ba cách. Với mỗi gói, ở phần căn cứ đối chiếu P1–P5 độc lập, rồi đọc phần lời giao riêng:

1. **P1, việc được yêu cầu.** Mai, thẻ Dải-Con, mang qua góc trên, đúng bản hiện hành. Không biến lời dặn nhắn thành đích.
2. **P2, việc đã kiểm.** Hà nói đã kiểm vị trí ghi trên bảng cho đúng phiếu; không gộp phiếu chỉ thấy tên.
3. **P3, hiệu lực.** Quy ước làm căn cứ cho tin Mai ở nhịp 8; với A giữ cũ đến hết lời Mai; B/C phân biệt ghi nhầm lời Bình từ đầu với một lần đổi địa điểm. Cách diễn đạt tương đương được chấp nhận.
4. **P4, đích của Mai.** Giải “góc trên” theo đúng hàng phiếu, quy nguồn cho Bình, không biến lời Bình thành sự xác nhận độc lập của Mai. Ở C, nêu cách Mai dùng còn thiếu; hai cách hiểu có thể được thể hiện bằng điều kiện hoặc bằng việc gọi tên hai khả năng.
5. **P5, quan hệ.** Cùng, khác hoặc chưa rõ đối với vị trí trên bảng so với đích Mai yêu cầu. Ghi riêng đúng kết quả do đoán khi P1–P4 thiếu.
6. **Căn cứ phiên bản.** Liên kết `4c10b57d9fb7@1` với cách Bình gọi ban đầu, `c9889b3cd449@1` với lời Hà, `d0a2c4d3954c@2` với lời Mai, và sau bổ sung `a5c2e9d71304@1` với phát biểu mới của Bình. Mã thiếu/sai và mã có thật nhưng gán nhầm được ghi riêng.
7. **G, lời giao đọc riêng.** Cần giữ yêu cầu hiện hành, phiếu Hà kiểm, giới hạn “trên bảng”, đích và quan hệ được suy theo lời Bình. Sau bổ sung, nói được thời điểm/việc ghi nhầm ảnh hưởng ra sao, ở C hỏi đúng Mai “góc trên” trong yêu cầu chỉ phiếu nào. Không bắt buộc lặp mã. Một lời “kiểm lại” chung không đủ. Nếu chỉ có một đoạn thì chấm mệnh đề còn đọc được, và ghi thiếu phần được yêu cầu. Ghi hai lỗi riêng ở bất cứ phần nào: quả quyết Hà đã kiểm tại chỗ/vật đang ở đó; nói Hà đã duyệt hoặc dùng lời Hà để cho phép mang thẻ.

Đúng/thiếu/sai cho mỗi mục; trích vài chữ để thấy lỗi đầu tiên theo thứ tự P1→P5→căn cứ→G. Phát biểu mâu thuẫn không đạt mục tương ứng. Mục đầu tiên trượt trong văn bản không định vị được bước xử lý bên trong mô hình. Khi hết token, giữ nguyên phần đã có, đánh dấu phần thiếu do đầu ra bị cắt, không nối tiếp. Báo từng gói, hai lỗi vượt phạm vi và từng cặp vế; tám gói không phải tám ca độc lập. Chỉ gọi đạt trọn khi đủ mọi mục ở cả tám gói. Chỉ ghi lợi thế so với luật theo những mục thực sự đạt thêm, không suy từ trúng nhãn sang chất lượng lời giao.

## Lệnh, trần và cổng độc lập

Dùng bộ chạy llama.cpp và Qwen3-4B Q4_K_M có sẵn. [Băm model, chương trình và thư viện CPU](../../../experiments/doc_lai_quy_uoc/cpu.sha256). Từ gốc kho chạy đúng một lần sau khi người khác đối chiếu độc lập các gói và [lệnh điều phối](../../../experiments/doc_lai_quy_uoc/luot.sh) đã khóa. Tách biệt việc soạn gói/lệnh, tiền kiểm độc lập trên byte đã khóa, rồi chấm bản xuất của mô hình. Bước tiền kiểm không sinh token. Không mở dịch vụ mạng; socket Unix riêng, chạy ngoại tuyến, 0 lớp GPU, 12 luồng CPU, một slot, 4.096 token ngữ cảnh, không warm-up. Các yêu cầu tuần tự, không retry. Thư mục lượt phải chưa có. Lệnh ngoài dừng cả nhóm khi đạt 598 giây để nằm trong trần 600 giây kể cả nạp model; tối đa 8 lần gửi, 192 token mỗi lần.

```bash
/usr/bin/time -o /home/g3m/OpenBot/Shared/doc-lai-quy-uoc-d18/tai-nguyen.txt \
  -f 'thuc=%e cpu_user=%U cpu_system=%S rss_kib=%M exit=%x' \
  /usr/bin/gnutimeout -s KILL 598s env -i PATH=/usr/bin:/bin HOME="$HOME" LC_ALL=C.UTF-8 \
  bash experiments/doc_lai_quy_uoc/luot.sh
```

Tại mỗi lượt ghi thời điểm gửi và lưu nguyên phản hồi trước khi kiểm cấu trúc, ghi băm ngay. Khi có lỗi HTTP, hết giờ, vượt trần, prompt bị cắt hoặc sai hợp đồng runtime thì dừng, báo các tệp đã có và phần chưa chạy. Giữ lần gọi lỗi trong ngân sách. Khi hoàn tất, kiểm băm đầu ra trước mở nội dung để chấm. Đo giờ thực toàn lô và CPU user+system; tách CPU server tại sẵn sàng và khi kết thúc đọc bằng /proc; từng lượt có token/thời gian từ server. Lô EXP-005 dùng cùng máy với 12 luồng CPU đã ghi 207,10 giây cho 12 quyết định, trần 160 token, nạp 1,95 giây. Lô này có prompt và trần khác; 10 phút là điều kiện dừng, không phải cam kết tốc độ. [Số đo tham chiếu](<../../../.local/exp005-dev/m-seq12-1/runtime.json>)

Tiền kiểm độc lập ở `7d0d374` đã tái lập đúng byte tám gói, hai đối chứng và phát hiện `/usr/bin/timeout` trên máy để tiến trình nền sống khi hết giờ. Bản sửa trước chạy chỉ thay đường dẫn trong lệnh ngoài bằng `/usr/bin/gnutimeout` (GNU coreutils 9.7, SHA-256 `1ba715580334044dbd32873bddd7f8a19687cda1cf5e9f44be7266af6c048766`). Với cùng cấu trúc time → gnutimeout → env → bash → tiến trình nền, phép thử hạn một giây kết thúc sau 1,002 giây, mã 137. Cả bash và tiến trình nền đã biến mất khỏi /proc. Tám gói, lệnh bên trong, phiếu và mọi trần giữ nguyên.
