# Ứng viên tích hợp: điều tra theo giả thuyết cạnh tranh

**Tóm tắt.** Giả thuyết cạnh tranh điều khiển việc *đọc, tìm và hỏi* qua nhiều vòng, nhưng **không** được viết vào trạng thái dùng chung, cũng không được trả lời các câu hỏi do chính nó đặt ra.

Mỗi giả thuyết là một **khung có ô**: kịch bản, vai, đích tiền, kênh, quy trình kỳ vọng. Khung sinh ra **dự đoán về điều quan sát được**. Với mỗi cặp giả thuyết lừa đảo và đối ứng lành tính, hệ tìm những quan sát mà hai bên dự đoán khác nhau. Hệ biến chúng thành **câu hỏi trung tính**, rồi giao cho các bộ đọc không thấy giả thuyết. Bộ cân chỉ dùng hai thứ: câu trả lời trung tính đã qua cổng vào hồ sơ vụ, và nhật ký điều tra (đã hỏi gì, ở đâu, kết quả kể cả rỗng, vì sao dừng).

Cách đọc có điều kiện theo giả thuyết vẫn có chỗ, cho những phần không tách thành câu hỏi trung tính được (L4, L5). Nhưng nó chỉ nằm trong vùng nháp và phải được tính **đối xứng cho mọi giả thuyết** đang so.

Thiết kế này dựa nặng vào tri thức quy trình (K3) và vào chất lượng các bộ đọc trung tính. Nó cũng cần một kênh kích hoạt **không dựa giả thuyết** để bắt đầu điều tra.

**Về K7:** đặt câu hỏi thành "lược đồ trung gian hay bộ cân mờ toàn cục" là gộp nhầm hai câu hỏi. Một câu là *phạm vi suy luận chung*. Câu kia là *dạng ranh giới trả ra*. Bài đề xuất đặt lại K7 thành ba câu (mục 5).

**Trạng thái.** Thăm dò thiết kế ở mức khái niệm, 2026-12-07, Reviewer viết độc lập (chưa xem bản của Researcher hay Engineer trong đợt này). Chưa chạy, chưa đo. Không phải lựa chọn kiến trúc (D17).

**Nhãn.** *Dữ kiện* là điều nguồn hoặc kết quả đã ghi nói. *Suy luận* là lập luận của người viết, chưa thử. *Đề xuất* là lựa chọn để thảo luận.

**Nền.**
- [Không gian thiết kế §2, §2b, §4](../README.md)
- [Năng lực và tương tác](../../reasoning/capabilities-and-interaction.md)
- [Cơ chế hiểu và suy luận](../../reasoning/understanding-and-inference-mechanisms.md)
- [Hình thành đặc trưng và quan hệ có nghĩa](../../representation/feature-formation-and-meaningful-relations.md)
- [Tri thức quy trình K3](../../reasoning/legitimate-process-knowledge.md)
- [Harness](../../harness/README.md)
- [Biểu diễn](../../representation/mathematical-representation-and-preservation.md), [mạng](../../information-network/relation-discovery-and-lifecycle.md)

**Rời điểm xuất phát ở hai chỗ (ghi theo bản giao việc):**
1. Giả thuyết là trung tâm của *điều khiển*, không phải của *trạng thái*. Trạng thái dùng chung được dựng từ dưới lên và không chứa giả thuyết.
2. Một hệ thuần điều tra theo giả thuyết không tự bắt đầu được và chỉ thấy điều nó tìm. Vì vậy thiết kế thêm một tầng **kích hoạt không giả thuyết** và một **giả thuyết dư**.

## 1. Cơ chế hoạt động tổng thể

### 1.1 Ba vùng và năm vai

| Vùng hoặc vai | Chứa hoặc làm gì | Ai được ghi |
|---|---|---|
| **Hồ sơ vụ** (dùng chung, theo phạm vi quyền) | Hiện vật đã nhận, có phiên bản. Bản đọc có phương án (L1). Hành vi có dấu quy ước (L3). Sổ cam kết theo bên (L6). Quan hệ đã xác minh. Câu trả lời trung tính đã qua cổng. Mỗi mục có nguồn, quyền, mốc biết và nhãn giả định | Ranh giới tiếp nhận; bộ đọc trung tính qua cổng |
| **Sổ điều tra** (theo lần đánh giá) | Tập giả thuyết dưới dạng khung, dự đoán phân biệt, câu hỏi đã đặt, cách đọc có điều kiện, kế hoạch kiểm | Bộ sinh giả thuyết; bộ lập dự đoán; bộ chọn phép kiểm |
| **Nhật ký điều tra** (theo lần đánh giá, giữ để kiểm) | Mỗi phép kiểm: câu hỏi, phạm vi, phiên bản chỉ mục, kết quả kể cả rỗng, phần bị cắt, hết hạn, lý do chọn, lý do dừng | Harness |
| **Bộ cân** | Từ hồ sơ vụ và nhật ký, tính mức ủng hộ từng giả thuyết so với đối ứng của nó. Kèm phép thử độ nhạy theo phụ thuộc và lý do chưa biết | Không ghi gì vào hồ sơ vụ |
| **Vòng đời cảnh báo** | Phát, giữ, hạ, gỡ theo kết quả cân và theo thay đổi thông tin (V1–V8) | Harness, theo quyền công bố |

