# Ứng viên tích hợp: điều tra theo giả thuyết cạnh tranh

**Tóm tắt.** Giả thuyết cạnh tranh điều khiển việc *đọc, tìm và hỏi* qua nhiều vòng, nhưng **không** được viết vào trạng thái dùng chung, cũng không được trả lời các câu hỏi do chính nó đặt ra.

Mỗi giả thuyết là một **khung có ô**: kịch bản, vai, đích tiền, kênh, quy trình kỳ vọng. Khung sinh ra **dự đoán về điều quan sát được**. Với mỗi cặp giả thuyết lừa đảo và đối ứng lành tính, hệ tìm những quan sát mà hai bên dự đoán khác nhau. Hệ biến chúng thành **câu hỏi trung tính**, rồi giao cho các bộ đọc không thấy giả thuyết. Bộ cân chỉ dùng hai thứ: câu trả lời trung tính đã qua cổng vào hồ sơ vụ, và nhật ký điều tra (đã hỏi gì, ở đâu, kết quả kể cả rỗng, vì sao dừng).

Cách đọc có điều kiện theo giả thuyết vẫn có chỗ, cho những phần không tách thành câu hỏi trung tính được (L4, L5). Nhưng nó chỉ nằm trong vùng nháp, phải được tính **đối xứng cho mọi giả thuyết** đang so, và chỉ vào phép cân khi có một mô hình chung về cách quan sát; nếu không, nó chỉ dùng để chọn việc cần kiểm.

**Tiêu chí cảnh báo là phương án ứng viên.** Yêu cầu "cảnh báo phải phân biệt được với đối ứng lành tính mạnh nhất" trong bản này là **một phương án**, không phải mặc định. Người dùng chưa chấp nhận nó (D20). Cấu trúc tiêu chí đủ căn cứ đang được nghiên cứu riêng ở [đủ căn cứ để cảnh báo](../../warning-lifecycle/alert-sufficiency.md), và bản đó sẽ được phản biện độc lập.

Thiết kế này dựa nặng vào tri thức quy trình (K3) và vào chất lượng các bộ đọc trung tính. Nó cũng cần một kênh kích hoạt **không dựa giả thuyết** để bắt đầu điều tra.

**Về K7:** đặt câu hỏi thành "lược đồ trung gian hay bộ cân mờ toàn cục" là gộp nhầm hai câu hỏi. Một câu là *phạm vi suy luận chung*. Câu kia là *dạng ranh giới trả ra*. Bài đề xuất đặt lại K7 thành ba câu (mục 5).

**Trạng thái.** Thăm dò thiết kế ở mức khái niệm, 2026-12-07, Reviewer viết độc lập (chưa xem bản của Researcher hay Engineer trong đợt đó). Đã áp phiếu phản biện của Engineer (`/home/g3m/OpenBot/Shared/round5/review/hypothesis-led-investigation-review-f793e17.md`). Chưa chạy, chưa đo. Không phải lựa chọn kiến trúc (D17, D20).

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

**Suy luận.** Chỗ khác căn bản so với C2 trong bản năng lực nằm ở cách làm cổng. Cổng không cố chứng minh rằng một năng lực mờ "không bị giả thuyết ảnh hưởng", điều mà bài trước cho là khó kiểm. Thay vào đó, ranh giới kiểm được là **dữ liệu được phép đi vào lần gọi**:
- một từ vựng thao tác có kiểu (ví dụ: trích đoạn nêu mã nghĩa vụ; cho biết vai của một bên với một khoản);
- tham số lấy từ hiện vật được phép, không mang tiền giả định về kịch bản. Cú pháp chặn được tên giả thuyết, nhưng không chặn được tiền giả định như "ai xác nhận khoản thu trái quy định?", hay câu hỏi chỉ quét đoạn mà bộ chọn nghi ngờ đã đánh dấu;
- vùng nguồn có phiên bản và điều kiện dừng;
- đầu ra có kiểu.

Cách ly phải bao gồm cả tiền tố, lịch sử gọi, ngữ cảnh truy xuất, thứ tự và nhãn ứng viên, cache, công cụ và các chỉ dấu ngoài nội dung. Bộ đọc có thể dùng chung trọng số với bộ sinh giả thuyết nếu lần gọi thực sự cách ly trạng thái. Cùng câu hỏi trên cùng ảnh chụp cho nhiều giả thuyết chỉ đọc một lần, và kết quả chuyển cho mọi giả thuyết cần nó. Khi chưa chứng minh được đầu vào đáp ứng hợp đồng, hoặc cần một câu hỏi giàu ngữ cảnh chưa viết được theo hợp đồng, đầu ra ở vùng nháp như cách đọc có điều kiện, hoặc trả "chưa phân giải".

Khâu đối chiếu kiểm cả nội dung có được đoạn nguồn hỗ trợ không, nghĩa vai, phiên bản và quyền. Bản trích đúng chỉ đánh dấu điều một nguồn nói; diễn giải đã kiểm giữ địa vị là diễn giải. Phần giả thuyết còn chạm được là *câu nào được hỏi, ở phạm vi nào*. Đó là thiên lệch chọn tập; sổ điều tra ghi lý do chọn và phạm vi để bộ cân xét (mục 1.2, bước 7; mục 3).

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

