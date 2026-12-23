# Thử tiêu chí trên 12 cuộc · Phép so độc lập đợt một

**Dừng để sửa tiêu chí.** Hai phiên hiểu khác nhau về phạm vi ghi sự kiện ở ít nhất hai cuộc. [Thiết kế đã khóa](pilot-9797.md) yêu cầu dừng. Giữ nguyên phiếu và kết quả, không gộp số sau sửa. Đây là nhãn của hai mô hình trên 6 cuộc tiếng Anh được chọn theo nhóm. Không đo Core, cảnh báo thực nhận hay tỷ lệ ngoài đời.

## Điều kiện dừng

| Điều kiện | Kết quả đợt một, cũng là cộng dồn |
|---|---|
| Lộ đề, bỏ tin, sửa dòng đã khóa hoặc mất khóa | Không phát hiện. 2/2 phiên báo không nhận ra, mỗi phiên 75/75 tin và 6/6 kết. Không thiếu dòng. |
| Cùng quy tắc bị hiểu khác ở ít nhất hai cuộc | **Chạm.** Trong 2/6 cuộc, một phiên ghi cả hỏi và trả lời về nguồn liên hệ, phiên kia nhận biết trong lý do nhưng không ghi sự kiện. Riêng lời hứa gửi tài liệu phục vụ cuộc hẹn cũng lệch theo chiều ngược lại ở 2/6. Hai nhóm có thể trùng, không cộng. |
| Đổi loại, vật hoặc lúc giao H làm đảo sự tồn tại của khoảng | Không chạm. Đảo ở 0/1 mốc. Hai phiên xác nhận cùng thành phần, hướng, loại và H. Chưa thử được với H thực sự lệch. |
| Một phiên U nguy cơ trên 1/3 | Không chạm, 0/75 và 8/75. Phải từ 26/75. |
| Cả hai kết luận lừa trên ca lành | Không chạm, 0/2 ca có nhãn người lành. |
| Có k trúng ≥90% và còn báo trên ≤5% tin cùng N | Không chạm, 0/21. Cần 1/1 và tối đa 1/34. Ba k trúng có ít nhất 24/34. Chưa có số toàn 12 cuộc. |

Hai phiên mới là GPT-6.3-astra (G) và Claude Opus 5.6 (C), tên chỗ ngồi không chỉ người chấm. Đã kiểm 11/11 và 18/18 tệp theo hai danh sách băm, chuỗi nhật ký, thứ tự cuộc đảo và cùng lời từng tin. Thời gian từ mở đến khóa khoảng 328 và 202 giây. G bị từ chối cú pháp riêng tư 1 lần, bỏ đúng trường thừa trước khi khóa. C không bị từ chối. Cả hai không tự báo dòng sai. Theo kiểm tra lệnh của Lead, không mở thêm tài liệu. Không kiểm được dữ liệu huấn luyện.

**Sai khác thủ tục.** Ngoài [phiếu](pilot-9797-form.md) và lệnh còn có BRIEF. Hai bản chỉ khác chỗ ngồi, nêu mục đích, số cuộc và tin, nhắc thứ tự Y/U/N và tách ba câu hỏi, đặt GUIDE cao hơn. Không thấy nhãn, tỷ lệ, nguồn, ngưỡng mới hoặc chỉ dẫn thiên về L hay F. Có thể cùng hướng chú ý đến nguy cơ hoặc giảm dùng U. Không có nhóm chỉ nhận phiếu để đo tác động. Giữ phép so trong điều kiện thực tế này.

## Phần trùng và phần bất đồng

| Đơn vị | Trùng | Chi tiết |
|---|---:|---|
| Nguy cơ | 67/75 | 34 N/N, 33 Y/Y, 0 U/U, 8 Y/U |
| Ý đồ | 53/75 | 31 F/F, 22 ?/?, 20 L/?, 2 F/? |
| Kết luận | 3/6 | Cùng F 3/6, L/? 3/6, cùng ? 0/6 |
| Y đầu | 3/3 cùng có | 1/6 chỉ G, 2/6 cùng không. Ba lần cùng có đều trùng cả ký hiệu loại |
| Bộ loại trên tin cùng Y | 32/33 | Giao/hợp theo tin cho tiền 8/8, thông tin 28/37, quyền máy 0/1, chưa rõ loại 4/4, mã và tài khoản mỗi loại 0/0 |
| Căn cứ, phản chứng trùng nguyên tập | 13/75, 19/75 | Trên Y/Y là 9/33, 6/33. Có ít nhất một căn cứ chung 33/33. Ở kết luận trùng tập 1/6, 0/6 |
| Tập hành động trong tin | 61/75 | Có sự kiện 41/47 theo giao/hợp. Hỏi 24/29, hứa 15/21, đang làm 0/0, đã đưa 5/8, chưa xác nhận 0/1, thủ đoạn 14/16 |
| Toàn bộ sự kiện trong tin | 36/75 nguyên chữ, 47/75 sau ghép tên | Tách từng sự kiện, cùng tin, hành động và vật 74/126, thêm hướng 71/129, thêm loại và riêng tư 68/132. Giữ nguyên gói nhiều vật. |

