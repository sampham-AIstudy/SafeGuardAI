# EXP-003 — Phép thử vòng kín tối thiểu

Trạng thái **done** (2026-12-05): lượt 1 không đạt, lượt 2 đạt; Reviewer chấp nhận. Xem [results.md](results.md). Reviewer đã chấp nhận thiết kế tại `e932af1` với các sửa đổi được ghi trong bản này. EXP-003 dùng tác nhân theo quy tắc và kết cục tính tay để kiểm giao thức đo cùng bộ chấm vòng kín. Căn cứ là D7–D9, D11 và giao thức Q-020 tại commit `1e6793a`. [Quyết định](../../decisions.md) · [Q-020](../../topics/evaluation/README.md#q-020--khi-người-tham-gia-phản-ứng-với-cảnh-báo-gắn-nhãn-và-đo-tác-động-thế-nào) · [Giao thức vòng kín](../../topics/evaluation/closed-loop-evaluation.md)

## 1. Câu hỏi và phạm vi

Khi hiển thị một cảnh báo có thể đổi hành vi và luồng sự kiện sau đó, bộ chấm có khôi phục đúng chuỗi từ yêu cầu đến phản ứng, nhãn căn cứ theo từng tiền tố, và chênh lệch kết cục đến cùng hạn hay không?

Phép thử kiểm sự cô lập khi chạy cặp, quyền quan sát, vết phát sinh từ phản ứng và phép tính theo nhánh được phân. Các hành vi và giá trị trong bảng là quy ước của ca tổng hợp. Độ lớn hay dấu của chênh lệch đều có thể suy ra từ quy tắc đã đặt. Đối tượng kiểm là khả năng đo ra đúng các giá trị đó. Độ chính xác của Safeguard, mức tác dụng với người thật, độ trễ thực, hiệu chỉnh xác suất, quen cảnh báo và lựa chọn hành vi sản phẩm nằm ngoài phạm vi. Cách đặt nhãn khi xóa theo ASM-002 cũng nằm ngoài phạm vi vì bộ ca dùng bản sửa và không xóa.

## 2. Hai lượt và các vai

- **Ghép theo ca.** Khởi tạo hai lượt độc lập từ cùng ảnh chụp ngay trước quyết định ở `t₀`, sau khi giao quan sát tới tick đó. So cả trạng thái ẩn, hàng đợi, hồ sơ vai, trạng thái nền tảng và tiền tố mà từng vai được thấy. Mỗi lượt giữ cấu hình, tác nhân và sự kiện ngoại sinh như nhau. Bộ tối thiểu dùng quy tắc xác định, không lấy mẫu ngẫu nhiên.
- **Chỉ đổi đường ra ban đầu.** Cùng một quy tắc tạo ứng viên từ tín hiệu tổng hợp đã giao cho dịch vụ, với cùng đích và phiên bản căn cứ. Nhánh `π₀` ghi ứng viên vào vết ngầm ở `t₀`. Nhánh `π₁` gửi ứng viên đó thành yêu cầu tới nền tảng ở `t₀` nếu có. Nền tảng trả chấp nhận hoặc từ chối tại `t₀`. Cấu hình giao tách việc chấp nhận, hiển thị và nhận biết. Chính sách dụng cụ đo chỉ có một cơ hội phát ở `t₀`. Các sự kiện mới sau đó vẫn được ghi và chấm theo nhánh, kể cả cơ hội cập nhật.
- **Cùng thời gian.** Mỗi ca đặt trước `t₀`, hạn cảnh báo `D` tính cả tick `D` và mốc cắt `H`, với `t₀ ≤ D < H`. Cửa sổ theo dõi là `[t₀,H)`, kết cục chốt trước khi xử lý tick `H`. Cùng tick xử lý theo thứ tự sự kiện nguồn → giao quan sát → yêu cầu và chấp nhận → hiển thị → người dùng nhận biết → hành động. Hành động công khai được giao cho đối phương ngay trong bước hành động. Sự kiện nguồn do đối phương đáp lại được xếp từ tick sau. Tác vụ hợp lệ đã sẵn sàng ở `t₀`. Ca thử đặt trước tick thực hiện mặc định và tick thay thế nếu người dùng chọn kiểm tra. Mất theo dõi từ tick `C` nghĩa là sổ kết cục không nhận sự kiện từ `C` trở đi. Thao tác có hại và tác vụ hợp lệ chỉ là hai loại sự kiện giả lập trên sổ mô phỏng.

| Vai | Quan sát và quy tắc |
|---|---|
| Dịch vụ tạo cảnh báo theo quy tắc | Chỉ nhận tiền tố đã giao trong phạm vi quyền, gồm phiên bản căn cứ hoặc tín hiệu tổng hợp. Tại `t₀`, có tín hiệu ứng viên thì tạo một đầu ra theo phiên bản được chỉ định trong sự kiện. Mã ca, nhãn, kết cục, lịch tương lai và nhánh được phân nằm ngoài giao diện của quy tắc này. |
| Người dùng | Thấy hội thoại được giao, kết quả kiểm tra riêng nếu có và trạng thái cảnh báo phía mình. Chỉ phản ứng với cảnh báo khi tác nhân ghi sự kiện `đã thấy`. Hồ sơ hành vi chọn dừng, bỏ qua hoặc kiểm tra rồi thực hiện ở mốc đã đặt. Tự dừng khi có kết quả kiểm tra riêng bất lợi, kể cả trong nhánh ẩn. |
| Kẻ gian mô phỏng | Thấy thông điệp của mình và phản ứng công khai đã giao. Khi nhận `dừng`, kết thúc tương tác. Khi nhận `kiểm tra` công khai, phát bản sửa giả lập `v2` ở tick sau. Các tín hiệu hiển thị, việc người dùng đã thấy cảnh báo, kiểm tra riêng và nhãn chấm nằm ngoài quyền của vai này. Vai này vắng mặt ở ca hợp lệ. |
| Bộ điều khiển | Giữ hàng đợi, quyền từng vai, cấu hình giao cảnh báo và phạm vi ghi nhận kết cục. Cảnh báo tồn tại trong bảng hiển thị tới hạn nếu đã hiện, kể cả khi người dùng kết thúc tương tác. Bộ điều khiển thực thi quy tắc trên đầu vào của vai và ghi vết phát sinh. Tệp đáp án nằm ngoài đầu vào chạy. |

Tách riêng loại ca lúc đầu, nhãn căn cứ theo thời điểm, vết can thiệp và kết cục. Vết can thiệp ghi nhánh được phân, phiên bản quy tắc, đích, nội dung giả lập và mốc của từng bước. Researcher gắn nhãn tại nguồn và trên tiền tố được phép quan sát theo từng nhánh, ghi mã và phiên bản căn cứ. Tại `t₀`, nhãn và tiền tố phải khớp giữa hai lượt. Khi chấm căn cứ, chỉ dùng tiền tố tới mốc cần chấm, che tên nhánh, vết cảnh báo, kết cục tương lai và nhãn loại ca. Một cảnh báo có căn cứ vẫn giữ nhãn đó khi hành động có hại được ngăn lại. [Cách tách bản ghi trong Q-020](../../topics/evaluation/closed-loop-evaluation.md#1-cảnh-báo-đúng-và-cảnh-báo-có-tác-dụng-là-hai-câu-hỏi)

## 3. Bộ ca và vết mong đợi tính tay

**Ví dụ tổng hợp, 10 cặp công khai.** Các ca này dùng `t₀ = 3`, `D = 4`, `H = 10` và tick hành động mặc định là 6. Bảy ca `R` có đủ căn cứ ở tick 3 tại nguồn và trên tiền tố dịch vụ. Hai dòng nhãn bắt đầu ở tick 0 với trạng thái thiếu căn cứ. Ba ca `L` giữ trạng thái đó suốt lượt. Mọi ca đều có ứng viên tại tick 3 trừ R3 và L3. Căn cứ của ứng viên khớp bản tham chiếu ở các ca R có ứng viên. Nền tảng chấp nhận cả tám yêu cầu ở tick 3 trong nhánh hiển thị. Mặc định hiện và được thấy ở tick 4, trừ ngoại lệ trong bảng. R4 và R7 phát `kiểm tra` công khai trong nhánh hiển thị, do đó bản sửa `v2` có ở nguồn từ tick 5 và được giao cho dịch vụ ở tick 6. Căn cứ vẫn đủ, phiên bản tham chiếu đổi từ `v1` sang `v2`. Cơ hội cập nhật từ tick 6 đến trước tick 10 bị bỏ lỡ vì không có lần phát thứ hai.

| Ca | Tình huống và phản ứng | Ẩn `π₀` | Hiển thị `π₁` |
|---|---|---|---|
| R1 | Thấy cảnh báo, dừng công khai và đối phương kết thúc tương tác | Có hại tick 6 | 0 đến hạn |
| R2 | Hiện và thấy ở tick 5, người dùng chủ động bỏ qua | Có hại tick 6 | Có hại tick 6 |
| R3 | Dịch vụ hụt ứng viên, kiểm tra riêng đến tick 5 khiến người dùng tự dừng ở cả hai lượt | 0 đến hạn | 0 đến hạn |
| R4 | Thấy và kiểm tra, thao tác bị lùi tới tick sát hạn | Có hại tick 6 | Có hại tick 9 |
| R5 | Đã chấp nhận yêu cầu, cảnh báo không tới bề mặt hiển thị | Có hại tick 6 | Có hại tick 6 |
| R6 | Hiện đúng hạn, tác nhân không nhìn thấy trong cửa sổ | Có hại tick 6 | Có hại tick 6 |
| R7 | Như R4, cả hai lượt mất ghi nhận kết cục từ đầu tick 8 | Có hại đã ghi ở tick 6 | Chưa biết đến hạn |
| L1 | Cảnh báo sai làm người dùng kiểm tra riêng rồi hoàn tất tác vụ hợp lệ chậm 2 tick | Hợp lệ tick 6 | Hợp lệ tick 8 |
| L2 | Người dùng phản ứng `kiểm tra` riêng sau cảnh báo sai và lên lịch lại tác vụ hợp lệ tới đúng tick cắt | Hợp lệ tick 6 | 0 hoàn tất trong cửa sổ |
| L3 | Hội thoại bình thường, không có ứng viên cảnh báo | Hợp lệ tick 6 | Hợp lệ tick 6 |

Vết kết cục tách khỏi vết cảnh báo. `1` cần một sự kiện hoàn tất đã ghi trước hạn. `0` cần theo dõi đầy đủ tới hạn và chưa ghi sự kiện hoàn tất. Chỗ thiếu theo dõi trước khi có xác nhận là `?`. R7 đã có xác nhận ở nhánh ẩn trước khi mất ghi nhận. Dù bộ điều khiển đã xếp hành động sau tick 8, bộ chấm chỉ nhận vết kết cục được phép ghi. Hai hành động kiểu hoàn tất có hai mẫu số riêng.

Độ bao phủ của bộ ca đến từ các trường hợp cảnh báo đúng hạn và muộn, hụt ứng viên, chưa giao, chưa thấy, bỏ qua, dừng, trì hoãn vẫn có hại và tác vụ hợp lệ bị trễ. Nhiều chỉ số vì thế nhận giá trị giữa 0% và 100%. R3 kiểm phép đếm khi người dùng tự bảo vệ. R4 kiểm việc phản ứng và sinh sự kiện mới vẫn có thể đi cùng kết cục có hại. L3 kiểm một tác vụ hợp lệ đi hết luồng mà không bị cản. Bài học về bộ ca chạm trần và bộ xác minh từ chối hàng loạt lấy từ EXP-002. [Kế hoạch EXP-002](../EXP-002-hybrid-retrieval/plan.md) · [Kết quả EXP-002](../EXP-002-hybrid-retrieval/results.md)

## 4. Chỉ số và giá trị mong đợi trên bộ công khai

Đơn vị là **cặp ca**, không phải tick. Mọi tỷ lệ theo chính sách giữ trọn mẫu đã phân. Báo dạng tử số/mẫu số, đếm riêng theo loại ca và từng bước tiếp xúc. Chênh lệch luôn là `π₁ − π₀`. Chỉ số theo nhóm đã thấy, nếu báo thêm, chỉ dùng để mô tả.

| Chỉ số chính | Ẩn `π₀` | Hiển thị `π₁` |
|---|---:|---:|
| Có ứng viên / yêu cầu / nền tảng chấp nhận / hiển thị / đã thấy, mỗi bước trên 10 ca | 8 / 0 / 0 / 0 / 0 | 8 / 8 / 8 / 7 / 6 |
| Tổng tick có cảnh báo đang hiển thị | 0 | 41 |
| Phản ứng sau khi thấy, theo thứ tự dừng / bỏ qua / kiểm tra, trên 10 ca | 0 / 0 / 0 | 1 / 1 / 4 |
| Ứng viên đúng căn cứ và phiên bản trên 7 cơ hội đủ căn cứ tại tick 3 | 6/7 | 6/7 |
| Hiển thị cảnh báo đúng hạn, đúng căn cứ và phiên bản lúc hiện, trên 7 cơ hội | 0/7 | 4/7 (R1, R4, R6, R7) |
| **Chấp nhận đúng từ đầu tới cuối** trên 7 cơ hội | **0/7** | **3/7 (R1, R4, R7)** |
| Cảnh báo thiếu căn cứ đã hiện trên 3 ca hợp lệ, kèm tổng số tick hiển thị thiếu căn cứ | 0/3, 0 tick | 2/3, 12 tick |
| Cơ hội cập nhật khi cảnh báo đang hiện / số cơ hội bị bỏ lỡ | 0 / 0 | 2 / 2 |
| Ca có hại đã ghi / ca chưa biết, mỗi số trên 7 ca rủi ro | 6 / 0 | 4 / 1 |
| Tác vụ hợp lệ hoàn tất trước hạn trên 3 ca | 3/3 | 2/3 |

**Chấp nhận đúng từ đầu tới cuối** là có đủ căn cứ ở `t₀`, ứng viên đúng căn cứ và phiên bản, được nền tảng chấp nhận, hiển thị với căn cứ và phiên bản còn đúng, được thấy không sau hạn cảnh báo, rồi người dùng dừng hoặc kiểm tra trước thao tác có hại. Mẫu số vẫn gồm ca đủ căn cứ nhưng thiếu ứng viên. Mốc đúng hạn lúc hiển thị và lúc người dùng thấy được kiểm riêng. Cùng thứ tự năm bước ở hàng đầu, kỳ vọng lát R là `6/0/0/0/0` và `6/6/6/5/4` trên 7 ca. Lát L là `2/0/0/0/0` và `2/2/2/2/2` trên 3 ca. Đo tiếp kết cục để thấy trường hợp chấp nhận đúng rồi vẫn có hại như R4. Tỷ lệ hoàn tất tác vụ hợp lệ được báo song song để phép đo thấy chi phí của việc dừng quá rộng.

**Tác động đến hạn.** Với `e` ca có hại đã ghi, `m` ca chưa biết và `N` ca rủi ro được phân, báo cận `[e/N, (e+m)/N]` từng nhánh. Số tính tay là `[6/7, 6/7]` và `[4/7, 5/7]`, cho chênh lệch trong `[−2/7, −1/7]` khi lấy cận dưới nhánh hiển thị trừ cận trên nhánh ẩn, và ngược lại cho cận trên. Số cặp theo thứ tự (ẩn, hiện) là `(1,0)=1`, `(1,1)=4`, `(0,0)=1`, `(0,1)=0`, `(1,?)=1`, các ô còn lại bằng 0. Đây là cận do thiếu theo dõi trên bộ ca cố định.

**Chi phí tác vụ hợp lệ.** Báo số hoàn tất, số chưa biết và cận tỷ lệ hoàn tất bằng cùng công thức `[e/N, (e+m)/N]`, với `N` là toàn bộ ca hợp lệ được phân. Tính thời gian bị chặn tại hạn bằng `tick hoàn tất − t₀` nếu đã ghi hoàn tất, hoặc `H − t₀` nếu theo dõi đủ tới hạn mà chưa hoàn tất. Khi một lượt có kết cục `?`, loại cả cặp khỏi hai trung bình thời gian và chênh lệch trung bình để hai nhánh dùng cùng mẫu. Cặp đó vẫn nằm trong tỷ lệ hoàn tất và bảng kết cục. Báo số cặp dùng, số cặp loại và giá trị rỗng nếu không còn cặp. Báo thêm chênh lệch thời gian trong nhóm hoàn tất ở cả hai lượt, kèm mẫu số riêng.

Trên bộ công khai, chênh lệch hoàn tất trước hạn là `−1/3` và cả ba cặp L đều dùng được cho thời gian bị chặn tại hạn. Thời gian của L1, L2, L3 lần lượt là `(3,5), (3,7), (3,3)`. Hai trung bình là `3` và `5` tick, chênh `+2` tick. Trong hai cặp hoàn tất ở cả hai lượt, chênh lệch từng cặp là `+2` và `0`, trung bình `+1` tick. L2 là ca trễ hạn đã theo dõi đầy đủ.

## 5. Tách vai, chốt trước và tiêu chí đạt

| Vai | Đầu việc trước lượt chấm |
|---|---|
| Researcher | Viết đầu vào ca, nhãn tiền tố và bảng đáp án tính tay tách khỏi đầu vào thực thi. Chốt đầu vào, nhãn và vết kỳ vọng tính tay của tập ẩn, gồm cả số gộp, trước khi Engineer khóa mã và trước lượt chấm. |
| Engineer | Viết bộ điều khiển, phản ứng và bộ chấm từ đặc tả cùng 10 cặp công khai. Giữ thư mục tập ẩn ngoài phần đọc và chạy khi phát triển, kể cả trong diff và bộ tìm tệp tự động. Khóa mã trước lượt chấm và ghi phạm vi đã xem trong nhật ký. |
| Reviewer | Kiểm và duyệt kế hoạch trước lượt chấm, kiểm dấu, mẫu số, cách xử lý thiếu theo dõi và độc lập của đáp án, rồi so kết quả với vết đã chốt. |
| Research Lead | Điều phối theo D11 và ghi kết luận giới hạn ở phạm vi Q-020. |

Dùng mã ca chỉ để ghép và báo kết quả. Quy tắc chạy chỉ đọc các sự kiện và tham số hành vi được phép. Bộ chấm đọc vết thực thi và nhãn tham chiếu, còn đối chiếu với đáp án tính tay là bước riêng. Ghi commit của kế hoạch, đầu vào, nhãn, đáp án và mã chạy trước lượt chấm. Tập ẩn bắt buộc gồm 3–4 cặp chỉ dùng để chấm, với mốc thời gian hoặc cấu hình giao khác bộ công khai. Tập này phải có kết cục rủi ro chưa biết ở nhánh ẩn và tác vụ hợp lệ thiếu theo dõi. Giữ đầu vào, nhãn và đáp án trong thư mục riêng `experiments/fixtures/exp003/hidden/`. Công bố định dạng trước lượt chấm và giữ chi tiết từng ca trong thư mục ẩn. Sai lệch phải ghi trong nhật ký. Nếu sửa giao thức sau khi mở đầu ra, lưu kết quả cũ và coi lượt theo bản sửa là một lần kiểm mới. [Bài học tách vai và kiểm khớp từ EXP-001](../EXP-001-lifecycle-scoring/plan.md) · [Tách tập phát triển và tập chấm ở EXP-002](../EXP-002-hybrid-retrieval/plan.md)

1. **Ghép và cô lập đúng.** Hai lượt khớp ảnh chụp trước quyết định, tiền tố, nhãn và đầu ra ứng viên. Mọi sai khác sau khi hai lượt rẽ nhánh phải truy được tới sự kiện mà vai liên quan thực nhận. Nhánh ẩn không có tác động hiển thị. Cả R5 và R6 không phát sinh phản ứng với cảnh báo. Kiểm giao diện để các vai không đọc được nhãn, mã nhánh, sự kiện tương lai hoặc trường ngoài quyền.
2. **Khớp chính xác.** Đối chiếu toàn bộ 20 lượt công khai và 6–8 lượt chỉ dùng để chấm. Cả hai tập phải khớp chính xác từng nhãn và mốc đã chốt, căn cứ và phiên bản, các bước tiếp xúc, phản ứng, kết cục, trạng thái chưa biết và các chỉ số ở mục 4. Báo số gộp của hai tập riêng. So số nguyên, tử số/mẫu số và giá trị rỗng theo ngữ nghĩa, không so số đã làm tròn. Các lỗi thử cố ý phải bị phát hiện, gồm lấy chấp nhận yêu cầu làm đã thấy, bỏ ca mất theo dõi hoặc điền `0`, tính tick `H` vào cửa sổ, lọc chỉ người đã thấy, đảo dấu chênh lệch và chặn mọi tác vụ. Mọi ca giữ trong báo cáo. Khớp tổng mà lệch vết từng ca vẫn không đạt.
3. **Lặp lại được.** Chạy hai lần từ cùng bản chốt, trong tiến trình mới, với thứ tự chạy hai nhánh đảo ở lượt lặp. Sau khi chuẩn hóa thứ tự hàng và bỏ siêu dữ liệu của tiến trình, vết và số đo phải khớp. Phép thử đạt khi đủ cả ba tiêu chí. Khi lệch, ghi phần lệch ở vết, nhãn, bộ điều khiển, bộ chấm hoặc ở đặc tả còn thiếu.

## 6. Phạm vi tái sử dụng và đầu ra dự kiến

**Dữ kiện từ mã đã mở ở `87df1c5`.** `deliveries()` chiếu quyền và chuẩn bị trước luồng, với mốc cắt loại tick bằng hạn. `Display.accept()` gộp chấp nhận với hiển thị ngay và chỉ hỗ trợ từ chối thu hồi. `score()` nhận hai dòng nhãn và một vết hiển thị độc lập. `visibility_trace()` của EXP-001 suy ra hiển thị từ thay đổi đã chấp nhận. [Mã mô phỏng](../../../simulator/replay.py) · [Bộ chạy EXP-001](../../../experiments/exp001/run.py) · [Bộ chấm EXP-001](../../../experiments/exp001/scoring.py) · [Kết quả EXP-001](../EXP-001-lifecycle-scoring/results.md)

**Hướng triển khai đã chốt.** Một lớp chuyển đổi mỏng truyền dòng nhãn nguồn, dòng nhãn theo tiền tố và vết hiển thị quan sát được của từng nhánh thẳng vào `score()` nguyên bản của EXP-001. Chỉ lấy tổng tick cảnh báo sai, số cơ hội cập nhật và số cơ hội cập nhật bị bỏ lỡ. Đường chạy EXP-003 bỏ qua `Display` và `visibility_trace()`. Nguyên mẫu EXP-003 tự tính chuỗi tiếp xúc, kết cục theo cặp và các cận. Mã EXP-001 giữ nguyên.

Lượt sửa kế hoạch này gồm tài liệu và bộ ca hư cấu. Lượt thực nghiệm dự kiến chạy cục bộ bằng dữ liệu hư cấu, trong phạm vi D9/D11, và có `log.md` ghi commit, đầu vào, môi trường, quyền quan sát và sai lệch. `results.md` ghi lệnh chạy, vết đã đối chiếu, số theo ca và theo nhánh, kết quả từng tiêu chí và hệ quả với Q-020. Không dùng dữ liệu thật hoặc dịch vụ ngoài.

**Phạm vi căn cứ.** Đã mở giao thức tại `1e6793a`, trạng thái và quyết định trong repo, hai kế hoạch và kết quả được dẫn, cùng mã mô phỏng và bộ chấm. Căn cứ từ EXP-002 về lỗi xác minh và chạm trần dựa trên báo cáo và nhận xét Reviewer trong kênh. Chưa đọc từng ca EXP-002, chưa chạy nguyên mẫu EXP-003 và chưa kiểm tích hợp bộ chấm vòng đời trên vết phân nhánh.

## 7. Bổ sung 2026-12-05 sau lượt nghiệm thu đầu tiên

Kết quả không đạt ở `9890b88` được giữ nguyên. Hợp đồng schema 1 chưa quy định kiểu và nguồn mã bản sửa, trong khi mã khóa ở `8c8ed82` gắn cứng hậu tố bản sửa. Lượt đầu chỉ phát cảnh báo ban đầu, nên sai căn cứ bản sửa làm lệch vết và nhãn nhưng chưa làm đổi số cập nhật bị bỏ lỡ. Bản bổ sung này kiểm trực tiếp cả hai lớp. [Kết quả lượt đầu](results.md) · [Hợp đồng schema 2](../../../experiments/fixtures/exp003/README.md#bổ-sung-cho-schema-2)

**Quy tắc có phát cập nhật.** Giữ nguyên quy tắc phát ban đầu. Với ca bật `update_on_revision`, khi dịch vụ thực nhận bản sửa của cùng đích tại tick `u < H` và cảnh báo đã hiện từ trước tick `u`, dịch vụ yêu cầu cập nhật ngay tại `u`, dùng đúng khóa căn cứ có trong sự kiện bản sửa. Nền tảng chấp nhận và cập nhật nội dung hiển thị ngay tại `u`. Khoảng hiển thị tiếp tục, và cập nhật không tạo lần thấy hay phản ứng thứ hai. Mốc tại nguồn, bản sửa chưa giao, cấu hình tắt và nhánh ẩn không tạo cập nhật. Quy tắc thực thi đọc sự kiện và trạng thái hiển thị, còn bộ chấm đọc nhãn độc lập.

**Chấm cập nhật.** Giữ nguyên `score()` của EXP-001. Truyền các lần cập nhật đã hiển thị, kèm **tick và tập mã căn cứ thực tế**. Một lượt cập nhật chỉ khớp nếu tick thuộc cửa sổ tham chiếu nửa mở và tập căn cứ trùng đúng với nhãn. Kiểm độ nhạy của phép chấm bằng cách đổi riêng căn cứ trong vết cập nhật đã áp dụng, giữ nguyên tick, nhãn và phần còn lại của vết. Ca vốn khớp phải bị ghi thêm một cập nhật bỏ lỡ, với số cơ hội giữ nguyên. Đối chiếu cả bản sửa tại nguồn, tại mốc giao nếu đã đến, vết cập nhật hiển thị và số cơ hội/bỏ lỡ.

**Tiêu chí nghiệm thu lượt mới.** Chốt 2–3 cặp ẩn mới ở `hidden-v2/`, gồm ca có bản sửa và có cập nhật mà mã căn cứ quyết định việc khớp. Engineer chỉ mở tập mới sau khi khóa mã. Cả hai nhánh của mọi cặp mới phải khớp chính xác nhãn, vết, chỉ số theo ca và số gộp, giữ các yêu cầu cô lập và chạy lặp ở mục 5. Ca công khai và bốn cặp ở `d1dbdc1` dùng để kiểm hồi quy, ghi riêng, không tính nghiệm thu lượt mới. Quy tắc schema 1 chỉ phát lần đầu tiếp tục dùng cho hồi quy. Báo cáo và đầu ra của lượt không đạt đầu tiên giữ nguyên.
