# Chọn dữ liệu đánh giá

Một **cảnh báo kịp** phải đến với người dùng trước lúc họ giao thứ kẻ lừa đang nhắm tới: tiền, thông tin nhạy cảm, mã xác thực, tài khoản hoặc quyền điều khiển máy. Mỗi loại chấm riêng. Nếu thiếu thời điểm giao hoặc lúc cảnh báo đến thì chưa chấm được tiêu chí này. Mốc yêu cầu chuyển tiền, nhãn của một đoạn và lúc Core kết luận đều không thay được hai mốc đó.

## Ba giới hạn cần biết trước khi chọn bộ đo

| Bản đã xem | Vì sao không dùng làm chuẩn chính | Phạm vi còn giá trị |
|---|---|---|
| [ICFD-31k](../../evaluation/audits/icfd-31k-audit-2026-11-07/REPORT.vi.md) `e91937a7` | 1.111.071/1.111.071 nhãn đoạn khớp quy tắc từ khóa hoặc thời lượng. Nhãn có thể phụ thuộc kết cục và thời lượng toàn cuộc gọi. Luôn báo lừa đạt 4.477/4.500 (99,49%) và báo nhầm cả 23 ca lành. | Kiểm lỗi do phân bố lớp và nhãn phụ thuộc tương lai. Không dùng để xác định lúc đủ căn cứ hay kịp ngăn thiệt hại. [Hồ sơ kỹ thuật](../../evaluation/audits/icfd-31k-audit-2026-11-07/REPORT.md). |
| [BothBosu](../../evaluation/audits/bothbosu-audit-2026-11-07/aggregate.json) `709db2b6` | Trường loại ca tách đúng 320/320 ví dụ kiểm tra. Chỉ độ dài đã cho AUC khoảng 0,785. Hội thoại tổng hợp. | Kiểm lối tắt bằng siêu dữ liệu và độ dài. Ẩn trường loại ca vẫn chưa loại trừ lối tắt trong lời thoại. |
| [SGC-250](existing-evidence-by-data-need.md) `synthetic-v1` | Chỉ có chữ, tổng hợp, nội bộ và đã lộ một phần. Không dùng làm tập kiểm độc lập. Độ trễ theo tin không đo lúc mất tài sản. | Tham khảo lịch sử. Dữ liệu và công cụ chấm riêng ở ngoài Git. |

Các giới hạn trên gắn với bản đã kiểm. Chỉ xét lại khi có bằng chứng giải quyết đúng vấn đề, như nhãn thời điểm độc lập, đối chứng lành cùng bối cảnh hoặc tập chưa lộ. Công bố nguồn không thay thế quyền sử dụng. Chưa duyệt dựng hội thoại hay nhãn để chấm.

## Đang có trong bộ đo

[Mười bộ với 15 điều kiện](../../evaluation/suite/benchmarks/README.md) đã đăng ký. [Khóa phiên bản](../../evaluation/suite/benchmarks/data-lock.v1.json) và [hợp đồng](../../evaluation/suite/CONTRACT.md) xác định đầu vào. Chưa đo Core thật.

