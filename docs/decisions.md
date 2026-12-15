# Nhật ký quyết định

Nhật ký chỉ ghi thêm các quyết định người dùng đã xác lập. Mỗi mục ghi phạm vi ở thời điểm quyết định. Tra [trạng thái hiện tại](state.md) và [D41](#d41-quyền-vận-hành-và-thực-nghiệm-nghiên-cứu) trước khi áp dụng điều kiện của một đợt cũ.

## D1: Giai đoạn hiện tại là hiểu bài toán, chưa xây dựng
Ngày: 2026-12-04 | Trạng thái: accepted
Quyết định: Trước khi chọn công nghệ hoặc xây dựng, nhóm nghiên cứu bản chất của Safeguard, các năng lực cần có, các vấn đề khoa học và kỹ thuật, quan hệ giữa chúng và khả năng hiện thực hóa. Mã nguồn hiện có trên `g3m` chỉ được coi là tài liệu tham khảo.
Phương án đã xét: tiếp tục phát triển mã hiện có. Không chọn vì người dùng đánh giá cách tiếp cận đó là sai hướng: đã xây dựng trước khi xác định nhu cầu.
Lý do: chỉ dẫn của người dùng trong kênh dự án ngày 2026-12-04.
Phân tích: [system/overview.md](system/overview.md#phân-tích-cho-d1)

## D2: Safeguard vận hành phía máy chủ (server-side)
Ngày: 2026-12-04 | Trạng thái: accepted
Quyết định: Safeguard xử lý thông tin, suy luận và đánh giá trên máy chủ. Hệ thống nhận thông tin được phép xử lý từ nền tảng nhắn tin và trả kết quả về nền tảng đó. Quyết định này chỉ xác định môi trường vận hành; kiến trúc, hạ tầng, giao thức tích hợp và công nghệ vẫn chưa được xác định.
Phương án đã xét: chạy trên thiết bị (on-device) và lai (hybrid). Không nghiên cứu lúc này vì chúng thêm các ràng buộc về tài nguyên và môi trường thực thi mà mục tiêu nghiên cứu hiện tại không cần.
Lý do: câu trả lời của người dùng trong kênh dự án ngày 2026-12-04.
Phân tích: [topics/integration-privacy/README.md](topics/integration-privacy/README.md#phân-tích-cho-d2)

## D3: Tài liệu được tổ chức như một nền tảng tri thức xoay quanh chủ đề
Ngày: 2026-12-04 | Trạng thái: accepted
Quyết định: Tài liệu dùng kiến trúc gồm bài chủ đề tổng hợp, căn cứ nguyên tử, nhiều tầng đọc, liên kết có nghĩa và quy ước tối thiểu.
- Các chủ đề chỉ là điểm xuất phát, được thêm, tách, gộp hoặc tổ chức lại khi hiểu biết thay đổi.
- Mức hình thức hóa đi theo mức hiểu biết.
- Việc đánh giá hệ thống tài liệu không chặn nghiên cứu.

Phương án đã xét:
- Bộ sổ ghi chép theo loại nội dung (bản 2). Không chọn vì dễ phân mảnh tri thức và tạo thủ tục thừa.
- Đặt mục tiêu ít tệp. Không chọn vì số lượng tệp không phải tiêu chí.

Lý do: phản hồi của người dùng ngày 2026-12-04; các báo cáo nghiên cứu trong [documentation-system/](documentation-system/README.md).
Phân tích: [documentation-system/README.md](documentation-system/README.md#phân-tích-cho-d3)

## D4: Giữ `state.md` và `decisions.md` theo skill `project-state`, có điều chỉnh
Ngày: 2026-12-04 | Trạng thái: accepted
Quyết định: Giữ vị trí và cách ghi của `docs/state.md` và `docs/decisions.md`, với các điều chỉnh sau:
- Nội dung viết bằng tiếng Việt.
- Mỗi quyết định có thêm dòng "Phương án đã xét" và "Phân tích".
- Dòng "Spec" đổi thành "Căn cứ hiện hành"; chỉ những gì đã có quyết định chấp nhận mới được liệt kê ở đó.
- Thêm dòng "Đọc tiếp".

Chỉ dẫn kênh giữ nguyên, chỉ chứa nội dung ổn định.
Phương án đã xét: chuyển mỗi quyết định thành một tệp trong `docs/decisions/`. Không chọn vì phần phân tích đã nằm trong bài chủ đề, nên một bản ghi ngắn trong một tệp là đủ.
Lý do: người dùng duyệt ngày 2026-12-04; Reviewer kiểm tra hai lần.
Phân tích: [documentation-system/README.md](documentation-system/README.md#phân-tích-cho-d4)

## D5: `docs/vision.md` là tài liệu tầm nhìn chính thức
Ngày: 2026-12-04 | Trạng thái: accepted
Quyết định: Sau khi sửa theo năm góp ý của người dùng, `docs/vision.md` là tài liệu tầm nhìn chính thức. Duyệt tầm nhìn không xác nhận tính khả thi và không biến các ý tưởng thành yêu cầu kỹ thuật bắt buộc. Chỉ thay đổi về ý nghĩa, mục đích, định hướng hoặc nguyên tắc mới cần người dùng duyệt; sửa cách diễn đạt, thuật ngữ hoặc lỗi tài liệu thì nhóm tự làm.
Phương án đã xét: không có phương án khác đáng kể.
Lý do: người dùng duyệt trong kênh dự án ngày 2026-12-04.
Phân tích: [vision.md](vision.md#lịch-sử-hiểu-biết)

## D6: Làm rõ phạm vi giai đoạn hiểu bài toán, và quyền commit `docs/`
Ngày: 2026-12-04 | Trạng thái: accepted
Quyết định:
- Chưa chọn công nghệ không có nghĩa là không nghiên cứu: nhóm được nghiên cứu, phân tích và so sánh các công nghệ cụ thể.
- Các agent được chủ động commit thay đổi trong `docs/` trên nhánh `g3m`, với nội dung commit rõ ràng và truy nguyên được. Quyền này không bao gồm thay đổi mã nguồn, push hay chuyển nhánh.
- Ba vấn đề gốc chỉ là điểm xuất phát, không phải thứ tự nghiên cứu bắt buộc.
- Chỉ trao đổi với người dùng khi cần ý định, quan điểm, thẩm quyền hoặc quyết định của người dùng.

Phương án đã xét: về commit, có hai phương án khác: commit cuối mỗi việc khi được phép, và hỏi riêng trước mỗi lần commit.
Lý do: người dùng chọn phương án (a) trong kênh dự án ngày 2026-12-04. Commit thường xuyên giữ được lịch sử để truy nguyên.
Phân tích: [documentation-system/README.md](documentation-system/README.md#phân-tích-cho-d3)

## D7: Hướng tích hợp với nhà vận hành nền tảng; nghiên cứu trên một nền tảng nhắn tin mô phỏng
Ngày: 2026-12-04 | Trạng thái: accepted
Quyết định:
- Safeguard hướng tới tích hợp với chính nhà vận hành nền tảng nhắn tin.
- Trong nghiên cứu và phát triển hiện tại, nhóm không phụ thuộc vào việc nền tảng thực tế có cấp quyền hay không. Nhóm dùng một nền tảng nhắn tin mô phỏng (Simulated Messaging Platform) do mình kiểm soát, để nghiên cứu, thực nghiệm, đánh giá và trình diễn.
- Môi trường mô phỏng chỉ là đối tượng tích hợp phục vụ nghiên cứu, không thuộc năng lực cốt lõi của Safeguard.
- Kết quả nghiên cứu về giới hạn của nền tảng thực tế được lưu giữ, nhưng không phải ràng buộc mặc định.
- Đây là định hướng, chưa phải yêu cầu xây dựng môi trường mô phỏng ngay.

Phương án đã xét:
- (b) Bot hoặc tài khoản doanh nghiệp được cấp quyền.
- (c) Người dùng chủ động chuyển tiếp hoặc báo cáo nội dung.
Cả hai chỉ thấy một phần hội thoại.

Lý do: người dùng chọn trong kênh dự án ngày 2026-12-04, sau khi xem kết quả Q-010.
Phân tích: [topics/integration-privacy/README.md](topics/integration-privacy/README.md#phân-tích-cho-d7)

## D8: Giữ D2 và D7; tách giới hạn quan sát khỏi giới hạn năng lực xử lý
Ngày: 2026-12-05 | Trạng thái: accepted
Quyết định:
- Giữ nguyên D2 và D7. Safeguard chạy phía máy chủ và xử lý thông tin được nền tảng tích hợp cung cấp hợp lệ.
- Năng lực của Safeguard không bị giới hạn theo quyền truy cập của các nền tảng hiện có.
- Các mức quan sát sau là điều kiện nghiên cứu trong môi trường mô phỏng: đầy đủ, một phần, thiếu sự kiện, chỉ metadata, chỉ nội dung người dùng cung cấp.
- Safeguard không có trách nhiệm vượt qua cơ chế mã hóa hay quyền truy cập của nền tảng.
- Giới hạn quan sát thông tin được phân biệt với giới hạn năng lực xử lý của Safeguard.

Phương án đã xét:
- Chỉ nhắm vào các loại chat không mã hóa đầu cuối.
- Xem lại D2 để cho phép xử lý một phần trên thiết bị.

Lý do: người dùng quyết định trong kênh dự án ngày 2026-12-05, sau khi Reviewer kiểm chéo và chỉ ra hệ quả của mã hóa đầu cuối đối với D7.
Phân tích: [topics/integration-privacy/README.md](topics/integration-privacy/README.md#hệ-quả-của-mã-hóa-đầu-cuối-đối-với-d7-2026-12-05)

## D9: Cho phép thực nghiệm đầu tiên (EXP-001)
Ngày: 2026-12-05 | Trạng thái: accepted
Quyết định:
- Cho phép viết code và commit trong `experiments/` và `simulator/` trên nhánh `g3m`, trong phạm vi lát thực nghiệm đầu tiên đã đề xuất.
- Phương pháp và bộ chấm phải phù hợp với kết luận cần kiểm. Baseline và kịch bản không được thiết kế sao cho kết quả của giả thuyết đã định sẵn.
- Phân biệt điều thực nghiệm kiểm được về giao thức đo, bộ chấm và baseline với kết luận về năng lực của Safeguard.
- Chưa bao gồm: implementation chính của Safeguard, dịch vụ bên ngoài, dữ liệu thật, phát sinh chi phí.

Phương án đã xét: không có phương án khác đáng kể.
Lý do: người dùng duyệt trong kênh dự án ngày 2026-12-05.
Phân tích: [topics/simulated-platform/experiment-base.md](topics/simulated-platform/experiment-base.md#5-đề-xuất-lát-code-thực-nghiệm-đầu-tiên-đang-chờ-người-dùng-duyệt)

## D10: Tổ chức lại repository theo đề xuất khảo sát
Ngày: 2026-12-05 | Trạng thái: accepted
Quyết định:
- Theo hướng của Engineer: một repository, code mới tổ chức theo mục đích (`experiments/`, `simulator/`, `src/`, `tests/`); chỉ tạo thư mục khi có nhu cầu dùng.
- Trình tự bảo toàn implementation cũ, theo đúng thứ tự:
  1. Tạo Git tag cục bộ và ghi commit SHA.
  2. Sao lưu các tài nguyên cần thiết nằm ngoài Git.
  3. Kiểm khả năng phục hồi.
  4. Chỉ sau khi xác nhận phục hồi được đầy đủ mới đưa implementation cũ ra khỏi cây hiện hành.
- Tài nguyên chưa rõ giá trị hoặc chưa bảo toàn được thì không xóa.
- Reader, bộ kiểm thử và thành phần có giá trị phải giữ khả năng truy xuất. Không mặc định đưa chúng vào implementation mới; việc tái sử dụng phải có nhu cầu và căn cứ kỹ thuật.
- `docs/` nằm ngoài phạm vi dọn dẹp.
- Được tạo tag cục bộ và commit thay đổi phục vụ việc tổ chức lại. Không push, không chuyển nhánh.

Phương án đã xét: monorepo nhiều package; repo riêng cho simulator; thư mục `legacy/` trong cây; nhánh lưu trữ.
Lý do: người dùng duyệt trong kênh dự án ngày 2026-12-05.
Phân tích: [project/repository-survey.md](project/repository-survey.md#4-cấu-trúc-đề-xuất-và-đánh-đổi)

## D11: Research Lead tự phân công và quyết việc vận hành; thực nghiệm tiếp theo theo cùng giới hạn của D9
Ngày: 2026-12-05 | Trạng thái: accepted
Quyết định:
- Research Lead phân công và tự quyết các việc vận hành thông thường.
- Chỉ dừng lại hỏi người dùng với quyết định quan trọng: tầm nhìn và nguyên tắc; vượt quyền đã cấp; chi phí; dịch vụ ngoài; dữ liệu thật; push; xóa tài nguyên chưa rõ giá trị; lựa chọn hành vi sản phẩm.
- Các thực nghiệm tiếp theo trong `experiments/` và `simulator/` được tiến hành theo kế hoạch chốt trước và Reviewer kiểm, với cùng giới hạn của D9: không implementation chính của Safeguard, không dịch vụ ngoài, không dữ liệu thật, không chi phí.
- Nguyên mẫu nghiên cứu hẹp, dùng một lần trong `experiments/`, được coi là code thực nghiệm. Tải trọng số mô hình mã nguồn mở để chạy cục bộ, không trả phí, được coi là thuộc phạm vi này; nguồn và giấy phép của mô hình phải được ghi lại.

Phương án đã xét: hỏi người dùng trước mỗi thực nghiệm.
Lý do: chỉ dẫn của người dùng trong kênh dự án ngày 2026-12-05.
Phân tích: không có.

## D12: Cho phép dùng Jev cho EXP-006, trần 1 USD
Ngày: 2026-12-06 | Trạng thái: accepted
Quyết định: Được gửi ca hư cấu của EXP-006 lên Jev (`jev-1.14.0`), dùng tiết kiệm, trần 1 USD cho cả thực nghiệm. Quyền này chỉ áp cho EXP-006, không áp cho việc khác. Gửi tập giữ lại cần người dùng cho phép riêng, sau khi ZDR được bật hoặc người dùng chấp nhận rõ việc chưa bật.
Phương án đã xét: chỉ chạy mô hình cục bộ.
Lý do: người dùng cho phép trong kênh dự án ngày 2026-12-06; điều kiện ghi ở [kế hoạch EXP-006 §9](experiments/EXP-006-relation-extraction/plan.md).
Phân tích: [kế hoạch EXP-006](experiments/EXP-006-relation-extraction/plan.md)

## D13: Đi từ năng lực, không xoay quanh một công nghệ; dừng EXP-006 ở tập phát triển
Ngày: 2026-12-07 | Trạng thái: accepted
Quyết định:
- Nghiên cứu xuất phát từ bản chất vấn đề và năng lực cần đạt, rồi mới tới phương pháp. Jev là một trong nhiều phương pháp, không bị loại bỏ hay thay bằng một mô hình cụ thể khác.
- Phân biệt năng lực với cách biểu diễn và cách đo; không để bộ ca hay bộ chấm chi phối cách hiểu bài toán. Giữ đúng phạm vi kết luận.
- EXP-006 dừng ở tập phát triển. Không mở rộng thực nghiệm chỉ để cải thiện kết quả của Jev hoặc quanh cấu trúc bộ ca cũ.

Phương án đã xét: chạy tập giữ lại của EXP-006.
Lý do: chỉ dẫn của người dùng trong kênh dự án ngày 2026-12-07, sau khi thấy nghiên cứu tập trung quá nhiều vào Jev.
Phân tích: [kết quả EXP-006](experiments/EXP-006-relation-extraction/results.md)

## D14: Trọng tâm nghiên cứu là bốn vùng vấn đề nền tảng
Ngày: 2026-12-07 | Trạng thái: accepted
Quyết định:
- Bốn vùng trọng tâm: Information Representation; Information Network; Intelligence and Capabilities, kể cả tương tác giữa chúng; Comprehensive and High-performance Harness (lớp điều phối khi vận hành, khác công cụ đo). Đây là vùng vấn đề có liên hệ với nhau, không phải thành phần kiến trúc hay nhiệm vụ theo thứ tự cố định.
- Đi vào bản chất và cơ chế; độ sâu theo giá trị đối với Safeguard. Được hình thành và so sánh thiết kế ứng viên ở mức khái niệm, chưa chọn kiến trúc hay công nghệ.
- Dữ liệu, đo lường, tích hợp và quyền riêng tư không là rào cản mặc định đối với nghiên cứu năng lực cốt lõi.

Phương án đã xét: tiếp tục trọng tâm bài toán lừa đảo, vòng đời cảnh báo và đo lường.
Lý do: chỉ dẫn của người dùng trong kênh dự án ngày 2026-12-07.
Phân tích: [không gian thiết kế](topics/design-space/README.md)

## D15: Chưa cố định mô hình quan sát; không đặt tiêu chí tùy ý
Ngày: 2026-12-07 | Trạng thái: accepted
Quyết định:
- Chưa cố định khả năng quan sát của Safeguard theo một nền tảng. Thiết kế ứng viên được xét trên nhiều điều kiện quan sát: đầy đủ nội dung, một phần, thiếu sự kiện sửa/xóa/đổi quyền, chỉ metadata, chỉ phần người dùng tự gửi.
- Mục tiêu cảnh báo: cảnh báo có căn cứ cho người dùng qua nền tảng tích hợp. Các tiêu chí cụ thể như mức chấp nhận báo nhầm chỉ xác lập khi có đủ cơ sở, không đặt giá trị tùy ý.

Phương án đã xét: cố định một mô hình quan sát và đặt tiêu chí báo nhầm ngay.
Lý do: chỉ dẫn của người dùng trong kênh dự án ngày 2026-12-07, nhắc lại trong trao đổi về kết quả đợt nghiên cứu nền tảng.
Phân tích: không có.

## D16: Đóng EXP-005 ở trạng thái đã dừng, chưa trả lời câu hỏi chính
Ngày: 2026-12-07 | Trạng thái: accepted
Quyết định: EXP-005 đóng với trạng thái dừng ở cổng tập phát triển, câu hỏi nghiên cứu chính chưa được trả lời. Giữ kết quả, giới hạn, vấn đề của phương pháp đo và các phân tích ngoài đăng ký. Việc đóng không bác bỏ một họ phương pháp và không giải quyết Q-006.
Phương án đã xét: mở thêm lượt chọn R trên tập phát triển v2.
Lý do: người dùng quyết trong kênh dự án ngày 2026-12-07.
Phân tích: [kết quả EXP-005](experiments/EXP-005-minimal-reasoner/results.md)

## D17: Giai đoạn Scientific and Technical Exploration; cách giữ trạng thái và tri thức
Ngày: 2026-12-07 | Trạng thái: accepted
Quyết định:
- Dự án đang ở giai đoạn Scientific and Technical Exploration. Mục tiêu là đủ hiểu biết có căn cứ để giải thích cơ chế có thể hiện thực hóa Safeguard, hiểu tương tác và đánh đổi giữa chúng, hình thành và so sánh thiết kế có ý nghĩa, và nhận diện giả định cần kiểm chứng. Khi đội đánh giá đã đủ, Research Lead trình cơ sở và đề xuất chuyển sang Conceptual System Design để người dùng xem xét. Không tự chuyển sang chọn kiến trúc chính thức, implementation chính hay triển khai.
- Research Lead được tự cập nhật `docs/state.md` theo trạng thái thực tế, sửa thông tin trạng thái lỗi thời hoặc không nhất quán, giữ nhất quán trạng thái câu hỏi, giả thuyết và thực nghiệm, và ghi vào `decisions.md` các quyết định người dùng đã thực sự xác lập trong hội thoại, không cần duyệt từng lần. Không biến nhận định, phản hồi tích cực hay đề xuất thành quyết định; điều chưa xác định được thì giữ ở trạng thái chưa xác lập.
- Kết quả bước 1, bước 2 và đợt nghiên cứu nền tảng là tri thức dùng tiếp được với mức căn cứ và giới hạn tương ứng. Hoàn thành nghiên cứu hay phản biện không có nghĩa người dùng đã chấp nhận các nhận định và phương án trong đó làm nguyên tắc thiết kế.

Phương án đã xét: hỏi người dùng trước mỗi lần cập nhật trạng thái.
Lý do: chỉ dẫn của người dùng trong kênh dự án ngày 2026-12-07.
Phân tích: không có.

## D18: Quy trình và nguyên tắc chọn thực nghiệm
Ngày: 2026-12-07 | Trạng thái: accepted
Quyết định:
- Quy trình: kế hoạch và bản đăng ký qua Reviewer → chạy → Reviewer kiểm độc lập → mới ghi kết luận vào tài liệu → báo cáo trong kênh.
- Thực nghiệm có thể phục vụ hình thành hiểu biết, khám phá cơ chế, kiểm giả thuyết, xác định giới hạn hay phân biệt phương án. Không thực nghiệm chỉ vì một câu hỏi chưa có lời đáp, và không đòi phải có một quyết định kiến trúc đang chờ. Giá trị thông tin phải tương xứng với thời gian, tài nguyên và công sức. Đề xuất nêu câu hỏi, lý do, hiểu biết có thể thu, giới hạn và chi phí dự kiến; ưu tiên tận dụng công cụ và dữ liệu đã có.
- Phạm vi và quyền thực nghiệm vẫn theo D9, D11 và D12; quyết định này không mở rộng dịch vụ ngoài hay chi phí.

Phương án đã xét: chỉ đề xuất thực nghiệm khi một quyết định thiết kế đang chờ kết quả (Research Lead đề xuất, người dùng bác ngày 2026-12-07).
Lý do: người dùng nêu quy trình trong kênh ngày 2026-12-06 và nguyên tắc chọn ngày 2026-12-07.
Phân tích: không có.

## D19: Ba nhu cầu dữ liệu; cho phép nghiên cứu tài liệu công khai (phương án B)
Ngày: 2026-12-07 | Trạng thái: accepted
Quyết định:
- Phân biệt ba nhu cầu: dữ liệu và tài liệu để hiểu miền lừa đảo; dữ liệu để hình thành, khám phá hay kiểm cơ chế; dữ liệu đại diện để đánh giá chất lượng và khả năng khái quát.
- Được nghiên cứu tài liệu và mô tả công khai có nguồn đáng tin cậy về lừa đảo, quy trình hợp lệ và hành vi giao tiếp liên quan (phương án B). Không thu thập dữ liệu cá nhân, hội thoại riêng tư hay dữ liệu không có quyền phù hợp.
- Xem xét tận dụng SGC-250 và hiện vật nghiên cứu đã có trước khi đề xuất dựng dữ liệu mới, sau khi kiểm phương pháp hình thành, chất lượng, phạm vi và mức phù hợp.
- Phương án A, B+, C và phương án khác: làm rõ giá trị bổ sung trước khi người dùng quyết phạm vi dùng mới.
- Chưa có dữ liệu đại diện không là rào cản mặc định cho nghiên cứu năng lực cốt lõi.

Phương án đã xét: dùng ngay A + B (Research Lead đề xuất); người dùng chỉ mở B ở phạm vi trên.
Lý do: người dùng quyết trong kênh dự án ngày 2026-12-07.
Phân tích: [nguồn dữ liệu lừa đảo tiếng Việt](topics/evaluation/vietnamese-scam-data-sources.md)

## D20: Chuyển trọng tâm sang Conceptual System Design
Ngày: 2026-12-07 | Trạng thái: accepted
Quyết định:
- Chính thức chuyển trọng tâm sang Conceptual System Design. Mục tiêu: một hoặc nhiều thiết kế khái niệm có căn cứ, giải thích cơ chế hoạt động tổng thể, sự phối hợp giữa các năng lực, đặc tính đạt được, giả định, giới hạn và đánh đổi. Cơ sở vẫn là `vision.md` và các quyết định đã xác lập.
- Nghiên cứu khoa học và kỹ thuật vẫn tiếp tục khi thiết kế đòi hiểu biết sâu hơn hoặc bằng chứng bổ sung.
- Quyết định này **không** chấp thuận: một trong ba thiết kế ứng viên; giả thuyết nền kiến trúc chung; các cơ chế, phương pháp hay tiêu chí đang đề xuất (kể cả tiêu chí phân biệt với đối ứng lành tính mạnh nhất); việc chọn kiến trúc, model, thuật toán hay công nghệ chính thức; implementation chính hay triển khai. Không cấp thêm quyền thực nghiệm, dịch vụ ngoài hay chi phí; phạm vi thực nghiệm vẫn theo D9, D11, D12, D18.

Phương án đã xét: ở lại giai đoạn thăm dò để áp phiếu phản biện và phân rã thêm trên giấy.
Lý do: người dùng quyết trong kênh dự án ngày 2026-12-07, sau khi xem ba thiết kế ứng viên tích hợp và đánh giá của Research Lead.
Phân tích: [không gian thiết kế §6](topics/design-space/README.md#6-ba-thiết-kế-ứng-viên-tích-hợp-và-so-sánh-2026-12-07)

## D21: Khai thác chuyên môn theo trọng tâm trách nhiệm của từng vai
Ngày: 2026-12-07 | Trạng thái: accepted
Quyết định:
- Giữ nguyên thành viên, vai trò, mô tả và instructions. Điều chỉnh cách khai thác chuyên môn:
  - Researcher: hiểu biết khoa học, toán học, bản chất phương pháp, cơ chế, giả thuyết và tri thức cần cho thiết kế.
  - Engineer: khả năng hiện thực hóa, cụ thể hóa cơ chế, phân tích kỹ thuật, độ phức tạp, tài nguyên, hiệu năng, điều kiện khiến thiết kế hoạt động hay thất bại.
  - Reviewer: đánh giá độc lập, phản biện giả định, tìm phản ví dụ, kiểm tính hợp lệ của phương pháp, bằng chứng và kết luận. Vẫn được nghiên cứu, đề xuất phương pháp hay xây công cụ kiểm chứng, nhưng tự đánh giá kết quả của chính mình không phải kiểm chứng độc lập.
  - Research Lead: dẫn dắt nghiên cứu và thiết kế, chọn vấn đề và phương pháp, kết nối đóng góp, giải quyết phụ thuộc, phân tích đánh đổi, trình quyết định.
- Đây là trọng tâm trách nhiệm, không phải giới hạn tuyệt đối. Không mặc định mọi vấn đề cần cả bốn người, không thay phân công theo chủ đề bằng một quy trình tuần tự bắt buộc; chọn song song hay tuần tự theo bản chất công việc và phụ thuộc thực tế.
- Mức phản biện và kiểm chứng tương xứng với bất định, ảnh hưởng và rủi ro; không biến phản biện chéo thành nghi thức mặc định.

Phương án đã xét: tiếp tục phân công theo chủ đề với phản biện chéo đối xứng (cách đã dùng trong ba đợt trước).
Lý do: người dùng nhận xét ba thành viên đang làm cùng một loại việc; Research Lead tự đánh giá và đồng ý; người dùng chấp thuận hướng điều chỉnh trong kênh ngày 2026-12-07.
Phân tích: không có.

## D22: Cho phép phép kiểm chẩn đoán văn bản đầu tiên của S1
Ngày: 2026-12-08 | Trạng thái: accepted
Quyết định:
- Cho phép phép kiểm chẩn đoán chữ đầu tiên trong `S1-feasibility-validation.md`: hai cặp ca EXP-006 hiện có (bốn ca, 12 tiền tố); nhánh tự hình thành vai và quan hệ; nhánh được cấp quan hệ chuẩn đúng mốc; đối chứng đọc thẳng toàn tiền tố. Chỉ dùng tài nguyên cục bộ hiện có, không phí dịch vụ. Kế hoạch qua Reviewer trước khi chạy; Reviewer kiểm độc lập kết quả (D18).
- Giữ đúng tính chất: nhánh cấp quan hệ là can thiệp chẩn đoán, không phải phép so công bằng hay giới hạn trên của S1; so nhánh tự tạo với đọc thẳng ở điều kiện tương ứng về thông tin, model, yêu cầu đầu ra và ngân sách, ghi rõ khác biệt và công bước trung gian; phân biệt lỗi model với lỗi phương pháp, không tự mở rộng sang nhiều model; bốn ca thuộc tập phát triển, kết quả chỉ chẩn đoán cơ chế trên các ca đó; giữ kết quả bất lợi; phân tích sau khi thấy kết quả được ghi là thăm dò.
- Chưa cho phép: T4, T5, dữ liệu mới, ảnh, âm thanh, thêm model hay dịch vụ. Nhánh chẩn đoán bổ sung sau khi thấy kết quả phải được xét theo kế hoạch đã qua phản biện, không mặc định được mở.
- Không chấp thuận S1, S1-lean hay bất kỳ lựa chọn kỹ thuật nào của S1 (biểu diễn, Argumentation, neo theo vai, Harness). Nhận định chuyên môn của người dùng trong tin cấp quyền không tự trở thành nguyên tắc thiết kế.

Phương án đã xét: chưa thực nghiệm, tiếp tục phân tích trên giấy; hoặc ưu tiên Harness (lịch, tải) trước.
Lý do: người dùng quyết trong kênh dự án ngày 2026-12-08: phép kiểm nhắm giả định chịu tải (tự hình thành biểu diễn), EXP-006 cho 252/252 mốc nhưng 6/36 cảnh báo đủ chuỗi căn cứ, có đối chứng đọc thẳng, phạm vi nhỏ, kết quả có thể dẫn nhiều hướng.
Phân tích: [S1-feasibility-validation.md](topics/design-space/designs/S1-feasibility-validation.md)

## D23: Lập kế hoạch kiểm chứng trên T2
Ngày: 2026-12-08 | Trạng thái: accepted
Quyết định: Trong Conceptual System Design, lập kế hoạch kiểm chứng trên T2 và trình đề xuất để người dùng xem xét. Quyền lần này chỉ bao gồm lập kế hoạch. Chưa cấp quyền chạy thực nghiệm mới, phát sinh chi phí hay chọn kiến trúc chính thức.
Phương án đã xét: tiếp tục chẩn đoán riêng lỗi nối phạm vi của EXP-007 hoặc ưu tiên ngay việc xếp hạng tín hiệu yếu.
Lý do: T2 giúp khảo sát cách các năng lực phối hợp để đưa ra lời khuyên có căn cứ trước hành động. Vision và phạm vi Intelligence vẫn rộng hơn tình huống này.
Phân tích: [Phân tích cho D23](topics/reasoning/t2-verification-plan.md#phân-tích-cho-d23)

## D24: Tạo skill Knowledge Management dùng chung
Ngày: 2026-12-08 | Trạng thái: accepted
Quyết định: Giữ định hướng kho tri thức theo chủ đề và cấu trúc hiện có. Người dùng quyết định tạo skill Knowledge Management dùng chung cho các thành viên. Nội dung và cách tích hợp cần trình duyệt trước khi áp dụng chính thức.
Phương án đã xét: chỉ sửa một số đường tra cứu và tiếp tục dựa vào quy ước hiện hành.
Lý do: tài liệu đã mô tả phương pháp, nhưng việc đưa bằng chứng mới trở lại chủ đề và dẫn đúng nguồn chưa nhất quán. Người dùng muốn phương pháp được áp dụng trong công việc thường xuyên, tùy giá trị của hiểu biết.
Phân tích: không có mục phân tích riêng.

## D25: Cho phép phép kiểm T2 trên cùng bản ghi căn cứ
Ngày: 2026-12-08 | Trạng thái: accepted
Quyết định: Cho phép chuẩn bị và chạy theo kế hoạch T2, tối đa 10 gói chữ hư cấu (2 kiểm tối thiểu, 8 mục tiêu), 20 lượt Qwen3-8B cục bộ, 768 token sinh cộng hai lượt/gói, 30 phút GPU kể cả nạp model, 0 USD phí dịch vụ. Reviewer duyệt khóa, dữ liệu và mã thực tế trước chạy theo D18. Dừng khi kiểm tối thiểu không đạt.
Phương án đã xét: kết luận của model và quy tắc đối chiếu dùng chung bản ghi đã khóa.
Lý do: chẩn đoán việc phối hợp các cơ chế Intelligence cho kết luận về nguồn cài trước hành động. Quy tắc tái sử dụng, không đặc chế cho ca. Chưa chọn kiến trúc hay mở phép kiểm khác.
Phân tích: [Phân tích cho D25](topics/reasoning/t2-verification-plan.md#phân-tích-cho-d25)

## D26: Áp dụng Knowledge Management trong công việc Safeguard
Ngày: 2026-12-08 | Trạng thái: accepted
Quyết định: Theo D24, dùng một skill chung cho bốn thành viên, kích hoạt qua chỉ dẫn kênh và kiểm việc áp dụng qua sản phẩm công việc thực tế.
Phương án đã xét: chỉ dựa vào việc skill xuất hiện trong danh sách hoặc thành viên xác nhận đã đọc.
Lý do: sản phẩm cho thấy người tiếp nhận có thể tìm, hiểu và kiểm chứng tri thức. Độ sâu phụ thuộc câu hỏi và giá trị tái sử dụng.
Phân tích: không có.

## D27: Chấp thuận mục tiêu và phương pháp đối chiếu model tham chiếu
Ngày: 2026-12-08 | Trạng thái: accepted
Quyết định: Đồng ý mục tiêu và phương pháp đối chiếu trong thiết kế khái niệm. Chưa duyệt OpenAI API, chạy thực nghiệm mới hoặc phát sinh chi phí.
Phương án đã xét: model tham chiếu qua API hoặc tự vận hành; phương tiện tiếp tục được đánh giá.
Lý do: tách khả năng phối hợp các năng lực khỏi giới hạn của cấu hình hiện có, ưu tiên khả năng kiểm soát môi trường.
Phân tích: [Phân tích cho D27](topics/reasoning/reference-model.md#phân-tích-cho-d27)

## D28: Cho phép thực hiện cặp đối chiếu model tham chiếu
Ngày: 2026-12-08 | Trạng thái: accepted
Quyết định: Chuẩn bị tài nguyên và thực hiện phép D27 trên một cặp ca văn bản hư cấu, tối đa sáu lượt gọi kể cả lỗi, 0 USD thực trả và theo D18. Giữ mục tiêu, điều kiện dừng và phạm vi diễn giải đã thống nhất.
Phương án đã xét: WSL, GPU nội bộ hoặc Modal; đội chọn môi trường. Modal chỉ dùng sau khi xác nhận quyền sử dụng, tín dụng, giới hạn chi tiêu và điều kiện xử lý dữ liệu.
Lý do: kiểm riêng bước đọc và bước áp dụng căn cứ trong ngân sách đã duyệt. Phát sinh chi phí, mở rộng thực nghiệm hoặc thay đổi đáng kể câu hỏi cần người dùng xét lại.
Phân tích: [Phân tích cho D28](topics/reasoning/reference-model.md#phân-tích-cho-d28)

## D29: Hạ ưu tiên thử thêm ở bước trích văn bản
Ngày: 2026-12-08 | Trạng thái: accepted
Quyết định: Hạ ưu tiên thử thêm ở bước trích văn bản. Tiếp tục phân tích trên giấy, dùng T4 để hiểu các năng lực và cách phối hợp trong thiết kế tổng thể; đội được điều chỉnh hướng theo giá trị thiết kế. Chưa mở thực nghiệm mới ở bước này.
Phương án đã xét: tiếp tục khảo sát bước trích hoặc chuyển trọng tâm sang phân tích thiết kế tổng thể.
Lý do: các vòng gần đây chưa phân biệt được cách phối hợp nào đưa tới lời khuyên có căn cứ trước hạn.
Phân tích: [Phân tích cho D29](topics/design-space/research-direction-after-exp009.md#phân-tích-cho-d29)

## D30: Khảo sát khả năng tự phát hiện qua đối chiếu E3 và S1
Ngày: 2026-12-08 | Trạng thái: accepted
Quyết định: Phát triển E3 trên giấy trong Conceptual System Design để xét cách Safeguard nhận ra diễn tiến đáng chú ý. Giữ mở cách ghép, sửa hoặc hình thành phương án khác. Chưa mở thực nghiệm mới.
Phương án đã xét: tiếp tục phân tích hồ sơ đã được chú ý hoặc chuyển trọng tâm sang cách phân bổ chú ý.
Lý do: chất lượng xử lý hồ sơ được chọn chưa cho biết hệ bỏ sót diễn tiến nào; tín hiệu học được có thể thách thức giả định của S1.
Phân tích: [Phân tích cho D30](topics/design-space/candidates/learned-attention.md#phân-tích-cho-d30)

## D31: Hai chiều giữa hiểu tình huống và nhận diện nguy cơ
Ngày: 2026-12-08 | Trạng thái: accepted
Quyết định: Tiếp tục Conceptual System Design theo cách hiểu đã làm rõ của Vision. Safeguard có thể điều tra từ nguy cơ đã nhận diện và cũng có thể nhận diện nguy cơ từ việc hiểu, liên kết và suy luận; sự chú ý và việc hình thành hiểu biết ảnh hưởng lẫn nhau. Giữ phạm vi quyền hạn hiện hành.
Phương án đã xét: khai thác cả hai chiều trong thiết kế tổng thể; không lấy riêng việc xếp ưu tiên hoặc khám phá thủ đoạn mới làm trọng tâm toàn hệ.
Lý do: thiết kế hiện tại đã cụ thể hóa nhiều hơn chiều điều tra sau khi chú ý; Vision ban đầu đã bao gồm chiều ngược lại.
Phân tích: [Phân tích cho D31](topics/design-space/system-picture.md#phân-tích-cho-d31)

## D32: Áp dụng và phân bổ bộ skill nghiên cứu
Ngày: 2026-12-09 | Trạng thái: accepted
Quyết định: Giữ nguyên knowledge-management; giao knowledge-management và research-alignment cho cả bốn vai. Áp dụng bản sửa đã duyệt của project-state và chỉ giao skill này cho Research Lead. Nạp theo nhiệm vụ.
Phương án đã xét: kích hoạt theo lựa chọn hướng nghiên cứu hoặc đánh giá tiến triển để xác định ưu tiên; các lựa chọn thường lệ trong nhiệm vụ đã giao thuộc quyền tự chủ hiện hành.
Lý do: phân biệt định hướng, quản lý tri thức và ghi nhận thẩm quyền trong giới hạn usage. Nguồn phê duyệt: lời người dùng trong kênh mini-safeguard, tin d674bded-7fa2-4574-9f38-e4191f348f8d (seq 3383).
Phân tích: không có mục phân tích riêng.

## D33: Lấy việc hiện thực hóa Vision làm trọng tâm nghiên cứu xuyên suốt
Ngày: 2026-12-09 | Trạng thái: accepted
Quyết định: Đối chiếu năng lực và tính khả thi với Vision để chủ động chọn câu hỏi, phương pháp và công việc nghiên cứu trong phạm vi hiện hành. Liên hệ người dùng khi có phát hiện quan trọng, cần phản biện giả định nền tảng hoặc quyết định vượt thẩm quyền.
Phương án đã xét: tiếp tục từ các vấn đề của hướng hiện tại hoặc chọn lại vấn đề theo năng lực Vision còn thiếu.
Lý do: người dùng yêu cầu định hướng công việc theo khả năng hiện thực hóa Vision và giữ mở cả tính khả thi lẫn lựa chọn phương án (tin 7c90a81f-332a-4d4c-81cf-cc0b4610a6e3, seq 3414).
Phân tích: [Phân tích cho D33](project/vision-to-evidence.md#phân-tích-cho-d33)

## D34: Khôi phục quyền tự tổ chức thực nghiệm và nguyên mẫu nghiên cứu
Ngày: 2026-12-09 | Trạng thái: accepted
Quyết định: Kết thúc riêng giới hạn tạm thời về nghiên cứu trên giấy của D29–D30. Đội tự chọn thực nghiệm và nguyên mẫu theo D9, D11, D18, kể cả việc thực hiện hay bỏ qua phép thử hai khoản; các giới hạn thẩm quyền khác tiếp tục áp dụng.
Phương án đã xét: tiếp tục xin duyệt mở từng phép thử hoặc để đội tự chọn trong phạm vi đã giao.
Lý do: người dùng muốn đội chọn phương pháp theo giá trị đối với Vision và tiếp tục việc độc lập có giá trị khi một vấn đề khác cần người dùng quyết định (tin 8a7345c6-ff57-42bc-9324-2ebb548945cb, seq 3518).
Phân tích: [Phân tích cho D34](project/vision-to-evidence.md#phân-tích-cho-d34)

## D35: Phát triển Safeguard qua các phiên bản nghiên cứu tích hợp đầu–cuối
Ngày: 2026-12-11 | Trạng thái: accepted
Quyết định: Lấy hệ thống nghiên cứu tích hợp đang vận hành làm đối tượng chính của vòng xây dựng, chạy, đánh giá, chẩn đoán và cải thiện theo Vision; đo từ từng phiên bản và tiếp tục nghiên cứu độc lập khi có giá trị. Phiên bản đầu tự tiếp nhận, chú ý, khai thác trong quyền, suy luận và quyết định cảnh báo qua nền tảng mô phỏng, có dấu vết; tín hiệu hoặc đáp án chuẩn chỉ dùng ở đối chứng riêng.
Phương án đã xét: tiếp tục hoàn thiện riêng từng thành phần trước khi tích hợp hoặc dùng đường chạy chung để nhận diện thiếu hụt và thử dần các cơ chế.
Lý do: năng lực tự phát hiện và giá trị của các thiết kế chưa được chứng minh trong cùng một hệ thống. Đối thủ là nguồn tham khảo có giới hạn, benchmark phục vụ đánh giá Safeguard theo giai đoạn. Giữ quyền hiện hành về nguyên mẫu, dữ liệu, chi phí và triển khai. Nguồn phê duyệt: người dùng, kênh mini-safeguard, tin 47cf9a16-5943-4c20-857d-5be606f0ef69 ngày 11/12/2026.
Phân tích: [Phân tích cho D35](project/vision-to-evidence.md#phân-tích-cho-d35)

## D36: Bắt đầu xây và đo phiên bản nghiên cứu tích hợp đầu tiên
Ngày: 2026-12-11 | Trạng thái: accepted
Quyết định: Xây dựng, chạy và đo phiên bản đầu theo phương án và tiêu chí của D35, trong phạm vi hiện hành và theo D18. Bộ đọc quy tắc và việc tìm đề nghị hành động là điểm xuất phát có thể thay thế; giữ chiều khám phá quan hệ của D31 và kiểm nguyên nhân bằng vết cùng phép so phân biệt.
Phương án đã xét: bắt đầu tích hợp với cơ chế thay thế được hoặc kéo dài thiết kế tổng thể trước khi chạy.
Lý do: người dùng chấp nhận chất lượng ban đầu thấp để thu bằng chứng vận hành, giao nhóm tự quyết các lựa chọn nghiên cứu có thể thay thế. Nguồn: kênh mini-safeguard, tin c590a33f-d9cd-44a4-a5ab-3336222df77d.
Phân tích: [Phân tích cho D36](project/vision-to-evidence.md#phân-tích-cho-d36)

## D37: Xây dựng và duy trì nền tảng nhắn tin nghiên cứu cục bộ và Safeguard Inspector
Ngày: 2026-12-11 | Trạng thái: accepted
Quyết định: Cho phép xây và duy trì trong kho một nền tảng nhắn tin nghiên cứu cục bộ và Safeguard Inspector bằng web Python và SQLite theo D18, chỉ dùng danh tính và dữ liệu hư cấu, chi phí dịch vụ bằng 0. Tích hợp V1 nguyên trạng về năng lực phát hiện, giữ Simulator và khả năng thay hệ giữa các phiên bản.
Phương án đã xét: mở rộng nền tảng mô phỏng bằng giao diện tương tác; làm trình xem lại vết; tích hợp một máy chủ nhắn tin độc lập.
Lý do: người dùng cần trực tiếp nhắn tin, quan sát và đi sâu vào dữ liệu khi cần. Ưu tiên bản đơn giản, ổn định, có hướng dẫn sử dụng. Khi kiểm tương đương, phân biệt ngữ nghĩa xử lý và vòng đời cảnh báo với hành vi của trình duyệt. Nguồn phê duyệt: người dùng, kênh mini-safeguard, tin bd616396-12bb-4d43-88d5-44c9c29d8b2e ngày 11/12/2026, duyệt phần “Phần cần duyệt” tại commit `01df2ae`.
Phân tích: [Phân tích cho D37](project/interactive-messaging.md#phân-tích-cho-d37)

## D38: Triển khai ba đợt mở rộng Messaging Platform và nghiệm thu độc lập sau từng đợt
Ngày: 2026-12-11 | Trạng thái: accepted
Quyết định: Triển khai tuần tự cả ba đợt tại `7ec5503` theo D18, dùng giao thức nền tảng riêng có phiên bản, lớp chuyển đổi cho V1 và SQLite lưu tệp ban đầu; có thể đổi cách lưu khi có bằng chứng kỹ thuật. Chấp nhận biên nhận đọc theo vùng nhìn của tab hoạt động và bản chuyển tiếp có quyền, vòng đời riêng ở đích; giữ bốn lớp thông tin trong Inspector, V1, EXP-017, khả năng tái lập, môi trường cục bộ hư cấu, chi phí dịch vụ bằng không; ngoài phạm vi có nhóm và V2.
Phương án đã xét: mã hóa mọi thứ thành chữ; mở rộng Lab và giữ đường chạy V1; thay bằng máy chủ nhắn tin khác. Về tiến độ, duyệt từng đợt hoặc duyệt cả ba với nghiệm thu độc lập sau từng đợt.
Lý do: người dùng cần trải nghiệm nhắn tin tự nhiên, gồm cả tài liệu và tệp thông thường, độc lập với khả năng phân tích của Safeguard; chỉ trình lại khi ảnh hưởng đáng kể tới phạm vi, mục tiêu, chi phí hay quyết định đã chấp nhận. Nguồn phê duyệt: người dùng, kênh mini-safeguard, tin 544a3027-6bd3-4027-9cb4-3f46fa9b2668.
Phân tích: [Phân tích cho D38](project/messaging-platform-proposal.md#phân-tích-cho-d38), phương án gốc tại `7ec5503`.

## D39: Bắt đầu nghiên cứu cơ chế hiểu hội thoại trên nền V1 và Messaging Platform
Ngày: 2026-12-13 | Trạng thái: accepted
Quyết định: Nghiên cứu cách hệ nhận biết, ghi nhớ, liên tưởng và suy luận cả trước khi có nghi vấn. Đội tự chọn và điều chỉnh câu hỏi, phương pháp và thiết kế ứng viên theo bằng chứng, kể cả khi cần phản biện các đề xuất ban đầu. Giữ Vision làm căn cứ, trình người dùng mọi thay đổi có ý nghĩa đối với Vision; chưa triển khai V2.
Phương án đã xét: lấy việc đưa đúng căn cứ và phản chứng trở lại đúng lượt làm câu hỏi chung; nghiên cứu rộng hơn cơ chế hình thành cách hiểu.
Lý do: truy hồi kịp thời là một kết quả cần đạt nhưng chưa giải thích được sự hình thành quan hệ ban đầu. Chỉ dẫn và phê duyệt của người dùng trong kênh mini-safeguard, tin 24e3117e-6206-420e-92f6-dc90796fb5ef và 26332817-4852-4802-b7b7-1e6aafde3856.
Phân tích: [Phân tích cho D39](project/hieu-hoi-thoai-2026-12-12.md#phân-tích-cho-d39)

## D40: Kết thúc hồi cứu, tập trung vào phương pháp và thiết kế khái niệm
Ngày: 2026-12-14 | Trạng thái: accepted
Quyết định: Tiếp tục D39 bằng nghiên cứu tài liệu và phát triển phương án đủ cụ thể để cùng thảo luận. Tạm thời chưa mở thực nghiệm mới hoặc phát triển nguyên mẫu.
Phương án đã xét: đội được phát triển và phản biện các phương pháp, kể cả phương pháp khác Dynamic Graph và Clef-omni.
Lý do: người dùng muốn hiểu cơ chế giải quyết bài toán. Trọng số liên quan chủ yếu phục vụ chú ý và liên tưởng; EXP-021 chưa trực tiếp đánh giá tích lũy mạng liên hệ. Nguồn: người dùng, kênh mini-safeguard, tin df457c0d-d9b8-4dfa-8c4d-07d60deca98d.
Phân tích: không có

## D41: Quyền vận hành và thực nghiệm nghiên cứu

Ngày: 2026-12-14 | Trạng thái: accepted

Người dùng xác lập tại yêu cầu tái cấu trúc đội trong kênh mini-safeguard ngày 14/12, tin `1753d681-008f-44d3-930a-7d4bc4511b2c`, tệp `pasted-text.txt`, mục 1–7. Mục đích là tự chủ chuyên môn, kiểm chứng tương xứng và tích lũy một hệ thống nghiên cứu tích hợp.

- **Hiệu lực ngay.** Đội tạm dừng nghiên cứu và thực nghiệm cho đến nhiệm vụ tiếp theo. D40 là chặng khảo sát thiết kế đã kết thúc. Những giới hạn của một đợt, gồm D9, D12, D16, D22–25, D27–30, D36–38, chỉ mô tả phần việc đã cấp hoặc nghiệm thu. Bảo toàn kết quả, giới hạn kết luận và hợp đồng đã thiết lập của Lab.
- **Khi được mở lại.** Đội tự quyết câu hỏi, phương pháp, model và thiết kế ứng viên, dữ liệu, phép đo, thực nghiệm, phân tích và kỹ thuật hệ thống nghiên cứu tích hợp. Thay giới hạn nguyên mẫu hẹp, vị trí code và dữ liệu tự tạo của D9/D11/D34. Mở rộng D19 cho phép tìm, tải và dùng dataset nghiên cứu công khai có quyền sử dụng phù hợp, miễn phí và không chứa dữ liệu cá nhân cần phê duyệt riêng. Giữ các điều kiện riêng của Lab với dữ liệu cá nhân. Không chuyển một ngoại lệ dịch vụ hoặc ngân sách đời trước sang đợt mới.
- **Kiểm chứng.** Thay cổng đăng ký, tiền kiểm và hậu kiểm đồng loạt của D11/D18, kể cả khi được dẫn lại ở D34/D37/D38. Chọn mức kiểm theo mục đích, rủi ro và hệ quả. So sánh có tính xác nhận cần giao thức chốt trước và kiểm độc lập khi hệ quả đáng kể. Thử thăm dò có thể dùng hồ sơ ngắn. Đội tự giải quyết thất bại chuyên môn.
- **Quản trị.** D17 tiếp tục giao Lead cập nhật thực trạng và ghi quyết định đã xác lập mà không xin duyệt lại. D3/D4 giữ truy nguyên, tái lập và tái sử dụng; bỏ biểu mẫu cứng. D26/D32 chuyển sang stack v2, tám skill chung và project-state riêng Lead.
- **Quyết định cần người dùng.** Theo D33, báo sớm phát hiện quan trọng. Khi thật sự cần người dùng cấp tài nguyên, quyền hoặc quyết định ngoài phạm vi, trình nhu cầu, lựa chọn, chi phí và hệ quả rồi tạm dừng nghiên cứu và thực nghiệm toàn đội, kể cả nhánh độc lập đang làm theo D34. Kiểm việc đang chạy và xếp hàng, bảo toàn kết quả, chờ quyết định. Không tự chọn phương án kém phù hợp chỉ để né giới hạn hiện có. Việc đổi Vision/phạm vi, lựa chọn sản phẩm chính thức, triển khai, chi phí, dữ liệu cá nhân, dịch vụ ngoài phạm vi, chia sẻ ra ngoài, push hoặc đổi nhánh vẫn cần quyền riêng.

## D42: Mở nghiên cứu và thực nghiệm tích hợp Safeguard

Ngày: 2026-12-14 | Trạng thái: accepted

Người dùng chấp thuận hướng nghiên cứu và cho bắt đầu phát triển, thực nghiệm trong kênh mini-safeguard, tin `4673171c-43f4-4b0b-a08c-b0520c924367`. Kết thúc tạm dừng ban đầu của D41. Phạm vi là các phiên bản nghiên cứu đầu–cuối theo D35; các model và thiết kế là ứng viên có thể đổi theo bằng chứng. Đợt đầu xét Clef-omni trên Cloudflare Workers AI Free và Qwen3-Omni-Thinking tự vận hành trên Modal, dùng nội dung hư cấu phù hợp. Đội tự điều chỉnh chuyên môn và báo kết quả đáng kể.

Người dùng có thể cung cấp ba tài khoản Modal free-tier (khoảng 90 USD credit danh nghĩa), một tài khoản Cloudflare Workers AI free-tier và Jev (khoảng 5 USD, tạm chưa dùng). Không dùng Google AI Studio free-tier cho thực nghiệm. Quyền truy cập thực tế, số dư theo workspace và điều kiện vận hành cần kiểm trước khi dùng. Nhu cầu tài nguyên bổ sung, dịch vụ hoặc chi ngoài phạm vi trình theo D41.

## D43: Dùng dữ liệu nghiên cứu đã có

Người dùng yêu cầu tiếp tục D42 trên SGC-250 và các dataset hiện có, tin `f07b422b-356f-4b93-9cce-3194224cff3e` trong kênh mini-safeguard. Khi SGC-250 thiếu phạm vi, đội chủ động khai thác nguồn ngoài phù hợp, kể cả benchmark năng lực trí tuệ chung. Dừng tự tạo dữ liệu nghiên cứu. Ngoại lệ dành cho ca tối thiểu để kiểm thử kỹ thuật. Mục đích là đánh giá khả năng khái quát và tránh phát triển lẫn chấm phương pháp theo giả định riêng của đội.

## D44: Tạm dừng toàn đội

Ngày 2026-12-14, người dùng yêu cầu dừng toàn bộ nghiên cứu, phát triển và thực nghiệm, bảo toàn công việc và kiểm tra tác vụ, dịch vụ. Chỉ tiếp tục sau quyết định mới của người dùng. Nguồn là tin `3aecbd39-7837-43b4-9367-d1186317f0a1` trong kênh mini-safeguard. D42 là căn cứ của chặng vừa dừng. Quy định dữ liệu D43 vẫn áp dụng.

## D45: Mở lại nghiên cứu theo mốc

Ngày 2026-12-14. Người dùng chấp thuận phương án vận hành ở tin 6676 và yêu cầu tiếp tục nghiên cứu, phát triển và thực nghiệm cơ chế trí tuệ Safeguard ở tin 6677 (`37a2d5ef-3a8c-4346-b512-14b1c9cc254b`, kênh mini-safeguard). Kết thúc tạm dừng D44. Lead công bố mốc trước kết quả, giao từng đầu ra, kiểm việc được tiếp nhận, tích hợp và chọn vòng kế theo bằng chứng. Lead cập nhật trạng thái và báo mốc, đổi hướng hay trở ngại đáng kể trong kênh. Quyền và điều kiện dừng D41, giới hạn dịch vụ D42 và quy tắc dữ liệu D43 tiếp tục áp dụng.

## D46: Ưu tiên kiểm năng lực trí tuệ và phân biệt nguồn hạn chế

Ngày 2026-12-15. Người dùng đồng ý hoàn tất phép thử M2 đang chạy, yêu cầu sớm kiểm chứng với mô hình phù hợp hơn, phân biệt giới hạn mô hình, phương pháp và kiến trúc, xét lại ưu tiên theo giá trị đối với Safeguard. Lỗi của bản hiện tại chỉ là một căn cứ chọn câu hỏi kế tiếp. Nguồn là tin 7030 (`b8f75468-4d1f-4223-a7cd-26d376b81cc2`) trong kênh mini-safeguard. Lead chọn phép thử theo D45. Điều kiện D41–D43 tiếp tục áp dụng.

Bổ sung cùng ngày, tin 7045 (`5ea84110-976e-4fec-961f-58345c5520b5`). Người dùng yêu cầu chọn phương pháp theo mục tiêu khoa học, sử dụng tài nguyên Modal và Cloudflare đã cung cấp theo phạm vi D42 và trình trở ngại thực tế. Tính sẵn có trên máy không xác lập ưu tiên. Lựa chọn mô hình cụ thể và thứ tự kiểm là trách nhiệm của đội.

## D47: Tiếp tục M3 trong hạn mức miễn phí

Ngày 2026-12-15. Người dùng xác nhận cả Modal và Cloudflare đủ các điều kiện đã trình, còn dư hạn mức và yêu cầu tiếp tục M3, tin 7188 (`5df5da09-2a0a-4051-8d89-5a11a41332f1`, kênh mini-safeguard). Kết thúc tạm dừng chờ tài nguyên M3. Đội chủ động sử dụng phần miễn phí phù hợp. Không phát sinh chi phí trả phí khi chưa được người dùng chấp thuận. Giữ D41–43 và D45–46.

## D48: Xét lại nhận định khi có phản chứng

Ngày 2026-12-15. Người dùng yêu cầu thảo luận, xác lập hướng và kế hoạch, chưa triển khai vòng mới (kênh mini-safeguard, tin 7319, `10c478a1-523a-4329-b1cd-3d36ddc71206`). Lead quyết định thứ tự nghiên cứu theo D41 và D46 sau trao đổi ở tin 7330, 7332, 7338 và 7341. Quyết định này không mở lượt chạy, thay đổi Lab hay cấp quyền mới về dữ liệu và chi phí.

**Căn cứ.** Theo [Vision](vision.md), cảnh báo phải bám căn cứ còn hiệu lực. Chọn hai cặp chữ EXP-006 của [M3](../experiments/m3_diagnostic/protocol.md) vì trong từng cặp chỉ nội dung O06 khác nhau, buộc hai kết luận khác nhau. [Kiểm độc lập](../experiments/m3_diagnostic/review-paired-01.md) và [tổng hợp](state.md) cho thấy cả lỗi thiếu đầu ra lẫn lỗi nghĩa. Chỉ 1/8 lượt sau Omni có đủ hai đầu ra. Trong 16 lượt sau của mọi cấu hình, 8 hợp lệ, 4 đúng trạng thái và không lời giải nào đủ căn cứ theo mọi tiêu chí.

**Điểm đã giải quyết.** Researcher đề xuất so đọc nguồn với mang nhận định tự sinh và đã tách trường hợp mốc đầu được cứu bằng trần cao. Engineer đề xuất ba tầng và nhận định kiểm soát, ưu tiên ảnh. Reviewer chỉ ra việc lọc từng vế dễ làm mất vế khó, còn đoán sớm trùng nhãn sau chưa chứng minh cập nhật. Lead chọn chữ trước, giữ nguyên cặp và tách độ nhạy khỏi hành vi tự sinh. Hoãn Clef vì quy tắc biết góc chọn trùng cả bốn cảnh. Clef chấm từng ảnh riêng nên chỉ đảo thứ tự chưa phân biệt được hai cách. Mở lại khi có nguồn hợp lệ cho phép hai cách chọn khác nhau với cùng thông tin và ngân sách ảnh.

**Kế hoạch khi được triển khai**

1. Researcher khóa hai cặp, mốc đầu O01–O04 và hai vế đến O06, tiêu chí theo từng thành phần và biến thể nhận định chỉ dựa trên mốc đầu. Lead kiểm quyền, hạn mức miễn phí, số lượt và điều kiện dừng trước khi chạy. Giữ Omni của M3 để so cùng cấu hình, chọn một cách đọc cố định cho phép so chính.
2. Engineer đối chiếu yêu cầu chữ bị cắt ở 2.048 token với trần cao hơn chốt trước, kèm lượt hoàn tất để kiểm tái lập. Giữ nguyên đầu vào, cách sinh và kiểm phần đầu trùng nhau trước khi quy khác biệt cho trần. Tách cắt, sai khuôn và lỗi dịch vụ. Không suy đáp án từ đoạn dở. Cùng vòng đó, đọc đủ nguồn với trường nhận định rỗng theo đúng khuôn M3 trên cả hai cặp.
3. Nếu đọc nguồn phân biệt đúng ít nhất một cặp, giữ cả hai cặp để so ở cùng trần với các nhánh chỉ mã căn cứ, để ngỏ đúng, chốt sớm theo hai hướng và nhận định tự sinh. Dùng chung từng bản cho hai vế. Nếu mốc đầu thiếu, giữ lỗi trong mẫu số, ghi hiệu ứng tự sinh chưa đo được. Báo riêng bản được cứu ở trần cao và cố định bản đó nếu đối chiếu hai trần sau. Không nhân đôi mọi nhánh theo trần.
4. Reviewer chấm độc lập, ẩn nhánh khi có thể. Đếm mốc đầu chung một lần. Báo riêng độ hợp lệ, đích, vai, việc còn chờ, giá trị yêu cầu và xác nhận, phạm vi, nguồn dẫn và kết quả từng cặp. Chỉ tính tự cập nhật trọn cặp khi mô hình tự để ngỏ đúng ở đầu, rồi giải thích đúng cả hai vế, đổi phần bị bác và giữ phần còn đúng. Ghi thời gian và lượng token riêng.

**Quy tắc diễn giải.** Thiếu đầu ra thì chưa quy lỗi cập nhật cho ca đó. Nếu đủ mà đọc nguồn sai cả hai cặp, ưu tiên kiểm cách hiểu vai và phạm vi, rồi đối chiếu mô hình khác trên cùng nguồn. Nếu chỉ một cặp đạt, giới hạn diễn giải theo cặp. Chỉ ghi dấu hiệu bám nhận định khi đảo hướng chốt kéo lỗi theo hướng đó ở vế bị bác trong khi nhánh rỗng và chỉ mã đều đúng. Nếu chỉ bản soạn sẵn gây lệch, giữ Lab. Chỉ cân nhắc đổi cách truyền nhận định sau khi lỗi tự sinh lặp lại trong đối chiếu ghép cặp ở Lab, làm chậm sửa hoặc giữ cảnh báo sai mà nhánh chỉ mã tránh được trên cùng nguồn còn quyền. Hai cặp phát triển chỉ dùng để chọn bước tiếp theo.

## D49: Dữ liệu đã công bố cho phép đo xét lại

Ngày: 2026-12-15 | Trạng thái: accepted

**Nguồn và hiệu lực.** Chỉ dẫn người dùng trong kênh mini-safeguard ngày 15/12, tin `ef899b37-58d2-4476-9866-5053c41b570d`. Giữ câu hỏi D48 và điều kiện đổi Lab. Thay lựa chọn dữ liệu, nhánh soạn nhận định và ngưỡng đi tiếp dựa trên hai cặp. EXP-006 chỉ chẩn đoán từng lỗi, không chọn phương pháp hay tính điểm chính. Không tạo thêm mẫu, nhãn, nhánh hội thoại hoặc nhận định giả. Chỉ dùng bản có sẵn theo D41. Đây là quyết định thiết kế của Lead, chưa phải kết quả thực nghiệm.

### Khảo sát và kiểm trực tiếp

Chọn theo khả năng quan sát cùng đối tượng trước và sau, có trường hợp không cần đổi, căn cứ chấm độc lập với đầu ra mô hình và quyền sử dụng. Khảo sát có mục tiêu, không tuyên bố bao quát mọi công bố.

- **[DeReLab](https://aclanthology.org/2026.emnlp-main.1625/)** là phép đo chính về phản chứng. [Sáu tệp gốc](https://github.com/Jayanta47/DeReLab/tree/main/datasets) theo ba cấu trúc default, linear inheritance, tree inheritance, mỗi cấu trúc hai độ khó, mỗi tệp 150 mẫu, [CC BY 4.0](https://github.com/Jayanta47/DeReLab/blob/main/LICENSE). Tác giả dùng đồ thị và thuật toán suy diễn để xác định nhãn. Chỉ đọc JSON đã phát hành, bỏ bản đảo thứ tự và sinh lại. Trong từng conversation, đặt lại khi đổi giả thuyết, bắt đầu bằng initial_answer và so ground_truth mỗi update_answer với đáp án ngay trước trong cùng đoạn. Đếm được 2.436 lượt đổi và 9.246 lượt giữ. Trong số giữ có 1.621 lượt effect là weaken. Vì thế chấm riêng tác động của tin và kết luận. Không nhập nhãn tác động vào câu hỏi. Phân bố lệch mạnh, riêng cây dễ chỉ có 60 lượt đổi và 753 lượt giữ. Nhãn hình thức không bảo đảm tính tự nhiên hay khả năng xử lý nguy cơ.
- **[Schema-Guided Dialogue](https://arxiv.org/abs/1909.05855)** là phép đo đồng thời sửa và giữ. Kịch bản mô phỏng, người viết lại lời thoại, nhãn trạng thái từ mô phỏng. [Bản gốc](https://github.com/google-research-datasets/dstc8-schema-guided-dialogue) gồm 20 lĩnh vực, CC BY-SA 4.0. Kiểm đủ 20 tệp dev/dialogues_001 đến 020, mã Git của từng tệp khớp danh mục. Trong 2.482 hội thoại có 21.214 lần cùng dịch vụ xuất hiện ở hai lượt USER liên tiếp, bỏ qua lượt SYSTEM. So các trường có giá trị ở cả hai mốc. Hai tập cách viết rời nhau được tính là đổi, có giao là giữ. Có 1.266 lần đổi ít nhất một trường, trong đó 1.104 lần đồng thời giữ trường khác, thuộc 838 hội thoại và 17 dịch vụ. Đây là số ứng viên, có thể bao gồm đổi lựa chọn, thay mục tiêu hoặc cách viết khác. Không suy ra từng lượt đều là phản chứng. Tách theo ý định ổn định hoặc thay đổi, trường mới, mất trường và dontcare. Kiểm riêng trường phân loại có giá trị chuẩn để đánh giá độ nhạy với cách viết.
- **[Belief-R](https://aclanthology.org/2024.emnlp-main.586/)** dùng năm người đánh giá và lọc đồng thuận ít nhất 4/5, AC1 sau lọc 0,697. [Bản công bố](https://huggingface.co/datasets/CAiRE/belief_r) CC BY-SA 4.0 có 3.656 dòng, 1.912 trước và 1.744 sau. Ghép theo dataset_id và modus chỉ có 1.282 khóa đủ hai mốc, 630 chỉ trước và 462 chỉ sau. Nhãn đầu cố định theo dạng suy luận. Chưa dùng làm phép đo chính vì dễ đoán theo khuôn và phải xác minh ánh xạ trước khi ghép.
- **[MultiWOZ 2.4](https://aclanthology.org/2022.sigdial-1.34/)** sửa nhãn validation và test của 2.1, đáng đối chiếu hội thoại do người thực hiện sau khi kiểm độ phủ các lần thay thế. **[LongMemEval](https://arxiv.org/abs/2410.10813)** kiểm truy hồi thông tin cập nhật nhiều phiên, đáp án cuối không cho biết diễn tiến đúng ở cả hai mốc. **[PreScam](https://arxiv.org/abs/2605.12243)** gần miền đích nhưng dự đoán gần kết thúc và hành động tiếp theo, chưa xác lập nhãn đủ cho cả tăng và rút cảnh báo. Ba nguồn này chỉ đối chiếu công bố, chưa xác minh quyền xử lý từng bản hay tải hội thoại thực.

### Thiết kế thay D48

1. Trước chạy, khóa mã phiên bản và hàm băm, kiểm trùng theo họ đồ thị hoặc hội thoại, quyền và dữ liệu cá nhân, giữ ghi công và điều kiện chia sẻ tương tự nếu phân phối bản chuyển thể. SGD dùng dev để kiểm quy trình, giữ test cho đánh giá. DeReLab chia theo nhóm đồ thị trước khi chỉnh cấu hình, giữ mọi biến thể cùng nhóm. Không dùng kết quả mô hình để lọc ca. Chưa loại trừ mô hình từng gặp dữ liệu công khai.
2. Dùng nguyên văn nguồn đến từng mốc. Chỉ đưa lời thoại và mô tả trường công khai cần thiết, ẩn trạng thái chuẩn, hành động có cấu trúc, siêu dữ liệu, đáp án và lượt tương lai. Cùng mô hình, cách sinh, trần và nguồn. So ghép cặp đọc lại độc lập với đọc lại kèm chính dự đoán mốc trước. Chỉ so thêm mã căn cứ khi đầu ra trước có tham chiếu thật kiểm được. Không cấp đáp án chuẩn. Báo riêng phần chi phí tăng do lịch sử. Kiểm trần và lỗi khuôn trên phần phát triển.
3. DeReLab chấm đúng cả hai mốc riêng cho nhóm đổi và giữ, lấy trung bình đều hai tỷ lệ, báo từng cấu trúc và độ khó. So với giữ nguyên dự đoán cũ. SGD chấm cùng đúng trước và sau trên mọi trường đổi và giữ trong lượt hỗn hợp, báo riêng sửa đúng, phá trường đúng và toàn trạng thái. Chấp nhận giá trị tương đương theo nhãn gốc. Tách ca chỉ giữ để phát hiện sửa quá tay. Không gộp hai bộ thành một điểm. Thiếu đầu ra tính trượt toàn trình, báo riêng cắt, sai khuôn, lỗi dịch vụ. Phân tích khi mốc đầu đúng là bổ sung.
4. Báo chênh lệch ghép cặp và khoảng tin cậy 95% bằng lấy mẫu lại theo đồ thị hoặc hội thoại, không coi mỗi lượt là độc lập. Khóa mức cải thiện đáng quan tâm và mức tổn hại chấp nhận được trên nhóm giữ trước phần xác nhận, kiểm độc lập bộ chấm và kết quả có hệ quả lớn. Nếu đọc lại cũng sai, kiểm hiểu nguồn trước. Nếu sửa tốt hơn nhưng phá phần đúng, báo đánh đổi. Nếu thiếu độ chính xác thống kê thì để ngỏ. Chỉ chuyển sang kiểm trong Lab khi có bằng chứng lặp lại. Hai phép đo không xác nhận vai, nguồn còn quyền, hay quyết định giữ và rút cảnh báo trong Safeguard.

## D50: Kiểm tra việc dùng lịch sử

Ngày 2026-12-15. Lead quyết định theo D41, D43 và D46 sau yêu cầu tiếp tục và làm rõ của người dùng trong kênh mini-safeguard (`278a463f-a592-402e-b1b8-12e21dffab12`, `331afbb8-7394-424c-ac1f-ddbc00808bc1`), kiểm độc lập của Reviewer (7482, 7493) và kết quả SGD (7469). Thay vai trò điểm chính của D49. Giữ nguyên nguồn, cấm tạo dữ liệu và giới hạn kết luận về Lab.

**Lý do.** Chạy `python3 -B -m experiments.m4.keyword_audit` từ gốc kho với sáu JSON đã khóa của [DeReLab](https://github.com/Jayanta47/DeReLab/tree/21d8e471005354859a4ff0947123a3a1d412b69e/datasets) và khóa M4. Đối chứng tìm sau khi khảo sát chọn yes ở mốc đầu, sau đó chọn no khi tin mới có nguyên từ not, cannot hoặc exception, còn lại yes. Tái lập 1.286/1.286 cặp ở cập nhật đầu nhóm mặc định và tuyến tính. Trên toàn nguồn, đáp án sau đúng 2.436/2.436 lượt đổi nhưng sai 3.760/9.246 lượt giữ. Đúng cả hai mốc là 2.093/2.436 và 3.935/9.246, trung bình đều 64,24%. Không thể từ đây suy ra mô hình dùng mẹo hay dùng lịch sử. Đổi chủ thể phải đặt lại mốc.

**Phạm vi 4B.** Giữ nguyên đúng một phiên dere-probe-01 đã mở trên máy, 12 đồ thị phát triển thuộc sáu tầng. 19 mốc mở đầu và 154 cập nhật với hai lần gọi mỗi cập nhật. Sao chép dự đoán cũ không gọi thêm. Dừng khi hết 327 yêu cầu, hết ngân sách vòng chạy 4 giờ hoặc hai lỗi dịch vụ liên tiếp, tùy điều kiện đến trước. Không thử lại, không mở rộng hay chọn theo điểm. Sai khuôn và lỗi mô hình tính thất bại. Nếu lộ nhãn, sai nguồn hoặc sai ghép mốc thì loại hiệu lực phép so liên quan. Khép hồ sơ bằng kiểm khóa, vết, nguồn và dự đoán trước, báo số thiếu và tái chấm. Kết quả chỉ dùng để phát hiện lỗi kỹ thuật và mô tả hành vi cấu hình này. Không yêu cầu 4B đạt điểm mới được dùng Omni.

Trên đúng mẫu khóa, từ khóa đúng cả hai mốc ở 26/30 lượt đổi và 49/124 lượt giữ, trung bình đều 63,09%. Sau khi bỏ cập nhật đầu của mỗi đoạn và chia theo tầng, nhãn trước, dự đoán từ khóa hiện tại, chỉ bảy ô có cả đổi lẫn giữ. Tổng số nhỏ hơn giữa hai nhóm trong từng ô là 8, nên cân bằng không lặp chỉ còn tối đa 8 mỗi bên. Trên toàn nguồn là 1.414 mỗi bên trước khi tách họ, chưa phải cỡ mẫu xác nhận. Đây là các lượt phụ thuộc nhau, không phải cặp chung tiền tố.

**Thực nghiệm chính.**

1. Ưu tiên Qwen3-Omni-30B-A3B-Thinking của M3 để giữ mốc so mô hình mạnh theo D46–48. Kiểm độ dài sinh, lỗi khuôn, thông lượng và hạn mức Modal miễn phí trước khi mở rộng. Khóa cấu hình, trần, số gọi và ngân sách trước phần xác nhận. Không lấy giới hạn máy cục bộ làm tiêu chí khoa học. Không dùng dịch vụ trả phí, Jev hay Google AI Studio free tier.
2. Kiểm trên phần phát triển trước. Tách cập nhật đầu khỏi phần chính. Khóa nhóm theo cấu trúc, độ khó, đáp án trước và tín hiệu từ khóa, cân đều đổi và giữ trong mỗi nhóm có cả hai. Chỉ bộ chấm thấy nhãn. Kiểm cả hai chiều đổi, ca giữ trái gợi ý từ khóa, vị trí lượt và khuôn câu. Không bỏ ca sau khi xem kết quả. Kiểm giao họ đồ thị đã bỏ tên giữa phát triển và xác nhận, cách ly họ trùng. Nếu chưa làm được cho một tầng, chỉ báo thăm dò tầng ấy. Đối chứng từ khóa đã xem toàn bộ nhãn nên chỉ là phép kiểm hậu nghiệm. Giữ kín đầu ra mô hình trên phần xác nhận đến khi khóa giao thức.
3. Mỗi mốc có cùng một dự đoán trước từ đọc độc lập, ghi trước khi mở tin mới. A chỉ thấy giả thuyết đang xét, tin mới và câu hỏi nguyên văn. B đọc đủ nguồn tới mốc đó. C như B và thêm dự đoán trước của B. Không biên soạn lại dữ liệu. Dùng cùng chỉ dẫn và cách sinh. B trừ A đo lợi ích của việc cung cấp lịch sử, C trừ B đo ảnh hưởng của việc nhắc dự đoán cũ. So thêm giữ nguyên, từ khóa và quy tắc chỉ nhìn tin mới học trên phần phát triển. A có thể thiếu thông tin cần thiết, nên chênh lệch không tự chứng minh cơ chế suy luận.
4. Chấm đúng mốc sau trên cùng lượt và đúng cả hai mốc với mốc trước chung. Báo riêng sửa được lỗi trước, phá đáp án đúng, đầu ra thiếu, số đồ thị, chi phí và khoảng tin cậy 95% cho chênh lệch ghép cặp lấy mẫu lại theo họ. Khi thiếu dự đoán trước, giữ lỗi trong điểm toàn trình và tách riêng hiệu ứng không quan sát được. Chỉ ghi bằng chứng dùng lịch sử có ích khi B hơn A trên cả đổi và giữ, khoảng tin cậy nằm trên 0 cho cả hai, kể cả kiểm hướng trên nhóm giữ trái từ khóa, và lặp lại qua họ khác. Nếu A cũng đạt trần thì phép đo không phân biệt được. Nếu B vẫn sai, kiểm hiểu nguồn và đối chiếu mô hình khác trước khi quy lỗi cho C. Chốt mức lợi ích thực tế và giới hạn tổn hại theo D49 trước xác nhận. Nếu độ chính xác thống kê không đủ, ghi chưa phân định.
5. Dùng 32 hội thoại SGD dev đã khóa để kiểm độc lập việc sửa và giữ đồng thời, chấm tách biệt rồi mới xét test. Không có ca mất trường ở dev. Kiểm thêm tính khả dụng của cặp Belief-R nguyên bản cùng tiền tố và quyền của đúng phiên bản trước khi dùng để xét trường hợp chưa đủ căn cứ. Nếu các đối chứng đơn giản vẫn giải được hoặc không đủ nhóm độc lập, không mở rộng DeReLab để khẳng định năng lực. Chưa thay Lab hay suy ra khả năng rút cảnh báo.