**Suy luận.** Chỗ khác căn bản so với C2 trong bản năng lực nằm ở cách làm cổng. Cổng không cố chứng minh rằng một năng lực mờ "không bị giả thuyết ảnh hưởng", điều mà bài trước cho là khó kiểm. Thay vào đó, mọi thứ vào hồ sơ vụ đều là **câu trả lời cho một câu hỏi trung tính, do một bộ đọc không thấy giả thuyết đưa ra**. Hai điều kiện này kiểm được bằng cú pháp và bằng cấu hình chạy, không cần suy ra trạng thái bên trong mô hình. Phần giả thuyết còn chạm được là *câu nào được hỏi*. Đó là thiên lệch chọn tập, và nhật ký điều tra cùng bộ cân phải xử lý nó (mục 1.3, bước 6).

### 1.2 Vòng điều tra

```mermaid
flowchart LR
  E[Sự kiện: tin, sửa, xóa, đổi quyền, người dùng gửi, mốc thời gian] --> I[Tiếp nhận và cập nhật hồ sơ vụ]
  I --> T{Kích hoạt không giả thuyết}
  T -->|chưa| W[Chờ sự kiện]
  T -->|có| G[Sinh và cập nhật khung giả thuyết, đối ứng lành tính, giả thuyết dư]
  G --> P[Lập dự đoán phân biệt]
  P --> S[Chọn phép kiểm theo VOI trước hạn]
  S --> Q[Câu hỏi trung tính tới bộ đọc, truy xuất, tri thức quy trình, hỏi người dùng]
  Q --> L[Nhật ký điều tra]
  Q --> K[Cổng vào hồ sơ vụ]
  K --> I
  L --> A[Bộ cân]
  I --> A
  A --> D{Đủ căn cứ? còn phép kiểm đáng làm trước hạn?}
  D -->|đọc, tìm, hỏi tiếp| S
  D -->|dừng| O[Cảnh báo có căn cứ, hoặc chưa đủ căn cứ, hoặc chưa giải thích được]
```

**Đề xuất, từng bước:**

0. **Tiếp nhận.**
   - Mỗi sự kiện tạo gốc quan sát có phiên bản và quyền.
   - Sửa, xóa hay đổi quyền làm vô hiệu các mục phụ thuộc trong hồ sơ vụ theo nhãn giả định (V6; duy trì kiểu ATMS hoặc dataflow). Mục nào còn tập hỗ trợ khác thì được giữ.
   - Các phép kiểm trong nhật ký có kết quả phụ thuộc mục bị vô hiệu thì bị đánh dấu *cũ*.
1. **Đọc nền, không giả thuyết, rẻ.**
   - Cảm nhận trả các cách đọc thay thế; L1 lấp khung giá trị và vai; L3 chỉ ghi hành vi có dấu quy ước; sổ cam kết L6 cập nhật khi đầu vào đã xác định.
   - Phần L2 xuyên lượt hay xuyên phương thức chưa nối được thì để ở trạng thái chưa nối, kèm lý do nếu tách được.
2. **Kích hoạt không giả thuyết.** Đây là các tín hiệu tự bắt đầu một cuộc điều tra mà không cần giả thuyết:
   - một yêu cầu chuyển tiền, mã hay quyền truy cập xuất hiện trong khung L1;
   - người nhận mới so với lịch sử được phép (F3);
   - một bên tự thay khẳng định của chính mình (L6);
   - người dùng tự gửi hiện vật;
   - hạn chót sắp tới.

   Ngưỡng kích hoạt chưa đặt (D15). Tầng này quyết định trần độ phủ của cả hệ: không kích hoạt thì không điều tra.
3. **Sinh khung giả thuyết.**
   - Lấy từ thư viện kịch bản lừa đảo và **khung quy trình hợp lệ** (K3), cộng sinh mở.
   - Mỗi giả thuyết lừa đảo phải có ít nhất một đối ứng lành tính cụ thể, khi tư liệu cho phép.
   - Luôn có một giả thuyết dư "chưa có lời giải thích trong tập". Nó là phương tiện biểu đạt, chưa có xác suất trừ khi có mô hình cho nó.
   - Ô chưa điền của khung chính là chỗ còn thiếu căn cứ.
4. **Lập dự đoán phân biệt.**
   - Với mỗi cặp giả thuyết, khung sinh danh sách quan sát mà hai bên dự đoán khác nhau, kèm thời điểm đến hạn.
   - Ví dụ ở T4: giả thuyết lành tính dự đoán có hợp đồng hoặc thông báo trước về bên thu hộ, gắn cùng mã nghĩa vụ. Giả thuyết lừa đảo không dự đoán điều đó.
   - Dự đoán ghi rõ là mức đề xuất, lấy từ tri thức quy trình có nguồn hoặc từ bộ sinh.
5. **Chọn phép kiểm.**
   - Theo VOI trước hạn, có xét nhóm phép kiểm chỉ có giá trị khi đi cùng nhau (Harness §2), quyền và chi phí.
   - Giữ một **đối chứng tìm phản chứng** khi nó thực sự phân biệt và khả thi.
   - Loại phép kiểm:
     - đọc lại vùng ở độ phân giải cao;
     - câu hỏi trung tính tới bộ đọc L1–L3;
     - truy xuất trong miền được phép, đã lọc quyền trước khi sinh ứng viên;
     - tra tri thức quy trình có phiên bản;
     - hỏi người dùng (quyết định sản phẩm, mang dấu sau tác động).