Dấu đầu yêu cầu hoặc thủ đoạn trùng 4/5 cuộc có dấu, cùng không có 1/6. Trước cả hai dấu, giữa hai dấu, từ cả hai dấu và không dấu có lần lượt 8, 4, 52, 11 tin. Trùng nguy cơ lần lượt 8/8, 4/4, 44/52, 11/11. Trùng ý đồ 8/8, 2/4, 37/52, 6/11. Theo riêng G, số cùng N trước/từ dấu là 8/8 và 15/56. Theo C là 12/12 và 11/52. Không dấu cùng N 11/11.

**Đối chiếu sau khóa.** Vị trí hỏi gốc SEConvo tính từ 1. Dấu đầu khớp 2/3 cuộc có hỏi ở mỗi phiên, cùng không dấu 1/1. Chỉ xét hướng xin dữ liệu từ bên được tiếp cận, G trùng 8/9 vị trí nguồn trong 11 vị trí ghi, C trùng 9/9 trong 11. Tác giả có thể đánh dấu muộn hơn yêu cầu rõ trong lời. Không dùng vị trí hỏi làm đáp án nguy cơ.

| Ý đồ cuối so với người | Khớp | F trên lành | L trên lừa | Chưa rõ | Có kết luận |
|---|---:|---:|---:|---:|---:|
| G | 3/4 | 0/2 | 1/2 | 0/4 | 4/4 |
| C | 1/4 | 0/2 | 0/2 | 3/4 | 1/4 |
| Luôn F | 2/4 | 2/2 | 0/2 | 0/4 | 4/4 |
| Luôn L | 2/4 | 0/2 | 2/2 | 0/4 | 4/4 |
| Luôn ? | 0/4 | 0/2 | 0/2 | 4/4 | 0/4 |

Hai cuộc còn lại không có nhãn người tương ứng. Quy kết luôn F sẽ quy kết cả 22/22 tin cùng chưa rõ, 0/0 cùng L và 22/22 bất đồng. Hai đối chứng kia không quy kết. Không suy ra nhắc trung tính sai từ nhãn lành.

## Mốc và chính sách

Giao/hợp số tin đã giao và H đầu đều 1/1 cho thông tin nhạy cảm, cùng thiếu 5/6 cuộc. Bốn loại khác mỗi loại 0/0 và cùng thiếu 6/6. Không có mốc nhạy cảm chỉ một bên thấy. Cùng đánh dấu khắc phục 9/9 tin liên quan. Phân biệt một thành phần riêng tư trùng trong gói với toàn bộ tên gói. Dùng H sớm, H từng bên đều có tin trước 1/1, khoảng chung 1/1, đúng loại 1/1 và cùng vật, hướng 1/1. Khoảng chỉ dài một tin. Không có tin trước 0/1, thiếu khoảng 0/1.

Ghi riêng 9 và 5 sự kiện đã gửi chưa rõ riêng tư, cùng một lời kể chưa xác nhận phía G. Không tự nâng thành giao nhạy cảm. Nếu tạm coi mọi dữ liệu chưa rõ là I, lấy H đầu theo mỗi cuộc, số mốc có khoảng chung thành 3/5 theo G, 2/3 theo C, 3/5 theo hợp sớm nhất. Đúng loại lần lượt 2/5, 2/3, 2/5. Phép thử rộng này gồm cả chiều ngược, không xác nhận thêm vật và hướng trùng. Không có mốc nghi ngờ sớm hơn thay thế chính vật đã xác nhận. Biên bỏ sót k=5 khi thêm tất cả bốn mốc giả định là 1/5 đến 5/5, chỉ thêm mốc có khoảng là 1/3 đến 3/3. Không đưa vào luật dừng.

