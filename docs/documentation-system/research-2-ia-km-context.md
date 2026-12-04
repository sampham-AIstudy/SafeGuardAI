# Căn cứ thiết kế nền tảng tri thức Safeguard

**Câu hỏi nghiên cứu · 04/12/2026.** Làm sao để người và agent xuất phát từ một câu hỏi tự nhiên, hình thành hiểu biết qua nhiều nguồn và kiểm tra được căn cứ của kết luận?

**Kết luận.** Nền tảng tri thức cần lưu được cả kết luận tổng hợp lẫn từng căn cứ có thể kiểm tra. Với Markdown trong Git, tìm toàn văn theo mục, bản đồ chủ đề biên tập và liên kết có nghĩa là mốc so sánh ban đầu. Embeddings, GraphRAG và tóm tắt tự động cần chứng minh lợi ích trên câu hỏi của nhóm. Đây là căn cứ cho Research Lead, kế thừa [báo cáo thứ nhất](research-1-pstack-and-methods.md) và phản hồi về đề xuất bản 2 (nằm ngoài repo, đã được thay bằng [README.md](README.md)).

**Cách đọc mức chứng cứ.** “Đã xác minh” nghĩa là đã đọc nguồn gốc mô tả cơ chế hoặc kết quả của chính tác giả. “Suy luận” là cách áp dụng vào Safeguard. Mức tin cậy ở phần 4 phản ánh căn cứ cho yêu cầu thiết kế, hiệu quả thực tế vẫn cần đo.

## 1. Information Architecture

**Đã xác minh.** Rosenfeld, Morville và Arango xem tổ chức, gắn nhãn, điều hướng và tìm kiếm là bốn hệ phối hợp. Thứ tự thư mục chỉ giải quyết một phần của tổ chức. Yee và cộng sự dùng metadata nhiều mặt để người dùng kết hợp tìm từ khóa với duyệt bộ sưu tập theo các chiều khái niệm. Trong nghiên cứu trên 32 sinh viên lịch sử mỹ thuật, 90% thích giao diện nhiều mặt hơn giao diện đối chứng. Đây là kết quả về sở thích của nhóm người dùng cụ thể. [1–2]

| Hệ | Suy luận áp dụng | Dấu hiệu cần sửa |
|---|---|---|
| Tổ chức | Gom nội dung theo câu hỏi có chung phạm vi hoặc diễn biến nghiên cứu. Một chủ đề có thể dẫn tới cơ chế, giả thuyết, bài báo và thực nghiệm. | Muốn hiểu một vấn đề phải tự ghép hàng loạt bản ghi rời. |
| Gắn nhãn | Tiêu đề nói rõ mục giải đáp điều gì. Dùng thêm thuật ngữ tiếng Anh hoặc từ đồng nghĩa khi người đọc thực sự tra bằng từ đó. | Người mới phải biết mã hoặc từ nội bộ trước khi bắt đầu. |
| Điều hướng | Bản đồ chủ đề giải thích vì sao một hướng đọc phù hợp. Từ kết quả cũng có thể quay về câu hỏi hoặc sang phương pháp liên quan. | Các đường dẫn chỉ đưa về cha, con hoặc một danh sách tên. |
| Tìm kiếm | Truy vấn tiêu đề, đoạn văn và bí danh. Trả về tiêu đề mục, đoạn khớp và liên kết mở đúng vị trí. | Kết quả chỉ hiện tên tệp, hoặc ưu tiên bản cũ vì nó chứa đúng từ hơn. |

**Phân loại nhiều mặt (faceted classification).** Một mục có thể mang nhiều giá trị trên các chiều như chủ đề, loại nội dung và hiệu lực. Người dùng có thể tìm “đánh giá cảnh báo”, rồi thu hẹp theo “phương pháp đo” hoặc mở rộng sang “bằng chứng thực nghiệm”. Một số chiều có thể suy ra từ tiêu đề, liên kết và cấu trúc sẵn có. Chỉ giữ các chiều người đọc thực sự dùng để chọn kết quả. Trạng thái dự thảo hoặc đã thay thế có ý nghĩa với hiệu lực. Một danh sách thẻ đồng nghĩa dài ít giúp chọn hơn một nhãn rõ. Đây là suy luận từ Flamenco. [2]