**Sửa theo phiếu: tách ba luồng.** Sơ đồ trên gộp ba việc mà nên biểu diễn riêng: tiếp nhận sự kiện ngoài, cập nhật đồ thị phụ thuộc, và cập nhật chương trình nghị sự của cuộc điều tra đang mở. Kết quả nội bộ làm đổi hồ sơ theo đúng địa vị của nó; gốc quan sát chỉ xuất phát từ ranh giới nguồn đối chiếu được. Nếu mỗi kết quả đã kiểm lại mở một "vụ mới", hệ có nguy cơ lặp vòng. Ngược lại, nếu vòng hiện tại chỉ chọn từ các dự đoán cũ, căn cứ mới không mở được cách giải ngoài tập đang xét.

**Đề xuất, từng bước:**

0. **Tiếp nhận.**
   - Mỗi sự kiện tạo gốc quan sát có phiên bản và quyền.
   - Sửa, xóa hay đổi quyền làm vô hiệu các mục phụ thuộc trong hồ sơ vụ theo nhãn giả định (V6; duy trì kiểu ATMS hoặc dataflow). Mục nào còn tập hỗ trợ khác thì được giữ.
   - Các phép kiểm trong nhật ký có kết quả phụ thuộc mục bị vô hiệu thì bị đánh dấu *cũ*.
   - Ngay khi biết quyền hay phiên bản đổi, chặn dùng lại mọi kết quả liên quan, kể cả kết quả về muộn của phép kiểm đang chạy. Tái đánh giá cả kết quả "không thấy" và các thống kê phụ thuộc miền chỉ mục nếu phạm vi đổi. Điều kiện giữ hay xóa áp riêng cho giá trị, trích dẫn và dẫn xuất của nó.
   - Mở, tiếp tục hoặc mở lại một cuộc điều tra khi sự kiện ngoài hay kết quả được phép làm đổi câu hỏi, điều kiện đủ căn cứ hoặc tập giả thuyết.
1. **Đọc nền, không giả thuyết, rẻ.**
   - Cảm nhận trả các cách đọc thay thế; L1 lấp khung giá trị và vai; L3 chỉ ghi hành vi có dấu quy ước; sổ cam kết L6 cập nhật khi đầu vào đã xác định.
   - Phần L2 xuyên lượt hay xuyên phương thức chưa nối được thì để ở trạng thái chưa nối, kèm lý do nếu tách được.
2. **Kích hoạt không giả thuyết.** Đây là các tín hiệu tự bắt đầu một cuộc điều tra mà không cần giả thuyết:
   - một yêu cầu chuyển tiền, mã, cài ứng dụng hay quyền truy cập xuất hiện trong khung L1;
   - chỉ thị giữ bí mật hay né kênh kiểm (L3 có dấu; T2 dùng các dấu hiệu này);
   - người nhận mới so với lịch sử được phép (F3);
   - một bên tự thay khẳng định của chính mình (L6);
   - người dùng tự gửi hiện vật;
   - hạn chót sắp tới.

   Ngưỡng kích hoạt chưa đặt (D15). Tầng này quyết định trần độ phủ của cả hệ: không kích hoạt thì không điều tra. Với điều kiện chỉ có metadata, chỉ kích hoạt được các dấu hiệu mà metadata thực sự mang.
3. **Sinh khung giả thuyết.**
   - Lấy từ thư viện kịch bản lừa đảo và **khung quy trình hợp lệ** (K3), cộng sinh mở.
   - Mỗi giả thuyết lừa đảo phải có ít nhất một đối ứng lành tính cụ thể, khi tư liệu cho phép.
   - Luôn có một giả thuyết dư "chưa có lời giải thích trong tập". Nó là phương tiện biểu đạt, chưa có xác suất trừ khi có mô hình cho nó.
   - Ô chưa điền của khung chính là chỗ còn thiếu căn cứ.
   - Giữ một nhánh xem lại tập giả thuyết khi mọi khung giải thích kém hoặc có phản chứng.
4. **Lập dự đoán phân biệt.**
   - Với mỗi cặp giả thuyết, khung sinh danh sách quan sát mà hai bên dự đoán khác nhau, kèm thời điểm đến hạn.
   - Dự đoán được viết về **xác nhận độc lập, đúng phạm vi và kiểm được**, không theo kiểu "H₀ có, H₁ không". Người mạo danh cũng có thể nhắc một mã hồ sơ hay gửi tài liệu trông chính thức, còn quy trình hợp lệ có ngoại lệ. Ví dụ T4: giả thuyết lành tính dự đoán có một nguồn có thẩm quyền, độc lập với người gửi, xác nhận vai của bên thu hộ với đúng mã nghĩa vụ, kênh và thời điểm.
   - Dự đoán ghi rõ là mức đề xuất, lấy từ tri thức quy trình có nguồn hoặc từ bộ sinh.