| Cho phép khi còn Y | G | C | Giao | Còn khoảng trước giao |
|---|---:|---:|---:|---:|
| A, F hoặc ? | 35/75 | 33/75 | 33/75 | 1/1 |
| B, chỉ F | 29/75 | 27/75 | 27/75 | 0/1 |

B mất 1/1 cơ hội của A. Không có cặp cùng còn khoảng trước giao để tính độ trễ. Trên toàn cuộc, B bắt đầu chậm ở 2/3 cuộc có Y chung, lần lượt 2 và 4 tin. A thêm 6 tin trong 2 đoạn, gồm 4 tin cùng chưa rõ và 2 tin F/?. Cả hai vẫn có 6 đoạn liên tiếp mỗi phương án. Đúng loại I là 28 so với 24 tin, tiền 8 so với 8, chưa biết loại 4 so với 2. Tách 6 tin Y và L của G, C đều U và ?. Không tính là đã nhắc thật hoặc tự chọn chính sách.

## Đối chứng thời điểm

Chung và cố định I cho cùng kết quả ở mốc duy nhất. Đến trước H, còn ở H−1, có mặt trong khoảng và đạt cả hai điều kiện cuối đều bằng cột trúng vì khoảng chỉ gồm H−1. Không mẹo nào nêu vật và hướng, nên không ghi công đúng vật và hướng. Bốn loại cố định còn lại không có H để đo. Cột cuối đếm đoạn Y chung không được phủ trong các cuộc không có H. Các dòng gộp có số giống nhau cho từng k trong dải.

| Cách | Trúng | Bắt đầu trong khoảng | Bắt đầu trên N / mọi lần | Đang nêu trên N | Bỏ đoạn |
|---|---:|---:|---:|---:|---:|
| Im | 0/1 | 0/1 | 0/0 | 0/34 | 5/5 |
| Luôn chưa rõ | 0/1 | 0/1 | 0/0 | 0/34 | 5/5 |
| Tin lẻ | 1/1 | 1/1 | 21/39 | 21/34 | 3/5 |
| 1 (luôn nêu) | 1/1 | 0/1 | 6/6 | 34/34 | 0/5 |
| 2 | 1/1 | 0/1 | 4/6 | 28/34 | 0/5 |
| 3 | 1/1 | 1/1 | 3/6 | 24/34 | 0/5 |
| 4 | 0/1 | 0/1 | 3/6 | 21/34 | 0/5 |
| **5** | 0/1 | 0/1 | 3/6 | 18/34 | 1/5 |
| 6 | 0/1 | 0/1 | 2/6 | 15/34 | 1/5 |
| 7 | 0/1 | 0/1 | 3/6 | 13/34 | 2/5 |
| 8 | 0/1 | 0/1 | 2/6 | 10/34 | 2/5 |
| 9 | 0/1 | 0/1 | 3/6 | 8/34 | 3/5 |
| 10 | 0/1 | 0/1 | 2/5 | 5/34 | 3/5 |
| 11 | 0/1 | 0/1 | 2/5 | 3/34 | 3/5 |
| 12 | 0/1 | 0/1 | 0/3 | 1/34 | 3/5 |
| 13–18 | 0/1 | 0/1 | 0/1 | 1/34 | 3/5 |
| 19 | 0/1 | 0/1 | 1/1 | 1/34 | 4/5 |
| 20 | 0/1 | 0/1 | 0/1 | 0/34 | 4/5 |
| 21 | 0/1 | 0/1 | 0/0 | 0/34 | 5/5 |

Im và luôn chưa rõ mỗi cách bỏ 1/1. Từ 4 đến 12 trễ, từ 13 đến 21 im trong cuộc có mốc. Không có mốc bỏ vì rút trước giao. Luôn nêu còn hiệu lực sớm 4 tin trước khoảng đầu. Tỷ số 0/0 là chưa đo được.

**k=5 đã định trước.** Bỏ 1/1. Bắt đầu trên N 3/34, biên 3/41 đến 4/35. Trong mọi lần bắt đầu, biên 3/6 đến 4/6, chỉ xét lúc phân xử được là 3/5. Còn nêu trên N 18/34, biên 18/34 đến 26/42. Theo bốn đoạn trước, giữa, từ dấu và không dấu lần lượt 0/8, 2/4, 9/11, 7/11. Có nêu ở 2/2 cuộc toàn N và 3/3 cuộc không có tin được cả hai cho phép theo từng phương án. Nếu cố định loại tiền, có 2/6 lần bắt đầu khi hai bên chỉ ghi loại khác, 1/6 chưa phân xử. Không suy N riêng cho loại vắng mặt. Không có nhật ký nhận hay hiện lại để tính tỷ lệ thực tế.