**Mở dần chi tiết (progressive disclosure).** Nielsen phân biệt việc mở thêm theo nhu cầu với một quy trình bắt buộc đi qua từng bước. Với Safeguard, đoạn tóm tắt đầu mục có thể cho biết kết luận, điều kiện lớn và đích đọc tiếp. Kết quả tìm kiếm vẫn được phép mở thẳng bằng chứng hoặc chi tiết. Điều kiện làm đảo nghĩa kết luận cần xuất hiện cùng phần tóm tắt. Ví dụ, số đo trên dữ liệu mô phỏng cần giữ điều kiện đó ngay khi trích ra. [3]

## 2. Quản lý và tổng hợp tri thức

**Bản đồ chủ đề và structure note.** Milo dùng *Maps of Content* cho các ghi chú bậc cao giúp nhóm và phát triển ý tưởng. Fast mô tả lớp ghi chú nội dung, lớp ghi chú cấu trúc và lớp tổng quan. Đây là mô tả thực hành của tác giả. Với Safeguard, bản đồ biên tập có thể nêu câu hỏi trung tâm, giải thích quan hệ giữa các hướng và trỏ tới phần đang thiếu. Danh mục sinh tự động trả lời câu hỏi “kho có gì”. Bản đồ chủ đề trả lời “để hiểu vấn đề này, bắt đầu từ đâu và vì sao”. [4–5]

**Đơn vị tổng hợp.** Thomas và Harden phân biệt chủ đề mô tả bám sát nghiên cứu gốc với chủ đề phân tích tạo diễn giải, cơ chế hoặc giả thuyết mới. Suy luận áp dụng là mỗi tổng hợp có thể trả lời một câu hỏi bằng cách nêu phần đồng thuận, điểm khác biệt, lý do có thể giải thích khác biệt và hệ quả cho Safeguard. Trích dẫn đặt ở luận điểm cụ thể. Gắn nhãn phần suy ra và nêu điều gì sẽ làm nhóm đổi kết luận. Một tổng hợp như vậy có giá trị riêng, kể cả khi từng kết quả thành phần đã được lưu ở nơi khác. [6]

| Dạng tổng quan | Đã xác minh từ nguồn | Suy luận về khi dùng |
|---|---|---|
| Tổng quan tài liệu (literature review) | Grant và Booth phân biệt nhiều dạng tổng quan theo cách tìm, thẩm định, tổng hợp và phân tích nguồn. [7] | Dùng khi lập bản đồ các khái niệm và cơ chế. Ghi phạm vi, nguồn đã tìm, ngày chốt và điểm mù để người đọc đánh giá độ bao phủ. |
| Tổng quan có hệ thống (systematic review) | PRISMA 2020 hướng dẫn báo cáo câu hỏi, cách tìm và chọn nghiên cứu, thẩm định và tổng hợp. [8] | Dùng khi một nhận định phụ thuộc vào việc tìm đủ tài liệu theo tiêu chí rõ. Bảng kiểm báo cáo hỗ trợ minh bạch. Thiết kế tìm kiếm và thẩm định vẫn cần được kiểm tra. |
| Tổng quan cập nhật liên tục (living systematic review) | Cochrane định nghĩa đây là tổng quan có hệ thống được cập nhật khi có bằng chứng mới. Tài liệu ghi nhận nhiều bản cập nhật trễ hoặc thiếu do nguồn lực và chi phí sàng lọc. [9] | Chọn cho câu hỏi quan trọng còn thay đổi nhanh. Một tổng hợp nội bộ có thể ghi mốc rà soát và điều kiện cập nhật mà vẫn gọi đúng là tổng hợp nội bộ. |

**Wiki kỹ thuật hoặc khoa học lâu dài.** Gene Wiki mô tả việc khởi tạo bài theo thực thể và cho cộng đồng bổ sung. MediaWiki hỗ trợ theo dõi thay đổi, xem lý do sửa và điều hướng bằng mục lục phân loại. Điều có thể chuyển sang Markdown Git là trang chủ đề được cải thiện tại chỗ, lịch sử xem được, liên kết hai chiều có thể truy ra và điểm rà soát cho tổng hợp quan trọng. Chuẩn hóa theo thực thể ích lợi khi đối tượng ổn định. Những chủ đề mới cần lớn dần theo vấn đề mà nhóm đang phát hiện. Wiki là tiền lệ tổ chức và bảo trì, chưa chứng minh rằng cơ chế đó làm nội dung chính xác hơn trong mọi dự án. [10–11]