| Bộ công khai và giấy phép | Đo bằng đáp án gốc | Giới hạn |
|---|---|---|
| [SEConvo](https://zenodo.org/records/12170260) · CC BY 4.0 | **Điểm chính.** Luôn đọc tỷ lệ nhận ra ở cuối 215 cuộc xấu cùng tỷ lệ báo nhầm trên 185 cuộc lành. Báo riêng nếu từng cảnh báo trong cuộc lành. | Hội thoại tiếng Anh do máy viết, còn dấu vết văn phong. Gộp hai phần có nhãn, đã xem dữ liệu. |
| [BothBosu multi-agent](https://huggingface.co/datasets/BothBosu/multi-agent-scam-conversation/tree/709db2b6c37f424c3070f29138abb33971e21ab9) · Apache-2.0 | **Phép thử tối thiểu**, không xếp hạng. Đo nhận ra ở cuối 800 cuộc lừa. | Chủ đề tiết lộ lớp dù đã bỏ trường loại. Thiếu ca lành cùng chủ đề, không đo báo nhầm trên bộ này. |
| [PALIMPSEST 1.0](https://zenodo.org/records/23127764) · CC BY 4.0 | **Điểm thành phần về xét lại.** Trong 238 cặp từ 130 chuỗi, báo riêng số đúng cả hai ngày ở 158 cặp phải đổi và 80 cặp phải giữ. | Hỏi hồi cứu, không đo tự cập nhật cảnh báo. Không chấm danh sách ứng viên. Trong 80 cặp phải giữ, 10 cặp có ứng viên đổi. |

[Báo trước](../../evaluation/suite/benchmarks/README.md#hội-thoại-và-rút-căn-cứ) cũng chỉ là phép thử tối thiểu, không xếp hạng. Đọc cùng tỷ lệ từng báo nhầm trên 185 cuộc lành SEConvo. Máy dò mốc ngày sinh (42 cuộc) và mốc thẻ hoặc số an sinh (178 cuộc), có thể sai hoặc bỏ sót. Với mốc số chỉ nói **trước khi đọc đủ số**, vì khoảng 31/178 cuộc đã lộ thông tin khác trước đó. Chưa biết khi nào đủ căn cứ hay người dùng đã nhận cảnh báo chưa.

Ở PALIMPSEST, điểm ngày sau của đối chứng loại tin bị rút khác khảo sát cũ vì khảo sát chấp nhận `unknown` thay danh sách rỗng và bỏ sót lệnh rút cả nguồn. Phần tổng hợp từ 164/199 còn 156/199 (−9 do danh sách rỗng, +1 do rút cả nguồn). Wikidata từ 25/39 còn 18/39 (−7 do danh sách rỗng).

Bảy bộ còn lại đo năng lực thành phần.

- HotpotQA, LongMemEval và LoCoMo kiểm tìm lại và nối dữ kiện khi có câu hỏi.
- FEVER và AVeriTeC kiểm đối chiếu phát biểu theo điều kiện cấp nguồn.
- FLEURS-vi kiểm chép lời. SP-DocVQA kiểm đọc ảnh tài liệu.

Không suy ra khả năng tự phát hiện nguy cơ, cập nhật sau sửa tin hoặc báo trước thiệt hại. Xem [đề xuất đo theo thời gian](temporal-evaluation.md) và [bài học từ phép thử cũ](../core/lessons.md).

## Các nguồn đã khảo sát riêng

Thông tin truy cập ghi ngày 03/12/2026. Kiểm lại giấy phép, phạm vi xử lý và đúng bản trước khi cân nhắc dùng. Không đưa dữ liệu riêng vào kho.

| Bộ | Nguồn và phiên bản | Truy cập (kiểm ngày 2026-12-03) | Giấy phép | Ngôn ngữ và dạng dữ liệu |
|---|---|---|---|---|
| SGC-250 `synthetic-v1` | Kho riêng của chủ dự án | Cần token Hugging Face có quyền đọc | Nội bộ | Tiếng Việt, hội thoại 1–1 dạng chữ, 125 lừa đảo / 125 bình thường |
| ICFD-31k | [rishia2220/icfd-31k](https://huggingface.co/datasets/rishia2220/icfd-31k) @ `e91937a7`; mã tham chiếu [SPELLAILab/ICFD-31k](https://github.com/SPELLAILab/ICFD-31k) @ `5d023116` | Gated: cần đăng nhập Hugging Face và đồng ý điều khoản | [Điều kiện phòng thủ và giới hạn thương mại](../sources/vietnamese-scam-data-source-audit-2026-12-07.md#s3-sgc-250-và-icfd-31k) | Anh/Hinglish, transcript cuộc gọi tổng hợp |
| BABILong | [RMT-team/babilong](https://huggingface.co/datasets/RMT-team/babilong) @ `ee0d5887` | Mở | Apache-2.0 (theo GitHub) | Tiếng Anh, hỏi đáp trên ngữ cảnh dài |
| PhishRewrite | [Zenodo 21018700](https://zenodo.org/records/21018700), `phishrewrite-benchmark-v1.0.zip` | Mở | CC BY 4.0 | Tiếng Anh, email gốc và các bản viết lại |
| PhishVN (nội dung) | [Zenodo 23634300](https://zenodo.org/records/23634300) | Bị hạn chế truy cập | CC BY 4.0 | Tiếng Việt mô phỏng; bản gốc chỉ có train, trùng nguồn giữa train và test thuộc bản dẫn xuất |
| BothBosu | [BothBosu/multi-agent-scam-conversation](https://huggingface.co/datasets/BothBosu/multi-agent-scam-conversation) @ `709db2b6` | Mở | Apache-2.0 | Tiếng Anh, hội thoại tổng hợp |

- [PhishVN](../../evaluation/audits/capability-audit-2026-11-07/phishvn.json) có 336 tin gốc mô phỏng. Với [PhishRewrite](../../evaluation/audits/capability-audit-2026-11-07/phishrewrite.json), giữ mọi bản viết lại cùng nguồn ở một phía của phép chia.
- [BABILong](../../evaluation/audits/capability-audit-2026-11-07/babilong.json) cần kiểm cách chấm trước khi so truy xuất dài. [SCAMBENCH](../../evaluation/audits/scambench-review-2026-11-07/review.json) mới đối chiếu cách làm và số tác giả, chưa kiểm từng hàng.
- [Kiểm tính phù hợp với môi trường cũ](../../evaluation/audits/local-suitability-audit-2026-11-08/aggregate.json) chỉ phản ánh cấu hình tại thời điểm kiểm. [Nguồn tiếng Việt](vietnamese-scam-data-sources.md) tách tin đơn, mô tả vụ việc và hội thoại có kết cục.