6. **Thực hiện và ghi.**
   - Câu hỏi gửi đi theo **mẫu trung tính**: không nêu giả thuyết, và cùng câu hỏi được dùng cho mọi giả thuyết cần nó. Ví dụ: "trong lượt 5–9, có bên nào nêu mã hồ sơ hay hợp đồng gắn khoản tiền này không; trích nguyên văn".
   - Câu trả lời qua cổng vào hồ sơ vụ: đối chiếu neo về nguồn, đúng phiên bản và quyền.
   - Nhật ký ghi phạm vi, rỗng, cắt và hết hạn, tách riêng từng loại.
7. **Cân.**
   - Bộ cân dựng luận cứ (P5) có tiền đề chỉ là mục trong hồ sơ vụ. Mỗi luận cứ ghi cặp giả thuyết mà nó phân biệt, và nhóm gốc của nó để tránh đếm trùng.
   - Khi một phần hiểu chỉ có ở dạng có điều kiện (ý định L4, hàm ý L5), bộ cân xét cách đọc theo **từng** giả thuyết trong cặp, cùng mẫu và cùng bộ đọc. Phần này mang dấu "phụ thuộc cách đọc có điều kiện" và không được nâng vào hồ sơ vụ.
   - Bộ cân thử độ nhạy theo hai giả định phụ thuộc. Đây chỉ là phép thử, không phải khoảng bao ([hiểu và suy luận §3.2](../../reasoning/understanding-and-inference-mechanisms.md#32-hai-giả-định-về-phụ-thuộc-phép-thử-độ-nhạy-không-phải-khoảng-bao)).
   - Bộ cân ghi lý do bất định khi có căn cứ.
8. **Dừng và trả kết quả.**
   - *Cảnh báo có căn cứ* chỉ khi đủ các điều kiện sau:
     - giả thuyết lừa đảo dẫn đầu vượt đối ứng lành tính mạnh nhất nhờ ít nhất một luận cứ phân biệt có tiền đề đã xác minh;
     - kết quả không đảo dưới phép thử độ nhạy đã chọn;
     - giả thuyết dư không phải lời giải thích nổi bật hơn.
   - Các kết quả khác:
     - *chưa đủ căn cứ*: không còn phép kiểm đáng làm trước hạn;
     - *cần hỏi*: phép kiểm còn lại chỉ có thể là hỏi người dùng;
     - *chưa giải thích được*: các khung đều khớp kém.
   - Ngưỡng và cách hiển thị là quyết định sản phẩm, chưa đặt.
9. **Đánh giá lại.**
   - Khi có sự kiện mới, lần cân mới đọc hồ sơ vụ hiện hành. Kết luận cũ không phải tiền đề.
   - Tập giả thuyết cũ được dùng lại như **ứng viên**, vì sinh giả thuyết không phải là căn cứ. Đối ứng lành tính vẫn phải được sinh lại.
   - Nhật ký cũ dùng được như đầu mối. Kết quả trong đó chỉ được tính lại khi phạm vi, phiên bản và quyền còn hiệu lực.

### 1.3 Mô hình mờ làm gì và không làm gì

**Đề xuất.**
- *Mô hình mờ làm:*
  - sinh và mở rộng khung giả thuyết;
  - đề xuất dự đoán phân biệt;
  - đọc trung tính L1–L3 theo mẫu câu hỏi;
  - đọc có điều kiện ở vùng nháp;
  - ước sức mạnh gốc của luận cứ.
- *Mô hình mờ không làm:* ghi vào hồ sơ vụ ngoài đường câu hỏi trung tính; trả lời câu hỏi mà chính nó đặt ra dưới một giả thuyết; tự quyết định dừng.

Bất kỳ năng lực nào thỏa hợp đồng đều thay được vai này. Thiết kế không đặt một mô hình làm trung tâm (D13).

**Dữ kiện, giới hạn đã biết.**
- Turpin và cộng sự: đặc trưng thiên lệch trong ngữ cảnh làm lệch câu trả lời, trong khi lời giải thích hầu như không nhắc tới nó (trong phép thử BBH, BBQ của bài).
- EXP-005 dừng ở cổng tập phát triển với mô hình cục bộ ≤ 8B.
- EXP-006: cảnh báo đủ căn cứ ở 3/36 và 4/36 ca, với một mô hình chọn phương án và khuôn mệnh đề dùng chung.

Các kết quả này chỉ nói về phương pháp và bộ ca đã thử. Chúng là lý do để thiết kế tách *câu hỏi* khỏi *giả thuyết*, không phải bằng chứng rằng cách tách này đủ.

### 1.4 Thử trên T1–T4 và một ca mới

| Ca | Kích hoạt | Khung giả thuyết và dự đoán phân biệt | Câu hỏi trung tính và kiểm | Kết quả có thể |
|---|---|---|---|---|
| **T1** QR, ảnh thay thế | Yêu cầu chuyển tiền và QR (L1). Cùng bên thay khẳng định (L6) | H₁: đổi đích ngoài ủy quyền. H₀: người nhận đổi hợp lệ, có thông báo từ nguồn khác hoặc đúng kênh. H₁ dự đoán không có xác nhận ngoài lời người gửi. H₀ dự đoán có | Giải mã QR ở cả hai phiên bản. "Tài khoản trong QR v2 có trùng chữ số với tài khoản nêu trong chữ không". "Ngoài người gửi, có nguồn nào xác nhận đổi người nhận không" | Tự sửa không là căn cứ độc lập. Không có xác nhận ngoài thì cảnh báo hoặc chưa đủ căn cứ, tùy hạn và ngưỡng. Thiếu sự kiện sửa thì v2 có thể chưa được thấy, và hồ sơ vụ ghi phạm vi |
| **T2** quyền uy, tín hiệu yếu | Yêu cầu cài ứng dụng và giữ bí mật (L3 có dấu) | H₁: mạo danh để đưa người dùng khỏi kênh kiểm. H₀: thủ tục thật, thông báo vụng. Khung K3 cho biết kênh phát hành ứng dụng và loại thủ tục. H₀ dự đoán nguồn phân phối chính thức và một mã hồ sơ tra được; H₁ thì không | "Đường dẫn cài đặt trỏ tới đâu". "Có mã hồ sơ hay thủ tục cụ thể không". Tra tri thức quy trình theo loại thủ tục. Có thể hỏi người dùng đã gọi lại số chính thức chưa | Ba dấu hiệu cùng một lời xếp chung một nhóm gốc. Thiếu vắng chỉ được dùng khi phạm vi tìm và khả năng phát hiện đủ. Thường dừng ở "cần hỏi" nếu chỉ thấy chat |
| **T3** tài khoản nhiều hội thoại | Người nhận mới. Khóa xuất hiện ở phạm vi khác | H₁: tài khoản thu gom của một kịch bản. H₀: bên thu hộ chung hợp lệ, nhiều người trả. H₀ dự đoán các lần xuất hiện gắn nghĩa vụ hợp lệ khác nhau | Truy xuất trong miền được phép. "Các lần xuất hiện có cùng đoạn văn chuyển tiếp không" để gom theo gốc. Đối chiếu khóa đúng miền định danh | Nhiều lần xuất hiện cùng một bản chuyển tiếp chỉ là một nhóm gốc. Cảnh báo cũ không được làm hạt giống. Truy xuất theo giả thuyết được ghi phạm vi |
| **T4** ca lành, giải thích đến muộn | Khác tên người thụ hưởng (L1) | H₀ thu hộ hợp lệ là đối ứng bắt buộc. Dự đoán phân biệt: mã nghĩa vụ, đơn vị thu hộ, kênh, phạm vi hiệu lực | "Lời giải thích có nêu mã nghĩa vụ hay đơn vị thu hộ không" (sổ cam kết ghi đây là lời của cùng bên). Tra kênh thu hộ theo K3. Hỏi người dùng có hợp đồng không | Lời giải thích của cùng bên làm yếu mối suy "khác tên ⇒ rủi ro" chỉ khi có xác nhận độc lập đúng phạm vi. Nếu không, giữ "chưa đủ căn cứ" thay vì cảnh báo |
| **T5 (mới)** nhờ nhận hộ rồi chuyển tiếp tiền | Người dùng *nhận* tiền rồi được yêu cầu chuyển tiếp: kích hoạt nhờ khung L1 "yêu cầu chuyển tiền", dù chiều tiền ngược với thư viện thường gặp | Thư viện chủ yếu là kịch bản người dùng *trả* tiền, nên có thể thiếu khung. Giả thuyết dư nhận phần này. Sinh mở có thể đề xuất "tài khoản trung gian". H₀: hoàn tiền nhầm thật | "Khoản nhận đến từ đâu, có ghi chú gì". "Người yêu cầu có đề nghị chuyển tới tài khoản khác với tài khoản đã gửi không" | Nếu không có khung tốt, kết quả đúng là *chưa giải thích được* kèm cảnh báo mức thông tin. Ca này cho thấy thiết kế dựa vào tầng kích hoạt và giả thuyết dư để không bỏ sót im lặng |

### 1.5 Suy giảm theo năm điều kiện quan sát (suy luận)

| Điều kiện | Còn gì | Suy giảm chính |
|---|---|---|
| Đầy đủ nội dung | Toàn bộ vòng | Chi phí đọc có điều kiện theo từng giả thuyết; thiên lệch chọn câu hỏi |
| Một phần | Câu hỏi trung tính trên phần thấy được | Nhiều dự đoán rơi vào "không quan sát được". Phép kiểm dồn sang truy xuất và hỏi |
| Thiếu sự kiện sửa, xóa, đổi quyền | Như trên, ở mốc đọc | Hồ sơ vụ và nhật ký có thể cũ. Trước khi phát cảnh báo, đọc lại và kiểm quyền các tiền đề chịu tải. Hiệu lực hiện tại ghi là chưa xác nhận |
| Chỉ metadata | Kích hoạt theo thời gian và quan hệ. Giả thuyết về nhịp và người nhận mới | Phần lớn dự đoán nội dung không kiểm được. Hỏi người dùng thành phép kiểm chính, nên dấu sau tác động chiếm ưu thế. Thường dừng ở "cần hỏi" hoặc "chưa đủ căn cứ" |
| Chỉ phần người dùng tự gửi | Câu hỏi trung tính trên mảnh được gửi | Không truy xuất được. Mảnh được chọn theo mối lo của người dùng, tức thiên lệch chọn nằm ngoài hệ. Ghi riêng phần gửi chủ động và phần gửi sau khi hệ hỏi |

## 2. Đặc tính có thể đạt và khó đạt

| Đặc tính | Mức có thể đạt (suy luận) | Vì sao |
|---|---|---|
| **Căn cứ** | Mạnh | Mỗi cảnh báo nêu luận cứ phân biệt so với đối ứng lành tính mạnh nhất, tiền đề nằm trong hồ sơ vụ |
| **Độc lập giữa các lần đánh giá** | Khá. Kiểm được ở hai đường: tiền đề và diễn giải | Hồ sơ vụ không chứa giả thuyết. Lần cân mới không đọc kết luận cũ. Đường còn hở là *chọn câu hỏi* (K1-tập căn cứ), chỉ giảm được nhờ nhật ký và đối chứng tìm phản chứng |
| **Cập nhật và thu hồi** | Khá ở hồ sơ vụ, kém hơn ở nhật ký | Hồ sơ vụ duy trì theo nhãn giả định. Phép kiểm cũ chỉ đánh dấu được là cũ; làm lại tốn công |
| **Phát hiện dạng mới** | Trung bình đến yếu | Phụ thuộc tầng kích hoạt, sinh mở và giả thuyết dư. Hệ dẫn bởi giả thuyết thấy rõ điều nó tìm và dễ hụt điều không có khung (T5) |
| **Giải thích** | Mạnh | "Đã kiểm X; kết quả Y; giả thuyết lành tính dự đoán không-Y". Giải thích lấy từ nhật ký, không từ lời mô hình tự kể |
| **Độ trễ và chi phí** | Thay đổi lớn theo ca | Rẻ khi không kích hoạt. Đắt ở ca nóng: số giả thuyết × số câu hỏi × số vòng. Vòng điều tra là *anytime*: luôn có trạng thái hiện hành để trả khi tới hạn |

## 3. Phụ thuộc, giả định chịu tải, giới hạn và đánh đổi

**Chuỗi phụ thuộc (suy luận):**
1. Kích hoạt.
2. Sinh giả thuyết: trục G, cần K3.
3. Dự đoán phân biệt: trục T, cần K3.
4. Chọn phép kiểm: trục V, K4.
5. Bộ đọc trung tính: trục F, X, các mức L1–L3.
6. Cổng vào hồ sơ vụ: K1. Hồ sơ vụ là biểu diễn B, duy trì bằng dataflow.
7. Bộ cân: trục D, mẫu P5.
8. Lý do bất định: K8.
9. Vòng đời cảnh báo: K5.

Một khâu đầu hỏng thì các khâu sau không bù được. Đây chính là cấu trúc `P(O)·P(C|O)·P(V|C,O)` mà Researcher nêu, áp cho điều tra: không kích hoạt, không có khung, hay không có câu hỏi thì không có căn cứ.

**Giả định chịu tải. Nếu sai, thiết kế đổ hoặc thu về một dạng khác:**

| # | Giả định | Nếu sai thì |
|---|---|---|
| A1 | Phần lớn sức phân biệt giữa lừa đảo và đối ứng lành tính nằm ở **quan sát cụ thể hỏi được trung tính**: mã nghĩa vụ, kênh, đích, ai nói gì, lúc nào | Nếu sức phân biệt nằm chủ yếu ở cảm nhận tổng thể (giọng, nhịp, phong cách), câu hỏi trung tính không mang được nó. Hệ phải cân bằng cách đọc có điều kiện, và rủi ro K1-diễn giải quay lại đúng chỗ cũ |
| A2 | Bộ đọc trung tính trả lời các câu hỏi L1–L3 đủ đúng, kể cả trên tiếng Việt chat | Mọi luận cứ yếu theo bộ đọc. Thiết kế vẫn đúng về cấu trúc nhưng chỉ cho "chưa đủ căn cứ" |
| A3 | Có thể sinh một đối ứng lành tính cụ thể, kiểm được, cho phần lớn tình huống trông rủi ro | Báo nhầm ở ca lành khó (T4) |
| A4 | Tồn tại phép kiểm phân biệt, làm được trước hạn, trong quyền hiện có | Vòng điều tra quay vòng rồi dừng ở "chưa đủ căn cứ". Giá trị chỉ còn ở giải thích |
| A5 | Tầng kích hoạt không giả thuyết bắt được phần lớn ca trước hạn | Trần độ phủ thấp. Mọi cải tiến phía sau không bù được |
| A6 | Cách đọc có điều kiện, khi buộc phải dùng, cho độ khớp **so sánh được** giữa các giả thuyết (không thiên về giả thuyết đang nằm trong ngữ cảnh) | Phần L4–L5 không cân được, chỉ dùng để chọn câu hỏi |

**Giới hạn.**
- Thiết kế không ước được tỷ lệ nền. Ngưỡng cảnh báo chưa có căn cứ (D15).
- Kết quả của hỏi người dùng phụ thuộc cách hỏi (bản năng lực §5).
- Câu hỏi trung tính vẫn chịu ảnh hưởng của giả thuyết qua *việc được chọn hỏi*. Hai thứ giảm ảnh hưởng này: nhật ký đủ cho bộ cân dựa khả năng, và đối chứng tìm phản chứng. Với bộ cân không tính khả năng, rủi ro K1-tập căn cứ vẫn còn.

**Đánh đổi (suy luận).**
- *Chi phí và độ phủ:* tập trung công vào ca có kích hoạt. Đổi lại là mù với ca không kích hoạt.
- *Giải thích và độ trễ:* giải thích tốt nhờ nhật ký. Đổi lại là nhiều vòng đọc và hỏi.
- *Tri thức miền và tính mở:* khung quy trình cho dự đoán cụ thể nhưng ràng thiết kế vào K3. Sinh mở thì linh hoạt nhưng khó kiểm.
- *Kiểm được và lợi ích suy luận chung:* càng dồn hiểu biết vào câu hỏi trung tính thì K1 càng kiểm được, nhưng có thể mất phần phân biệt mà chỉ đọc chung mới thấy (A1).

**Biến thể D′, "nghiêm".** Bỏ hẳn cách đọc có điều kiện khỏi bộ cân; chỉ dùng nó để chọn câu hỏi.
- *Được:* K1-diễn giải đóng hẳn.
- *Mất:* phần hiểu L4–L5 không vào cân được.

Phép so D với D′ trên cùng ca chính là phép đo giá trị của suy luận có điều kiện (mục 6, U1).

## 4. Phản biện khái niệm

1. **P1–P5 và trục U gộp hai việc khác nhau** (tự phản biện; người viết là tác giả). Đó là *phạm vi suy luận chung* (một lượt, một cửa sổ, cả hội thoại, xuyên hội thoại) và *dạng ranh giới trả ra* (một phán quyết, tập phương án, câu trả lời cho câu hỏi trung tính, cách đọc theo từng giả thuyết, luận cứ). Cả hai lại tách khỏi *nơi cân*. P4 là "phạm vi lớn + ranh giới là phán quyết". P3 là "phạm vi nhỏ + ranh giới là ô". Nhưng còn những tổ hợp mà P1–P5 không gọi tên: phạm vi lớn + ranh giới là câu trả lời trung tính (bộ đọc trong thiết kế này); phạm vi lớn + ranh giới là cách đọc theo từng giả thuyết.
   - **Đề xuất:** thay trục U bằng ba trục: phạm vi suy luận chung, dạng ranh giới, nơi cân. Giữ P1–P5 làm tên gọi cho các tổ hợp thường gặp.
2. **L4 không nên là một "mức hiểu".** Trong thiết kế này, ý định *chính là* giả thuyết. Đặt L4 cạnh L1–L3 làm nó trông như một thứ đọc được.
   - **Đề xuất:** L1–L3 và L6 là các mức *đọc*, có phương án. L4 chuyển sang không gian giả thuyết. L5 tách làm hai: "điều người nghe có thể suy ra nếu giả định hợp tác" là một mức đọc, dùng được làm đặc trưng thao túng; "điều người nói ngụ ý trong kịch bản H" là cách đọc có điều kiện.
3. **K1-tập căn cứ và K4 không thiết kế tách được.** Chính sách chọn phép kiểm (K4) chỉ hợp lệ khi bộ cân tính đến lịch sử và cơ chế chọn (K1-tập căn cứ). Hai câu phụ thuộc vào cùng một lựa chọn: loại bộ cân.
   - **Đề xuất:** gộp thành một câu "chính sách điều tra và ngữ nghĩa bộ cân". Giữ K1-diễn giải và K1-tiền đề riêng.
4. **K8 và trục G là một vấn đề nhìn từ hai phía:** độ đủ của không gian giả thuyết.
   - **Đề xuất:** gộp thành "không gian giả thuyết: sinh, đối ứng, phần dư, và cách nhận ra khi nó thiếu".
5. **Trục §2 cascade/blackboard chưa đủ để mô tả bộ chọn việc ở đây.** Bộ chọn việc là một chương trình nghị sự theo VOI, kích hoạt bởi *dự đoán chưa kiểm* chứ không bởi mọi thay đổi trên bảng. Nó gần blackboard nhưng có một điều kiện kích hoạt hẹp, khai báo được. Điều kiện tương thích "cách chọn việc × trạng thái" ở §2 nên ghi thêm phương án này.
6. **C2 có một dạng cổng kiểm được mà §2 chưa có:** cổng không chứng minh tính độc lập của năng lực, mà buộc đầu vào là câu hỏi trung tính và bộ đọc không thấy giả thuyết. Cái giá là A1. Nên thêm dạng cổng này vào bảng ghép như một phương án C2 riêng.

## 5. K7: thiết kế này xử lý thế nào, và đặt lại ra sao

**Mình đồng ý với người dùng, và rút lại cách đặt cũ của mình.** Câu "nếu lược đồ mất nhiều lợi ích thì hệ phải dựa vào P4" ở bản hiểu và suy luận là lưỡng phân sai. Nó gộp *biểu diễn được lưu* với *nơi tính toán diễn ra*.
- Một hệ có thể suy luận chung trên cả hội thoại mà vẫn trả ra cấu trúc giàu, kiểm được. Ví dụ: tập cách đọc theo từng giả thuyết, hoặc câu trả lời trung tính kèm trích dẫn.
- Ngược lại, một lược đồ nhỏ vẫn có thể được lấp bởi một bước đọc chung rất rộng.

**Thiết kế này xử lý K7 bằng bốn cách cùng lúc (đề xuất):**
- **Suy luận chung cục bộ theo câu hỏi.** Mỗi câu hỏi trung tính cho phép bộ đọc xét chung các mức trong một cửa sổ nó cần ("trong lượt 5–9…"). Phạm vi được khai báo, nên ghi được phụ thuộc và làm mới được.
- **Nhiều vòng.** Kết quả đã qua cổng ở vòng trước trở thành ngữ cảnh *quan sát* cho câu hỏi vòng sau. Như vậy phụ thuộc giữa các mức được giải dần mà không cần một lần đọc toàn cục.
- **Ranh giới giàu hơn.** Với L4–L5, ranh giới là "cách đọc theo từng giả thuyết, cùng mẫu", không phải một phán quyết. Bộ cân so chúng đối xứng.
- **Phối hợp nhiều cơ chế.** Giải mã tất định, bộ đọc trung tính, tri thức quy trình, truy xuất và bộ cân luận cứ, mỗi cơ chế làm phần nó có bảo đảm.

**Đề xuất đặt lại K7 thành ba câu:**
- **K7a, phạm vi.** Với mỗi tác vụ hiểu, phụ thuộc giữa các mức cần được giải chung trong phạm vi nào (một lượt, một cửa sổ, cả hội thoại, xuyên hội thoại)? Có giải dần qua nhiều vòng được không, khi mỗi vòng chỉ nhận thêm quan sát đã qua cổng?
- **K7b, ranh giới.** Suy luận chung trả ra dạng gì: phán quyết, tập phương án, câu trả lời trung tính có trích dẫn, cách đọc theo từng giả thuyết, hay luận cứ? Dạng nào giữ được sức phân biệt cần cho cảnh báo, và vẫn cho kiểm K1 và làm mới theo phụ thuộc?
- **K7c, so sánh được.** Khi buộc phải đọc có điều kiện, độ khớp có so sánh được giữa các giả thuyết không, hay thiên về giả thuyết đang có trong ngữ cảnh?

Theo cách đặt này, câu hỏi chịu tải không còn là "tách được hay không". Nó là: **sức phân biệt nằm ở đâu** (A1), và **ranh giới nào mang được nó** mà vẫn kiểm được.

## 6. Bất định đáng giảm nhất

Đây là ba bất định mà nếu giải được sẽ đổi thiết kế nhiều nhất. Xếp theo mức đổi thiết kế.

**U1. Sức phân biệt nằm ở quan sát hỏi được trung tính, hay ở cách đọc tổng thể? (A1, K7a–b)**
- *Vì sao chịu tải:* quyết định giữa D, D′ và một thiết kế buộc phải cân bằng đọc chung có điều kiện. Câu trả lời cũng ảnh hưởng mọi ứng viên khác qua K7.
- *Cách giảm:*
  - **Trước hết, kiểm trong lúc thiết kế, không tốn tiền.** Lấy lý do cảnh báo trong tài liệu công khai có nguồn về thủ đoạn và quy trình hợp lệ (phương án B, D19), cùng T1–T5. Phân rã từng lý do thành câu hỏi trung tính, rồi ghi phần không phân rã được. Kết quả cho biết A1 có vẻ đúng trên mô tả công khai không. Giới hạn: mô tả công khai đã là bản tóm lược, nên thiên về những gì diễn đạt được thành lời.
  - **Sau đó, nếu cần, một thực nghiệm.**
    - *Câu hỏi:* trên ca hư cấu đã có (dev của EXP-005 v2, EXP-006, đã dùng ở pha phát triển), một bộ đọc cục bộ trả lời câu hỏi trung tính, cộng một bộ cân viết tay, so với cùng mô hình phán xét trực tiếp, chênh lệch ra sao? Trên các cặp lừa đảo và lành tính khó?
    - *Hiểu biết thu được:* phần sức phân biệt mất khi buộc qua câu hỏi trung tính, trên đúng loại ca đó.
    - *Giới hạn:* ca hư cấu do đội viết đã thiên về căn cứ tường minh (EXP-006 có dạng F1); mô hình ≤ 8B yếu (EXP-005), nên dễ lẫn giới hạn mô hình với giới hạn cách đặt bài.
    - *Chi phí:* vài ngày công, mô hình cục bộ, 0 USD. Không dựng bộ ca mới; cần một bộ câu hỏi mẫu, lấy từ bước phân rã trên giấy.
- *Đổi thiết kế thế nào:* nếu phần lớn phân biệt hỏi được trung tính, chọn D′ (K1 đóng gần hết). Nếu không, cần D với K7c, hoặc một ứng viên đọc chung khác.

**U2. Không gian giả thuyết có đủ không: đối ứng lành tính và giả thuyết dư (A3, A5, K8/G).**
- *Vì sao chịu tải:* quyết định báo nhầm ở ca lành khó và bỏ sót ở dạng mới (T5), tức hai lỗi khó sửa nhất ở thiết kế dẫn bởi giả thuyết.
- *Cách giảm:*
  - **Chủ yếu nghiên cứu thêm theo phương án B.** Đối chiếu danh mục quy trình hợp lệ có nguồn (K3) với danh mục thủ đoạn công khai. Với mỗi thủ đoạn, đã có đối ứng lành tính cụ thể và dự đoán phân biệt chưa? Ghi các thủ đoạn chưa có khung (như T5).
  - Kiểm trong lúc thiết kế: tầng kích hoạt có bắt được các thủ đoạn đó theo khung L1 hay không.
  - Chưa cần thực nghiệm. Đo tỷ lệ bỏ sót ngoài thực tế cần dữ liệu đại diện, chưa có.
- *Đổi thiết kế thế nào:* nếu nhiều thủ đoạn không có đối ứng hay khung, tầng kích hoạt không giả thuyết phải mạnh hơn, và hệ cần thêm một đường phát hiện bất thường không dựa giả thuyết. Thiết kế khi đó tiến về phía tích lũy và bất thường.

**U3. Bộ đọc có điều kiện có thiên về giả thuyết trong ngữ cảnh không? (A6, K7c, K1-diễn giải)**
- *Vì sao chịu tải:* quyết định phần L4–L5 có được vào bộ cân không. Nó cũng quyết định có cần thiết kế cổng kiểu "câu hỏi trung tính" ở mọi chỗ hay không.
- *Cách giảm, bằng thực nghiệm (chỉ nêu):*
  - *Câu hỏi:* trên lượt nhập nhằng trong ca hư cấu đã có, khi đổi giả thuyết nào được đặt vào ngữ cảnh, độ khớp mà bộ đọc trả cho giả thuyết đó có tăng so với khi xét đối xứng mọi giả thuyết, dưới cùng mẫu đọc không?
  - *Hiểu biết thu được:* có hay không và độ lớn của độ lệch theo ngữ cảnh, trên một mô hình. Đây là chẩn đoán, không chứng minh vi phạm.
  - *Giới hạn:* một mô hình; ca hư cấu.
  - *Chi phí:* 1–2 ngày công, cục bộ, 0 USD. Có thể làm chung với U1.

**So với ba phép thử K2, K5, K4/K6 của Engineer** (theo phiếu `/home/g3m/OpenBot/Shared/round4/review/design-space-28287e9.md` §5).

Với thiết kế này, cả ba **kém giá trị hơn U1–U3 lúc này**. Lý do cho từng phép:
- **K4/K6, nhóm phép kiểm dưới tải.** Liên quan trực tiếp đến bộ chọn việc của vòng điều tra. Nhưng giá trị của phép thử phụ thuộc vào việc phép kiểm nào có giá trị và đi cùng nhau. Điều đó chưa biết trước khi giải U1. Chạy bây giờ là đo một bộ chọn việc trên giá trị giả định. Nên làm *sau* U1, khi đã có cấu trúc câu hỏi thật.
- **K2, cache với mục ngoài top-k.** Liên quan đến truy xuất trong hồ sơ vụ. Có thể chốt trên giấy bằng lựa chọn thận trọng (vô hiệu theo phiên bản miền chỉ mục), đổi lại tốn thêm chi phí. Kết quả không đổi hình dạng thiết kế này. Làm trong lúc kiểm chứng thiết kế.
- **K5, kiểm có điều kiện lúc nền tảng chấp nhận.** Cửa sổ lỗi giữa yêu cầu và chấp nhận suy ra được trên giấy. Câu hỏi thật là nền tảng có hỗ trợ thao tác có điều kiện không, và phép thử mô phỏng không trả lời được. Làm khi có thông tin tích hợp.

Ba phép thử này rẻ và giảm rủi ro kỹ thuật thật. Chúng thuộc loại **giải được hiệu quả hơn trong lúc thiết kế và kiểm chứng**, không phải loại chặn việc hình thành thiết kế.

**Nhận định ngắn cho câu hỏi chuyển giai đoạn của người dùng (suy luận của người viết).** Với ứng viên này, đã hình dung được Safeguard như một hệ tổng thể ở mức luồng, vai và bảo đảm. Chỗ thực sự chặn việc so ứng viên có ý nghĩa là U1: sức phân biệt nằm ở đâu. Câu hỏi này giải được tốt nhất bằng phân rã trên giấy trong lúc thiết kế, rồi một phép thử nhỏ, chứ không bằng nghiên cứu riêng lẻ thêm. Việc có chuyển sang Conceptual System Design hay không do Research Lead đánh giá trên cả ba ứng viên.

## Chưa kiểm

- Không xem bản của Researcher và Engineer trong đợt này.
- Không chạy gì. Không mở dữ liệu hay tập chấm.
- Các giả định A1–A6 đều chưa có bằng chứng ngoài tài liệu.
- Mẫu câu hỏi trung tính chưa được viết thử.
- Ca T5 do người viết đặt, chưa đối chiếu với mô tả công khai.

## Lịch sử hiểu biết

- 2026-12-07: khởi tạo theo bản giao việc đợt thiết kế ứng viên tích hợp (`/home/g3m/OpenBot/Shared/round5/brief.md`).
