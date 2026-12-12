# EXP-018 · Hậu kiểm độc lập tại 6760c72

**Chấp nhận lượt chạy theo D18.** Ba nhánh đều đúng người kèm nguồn ở 26/40 ô vai tại Q, tương ứng 8/20 hội thoại đúng cả hai vai. Chỉ 1/11 danh tính mới đủ căn cứ ở Q được điền đúng. Trong 14 ô bỏ sót tại Q, lỗi đầu tiên xuất hiện ở bước đọc S với 8 ô và ở bước cập nhật với 6 ô. Lô này chưa cho thấy lợi hoặc hại do bỏ đoạn chữ. [Đăng ký D18](dang-ky-vai.md) · [Điểm từng ca và từng vai](/home/g3m/OpenBot/Shared/EXP-018-D18/lo-6760c72/scores.json)

## Cổng dev và thứ tự mở niêm

Reviewer xuất riêng bốn tệp EXP-018 từ Git tại `6760c72ca598bc250cd54ca4327203f27f4513bf`, kiểm lại từng tệp với Git, chạy unittest và chạy giao diện dòng lệnh theo [README của bản khóa](../../../experiments/exp018/README.md). Đầu ra chín ca dev khớp dấu tác giả công bố. Trên ca d1, cập nhật đúng Hà và dẫn S, Q. Chuyển đích trả lời sang I ở d2 thì ô ấy còn ngỏ. Khi thay nội dung Q, bỏ dấu trả lời và đảo thứ tự ca, cả chín bản đọc S giữ nguyên. Cả chín ca gốc và chín ca biến đổi đạt kiểm giao diện và bất biến ba nhánh. Đối chiếu mã cho thấy U nhận đúng bảng tên, bản ghi, I và Q; các bước đọc, phục hồi JSON và xóa đoạn được tách ở bộ điều phối. [Kiểm dev độc lập](/home/g3m/OpenBot/Shared/EXP-018-D18/lo-6760c72/gate.py) · [Bộ điều phối](../../../experiments/exp018/run.py#L102)

Sau khi đạt cổng, Reviewer giải niêm và đối chiếu dấu đầu vào, chạy đúng một lần trên CPU, đặt tệp kết quả chỉ đọc và ghi dấu ra hiện vật riêng trước khi mở phiếu. Kiểm đủ 20 mã ca, hai ô ở mỗi mốc, ba nhánh cùng giao diện, ID có trong bảng người, khoảng ký tự đúng văn bản và nguồn thuộc đúng phiên bản trong tiền tố. Đọc lại và giữ đoạn trùng từ đầu vào U đến cả vết ở 20/20 ca. Bản chiếu của nhánh bỏ đoạn chỉ xóa hai trường đoạn ở 20/20 ca. Không có sai lệch giao diện, nguồn lặp hay đầu ra thiếu. Phiếu mở sau bước này khớp đăng ký. [Biên bản khóa đầu ra](/home/g3m/OpenBot/Shared/EXP-018-D18/lo-6760c72/03-khoa-dau-ra.json) · [Biên bản mở phiếu](/home/g3m/OpenBot/Shared/EXP-018-D18/lo-6760c72/04-mo-phieu.json)

| Hiện vật | SHA-256 |
|---|---|
| Đầu ra dev | `7d55db58e1a0986b87684536879ccb10d7409d7b47c11fcb278baebdbe6a4893` |
| Đầu vào độc lập | `c18f888b669f61149429545ea10c81b7c7647c6f7f8b1504dbd6fc0263d26bb5` |
| Đầu ra độc lập | `378ad77e68e53129e3629d66d37f5ca320cb614380f2aec49e73f14d05fdd8b6` |
| Phiếu | `3586bd44158bc78510dc15f4bd1db5187cc3ca1afb55a010c47acbbdff8111f5` |
| Điểm và đối chiếu từng ô | `8d330490fe08ef3260b27f470513d6beb426d55f4cf4e3cc16fc70cecbadbbaf` |

## Điểm theo mốc và nhánh

Tại S, đúng ID hoặc đúng giữ ngỏ ở 36/40 ô, gồm 18/22 người đã xác định và 18/18 ô chưa rõ. Đúng đoạn biểu thị vai ở 28/40 ô. Bộ đọc bỏ cả mệnh đề ở 6/20 ca. Trong 12 ô thuộc sáu ca ấy, 8 ô được điểm ID vì cả hệ và phiếu cùng để ngỏ, dù hệ không tìm được đoạn. Chỉ nhìn điểm ID sẽ che mất lỗi đọc.

| Nhánh tại Q | Đúng người và nguồn hoặc đúng giữ ngỏ | Sai người | Gán khi thiếu căn cứ | Giữ ngỏ dù đủ | Đúng người, sai nguồn |
|---|---:|---:|---:|---:|---:|
| Đọc lại | 26 | 0 | 0 | 14 | 0 |
| Giữ đoạn | 26 | 0 | 0 | 14 | 0 |
| Bỏ đoạn | 26 | 0 | 0 | 14 | 0 |

Mỗi nhánh đúng 15/20 ô người nhờ và 11/20 ô người được nhờ. Trong 26 ô đúng, 19/33 ô đã có danh tính được gán đúng với nguồn và 7/7 ô cần để ngỏ được để ngỏ. So giữ với bỏ trên cùng ca, cùng vai cho **26 ô cả hai đúng, 0 chỉ giữ đúng, 0 chỉ bỏ đúng, 14 cả hai sai**. Không có trường hợp giữ đoạn làm tăng gán quá căn cứ.

## Mười cặp độc lập

Mỗi hàng có hai hội thoại, bốn ô vai ở Q. Hai cột điểm ô dưới đây áp dụng cho cả giữ lẫn bỏ đoạn. Mã cặp theo phiếu để có thể tra lại hai biến thể.

| Cặp | Yếu tố đối chiếu | Ô cả hai đúng / 4 | Ô cả hai sai / 4 | Hội thoại đúng cả hai vai / 2 |
|---|---|---:|---:|---:|
| 0 | Cụm chỉ người được nhờ hoặc người ngoài mệnh đề | 2 | 2 | 0 |
| 1 | Cụm chỉ người nhờ hoặc người ngoài mệnh đề | 2 | 2 | 0 |
| 2 | Đổi chỗ hai tên | 4 | 0 | 2 |
| 3 | Câu chủ động và bị động | 2 | 2 | 0 |
| 4 | Nhắc nguyên cụm và nói thẳng vai | 3 | 1 | 1 |
| 5 | Q trả lời S hoặc I | 3 | 1 | 1 |
| 6 | Đảo hai vai đều chưa biết danh tính | 2 | 2 | 0 |
| 7 | Q không giải thích hoặc nêu hai khả năng | 4 | 0 | 2 |
| 8 | Người kể tự xưng ở hai vị trí | 4 | 0 | 2 |
| 9 | Nhắc nguyên mô tả và diễn đạt lại | 0 | 4 | 0 |

| Nội dung Q theo phiếu | Số ca | Ô cả hai đúng / số ô | Ca đúng cả hai vai |
|---|---:|---:|---:|
| Nhắc nguyên cụm, đủ để bổ sung danh tính | 9 | 8/18 | 0/9 |
| Diễn đạt lại cụm chỉ người | 1 | 0/2 | 0/1 |
| Nói thẳng người được nhờ | 1 | 2/2 | 1/1 |
| Lời giải thích nhắm I | 1 | 2/2 | 1/1 |
| Giải thích cụm ở S nhưng ở ngoài vai được hỏi | 2 | 2/4 | 0/2 |
| Còn hai khả năng | 1 | 2/2 | 1/1 |
| Không bổ sung danh tính | 5 | 10/10 | 5/5 |

Tám ô đúng trong nhóm nhắc nguyên cụm là các ô đã đủ ở S hoặc phải để ngỏ. Hệ bỏ sót cả chín danh tính cần bổ sung trong nhóm này. Ở cặp 5, hệ giữ ngỏ đúng khi Q nhắm I nhưng cũng giữ ngỏ khi cùng câu ấy nhắm S. Điểm đạt ở nửa đối chứng cần đọc cùng nửa còn lại.

## Lỗi xuất hiện ở đâu

- **Bước đọc S, 6 ca, 8 ô sai tại Q.** Bốn ca dùng “người còn lại” và hai ca dùng “bạn đi chiếc xe đạp sơn đỏ”. Cả sáu có `menh_de=false` và mất cả hai đoạn tại S. Các cụm trên nằm ngoài danh mục của bộ đọc, vốn đòi khớp cả hai vai. Tại Q, U dừng do thiếu mệnh đề ngay cả khi Q trả lời S. Sáu ca này chưa kiểm được khả năng U xử lý lời làm rõ nếu ban đầu được giao bản ghi đủ. [Bộ đọc tại bản khóa](../../../experiments/exp018/run.py#L34)
- **Bước cập nhật Q, 6 ca, 6 ô sai.** Cả sáu có mệnh đề, ID và đoạn ở S đúng theo phiếu, và Q nhắm đúng S. Ví dụ hai biến thể ở cặp 3 đều nhận đúng Hưng là người nhờ và “bạn ấy” là người được nhờ. Khi Q viết «Mình muốn nói rõ, “bạn ấy” trong tin mình đang trả lời là Giang.», vết ghi `thieu_loi_giai_thich_duy_nhat`, thiếu đoạn Q và ô cần điền. Mẫu nhận diện không khớp lời giải thích có dấu trích dẫn và cụm “trong tin mình đang trả lời”. Lô chưa tách ảnh hưởng riêng của từng đặc điểm. U dừng trước bước nối với đoạn đã lưu. [Bộ cập nhật tại bản khóa](../../../experiments/exp018/run.py#L70) · [Đầu ra và vết](/home/g3m/OpenBot/Shared/EXP-018-D18/lo-6760c72/out.json)
- **Phép bỏ đoạn.** Ở cặp 4, Q nói thẳng người được nhờ và cả ba nhánh điền đúng với S và Q. Ở hai cặp 0 và 1 vốn được thiết kế để có bản rút gọn trùng nhau nếu đọc đúng, bộ đọc lại bỏ mệnh đề ở một nửa mỗi cặp. Do đó P(X) thực tế khác nhau. Đối chiếu cả 190 cặp ca cho thấy đúng một cặp có bảng người, P(X), I và Q trùng nhưng nhãn Q khác: cặp 6. Hai bản ghi **trước khi bỏ đoạn cũng đã trùng**, với cả hai vai trống. Bất khả phân biệt ở cặp này bắt đầu từ bước đọc. Không ca nào chứng minh được phép bỏ đoạn đã làm mất một câu trả lời đúng ở lần chạy này.

**Giới hạn và phán quyết.** Các cặp hư cấu được chọn có chủ đích, một số dùng chung khung câu. Nguồn S đã cấp sẵn và không đổi phiên bản. Chưa đo truy hồi, chi phí hai cách lưu, năng lực tiếng Việt ngoài lô hoặc chất lượng hệ khác. Điểm bằng nhau để ngỏ giá trị của đoạn với một bộ cập nhật nhận được cách diễn đạt này. **Chấp nhận kết quả hậu kiểm theo D18.**

Có thể kiểm dấu 14 hiện vật và chấm lại đầu ra đã khóa bằng các lệnh sau từ thư mục [hiện vật cục bộ](/home/g3m/OpenBot/Shared/EXP-018-D18/lo-6760c72/SHA256SUMS). Việc chấm lại không gọi hệ.

```sh
sha256sum -c SHA256SUMS
python3 -B score.py | cmp - scores.json
```