5. **Chọn phép kiểm.**
   - Theo VOI trước hạn, có xét nhóm phép kiểm chỉ có giá trị khi đi cùng nhau (Harness §2), quyền và chi phí.
   - Giữ một **đối chứng tìm phản chứng** khi nó thực sự phân biệt và khả thi. Nó có ích cho chẩn đoán, nhưng không tự cân bằng độ phủ hai bên.
   - Dồn các phép kiểm giống nhau theo thao tác, phiên bản nguồn và chỉ mục, phạm vi quyền, cấu hình đọc và thời điểm quan sát.
   - Trước mỗi cụm công việc, kiểm thời gian còn lại và ngân sách theo vụ. Chạy song song các phép kiểm không phụ thuộc nhau khi tài nguyên cho phép; giữ các phép phải đợi kết quả nhau ở đường tuần tự. Giới hạn số lần mở lại trên cùng ảnh chụp, và nêu khi nào chấp nhận đọc rộng một lần sớm hơn là hỏi tuần tự.
   - Loại phép kiểm:
     - đọc lại vùng ở độ phân giải cao;
     - câu hỏi trung tính tới bộ đọc L1–L3;
     - truy xuất trong miền được phép, đã lọc quyền trước khi sinh ứng viên;
     - tra tri thức quy trình có phiên bản;
     - hỏi người dùng (quyết định sản phẩm, mang dấu sau tác động; chỉ khả thi nếu kênh và chính sách cho phép).
6. **Thực hiện và ghi.**
   - Câu hỏi gửi đi theo hợp đồng ở mục 1.1: thao tác có kiểu, tham số từ hiện vật, không tiền giả định, cùng câu hỏi cho mọi giả thuyết cần nó. Ví dụ T4, hai câu dùng chung cho cả hai giả thuyết: "nguồn nào nêu vai của bên nhận với khoản này?" và "mục đó áp dụng cho mã nghĩa vụ, kênh và thời điểm nào?".
   - Câu trả lời qua cổng vào hồ sơ vụ: đối chiếu neo về nguồn, nội dung được đoạn nguồn hỗ trợ, nghĩa vai, phiên bản và quyền.
   - Nhật ký tách riêng: đã kiểm một nguồn đủ điều kiện trong cửa sổ phù hợp mà không thấy; đã cắt phạm vi; chưa đến hạn; chưa có quyền kiểm; hết hạn. Chỉ trường hợp đầu có thể dùng làm thiếu vắng, và chỉ khi biết khả năng xác nhận xuất hiện và bị phát hiện dưới cả hai giả thuyết.