**Trích dẫn và chèn theo tham chiếu (transclusion).** MediaWiki có thể hiện một đoạn từ trang gốc ở nhiều trang, nên một lần sửa ảnh hưởng mọi nơi dùng. Cơ chế này hữu ích cho định nghĩa ổn định nếu bản hiển thị và bản agent đọc đều giải được tham chiếu. Với Markdown trong Git, một đoạn tổng hợp có luận điểm riêng và liên kết đến đúng nguồn dễ xem trực tiếp hơn. Nếu một kết quả cần được kiểm lại ở phiên bản cũ, chỉ rõ số bảng, mục, phiên bản hay commit. Chèn trực tiếp đoạn gốc phù hợp khi cần cùng một nội dung, còn trích dẫn phù hợp khi tạo diễn giải mới hoặc dùng bằng chứng trong phạm vi khác. [6, 12–13]

## 3. Context Engineering cho agent

**Đã xác minh.** Anthropic mô tả cách đưa một ít hướng dẫn vào ban đầu và nạp thông tin đúng lúc (just-in-time), qua tìm kiếm hoặc liên kết. Agent Skills nạp mô tả, chỉ dẫn và tài nguyên ở các thời điểm khác nhau. `AGENTS.md` có thể dẫn agent tới chỉ dẫn và phạm vi công việc có hiệu lực. `llms.txt` cung cấp một mẫu mục lục ngắn cho website có tài liệu cần khám phá. **Suy luận.** Có thể dùng kiểu mục lục đó trong kho nội bộ và kiểm tra hành vi nạp của agent trên công cụ thực tế. [14–15] [Báo cáo thứ nhất](research-1-pstack-and-methods.md#đối-chiếu-phương-pháp)

| Cơ chế | Cách hoạt động và căn cứ | Đánh đổi với vài chục đến vài trăm tài liệu |
|---|---|---|
| Tìm toàn văn và tìm từ khóa có xếp hạng | `git grep` tìm mẫu trong cây Git. BM25 xếp hạng theo sự khớp từ có trọng số. BEIR cho thấy BM25 là mốc so sánh vững trên nhiều bộ dữ liệu. [16–17] | Dễ chạy cục bộ, dễ kiểm tra kết quả và giỏi tìm thuật ngữ. Có thể bỏ sót câu hỏi diễn đạt khác, viết không dấu hoặc trộn Việt–Anh. Thử tiêu đề giàu thông tin, bí danh và chuẩn hóa truy vấn trước. |
| Chỉ mục sinh tự động | Đọc tiêu đề, đường dẫn, mục, đoạn mở đầu, liên kết và trường có sẵn. Tạo danh mục hoặc chỉ mục đảo từ Git. Đây là suy luận kỹ thuật từ nội dung Markdown có liên kết theo mục và tìm kiếm theo phiên bản. [13, 16] | Tạo nhiều lối vào mà không sửa song song nhiều bản sao. Cần chỉ rõ phiên bản đã lập chỉ mục và xử lý tài liệu đổi tên, xoá hoặc mất neo. Danh mục tự sinh cung cấp độ phủ, bản đồ biên tập giải thích ý nghĩa. |
| Tìm ngữ nghĩa và tìm lai | Embeddings biểu diễn truy vấn và đoạn văn thành vector để so độ tương tự. DPR là một ví dụ. Anthropic thử kết hợp embeddings, BM25 và thêm ngữ cảnh vào đoạn. [18–19] | Có thể tìm diễn đạt gần nghĩa. Cần kiểm tra tiếng Việt, chọn đơn vị cắt đoạn, lưu chỉ mục đúng phiên bản và giữ đường về văn bản gốc. Tìm lai giữ được dấu hiệu từ khóa hiếm và thêm ứng viên gần nghĩa. Chọn mô hình xử lý cục bộ nếu dữ liệu cần giữ nội bộ. |
| Đồ thị liên kết và knowledge graph | Markdown đã tạo đồ thị qua liên kết. Quan hệ có kiểu phân biệt những đường đi khác nghĩa, chẳng hạn liên kết “đo bằng” và “phản bác”. GraphRAG của Microsoft trích thực thể và quan hệ, nhóm cộng đồng rồi tóm tắt theo nhóm. [13, 20] | Duyệt liên kết và tạo backlinks từ tệp hiện có ít công. Đồ thị tri thức do người biên tập kiểm soát tốt quan hệ, nhưng tốn công duy trì. GraphRAG thêm chi phí trích xuất, làm mới và kiểm tra cạnh sai. Bài gốc thử câu hỏi tổng hợp trên hai kho khoảng 1 triệu và 1,7 triệu token, nên lợi ích ở kho này chưa rõ. |
| Tóm tắt nhiều tầng và RAPTOR | RAPTOR nhúng, gom cụm và tóm tắt các đoạn đệ quy. Truy xuất có thể xét các nút nhiều tầng cùng lúc. Tác giả thử trên ba bộ câu hỏi–trả lời, gồm QASPER. [21] | Tóm tắt biên tập có thể dùng ngay để đọc theo mức. Tự sinh giúp nhóm các đoạn ở xa nhau, nhưng cần giữ đường về các đoạn gốc và làm mới tóm tắt cấp trên khi bằng chứng đổi. Kết quả điểm hỏi–đáp chưa đo được việc giữ phản chứng hay hiệu lực trong Git. |

**Giới hạn của ngữ cảnh dài.** Liu và cộng sự thay đổi vị trí bằng chứng trong tác vụ hỏi–đáp nhiều tài liệu và truy xuất khóa–giá trị. Các mô hình được thử thường dùng bằng chứng ở đầu hoặc cuối tốt hơn ở giữa. Báo cáo của Chroma thử 18 mô hình: hiệu năng giảm khi đầu vào dài hơn, và ảnh hưởng của thông tin gây nhiễu tăng theo độ dài đầu vào. Trong một thiết kế khác, Li và cộng sự thấy đọc ngữ cảnh dài cho điểm trung bình cao hơn phương án RAG của họ khi đủ tài nguyên, trong khi RAG tiết kiệm hơn. Suy luận cho Safeguard là ưu tiên đọc đúng phần và mở rộng khi thiếu chứng cứ hoặc khi cần tổng hợp rộng. Giới hạn token hoặc số tệp chỉ có ý nghĩa sau khi đo. [22–24]

**Suy luận về kết quả truy xuất.** Giữ tiêu đề cha, đường dẫn và phiên bản nguồn khi trả về đoạn trích, để câu độc lập vẫn còn đối tượng và điều kiện áp dụng. Với tiếng Việt, chuẩn hóa Unicode xử lý khác biệt về cách mã hóa cùng một chữ. Tìm không dấu là lựa chọn riêng và có thể sinh kết quả trùng sai, nên cần đối chiếu lại bản gốc khi trích. [13, 19, 26]

**Ví dụ minh họa.** Với câu hỏi “Điểm chắc chắn có tương ứng với tần suất cảnh báo sai không?”, agent có thể tìm bằng các cụm “hiệu chỉnh độ tin cậy”, “calibration” và “cảnh báo sai”. Mục tìm thấy nên dẫn đến tổng hợp về cách hiểu điểm, rồi đến thước đo và lượt thực nghiệm cùng giới hạn. Nếu một kết quả dùng nhóm mẫu khác, agent đọc thêm hai phương pháp trước khi so. Ví dụ mô tả đường truy xuất, chưa khẳng định có kết quả thực nghiệm.

## 4. Yêu cầu thiết kế và căn cứ

| Yêu cầu đề xuất | Dấu hiệu đáp ứng | Căn cứ và mức tin cậy |
|---|---|---|
| **Có đơn vị nguyên tử và đơn vị tổng hợp.** Đơn vị nguyên tử là đoạn nhỏ nhất vẫn hiểu, trích và kiểm được, như định nghĩa, kết quả, giả thuyết hoặc quyết định. Tổng hợp trả lời một câu hỏi bằng nhiều căn cứ. | Một kết quả vẫn mang phương pháp và phạm vi cần thiết. Tổng hợp chỉ ra nhất quán, mâu thuẫn và hệ quả. Mỗi đơn vị có thể là một mục hoặc cả tệp. | **Cao** về nhu cầu giữ riêng căn cứ và diễn giải mới. [4–7] |
| **Biểu diễn quan hệ bằng liên kết có nghĩa.** Ưu tiên các quan hệ giải thích, phụ thuộc, dùng phương pháp, dẫn xuất, ủng hộ, phản bác và thay thế. | Người đọc phân biệt hai kết quả trái nhau do phép đo với phản chứng thật sự. Quan hệ có chiều rõ, chẳng hạn kết quả ủng hộ giả thuyết. Có thể suy ra liên kết ngược từ liên kết gốc. | **Cao** về giá trị truy căn cứ. **Trung bình** về bộ quan hệ ban đầu, cần đối chiếu trên nội dung thật. [6, 13, 20, 25] |
| **Có nhiều tầng và nhiều điểm vào.** Tổng thể → vấn đề → cơ chế → phương pháp → bằng chứng → chi tiết kỹ thuật là một đường đọc có thể đi tắt hoặc đi ngược. | Mỗi điểm vào có tóm tắt đủ điều kiện hiểu và liên kết tiếp. Kết quả tìm kiếm có thể mở thẳng một mục hoặc hiện vật. | **Cao** về lợi ích của lối vào và phân tầng có chủ đích. **Trung bình** về mức chi tiết hợp với người và agent của nhóm. [1–3, 14–15] |
| **Tìm được khi chưa biết tên, mã hay vị trí.** Mức tối thiểu gồm tìm toàn văn, tiêu đề/bí danh có nghĩa, bản đồ chủ đề và kết quả kèm vị trí mở đúng mục. Chỉ mục sinh khi việc gom kết quả hoặc lọc lặp lại. | Truy vấn tự nhiên, từ gần nghĩa, Việt–Anh và không dấu tìm được mục phù hợp hoặc cho dấu hiệu để mở rộng. Kết quả cho biết nguồn và phiên bản. | **Cao** về nhu cầu do người dùng nêu. **Trung bình** về mức đủ của cấu hình ban đầu. [2, 14, 16–19] |
| **Giữ metadata phục vụ quyết định cụ thể.** Tiêu đề và phạm vi giúp chọn đoạn, loại nội dung và hiệu lực giúp lọc, bí danh giúp tìm, nguồn và phiên bản giúp kiểm. Ngày rà soát có ích khi tri thức có thể lỗi thời. | Ưu tiên thông tin vốn đã có trong tiêu đề, nội dung hoặc Git. Dùng ID ổn định khi có tham chiếu lâu dài qua đổi tên. Ngày sửa và ngày rà soát có ý nghĩa khác nhau. | **Cao** về các công dụng. **Trung bình** về trường nên chuẩn hóa, cần thử với các truy vấn cụ thể. [2, 9, 13, 15–16] |
| **Giảm thao tác duy trì và mở rộng theo lỗi đo được.** Tránh ép mọi đơn vị thành một tệp, sinh mã cho mọi đoạn, ghi cùng một thay đổi qua nhiều sổ, đặt ngưỡng số dòng hoặc bắt đọc theo luồng cố định. | Khi bằng chứng mới đổi kết luận, người viết sửa tổng hợp có giải thích, còn mục lục và backlinks cập nhật từ nguồn. Chỉ thử tìm lai khi thường bỏ sót diễn đạt khác. Chỉ thử tóm tắt tự động hoặc GraphRAG khi khó tổng hợp nhiều chủ đề. | **Trung bình** về cách duy trì ban đầu. **Thấp** về ngưỡng nâng cấp và lợi ích của từng công cụ trước khi đo. [3, 6, 9, 17, 19–24] |

## Chưa kiểm chứng

- Chưa đo trên kho Safeguard bài toán tìm không có mã, độ bao phủ đồng nghĩa Việt–Anh, khả năng giữ lại phản chứng hoặc độ trễ khi cập nhật. So cùng một ảnh chụp Git qua tìm toàn văn, thêm bản đồ và bí danh, rồi thử tìm lai nếu cần. Dùng câu hỏi không tiết lộ tên mục, chấm riêng độ bao phủ bằng chứng, tỷ lệ dẫn đúng, khả năng nhận ra thiếu căn cứ, lượng ngữ cảnh đọc và công cập nhật. Có thể thêm bài thử đưa một kết quả mới trái với hiểu biết cũ.
- Chưa kiểm tra cách các agent trong kênh nạp chỉ dẫn hay giải liên kết tới đúng mục. Thử cả bản thường và bản đã thay thế, phần có dấu và không dấu, cùng hai phiên bản của một luận điểm có điều kiện khác nhau.
- Tài liệu công khai chưa cho ngưỡng quy mô tại đó GraphRAG hay RAPTOR đáng dùng cho kho Markdown của nhóm. `docs/state.md` chưa có khi kiểm tra. Phạm vi nghiên cứu theo yêu cầu trực tiếp. Repo ở nhánh `g3m` được đọc trạng thái, dữ liệu dự án được giữ cục bộ.

## Nguồn

Các nguồn dưới đây đã được mở ngày 04/12/2026. Với [1], bản đọc là trích bản xem trước chương 1 và mục lục. Trang nhà xuất bản chặn mở toàn văn trong trình duyệt. Hướng dẫn ArchWiki xuất hiện trong trích đoạn tìm kiếm nhưng không đọc được trang trong lần tra cứu, nên phân tích wiki dùng Gene Wiki và tài liệu MediaWiki đã mở.

1. Rosenfeld, Morville và Arango. O’Reilly, 2015. [Information Architecture, ấn bản 4, bản xem trước](https://api.pageplace.de/preview/DT0400.9781491913550_A25782247/preview-9781491913550_A25782247.pdf)
2. Yee, Swearingen, Li và Hearst. ACM CHI, 2003. [Faceted Metadata for Image Search and Browsing](https://people.ischool.berkeley.edu/~hearst/papers/flamenco.pdf)
3. Jakob Nielsen. Nielsen Norman Group, 03/12/2006. [Progressive Disclosure](https://www.nngroup.com/articles/progressive-disclosure/)
4. Nick Milo. Linking Your Thinking, 27/12/2024. [Navigating the consequences of the words we use in knowledge management](https://nickmilo.substack.com/p/navigating-the-consequences-of-the)
5. Sascha Fast. Zettelkasten Method, 27/03/2018. [A Tale of Complexity](https://zettelkasten.de/posts/three-layers-structure-zettelkasten/)
6. Thomas và Harden. BMC Medical Research Methodology, 2008. [Methods for the thematic synthesis](https://link.springer.com/article/10.1186/1471-2288-8-45)
7. Grant và Booth. Health Information & Libraries Journal, 2009. [A typology of reviews](https://fenix.iseg.ulisboa.pt/downloadFile/844558074130594/Grant_Booth_2009.pdf#page=4)
8. Page và cộng sự. BMJ, 2021, qua [PRISMA 2020 statement và bảng kiểm](https://www.prisma-statement.org/prisma-2020-statement)
9. Hodder và cộng sự. Cochrane Handbook 6.5.1, 2026. [Living systematic reviews](https://www.cochrane.org/authors/handbooks-and-manuals/handbook/current/chapter-21)
10. Huss và cộng sự. PLOS Biology, 08/07/2008. [A Gene Wiki for Community Annotation of Gene Function](https://journals.plos.org/plosbiology/article?id=10.1371/journal.pbio.0060175)
11. MediaWiki, tài liệu cập nhật theo wiki. [Tracking changes](https://www.mediawiki.org/wiki/Help:Tracking_changes), [Categories](https://www.mediawiki.org/wiki/Help:Categories)
12. MediaWiki, tài liệu cập nhật theo wiki. [Transclusion](https://www.mediawiki.org/wiki/Transclusion/en)
13. GitHub Docs, không hiện ngày công bố. [Basic writing and formatting syntax](https://docs.github.com/en/get-started/writing-on-github/getting-started-with-writing-and-formatting-on-github/basic-writing-and-formatting-syntax)
14. Nhóm Applied AI, Anthropic, 29/09/2025. [Effective context engineering for AI agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents)
15. Dự án Agent Skills, không hiện ngày. [Agent Skills Specification](https://agentskills.io/specification)
16. Dự án Git, tài liệu theo phiên bản. [git-grep](https://git-scm.com/docs/git-grep)
17. Thakur và cộng sự. NeurIPS Datasets and Benchmarks, 2021. [BEIR](https://arxiv.org/abs/2104.08663)
18. Karpukhin và cộng sự. EMNLP, 2020. [Dense Passage Retrieval for Open-Domain Question Answering](https://aclanthology.org/2020.emnlp-main.550/)
19. Anthropic, 19/09/2024. [Introducing Contextual Retrieval](https://www.anthropic.com/research/contextual-retrieval)
20. Edge và cộng sự. Microsoft Research, arXiv v2, 19/02/2025. [From Local to Global](https://arxiv.org/html/2404.16130)
21. Sarthi và cộng sự. ICLR, 2024. [RAPTOR](https://arxiv.org/html/2401.18059)
22. Liu và cộng sự. Transactions of the Association for Computational Linguistics, 2024. [Lost in the Middle](https://aclanthology.org/2024.tacl-1.9/)
23. Hong và cộng sự. Chroma, báo cáo kỹ thuật, 14/07/2025. [Context Rot](https://www.trychroma.com/research/context-rot)
24. Li và cộng sự. EMNLP Industry Track, 2024. [Retrieval Augmented Generation or Long-Context LLMs?](https://aclanthology.org/2024.emnlp-industry.66/)
25. W3C Provenance Working Group, 30/04/2013. [PROV Model Primer](https://www.w3.org/TR/prov-primer/)
26. Unicode Consortium, tài liệu theo phiên bản. [Unicode Normalization Forms](https://www.unicode.org/reports/tr15/)