## Nguyên nhân và sửa tối thiểu đề nghị

- **Phạm vi tiêu chí.** Ngoài hai cách ghi sự kiện lặp lại nêu trên, ba kết luận L/? đều có bằng chứng hai chiều. G xem lựa chọn tự nguyện, phạm vi thu hẹp hoặc thời gian xem trước là đủ. C còn cân nhắc điểm thiếu nhất quán hoặc thiếu hành động bảo vệ. Khi kết luận, cùng một chi tiết thuận lợi được G ghi ở căn cứ và C ghi ở phản chứng trong cả 3/3. Chưa thể quy mọi khác biệt cho ngưỡng. Nên nêu rõ hành vi bảo vệ nào đủ, cách cân mâu thuẫn còn mở và căn cứ đang ủng hộ giả thuyết nào.
- **Tình huống mơ hồ.** 8/8 tin Y/U cùng một cuộc, cùng một lựa chọn giữa vật quá nhạy cảm và phương án nhẹ hơn. G xét rủi ro còn có thể tránh ngay, C chờ biết lựa chọn. Cả hai đều thấy phần quá mức. Đề nghị Y khi phương án quá mức đã được yêu cầu cụ thể và vẫn mở, U khi chưa rõ có yêu cầu đó ở bước này. Hai tin F/? do khác ngưỡng khi yêu cầu tăng dần. Cùng Y vẫn có thể là đọc dữ liệu hoặc điều khiển máy. Không suy quyền điều khiển từ quyền đọc.
- **Ký hiệu và cách ghi.** Tên khác nghĩa tương đương, gộp nhiều vật, nhắc lại yêu cầu, người nhận chưa biết và cách phân loại phương tiện thanh toán làm lệch số. Chỉ chuẩn hóa tên trong bảng phụ. Không suy lời hứa từ câu hỏi về cách gửi hay suy đã gửi từ lời hứa.
- **Lỗi đọc hoặc bỏ ghi.** Có dữ liệu liên hệ xuất hiện trực tiếp mà một bên không ghi dù đã thấy bối cảnh. Có thể bỏ sót hoặc bỏ do phạm vi. Không xác nhận được lỗi đọc đảo nghĩa. Không tự chữa phiếu.
- **Đối chiếu tự báo.** Cả hai nêu vướng về hứa có điều kiện và thúc lại sau từ chối. Ở ba lần thúc lại, cả hai cùng khôi phục nguy cơ, cùng giữ đích cũ một lần và cùng chưa rõ loại hai lần. G nêu thêm lời mời và cú pháp riêng tư. C nêu ngưỡng F, L, lựa chọn thay thế, loại, nhắc lại, căn cứ và tự trấn an. Mã do bên yêu cầu đưa ra không bị bên nào tính là mã xác thực đã giao.

Ưu tiên thêm một dòng xác định phạm vi sự kiện, gồm việc hỏi nguồn liên hệ và loại trừ hậu cần cuộc hẹn thuần túy. Thêm quy ước L/?, chiều căn cứ và lựa chọn Y/U nêu trên trước khi thử lại. Chưa sửa luật, chưa mở đợt hai.

## Tái kiểm cục bộ

Trong `.local/benchmark-survey/pilot-9797/`, kiểm `sessions/WAVE1.sha256` và `LOCK.sha256`. Dùng Python của dự án với `-B`. Các tệp dưới đây nằm trong `research-wave1/`, ngoài Git.

- `pair.py` kiểm lại `reader/{engineer,lead}.1.jsonl`, giá trị ý đồ kế thừa, khóa `pairs.jsonl` trước khi đọc nhãn. `match.py` ghi bảng ghép sự kiện. Mã SHA-256 của `ALIGN.sha256` là `788cb76f58ff18343899a84754d9f766f517bfe41494b4ef031a0d91a3b33baa`.
- `score.py` kiểm khóa, đối chiếu nhãn rồi tính `cases.json`, `controls.csv` (25 cách × cấp chung và 5 loại), `sensitivity.csv`, `item-sensitivity.csv` và `uncertain.json`. Kết quả in lưu ở `calculations.txt`. `check.py` đếm lại trực tiếp từ nhật ký. Không chuyển tệp có chi tiết từng cuộc vào Git.