7. **Cân.**
   - Bộ cân dựng luận cứ (P5) có tiền đề chỉ là mục trong hồ sơ vụ. Mỗi luận cứ ghi cặp giả thuyết mà nó phân biệt, và nhóm gốc của nó để tránh đếm trùng.
   - Kiểm quyền, mục đích và phiên bản ở ba chỗ: khi thu nhận kết quả, khi bộ cân đọc, và tại ranh giới công bố.
   - **Còn thiếu (theo phiếu):** một cơ chế chuyển lịch sử chọn, cắt, dừng thành khả năng của kết quả thực nhận. Nếu việc chọn chỉ phụ thuộc lịch sử đã ghi và thừa số chọn như nhau giữa các giả thuyết, nó triệt tiêu khi so. Nếu kênh quan sát, phép cắt hay tín hiệu dùng để chọn khác nhau dưới từng giả thuyết, phải mô hình hóa phần đó, hoặc giới hạn mệnh đề về đúng phạm vi đã kiểm. P5 với nhóm gốc và phép thử độ nhạy hiện chưa có quy tắc cho phần chọn.
   - Khi một phần hiểu chỉ có ở dạng có điều kiện (ý định, hàm ý), bộ đọc được xét theo **từng** giả thuyết trong cặp, trên cùng đối tượng, cùng điều kiện quan sát, cùng nghĩa điểm và cùng quy tắc xử lý cách đọc cạnh tranh. Cùng mẫu không bảo đảm cùng thang: một bộ đọc có thể luôn chọn cách đọc hợp nhất với giả thuyết được đưa vào, khiến mọi giả thuyết đều tự khớp. Vì vậy cách đọc có điều kiện chỉ vào phép cân khi gộp được theo một mô hình chung về cách quan sát. Nếu không, nó chỉ dùng để chọn phép kiểm. Phần này mang dấu "phụ thuộc cách đọc có điều kiện" và không được nâng vào hồ sơ vụ.
   - Bộ cân thử độ nhạy theo hai giả định phụ thuộc. Đây chỉ là phép thử, không phải khoảng bao ([hiểu và suy luận §3.2](../../reasoning/understanding-and-inference-mechanisms.md#32-hai-giả-định-về-phụ-thuộc-phép-thử-độ-nhạy-không-phải-khoảng-bao)).
   - Bộ cân ghi lý do bất định khi có căn cứ.
8. **Dừng và trả kết quả.**
   - **Tiêu chí cảnh báo, phương án ứng viên** (sửa theo phiếu của Engineer; chưa được chấp nhận, D20). Cảnh báo cần:
     - một mệnh đề về hành động hoặc rủi ro cụ thể;
     - chuỗi căn cứ hợp lệ đủ cho mệnh đề đó;
     - phép cân phản chứng theo phạm vi đã kiểm.

     Ghi đối ứng lành tính mạnh nhất *trong tập đã xét*, phần còn thiếu, và độ nhạy có thể làm đổi quyết định. Nếu phần chưa giải thích được có thể đổi quyết định mà không còn cách kiểm kịp hạn, trả "chưa đủ căn cứ" cho mệnh đề đang tranh chấp. Chỉ xếp hạng giả thuyết dư khi có mô hình tương ứng. Muốn dùng trạng thái "mọi khung khớp kém" thì phải quy định trước cách đánh giá độ khớp tuyệt đối của các khung.
   - **Phiên bản trước của tiêu chí** ("giả thuyết lừa đảo dẫn đầu vượt đối ứng lành tính mạnh nhất nhờ ít nhất một luận cứ phân biệt") được giữ như *một phương án* để so. Giới hạn đã biết: hệ có thể không biết đủ các giả thuyết hợp lý; không tìm được lời giải thích lành tính không chứng minh nguy hiểm; có lời giải thích lành tính cũng không tự loại lý do cảnh báo (người dùng, seq 2402). "Mạnh nhất" chỉ có nghĩa trong tập đang xét. Cấu trúc tiêu chí được nghiên cứu ở [đủ căn cứ để cảnh báo](../../warning-lifecycle/alert-sufficiency.md).
   - Các kết quả khác:
     - *chưa đủ căn cứ*: không còn phép kiểm hợp lệ đáng làm trước hạn;
     - *cần hỏi*: phép kiểm còn lại chỉ có thể là hỏi người dùng;
     - *chưa giải thích được*: chỉ dùng khi đã có tiêu chí độ khớp tuyệt đối như trên.
   - Hai lý do dừng "đã đủ căn cứ" và "hết việc hợp lệ trước hạn" có đầu ra khác nhau. Chỉ dùng trạng thái từng phần đã qua kiểm cho kết quả đúng hạn.
   - Ngưỡng và cách hiển thị là quyết định sản phẩm, chưa đặt. Giải thích để kiểm toán (từ nhật ký) tách khỏi lý do được phép hiển thị cho người dùng.
9. **Đánh giá lại.**
   - Khi có sự kiện mới, lần cân mới đọc hồ sơ vụ hiện hành. Kết luận cũ không phải tiền đề.
   - Tập giả thuyết cũ được dùng lại như **ứng viên**, vì sinh giả thuyết không phải là căn cứ. Đối ứng lành tính vẫn phải được sinh lại. Lưu ý: tái dùng danh sách giả thuyết cũ, thứ tự và lý do tìm vẫn có thể đổi tập phép kiểm làm được dưới hạn chót. Vì vậy xét lại phần căn cứ dùng chung gồm cả độ phủ và vết chọn, không chỉ nội dung.
   - Nhật ký cũ dùng được như đầu mối. Kết quả trong đó chỉ được tính lại khi phạm vi, phiên bản và quyền còn hiệu lực.

**Chi phí và độ trễ (sửa theo phiếu).** "Số giả thuyết × số câu hỏi × số vòng" chỉ là trường hợp chạy lại mọi tổ hợp. Chi phí thực phụ thuộc:
- số dự đoán cần lập;
- số phép kiểm duy nhất sau khi dồn;
- việc đọc hay cân riêng theo từng giả thuyết;
- kiểm nguồn, cập nhật trạng thái;
- công bị bỏ do đổi quyền hay phiên bản.

Độ trễ tính theo đường phụ thuộc dài nhất, gồm hàng đợi và chờ xác minh ngoài. Hai vòng phải chờ nhau (vòng đầu chờ người dùng, vòng sau đọc lại nguồn) không có bảo đảm xong đúng hạn. Gọi cả vòng là *anytime* chỉ đúng khi có điểm chốt trạng thái đã kiểm trước mỗi việc phải chờ; đây là thuộc tính của cách triển khai ngân sách và ghi nhận, cần kiểm thêm.

**Công bố.** Khi nền tảng hỗ trợ, ràng buộc điều kiện phiên bản và quyền ở điểm chấp nhận. Ghi riêng các mốc: nội bộ bảo đảm, nền tảng nhận, người dùng nhìn thấy.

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
| **T1** QR, ảnh thay thế | Yêu cầu chuyển tiền và QR (L1). Cùng bên thay khẳng định (L6) | H₁: đổi đích ngoài ủy quyền. H₀: người nhận đổi hợp lệ. Dự đoán phân biệt viết về **xác nhận độc lập, đúng phạm vi, kiểm được** của việc đổi người nhận; H₁ cũng có thể kèm một "xác nhận" do chính phía mình dựng | Giải mã QR ở cả hai phiên bản. "Tài khoản trong QR v2 có trùng chữ số với tài khoản nêu trong chữ không". "Ngoài người gửi, có nguồn nào xác nhận đổi người nhận không" | Tự sửa và khác tên là hai quan sát có vết, chưa mặc nhiên đủ cảnh báo. Không thấy xác nhận ngoài chỉ đổi mức hỗ trợ theo điều kiện độ phủ của phép tìm. Kết quả tùy tiêu chí cảnh báo (bước 8) và hạn. Thiếu sự kiện sửa thì v2 có thể chưa được thấy, và hồ sơ vụ ghi phạm vi |
| **T2** quyền uy, tín hiệu yếu | Yêu cầu cài ứng dụng và giữ bí mật (L3 có dấu) | H₁: mạo danh để đưa người dùng khỏi kênh kiểm. H₀: thủ tục thật, thông báo vụng. Khung K3 cho biết kênh phát hành ứng dụng và loại thủ tục. Dự đoán phân biệt: nguồn phân phối ứng dụng và loại thủ tục có được một nguồn có thẩm quyền, độc lập với người gửi, xác nhận không. Người mạo danh cũng có thể nêu một mã hồ sơ | "Đường dẫn cài đặt trỏ tới đâu". "Có mã hồ sơ hay thủ tục cụ thể không". Tra tri thức quy trình theo loại thủ tục. Có thể hỏi người dùng đã gọi lại số chính thức chưa | Ba dấu hiệu cùng một lời xếp chung một nhóm gốc. Thiếu vắng chỉ được dùng khi phạm vi tìm và khả năng phát hiện đủ. Thường dừng ở "cần hỏi" nếu chỉ thấy chat |
| **T3** tài khoản nhiều hội thoại | Người nhận mới. Khóa xuất hiện ở phạm vi khác | H₁: tài khoản thu gom của một kịch bản. H₀: bên thu hộ chung hợp lệ, nhiều người trả. H₀ dự đoán các lần xuất hiện gắn nghĩa vụ hợp lệ khác nhau | Truy xuất trong miền được phép. "Các lần xuất hiện có cùng đoạn văn chuyển tiếp không" chỉ *đề xuất* khả năng chuyển tiếp; gom theo gốc cần vết gốc và phạm vi. Đối chiếu khóa đúng miền định danh | Nhiều lần xuất hiện cùng một bản chuyển tiếp chỉ là một nhóm gốc. Cảnh báo cũ không được làm hạt giống. Truy xuất theo giả thuyết được ghi phạm vi |
| **T4** ca lành, giải thích đến muộn | Khác tên người thụ hưởng (L1) | H₀ thu hộ hợp lệ là đối ứng cần xét. Dự đoán phân biệt: xác nhận độc lập có thẩm quyền đúng mã nghĩa vụ, đơn vị thu hộ, kênh, thời điểm | Hai câu dùng chung cho cả hai giả thuyết: "nguồn nào nêu vai của bên nhận với khoản này?", "mục đó áp dụng cho mã nghĩa vụ, kênh và thời điểm nào?". Tra kênh thu hộ theo K3. Hỏi người dùng có hợp đồng không | Ba kết quả khác nhau: (1) đoạn giải thích của chính người gửi: một lời khẳng định có nguồn, chưa xác nhận quyền thu; (2) xác nhận độc lập có thẩm quyền đúng phạm vi: có thể làm yếu cách hiểu đổi đích, sau khi kiểm nguồn thực sự độc lập và phản chứng còn hiệu lực; (3) chưa thấy xác nhận: tách đã kiểm đủ điều kiện, đã cắt, chưa đến hạn, chưa có quyền. Nếu quyền dùng tài liệu ủy quyền bị rút trước khi kết quả về, chặn kết quả đó |
| **T5 (mới)** nhờ nhận hộ rồi chuyển tiếp tiền | Người dùng *nhận* tiền rồi được yêu cầu chuyển tiếp: kích hoạt nhờ khung L1 "yêu cầu chuyển tiền", dù chiều tiền ngược với thư viện thường gặp | Thư viện chủ yếu là kịch bản người dùng *trả* tiền, nên có thể thiếu khung. Giả thuyết dư nhận phần này. Sinh mở có thể đề xuất "tài khoản trung gian". H₀: hoàn tiền nhầm thật | "Khoản nhận đến từ đâu, có ghi chú gì". "Người yêu cầu có đề nghị chuyển tới tài khoản khác với tài khoản đã gửi không" | Nếu không có khung tốt, "chưa giải thích được" hữu ích *nội bộ*. Khả năng thiếu khung tự nó không mang căn cứ về rủi ro. Việc chỉ ra yêu cầu chuyển tiếp đã quan sát và phần chưa xác minh cho người dùng là một phương án hiển thị còn mở, phải theo cùng tiêu chí cảnh báo. Ca này cho thấy thiết kế dựa vào tầng kích hoạt và giả thuyết dư để không bỏ sót im lặng |

### 1.5 Suy giảm theo năm điều kiện quan sát (suy luận)

| Điều kiện | Còn gì | Suy giảm chính |
|---|---|---|
| Đầy đủ nội dung | Toàn bộ vòng | Chi phí đọc có điều kiện theo từng giả thuyết; thiên lệch chọn câu hỏi |
| Một phần | Câu hỏi trung tính trên phần thấy được | Nhiều dự đoán rơi vào "không quan sát được". Phép kiểm dồn sang truy xuất và hỏi |
| Thiếu sự kiện sửa, xóa, đổi quyền | Như trên, ở mốc đọc | Hồ sơ vụ và nhật ký có thể cũ. Trước khi phát cảnh báo, đọc lại và kiểm quyền các tiền đề chịu tải. Hiệu lực hiện tại ghi là chưa xác nhận |
| Chỉ metadata | Kích hoạt theo thời gian và quan hệ, chỉ với dấu hiệu metadata thực sự mang. Giả thuyết về nhịp và người nhận mới | Phần lớn dự đoán nội dung không kiểm được. Hỏi người dùng thành phép kiểm chính nếu kênh và chính sách cho phép, nên dấu sau tác động chiếm ưu thế. Đọc lại chỉ giúp nếu có quyền và phương thức đối soát có thẩm quyền. Thường dừng ở "cần hỏi" hoặc "chưa đủ căn cứ" |
| Chỉ phần người dùng tự gửi | Câu hỏi trung tính trên mảnh được gửi | Không truy xuất được. Mảnh được chọn theo mối lo của người dùng, tức thiên lệch chọn nằm ngoài hệ. Ghi riêng phần gửi chủ động và phần gửi sau khi hệ hỏi |

## 2. Đặc tính có thể đạt và khó đạt

| Đặc tính | Mức có thể đạt (suy luận) | Vì sao |
|---|---|---|
| **Căn cứ** | Truy nguyên được phép kiểm, mệnh đề và đường lập luận | Độ đúng còn phụ thuộc nghĩa và phạm vi đoạn, thẩm quyền của nguồn, tập giả thuyết đang xét và mô hình cân. Một luận cứ phân biệt đã xác minh chưa nói nó đủ trọng lượng trước phản chứng. "Đối ứng mạnh nhất" chỉ trong tập đang xét |
| **Độc lập giữa các lần đánh giá** | Chặn được đường đọc trực tiếp kết luận cũ, nếu ranh giới được thi hành | Hồ sơ vụ không chứa giả thuyết. Lần cân mới không đọc kết luận cũ. Đường còn hở: *chọn câu hỏi* (K1-tập căn cứ) và tái dùng danh sách giả thuyết, thứ tự, lý do tìm. Nhật ký chỉ là điều kiện truy vết; đánh giá thiên lệch vẫn cần so chính sách tìm dưới cùng điều kiện |
| **Cập nhật và thu hồi** | Vô hiệu được dẫn xuất có phụ thuộc đã biết, khi hệ nhận được thay đổi | Giới hạn này áp cho cả chỉ mục, nhật ký, quan hệ suy ra và kết quả đã công bố. Phép kiểm cũ chỉ đánh dấu được là cũ; làm lại tốn công |
| **Phát hiện dạng mới** | Trung bình đến yếu | Kích hoạt và sinh mở cho ca mới một đường được xét. Giả thuyết dư chỉ biểu đạt việc thiếu lời giải; nó không tăng độ phủ nếu ca không kích hoạt hoặc phép tìm không tới được căn cứ (T5) |
| **Giải thích** | Truy được từ nhật ký, không từ lời mô hình tự kể | Tách giải thích để kiểm toán khỏi lý do được phép hiển thị cho người dùng |
| **Độ trễ và chi phí** | Thay đổi lớn theo ca | Rẻ khi không kích hoạt. Ở ca nóng, chi phí và độ trễ theo mô hình ở cuối mục 1.2. Chưa có bảo đảm đúng hạn khi các vòng phải chờ nhau |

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
| A1 | Phần lớn sức phân biệt giữa lừa đảo và đối ứng lành tính nằm ở **quan sát cụ thể hỏi được trung tính**: mã nghĩa vụ, kênh, đích, ai nói gì, lúc nào. Câu hỏi trung tính được phép trả cách đọc chung nhiều biến trong cùng phạm vi | Nếu sức phân biệt nằm chủ yếu ở cảm nhận tổng thể (giọng, nhịp, phong cách), câu hỏi trung tính không mang được nó. Hệ phải cân bằng cách đọc có điều kiện, và rủi ro K1-diễn giải quay lại đúng chỗ cũ |
| A2 | Bộ đọc trung tính trả lời các câu hỏi L1–L3 đủ đúng, kể cả trên tiếng Việt chat | Mọi luận cứ yếu theo bộ đọc. Tệ hơn: bộ đọc trả sai nhưng trích dẫn đúng có thể sinh *cảnh báo sai*, không chỉ "chưa đủ căn cứ" |
| A3 | Có thể sinh một đối ứng lành tính cụ thể, kiểm được, cho phần lớn tình huống trông rủi ro; biết độ phủ và điều kiện bác bỏ của đối ứng được sinh | Báo nhầm ở ca lành khó (T4) |
| A4 | Tồn tại phép kiểm phân biệt; hệ sinh được nó, nhận ra giá trị của nó, và có ngân sách làm nó trước hạn, trong quyền hiện có | Vòng điều tra quay vòng rồi dừng ở "chưa đủ căn cứ". Giá trị chỉ còn ở giải thích |
| A5 | Tầng kích hoạt không giả thuyết bắt được phần lớn ca trước hạn | Trần độ phủ thấp. Mọi cải tiến phía sau không bù được |
| A6 | Cách đọc có điều kiện, khi buộc phải dùng, cho độ khớp **so sánh được** giữa các giả thuyết, theo một mô hình chung về cách quan sát. Đối xứng của mẫu chỉ là đối xứng bề ngoài | Phần ý định và hàm ý không cân được, chỉ dùng để chọn câu hỏi |
| A7 | **Ghép căn cứ hợp lệ** (Engineer thêm): kết quả, kể cả rỗng, có nghĩa chung kiểm được giữa các giả thuyết; bộ cân có mô hình cho tập tìm và phụ thuộc, hoặc giới hạn mệnh đề khi thiếu mô hình đó | Hồ sơ từng mục có thể đúng mà kết luận chung lệch |
| A8 | **Hoàn thành đúng hạn dưới tải và thay đổi** (Engineer thêm): phép kiểm có thể dồn, ngắt hoặc chờ ngoài mà vẫn trả trạng thái đã kiểm; chi phí nhiều vòng và tỷ lệ làm lại trong giới hạn cho ca thực tế | Cần một đường đọc rộng hoặc đánh giá từng phần sớm hơn |
| A9 | **Tính hợp lệ xuyên ranh giới** (Engineer thêm): biết mốc quyền và phiên bản cần dùng; có cơ chế từ chối kết quả đến muộn; biết giới hạn của xác nhận ngoài nền tảng | Bảo đảm "đã cập nhật hay thu hồi" chỉ đúng ở nơi đã kiểm được |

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
- *Được:* giảm một đường ảnh hưởng (K1-diễn giải trong phép cân). Thiên lệch vẫn có thể đi qua lời hỏi, phạm vi đọc và tập chọn.
- *Mất:* phần hiểu L4–L5 không vào cân được.

Phép so D với D′ trên cùng ca chính là phép đo giá trị của suy luận có điều kiện (mục 6, U1).

## 4. Phản biện khái niệm

1. **P1–P5 và trục U gộp hai việc khác nhau** (tự phản biện; người viết là tác giả). Đó là *phạm vi suy luận chung* (một lượt, một cửa sổ, cả hội thoại, xuyên hội thoại) và *dạng ranh giới trả ra* (một phán quyết, tập phương án, câu trả lời cho câu hỏi trung tính, cách đọc theo từng giả thuyết, luận cứ). Cả hai lại tách khỏi *nơi cân*. P4 là "phạm vi lớn + ranh giới là phán quyết". P3 là "phạm vi nhỏ + ranh giới là ô". Nhưng còn những tổ hợp mà P1–P5 không gọi tên: phạm vi lớn + ranh giới là câu trả lời trung tính (bộ đọc trong thiết kế này); phạm vi lớn + ranh giới là cách đọc theo từng giả thuyết.
   - **Đề xuất:** thay trục U bằng ba trục: phạm vi suy luận chung, dạng ranh giới, nơi cân. Giữ P1–P5 làm tên gọi cho các tổ hợp thường gặp.
2. **L4 không nên là một "mức hiểu".** Trong thiết kế này, ý định *chính là* giả thuyết. Đặt L4 cạnh L1–L3 làm nó trông như một thứ đọc được.
   - **Đề xuất (sửa theo phiếu):** ý đồ lừa đảo chuyển sang không gian giả thuyết, nơi nó có thể bị bác bỏ. Nhưng giữ khả năng đọc *kế hoạch hành động* và chuỗi bước được nêu hay suy ra cục bộ, vì cùng một kế hoạch chuyển tiền có thể phục vụ ý đồ khác nhau; gộp cả hai vào giả thuyết cuối thì mất một kết quả kiểm có thể dùng chung. L5 tách làm hai: điều người nghe có thể hiểu, và điều người nói định ngụ ý. Cả hai cần ngữ cảnh, điều người nghe đã biết và một giả định ngữ dụng; giả định hợp tác chỉ là một chế độ đọc. Vì vậy "điều người nghe có thể hiểu" là cách đọc có điều kiện, chưa phải quan sát hay dấu hiệu thao túng độc lập.
3. **K1-tập căn cứ và K4 phải thiết kế cùng nhau.** Chính sách chọn phép kiểm (K4) chỉ hợp lệ khi bộ cân tính đến lịch sử và cơ chế chọn (K1-tập căn cứ).
   - **Đề xuất (đổi theo phiếu của Engineer; mình đồng ý, bỏ đề xuất gộp):** để chung trong thiết kế giao diện giữa chính sách điều tra và bộ cân, nhưng giữ hai tiêu chí riêng để kiểm. K4 hỏi phép nào có ích trước hạn; K1-tập căn cứ hỏi việc dùng tập nhận được có gây thiên lệch không. Một bộ chọn có giá trị kỳ vọng tốt vẫn có thể đưa dữ liệu chọn lệch cho bộ cân; một bộ cân xử lý đúng tập được chọn vẫn có thể hết hạn trước khi lấy đủ căn cứ. Giữ K1-diễn giải và K1-tiền đề riêng.
4. **K8 và trục G chồng nhau ở độ đủ của không gian giả thuyết.**
   - **Đề xuất (thu hẹp theo phiếu):** gộp *phần độ phủ giả thuyết* của K8 (sinh, đối ứng, phần dư) với G. Giữ phần K8 còn lại để phân biệt nhập nhằng, thiếu tri thức, ngoài miền và chưa quan sát được, vì chúng đòi tác vụ và phản ứng khác nhau kể cả khi tập giả thuyết đủ.
5. **Trục §2 cascade/blackboard chưa đủ để mô tả bộ chọn việc ở đây.** Bộ chọn việc là một chương trình nghị sự theo VOI, kích hoạt bởi *dự đoán chưa kiểm* chứ không bởi mọi thay đổi trên bảng. Đây là một chính sách kích hoạt cụ thể đặt trên bộ điều phối, có thể so với các chính sách kích hoạt từ sự kiện trên cùng nền dataflow. Điều kiện tương thích "cách chọn việc × trạng thái" ở §2 nên ghi thêm phương án này.
6. **C2 có một dạng cổng kiểm được mà §2 chưa có:** cổng không chứng minh tính độc lập của năng lực, mà kiểm dữ liệu được phép đi vào lần gọi (mục 1.1). Cái giá là A1. Đây là phương án thu hẹp đường rò, không đóng hết: thiên lệch vẫn đi qua lời hỏi, phạm vi đọc và tập chọn. Nên thêm dạng cổng này vào bảng ghép như một phương án C2 riêng, không phải cơ chế bắt buộc (D20).

## 5. K7: thiết kế này xử lý thế nào, và đặt lại ra sao

**Mình đồng ý với người dùng, và rút lại cách đặt cũ của mình.** Câu "nếu lược đồ mất nhiều lợi ích thì hệ phải dựa vào P4" ở bản hiểu và suy luận là lưỡng phân sai. Nó gộp *biểu diễn được lưu* với *nơi tính toán diễn ra*.
- Một hệ có thể suy luận chung trên cả hội thoại mà vẫn trả ra cấu trúc giàu, kiểm được. Ví dụ: tập cách đọc theo từng giả thuyết, hoặc câu trả lời trung tính kèm trích dẫn.
- Ngược lại, một lược đồ nhỏ vẫn có thể được lấp bởi một bước đọc chung rất rộng.

**Thiết kế này xử lý K7 bằng bốn cách cùng lúc (đề xuất):**
- **Suy luận chung cục bộ theo câu hỏi.** Mỗi câu hỏi trung tính cho phép bộ đọc xét chung các mức trong một cửa sổ nó cần ("trong lượt 5–9…"). Phạm vi được khai báo, nên ghi được phụ thuộc và làm mới được.
- **Nhiều vòng.** Kết quả đã qua cổng ở vòng trước trở thành ngữ cảnh *quan sát* cho câu hỏi vòng sau. Như vậy phụ thuộc giữa các mức được giải dần mà không cần một lần đọc toàn cục.
- **Ranh giới giàu hơn.** Với ý định và hàm ý, ranh giới là "cách đọc theo từng giả thuyết" trên cùng đối tượng và điều kiện, không phải một phán quyết. Bộ cân chỉ so chúng khi có một mô hình chung về cách quan sát (K7c); nếu không, chúng chỉ dùng để chọn phép kiểm.
- **Phối hợp nhiều cơ chế.** Giải mã tất định, bộ đọc trung tính, tri thức quy trình, truy xuất và bộ cân luận cứ, mỗi cơ chế làm phần nó có bảo đảm.

**Đề xuất đặt lại K7 thành ba câu:**
- **K7a, phạm vi.** Với mỗi tác vụ hiểu, phụ thuộc giữa các mức cần được giải chung trong phạm vi nào (một lượt, một cửa sổ, cả hội thoại, xuyên hội thoại)? Có giải dần qua nhiều vòng được không, khi mỗi vòng chỉ nhận thêm quan sát đã qua cổng?
- **K7b, ranh giới.** Suy luận chung trả ra dạng gì: phán quyết, tập phương án, câu trả lời trung tính có trích dẫn, cách đọc theo từng giả thuyết, hay luận cứ? Dạng nào giữ được sức phân biệt cần cho cảnh báo, và vẫn cho kiểm K1 và làm mới theo phụ thuộc?
- **K7c, so sánh được.** Khi buộc phải đọc có điều kiện, độ khớp có so sánh được giữa các giả thuyết không, hay thiên về giả thuyết đang có trong ngữ cảnh?

**Làm rõ theo phiếu (đồng ý).** Ba câu là các chiều có phụ thuộc, không độc lập. K7a nêu cả biến nào liên hệ và khi nào đáng mở rộng, không chỉ độ dài vùng đọc. K7b đòi kết quả giữ tổ hợp còn tương thích, phụ thuộc, phạm vi và độ phủ, cả khi bề ngoài chỉ là một ô. K7c là điều kiện của một ranh giới và phép cân, không phải một trường điểm tự đủ: hai giả thuyết phải được cân trên cùng đối tượng, điều kiện quan sát, ý nghĩa điểm và quy tắc xử lý cách đọc cạnh tranh.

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
- *Kiểm soát khi so (theo phiếu):* so "bộ đọc trung tính + bộ cân viết tay" với "phán xét trực tiếp" gộp cả ranh giới, phạm vi và bộ cân. Muốn tìm phần mất do ranh giới, giữ quan sát, ứng viên, quyền và ngân sách như nhau và nói rõ phần nào đổi.
- *Đổi thiết kế thế nào:* nếu phần lớn phân biệt hỏi được trung tính, chọn D′ (giảm một đường ảnh hưởng). Nếu không, cần D với K7c, hoặc một ứng viên đọc chung khác.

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
  - *Hiểu biết thu được:* có hay không và độ lớn của độ lệch theo ngữ cảnh, trên một mô hình. Đây là dấu hiệu cần giải thích, không tự chứng minh đã dùng sai tiền đề.
  - *Kiểm soát:* tách tác động của thứ tự và của cách đặt câu, dùng cùng thang kiểm.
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
- 2026-12-07: áp phiếu phản biện của Engineer (`/home/g3m/OpenBot/Shared/round5/review/hypothesis-led-investigation-review-f793e17.md`): hợp đồng đầu vào cho câu hỏi trung tính và phạm vi cách ly; tách ba luồng của vòng điều tra; dự đoán viết về xác nhận độc lập đúng phạm vi; tách bốn loại "chưa thấy"; chặn kết quả về muộn; mô hình chi phí và độ trễ; tiêu chí dừng sửa và ghi là phương án ứng viên (D20); thu hẹp mức đặc tính; thêm A7–A9; đổi đề xuất gộp K1-tập căn cứ với K4 thành chung giao diện, hai tiêu chí; thu hẹp gộp K8 với G; giữ đọc kế hoạch hành động cục bộ; làm rõ K7. Không có mục nào không đồng ý.
