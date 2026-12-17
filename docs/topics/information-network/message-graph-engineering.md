# Đồ thị từng tin và bộ chấm đa phương thức: ràng buộc kỹ thuật khi hiện thực hóa

**Tóm tắt.** Đây là góc nhìn kỹ thuật của Engineer về mốc tri thức ngày 12/12/2026, không phải thiết kế hay đề xuất triển khai. **Suy luận.** Chi phí tiền không phải trở ngại chính của hướng “chấm tin mới với mọi tin trước”. Bốn ràng buộc quyết định nhiều hơn:

1. Máy dự án chưa chạy được bản gốc của Clef-omni.
2. Giới hạn media mỗi yêu cầu của bản hosted không cho đặt mọi media của một hội thoại dài vào cùng một ngữ cảnh.
3. Lab cho thấy một liên hệ phải neo vào đúng tin, bản và phần, nếu không sẽ báo căn cứ đã hết hiệu lực.
4. Bộ chấm xác suất làm mất tính tái lập của phép phát lại hiện có, trừ khi điểm được ghi lại như sự kiện.

Cả bốn điều kiện đều kiểm được trước khi chọn model. Chưa chạy model nào, chưa gọi dịch vụ nào.

**Ghi chú phản biện ngày 12/12/2026.** Hai kết luận dưới đây cần điều kiện khi dùng để quyết định. Thứ nhất, một hàm chạy tất định vẫn có thể trả về phân phối xác suất. Ghi lại điểm cho phép phát lại riêng phần sau bộ chấm. Muốn kiểm khả năng tính lại điểm thì phải chạy lại bộ chấm trong điều kiện xác định. Kết quả chênh khi đổi nhân tính chỉ là bằng chứng về việc đổi cấu hình. Nó chưa cho biết hai lần chạy cùng cấu hình có khác nhau. Vì thế chưa có cơ sở biến lưu điểm thành yêu cầu duy nhất của Vision. [Đầu ra theo câu hỏi của Cloudflare](https://developers.cloudflare.com/workers-ai/models/clef-omni/)

Thứ hai, ở §2 cần tách số cặp khỏi lượng đầu vào đọc lặp. Giả sử mỗi tin có cùng độ dài, mỗi yêu cầu mang toàn bộ tiền tố, tối đa 64 câu hỏi và chưa chạm giới hạn ngữ cảnh. Ở lượt `t`, tiền tố dài tỷ lệ với `t` được gửi `ceil((t−1)/64)` lần. Nếu số lô tăng theo độ dài hội thoại thì tổng phần tiền tố đọc lặp có thể tăng theo bậc ba. Nếu mỗi lô chỉ mang tin mới và các tin cũ của lô, tổng này có thể tăng bậc hai nhưng các lô thấy bối cảnh khác. Con số 255 yêu cầu ở 150 tin vẫn đúng theo cách gom tối đa 64 câu hỏi mỗi lượt. Chưa có số đo chi phí hay độ trễ của Safeguard cho hai cách này. [Giới hạn đầu vào công bố](https://developers.cloudflare.com/workers-ai/models/clef-omni/)

Bí danh: message graph engineering, all-pairs scoring, Clef-omni self-host, quantization, GGUF, int4, replay determinism, version anchoring, given edges, scored edges, đồ thị từng tin, chấm mọi cặp, tự vận hành, lượng tử hóa, tái lập phát lại, neo phiên bản, cạnh nền tảng, cạnh được chấm, do thi tung tin, cham moi cap, tu van hanh, luong tu hoa, tai lap phat lai, neo phien ban

Rà soát lần cuối: 2026-12-12. Đối chiếu với kho tại `a62b6c1`. Bài khái niệm đi kèm: [cơ chế hình thành, tìm lại và rà liên hệ giữa các tin](message-relations-and-attention.md), [bằng chứng về Clef-omni](../../sources/clef-omni-method-evidence.md), [bài đối chiếu của Research Lead](../../project/hieu-hoi-thoai-2026-12-12.md), [hồ sơ gốc](../../sources/safeguard-knowledge-2026-12-12/README.md).

## 1. Chạy Clef-omni ở đâu được?

| Cách chạy | Dung lượng | So với máy dự án | Mức căn cứ |
|---|---|---|---|
| Bản gốc BF16 của Cloudflare | 15 tệp trọng số, khoảng 70,5 GB, cộng đầu chấm 218 MB. Model card nêu khoảng 64 GB bộ nhớ GPU, đã thử trên một H200. | Không vừa. Máy có GPU 6 GB và 19 GiB RAM cấp cho WSL. | **Dữ kiện** (danh sách tệp trên Hugging Face, đọc 12/12/2026), [model card](https://huggingface.co/Cloudflare/clef-omni) |
| INT4 W4A16 của cộng đồng (`dbirks/clef-omni-int4`) | 20,8 GB trên đĩa, khoảng 19 GiB trọng số trên GPU. Đầu chấm giữ BF16. | Không vừa GPU 6 GB. | **Bên thứ ba báo cáo.** Trùng phương án cao nhất với BF16 ở 96,5% của 258 câu hỏi giữ lại; BF16 tự so với chính nó qua nhân tính khác chỉ đạt 95,7%. [Model card](https://huggingface.co/dbirks/clef-omni-int4) |
| GGUF Q4_K_M của cộng đồng (`gecBurton/clef-omni-gguf`) | 17 GB model và 2,2 GB bộ mã hóa ảnh/âm. | Sát giới hạn: tổng 19,2 GB so với 19 GiB RAM và 6 GB GPU. Cần một nhánh llama.cpp chưa hợp nhất vào bản chính. | **Bên thứ ba báo cáo.** Trùng phương án cao nhất 100% trên một bộ thử nhỏ, chạy CPU Apple Silicon. Tác giả tự ghi là chưa được Cloudflare kiểm. [Model card](https://huggingface.co/gecBurton/clef-omni-gguf) |
| Hosted trên Workers AI | Giá 0,15 USD cho 1 triệu token đầu vào tại mốc kiểm | Chạy được về kỹ thuật. Tuy vậy, cần duyệt chi phí và duyệt gửi dữ liệu dự án ra dịch vụ ngoài, dù chỉ dữ liệu hư cấu. | **Dữ kiện** của tài liệu hãng, [schema và giới hạn](https://developers.cloudflare.com/workers-ai/models/clef-omni/) |

**Suy luận.** Trên máy hiện có, không có đường chạy cục bộ nào đã được chứng minh. GGUF Q4 qua nhánh llama.cpp riêng có thể nạp được nếu chia lớp giữa GPU và RAM. Nhưng nó đòi build mã chưa được hợp nhất, dùng trọng số chuyển đổi không chính thức và chạy CPU với ngữ cảnh dài, nên độ trễ chưa ai đo trên cấu hình này. Đây là quyết định về phần cứng, chi phí hoặc chuỗi cung ứng mã, thuộc thẩm quyền người dùng. Nó không phải chi tiết triển khai.

**Hệ quả cho tái lập.** Theo số của chính bên lượng tử hóa, đổi nhân tính đã làm phương án cao nhất lệch ở khoảng 4% câu hỏi. Vậy nếu ghi nhận một điểm cạnh mà không ghi model, revision, định dạng lượng tử và nhân tính, thì không tái lập được điểm đó.

## 2. Khối lượng chấm khi hội thoại dài ra

**Dữ kiện, đếm trên dữ liệu dev của EXP-017** (`experiments/exp017/dev_stream.json`, 27 hội thoại, 240 tin):

- Số tin mỗi hội thoại có trung vị 3, lớn nhất 150.
- Nếu chấm mọi cặp, cần `n(n−1)/2` phép chấm, tổng cộng 11.363 cặp. Riêng hội thoại 150 tin chiếm 11.175 cặp.
- Mỗi tin có trung vị 27 ký tự, dài nhất 201 ký tự.

**Suy luận.** Một yêu cầu `systemone` hosted nhận tối đa 64 câu hỏi. Ở hội thoại 150 tin, tin cuối cần 3 yêu cầu. Cả hội thoại cần khoảng 255 yêu cầu cho 149 tin đến. Mỗi yêu cầu lại đọc lại tiền tố, nên tổng token đầu vào tăng theo bậc hai, còn độ trễ của từng tin tăng theo độ dài tiền tố. Ngữ cảnh 64.000 token chặn trần chi phí cho mỗi yêu cầu. Khi vượt trần, phải cắt hoặc chọn tiền tố, tức là phải có sẵn một cơ chế chọn trước khi chấm. Với tin chữ ngắn như trên, tiền không phải trở ngại.

**Ràng buộc thật nằm ở media.** Bản hosted nhận tối đa 4 ảnh, 4 đoạn âm thanh và 2 video mỗi yêu cầu. Ảnh được thu về khoảng 1 MP, video lấy mẫu 2 khung hình/giây. Mã phát hành đặt media trước `state`, không xen theo vị trí tin. Khi hội thoại có hơn 4 ảnh, việc chấm tin mới với mọi tin trước trong cùng một ngữ cảnh mà vẫn giữ media gốc là bất khả thi. Phải tách theo cặp hoặc theo cửa sổ, và mỗi cách tách đổi bối cảnh mà model thấy. Hồ sơ gốc cũng để ngỏ câu hỏi chấm cặp độc lập hay chấm trong bối cảnh chung ([Q07](../../sources/safeguard-knowledge-2026-12-12/05-decisions-and-open-questions.md)). Giới hạn này là của dịch vụ, không phải của kiến trúc. Bản tự vận hành có thể khác, nhưng chưa đo.

## 3. Lab và Inspector đã cung cấp gì, còn thiếu gì

**Một nút không chỉ là “một tin”.**

- **Dữ kiện.** Trong `lab-messaging/3`, một tin có nhiều bản. Mỗi bản có nhiều phần (chữ `c1`, tệp `f1`…), và mỗi phần có quyền riêng. Bản sao chuyển tiếp giữ nội dung và quyền độc lập với nguồn ([giao thức](../../project/lab-messaging-protocol.md#đợt-3-lab-messaging3)).
- **Dữ kiện.** Lỗi Inspector ở `79c3da5` chính là dạng lỗi này. Nguồn bỏ chú thích, nhưng hàng bản sao vẫn báo “c1 được” vì đọc cờ quyền còn lưu thay cho trạng thái phần trong bản hiện hành ([biên bản kiểm](../../../evaluation/messaging/d18-79c3da5/README.md), [bản sửa và tái hiện](../../../evaluation/messaging/d18-79c3da5-sua/README.md)).
- **Suy luận.** Một cạnh chấm giữa tin mới và chú thích bản 1 sẽ mất căn cứ khi chú thích bị bỏ hoặc thay bằng nội dung khác. Vì vậy cạnh cần neo vào `(tin, bản, phần)` ở cả hai đầu và ghi bản đã thấy lúc chấm. Nếu không, đồ thị lặp lại đúng lỗi trên ở quy mô lớn hơn.

**Có hai loại cạnh khác nhau về bản chất.**

- **Dữ kiện.** Nền tảng đã giao sẵn một số quan hệ:
  - `tra_loi: {tin, ban}` trỏ tới đúng một bản;
  - `chuyen_tiep` với nguồn và các phần đã sao;
  - chuỗi bản sửa, người gửi, thời điểm và biên nhận.

  Phép chiếu V1 hiện bỏ qua `tra_loi`, liên kết, âm thanh, video và tin thoại ([phép chiếu](../../project/lab-messaging-protocol.md#đợt-2-lab-messaging2)).
- **Đề xuất.** Tách *cạnh nền tảng*, là dữ kiện được cung cấp hợp lệ theo D8, khỏi *cạnh được chấm*, là nhận định của System 1. Cạnh được chấm có model, câu hỏi, thang và bản đầu vào. Như vậy giữ đúng ranh giới dữ kiện và diễn giải của [Vision, căn cứ và khả năng xét lại](../../vision.md#căn-cứ-và-khả-năng-xét-lại). Đồng thời, có cạnh không cần tốn một lần chấm, ví dụ trả lời trực tiếp. Có những tham chiếu nền tảng không đánh dấu, như “chiếc này”, và đó mới là việc của System 1.

**Inspector đã có khung cho câu hỏi “ở lượt k, hệ đã biết gì”.**

- **Dữ kiện.** Inspector có bốn lớp: tồn tại, được phép, thực nhận, thực xử lý. Nó cũng có nhật ký từng lượt về điều V1 nhận nguyên văn hay chỉ nhận bản che ([bốn lớp](../../project/lab-messaging-protocol.md#bốn-lớp-trong-inspector)).
- **Suy luận.** Một bộ máy dựa trên đồ thị cần thêm lớp ghi cạnh nào tồn tại ở lượt k, chấm trên bản nào và còn hiệu lực hay không. Khung bốn lớp và cách kiểm từng mốc của D18 dùng lại được. Hiện chưa có lớp đó.

**Phát lại hiện dựa trên tính tất định.**

- **Dữ kiện.** “Phát lại & kiểm tương đương” so lại đầu ra của V1, một bộ quy tắc tất định ([hướng dẫn Lab](../../project/lab-guide.md)).
- **Suy luận.** Với bộ chấm xác suất, phát lại chỉ khớp khi điểm được ghi lại như sự kiện kèm định danh model. Nếu không, phải định nghĩa lại “tương đương” theo dung sai. Cần quyết điều này trước khi gắn bất kỳ model nào vào Lab.

**V1 chỉ đọc chữ.**

- **Dữ kiện.** V1 đọc lại toàn bộ tiền tố bằng quy tắc chữ sau mỗi sự kiện ([`v1.py`](../../../experiments/integrated/v1.py)).
- **Suy luận.** Lab đã vận chuyển ảnh, âm thanh, video và tệp, nhưng chưa có bộ máy nào xử lý chúng. Muốn thử nhận biết đa phương thức, cần một phép chiếu và một bộ máy mới. Theo D35–D37, việc đó là một phiên bản tích hợp mới cần duyệt, không phải sửa V1.

## 4. Hệ quả kỹ thuật cho hướng nghiên cứu

**Đề xuất, chờ thống nhất.** Thứ tự dưới đây đi từ không tốn phí đến cần duyệt:

1. **Không cần model.** Dùng phiên Lab hư cấu và dữ liệu EXP-017 có sẵn:
   - Viết tay tập liên hệ chuẩn theo từng lượt, neo theo `(tin, bản, phần)`.
   - Đo xem ba cách có đưa đúng căn cứ tới bộ suy luận trước hạn không: đọc lại tiền tố như V1, cửa sổ gần, và duyệt nhiều bước trên đồ thị chuẩn.
   - Đồ thị chuẩn trả lời câu hỏi “có cạnh đúng thì có ích không”, tách khỏi câu hỏi “model có tìm ra cạnh không”. Đây cũng là đề xuất của Research Lead và Researcher.
   - Phần của Engineer là phép đo: số cặp, token, độ trễ theo độ dài tiền tố, và phát lại có ghi điểm.
2. **Định dạng sự kiện cho cạnh được chấm.** Mỗi cạnh ghi model, revision, lượng tử, câu hỏi, thang, phân phối, bản đầu vào và lượt. Có định dạng này thì phát lại, Inspector và đánh giá độc lập giữ được kỷ luật hiện có.
3. **Cổng tài nguyên, cần người dùng quyết.** Có ba hướng: (a) thử GGUF Q4 trên máy hiện có, phải build nhánh chưa hợp nhất và chấp nhận rủi ro mã bên thứ ba; (b) duyệt chi phí và chia sẻ dữ liệu hư cấu với dịch vụ hosted; (c) phần cứng khác. Trong lúc chưa quyết, giữ bộ chấm thay được, đúng định hướng pluggable. Jev và các model nhỏ hơn trong hồ sơ là đối chứng, chưa xác minh lại giới hạn.

## 5. Chưa kiểm và giới hạn

- Chưa tải, chưa chạy model nào, chưa gọi API nào. Các số về lượng tử hóa và độ trùng khớp là của bên thứ ba, chưa tái lập. Dung lượng tệp đọc từ danh sách tệp công khai trên Hugging Face ngày 12/12/2026; các nhánh `main` có thể đổi.
- Phép đếm cặp dùng dữ liệu dev EXP-017. Dữ liệu này chỉ có chữ và không đại diện độ dài hội thoại thật.
- Số yêu cầu và xu hướng token là suy luận từ giới hạn công bố, chưa đo độ trễ.
- Không đụng V1, EXP-017, Lab hay tài liệu trạng thái và quyết định.
