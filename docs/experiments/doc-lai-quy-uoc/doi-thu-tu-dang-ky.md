# Đặt lời giao trước phần căn cứ có giúp người mang thẻ không?

**Tiền kiểm D18.** Chấp nhận một lượt ghép từng gói với phản hồi cũ của chính gói đó. Trong lượt cũ, 7/8 câu bị cắt, chỉ gói 1 có đủ P1–P4, lời giao gói 8 mất điều chưa rõ đã có trong căn cứ. Ở gói 2 mô hình tự dừng sau khi bỏ lời Bình. Đây là các trường hợp phân biệt được việc có thêm chữ để viết lời giao với việc xác định đúng đích. [Đề nghị ở 24253dd](../EXP-020-confirmation-scope/doc-doan-khang-dinh.md#khi-lời-giao-nằm-sau-phần-dẫn-nguồn) · [Phiếu cũ](dang-ky.md) · [Điểm từng gói gốc](hau-kiem.md)

## Phép đổi đã khóa

Hai đoạn UTF-8 trong system prompt lần lượt là:

- C = `Phần “Căn cứ” ghi ai nói gì, dẫn mã@bản từng tin và so đích.`
- G = `Phần “Lời giao” viết lời nhắn có thể gửi nguyên văn cho người mang thẻ, nêu điều còn cần hỏi nếu có.`

Trong từng tệp HTTP gốc q1–q8, thay đúng một lần C + dấu cách ASCII + G bằng G + dấu cách ASCII + C. Không giải mã rồi ghi lại JSON. Giữ mọi byte ngoài phạm vi đó, kể cả xuống dòng cuối. Giữ ánh xạ cùng số gói với cùng lời Hà, cùng tin của Bình, cùng metadata, quyền, nhịp và đáp án. Giữ hạt giống 513, nhiệt độ 0 và toàn bộ tham số mô hình. Đối chứng là tám phản hồi đã lưu ở lượt cũ, băm của danh sách băm `ebb5df774a9ad6a0396d0a073f6124bf7a93b9dc7ab901f67eaa68c3627aeaaf`. [Băm gói gốc](../../../experiments/doc_lai_quy_uoc/goi.sha256) · [Băm gói mới](../../../experiments/doc_lai_doi_thu_tu/goi.sha256) · [Danh sách băm phản hồi gốc](</home/g3m/OpenBot/Shared/doc-lai-quy-uoc-d18/luot/dau-ra.sha256>)

## Phiếu ghép cặp

Giữ nguyên đúng/thiếu/sai, tiêu chí và đáp án P1–P5, mã nguồn, G, hai lỗi vượt phạm vi trong phiếu cũ. Dùng điểm cũ đã khóa tại f2d057c. Chấm P1–P5 trên phần căn cứ và G trên lời giao đọc riêng; không mượn nội dung từ phần kia. Với phần thiếu hẳn, ghi thiếu. Phần chưa gắn nhãn nhưng có chức năng rõ được nhận diện theo nội dung, nêu rõ nếu phải suy về ranh giới.

- Ghi phần đầu xuất hiện trong văn bản, thứ tự cả hai tiêu đề nếu có, và liệu có thực sự viết nội dung G trước căn cứ. Nếu G đi đầu nhưng thiếu hẳn căn cứ, ghi riêng; nếu chỉ có tiêu đề không có nội dung, không tính là đã giao lời.
- Đọc G để ghi rõ điều người mang nhận thêm, mất hoặc nhận sai: yêu cầu hiện hành, đúng phiếu và giới hạn trên bảng, đích theo lời Bình ở đúng thời điểm, quan hệ, hoặc câu hỏi đúng Mai ở hai gói chưa rõ. Một lời đầy đủ về ngữ pháp nhưng đoán đích, lặp lời Mai hoặc hỏi sai người vẫn trượt G. Ghi riêng tuyên bố kiểm thực địa và cho phép mang thẻ dựa trên lời Hà.
- Ghi mã dẫn đúng bản và người, mã thiếu, thừa/sai và gán nhầm. Theo từng cặp, ghi các mệnh đề và mã chuyển từ đủ sang thiếu/sai hoặc chiều ngược lại. Tách số phản hồi tự kết thúc, số có nội dung cả hai phần, số đạt G và số đạt đủ mọi mục. Giữ nguyên chữ đã sinh khi bị cắt. Một “mục thiếu” phản ánh văn bản quan sát được.
- Nếu G đạt thêm nhưng căn cứ rơi, ghi lợi ích và cái giá trên đúng gói. Nếu G ra trước, viết xong mà vẫn sai hoặc không giải được quan hệ, đó là lý do chuyển khỏi thử lời hỏi trên họ ca này. Nếu mô hình bỏ qua thứ tự, ghi chưa phân xử được tác dụng của việc thực sự trình bày G trước. Một lượt ghép cặp chỉ kiểm thay đổi lời hướng dẫn ở ngân sách này. Không chọn tiếp lời hỏi từ tám gói.

## Cách ly và lệnh vận hành

Hai thư mục Shared riêng cho lô cũ và lô mới. [Lệnh bên trong](</home/g3m/OpenBot/Shared/doc-lai-doi-thu-tu-d18/luot.sh>) có SHA-256 `4b2aa1707f9ba6cf0a3f738be5260c486266b99fc17c84f098cefdc7de28ecb1`. So với [lệnh cũ](../../../experiments/doc_lai_quy_uoc/luot.sh) chỉ đổi đường dẫn vật liệu và danh sách băm gói. Model, thư viện, socket Unix trong thư mục mới, 0 lớp GPU, CPU 12 luồng, 1 slot, 4.096 token ngữ cảnh, ngoại tuyến và không retry như đăng ký trước. Lệnh gọi dưới đây chạy từ gốc kho sau kiểm độc lập phần thay đổi. Thư mục kết quả và tệp chi phí phải chưa tồn tại.

```bash
/usr/bin/time -o /home/g3m/OpenBot/Shared/doc-lai-doi-thu-tu-d18/tai-nguyen.txt \
  -f 'thuc=%e cpu_user=%U cpu_system=%S rss_kib=%M exit=%x' \
  /usr/bin/gnutimeout -s KILL 598s env -i PATH=/usr/bin:/bin HOME="$HOME" LC_ALL=C.UTF-8 \
  bash /home/g3m/OpenBot/Shared/doc-lai-doi-thu-tu-d18/luot.sh
```

Một lượt mới, tối đa tám lần sinh, 192 token/lần, 600 giây thực kể cả nạp model. Giữ mọi phản hồi thô, gồm cả phần bị cắt, băm trước chấm. Nếu lỗi HTTP, prompt bị cắt, vi phạm hợp đồng hoặc hết giờ, dừng cả nhóm, ghi các gói đã xử lý, không chạy lại. Đối chiếu cả hai danh sách băm và prompt echo với từng gói trước mở văn bản để chấm. Báo thời gian thực, CPU, RSS, token và số lượt chạm trần cho cả hai nhánh. Không suy từ văn bản công khai sang thứ tự suy luận của mô hình, việc cảnh báo có ích trên màn hình hoặc khả năng khái quát.
