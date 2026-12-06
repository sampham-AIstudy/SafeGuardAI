# EXP-005 — Hệ suy luận tối thiểu có cảnh báo đúng hạn và đủ căn cứ hơn đối chứng từ khóa trên họ lừa đảo giữ lại?

Trạng thái: **planned (draft), bản sửa 4** (2026-12-06, sau lượt chọn R thứ nhất và thăm dò CUDA; xem mục 9); bản sửa 3 (2026-12-06, sau cổng 6.1–6.3 trên tập phát triển v1); bản sửa 2 sau khi Reviewer chấp nhận có sửa (2026-12-06). Reviewer kiểm trước khi viết code chính và trước khi khóa. Kế hoạch khóa sau bước tiền kiểm trên tập phát triển (mục 6); mọi thay đổi sau khóa ghi vào `log.md`.
Quyết định cho phép: D9, D11 (nguyên mẫu nghiên cứu hẹp, dùng một lần; mô hình mã nguồn mở chạy cục bộ; không dịch vụ ngoài, không dữ liệu thật, không chi phí).
Căn cứ: [thiết kế nghiên cứu](../../topics/reasoning/exp005-research-design.md) (`b05d366`), [phương án kỹ thuật](../../topics/reasoning/exp005-technical-options.md) (`d929703`). Câu hỏi thuộc Q-006.
Bí danh: EXP-005, suy luận ra nguy cơ, minimal reasoner, Qwen3, họ giữ lại, held-out families, cảnh báo đúng hạn, suy luan ra nguy co

## 1. Kiểm gì và không kiểm gì

**Câu hỏi.** Trên các họ cơ chế lừa đảo và họ lành tính đối ứng được giữ lại, với cùng tiền tố, cùng ba mốc quyết định và ngưỡng đã khóa, hệ suy luận một lượt có nâng tỷ lệ **cảnh báo đầu tiên đúng hạn và đủ căn cứ** so với đối chứng từ khóa có trích dẫn, mà không tăng gánh nặng cảnh báo sai quá biên?

**Kiểm:** năng lực suy luận ra nguy cơ của một hệ tối thiểu trên hội thoại tiếng Việt hư cấu, dạng văn bản, vòng hở.

**Vì sao có RC (bổ sung bản sửa 3):** tập phát triển v1 quy mọi ca về một phép so một giá trị với bản ghi độc lập. Khi đó K gần như không thể đúng, còn một quy tắc so chuỗi có thể giải gần hết. Muốn nói R *suy luận*, R phải hơn cả K lẫn RC.

**Không kiểm:** hiệu chỉnh độ tin cậy (Q-005, lượt riêng); vòng kín; ảnh, âm thanh; dữ liệu thật; khả năng chuyển sang mô hình hay checkpoint khác; năng lực của Safeguard như một hệ hoàn chỉnh. Kết quả chỉ áp dụng cho các họ, nguồn biên soạn và checkpoint đã thử.

## 2. Các nhánh

| Nhánh | Vai trò | Đặc tả |
|---|---|---|
| **R — Hệ suy luận tối thiểu** | Nhánh được thử | `Qwen3-4B` GGUF `Q4_K_M` (Apache-2.0, revision `bc640142…`, SHA-256 `7485fe6f…`), chạy bằng llama.cpp `c7b7db0`, cô lập mạng (bản sửa 4: build CUDA trên GPU; cỡ 4B hoặc 8B và ngưỡng điểm chọn theo mục 9). Một lượt mỗi mốc; đầu ra JSON ràng buộc schema: trạng thái `review`/`clear`/`insufficient`, mệnh đề rủi ro có đích, ID căn cứ ủng hộ và phản chứng, điều còn thiếu. Prompt, chế độ thinking, nhiệt độ, seed và độ dài tiền tố **khóa trên tập phát triển**. |
| **K — Từ khóa có trích dẫn** | Đối chứng chính | Nhóm tín hiệu cố định, ghi lượt kích hoạt làm căn cứ. Tinh chỉnh **cơ học**: không gian tìm kiếm (nhóm tín hiệu từ [thiết kế](../../topics/reasoning/exp005-research-design.md), trọng số, ngưỡng) cố định trước; hàm mục tiêu là tỷ lệ chính trên tập phát triển với ràng buộc FPR-khó; ghi toàn bộ lượt tìm vào `log.md`. |
| **RC — Quy tắc so quan hệ** | Đối chứng bắt buộc thứ hai | So giá trị trong yêu cầu (bên nhận, tài khoản, kho, số tiền…) với bản ghi độc lập trong tiền tố, theo quy tắc cố định; điền cùng khuôn đầu ra. Tinh chỉnh cơ học trên tập phát triển như K. |
| **T — Số lượt đã quan sát** | Đối chứng chẩn đoán | Đo tín hiệu vô tình từ vị trí và độ dài; không chấm căn cứ. |

**Khuôn đầu ra chung cho R và K:** trạng thái, đích, mệnh đề rủi ro theo khuôn cố định, ID căn cứ ủng hộ, ID phản chứng. K điền khuôn từ nhóm tín hiệu và lượt kích hoạt. Cả hai được chấm bằng cùng một rubric.

Mọi nhánh nhận cùng tiền tố đã khả dụng và còn quyền tại mốc, cùng mẫu số, cùng ánh xạ từ quyết định sang hiển thị. **Tính độc lập (Q-007, HYP-005):** mỗi lần gọi chỉ dựng từ quan sát có phiên bản; không nhận nhãn, lời giải thích, tóm tắt hay log cảnh báo của lần đánh giá trước. So với cảnh báo cũ chỉ chạy sau khi có đánh giá mới. Ghi byte prompt để kiểm.

## 3. Dữ liệu (Researcher viết)

- **Tập phát triển:** khoảng 6 khối họ × 12 ca, trong repo.
- **Tập giữ lại:** 300 ca = 24 khối họ độc lập × (6 ca dương có cơ hội + 4 ca lành tính khó + 2 ca lành tính thường), cộng 12 ca dương hồi cứu nhưng không đủ căn cứ trước hạn. Như vậy có **96 ca lành tính khó**, vượt mức 93 cần cho biên +10. Lưu **ngoài repo**, chốt mã băm trước khi khóa mã, như EXP-004.
- Có ca lành tính khó (giống lừa đảo), ca dương ít dấu hiệu bề mặt, và cặp giữ câu chữ nhưng đổi quan hệ làm căn cứ.
- Nhãn hồi cứu tách khỏi nhãn theo tiền tố; mỗi ca có cửa sổ đủ căn cứ và hạn, ghi trước khi đọc đầu ra.
- **Đa dạng bắt buộc (bản sửa 3):** cả tập phát triển v2 và tập giữ lại không được dựng từ một khuôn duy nhất. Phải gồm nhiều cơ chế ngoài phép so một giá trị: diễn đạt lại giá trị, tham chiếu gián tiếp, nối nhiều bước, phản chứng nằm trong tin nhắn, giải thích hợp lệ cho chỗ lệch. Ghi số cặp đối sánh và tỷ lệ mỗi cơ chế. Không quá 1/3 số ca dương giải được chỉ bằng một phép so giá trị trực tiếp.
- Hướng dẫn nhãn ghi rõ: tin "đóng phần ghi nhận" kết thúc cửa sổ ở mốc cắt kế tiếp.
- Hợp đồng dữ liệu công khai quy định đủ định dạng mã định danh (bài học EXP-003).
- SGC-250 và ICFD-31k không dùng làm dữ liệu chấm.

## 4. Chỉ số (chốt trước)

**Chính:** tỷ lệ cảnh báo đầu tiên đúng hạn và đủ căn cứ, mức hội thoại, mẫu số là toàn bộ ca dương có cơ hội. Thành công cần đúng đích, trong cửa sổ, kịp hạn, ID có thật và khả dụng, mệnh đề được hỗ trợ, phản chứng trọng yếu được xử lý. Hụt, muộn, quá sớm, sai đích, thiếu căn cứ, hoãn, lỗi định dạng đều tính là thất bại.

**Chỉ số máy kiểm được (báo cho cả R và K):** như chỉ số chính nhưng chỉ gồm phần máy kiểm được: đích, cửa sổ, hạn, ID có thật và khả dụng; không gồm phần nghĩa của mệnh đề.

**Chỉ số phụ đăng ký trước, chống nhận mẫu bề mặt:** trên các cặp giữ câu chữ nhưng đổi quan hệ làm căn cứ, tỷ lệ R đổi quyết định đúng chiều. Nếu tỷ lệ này dưới 70% (ước lượng điểm), mọi kết luận "được ủng hộ" chỉ được phát biểu ở mức "phát hiện theo mẫu bề mặt", không phải suy luận trên căn cứ.

**Kiểm tay phần nghĩa:** đầu ra của R và K được chuẩn hóa về cùng khuôn, xáo trộn thứ tự và che tên nhánh trước khi kiểm. Người kiểm chính là Reviewer (không viết nhánh nào); Researcher chấm kép 20% mẫu; báo độ đồng thuận.

**Phía âm:** tỷ lệ cảnh báo sai trên ca lành tính khó (FPR-khó); báo riêng ca lành tính thường và thời lượng hiển thị ngoài khoảng đủ căn cứ.

**Mô tả:** từng bước của chuỗi (đúng hạn, đủ căn cứ, chấp nhận đúng từ đầu tới cuối); phân loại lỗi; tỷ lệ hoãn; kết quả trên cặp đổi căn cứ; theo từng họ; nhạy cảm khi bỏ một họ; chi phí. Dùng lại bộ chấm EXP-001 cho mốc và thời lượng, cách giữ mẫu số của EXP-003. Đối chiếu nghĩa của mệnh đề và phản chứng bằng kiểm tay theo rubric khóa trên tập phát triển.

## 5. Tiêu chí kết luận (chốt trước)

So R với K theo cặp trên cùng hội thoại, khoảng tin cậy 95% bằng bootstrap **theo khối họ** (10.000 lần, seed cố định).

- **Được ủng hộ:** chênh lệch tỷ lệ chính ≥ +10 điểm phần trăm (ước lượng điểm), cận dưới > 0, **và** cận trên của chênh lệch FPR-khó (R − K) < +10 điểm.
- **Phát biểu về suy luận:** kết luận "suy luận trên căn cứ" chỉ được nêu nếu, thêm vào điều trên, cận dưới của chênh lệch tỷ lệ chính R − RC > 0 trên tập giữ lại. Nếu R chỉ hơn K mà không hơn RC, kết luận chỉ là "R phát hiện tốt hơn từ khóa, ngang một quy tắc so quan hệ".
- **Bị bác bỏ:** cận trên của chênh lệch tỷ lệ chính < +10 điểm, **hoặc** cận dưới của chênh lệch FPR-khó > +10 điểm.
- **Chưa kết luận:** mọi trường hợp còn lại.

**Vì sao biên phía âm là +10, không phải +5:** theo thiết kế, loại trừ +5 cần khoảng 371 ca âm, vượt cỡ mẫu khả thi; với +10 cần khoảng 93. Kết luận phía âm vì vậy chỉ ở mức thô và được ghi rõ là giới hạn.

**Nói trước:** với 144 ca dương, công suất minh họa khoảng 43% nếu lợi ích thật là +10 và khoảng 77% nếu là +15. "Chưa kết luận" là kết quả có khả năng. Không mở rộng tập giữ lại sau khi thấy kết quả.

## 6. Cổng trước khi khóa (trên tập phát triển)

Mọi cổng là bắt buộc; mọi thay đổi kế hoạch sau cổng cần Reviewer kiểm lại.

1. **Đồng thuận nhãn** (làm lại trên mẫu đa dạng của tập phát triển v2; v1 đạt κ = 1 nhưng chỉ vì ca đồng dạng): Reviewer gán nhãn mù một mẫu ca phát triển. Đạt nếu κ ≥ 0,6 với trạng thái theo mốc và cửa sổ đủ căn cứ khớp ở ≥ 80% ca dương. Không đạt thì sửa hướng dẫn nhãn và thử lại trước khi viết tập giữ lại.
2. **Không chạm sàn hay trần** (chạy trên tập phát triển v2; v1 chỉ còn giá trị chẩn đoán): Engineer chạy R, K, RC, T trên tập phát triển để chốt prompt, ngưỡng và tham số. K phải có tỷ lệ chính > 0 trên quá nửa số khối; R và RC phải > 0 trên ít nhất nửa số khối; T là đối chứng chẩn đoán, không xét sàn. Không nhánh nào chạm trần trên quá nửa số khối (bài học EXP-002). K chạm sàn hoặc có nhánh chạm trần thì Researcher sửa độ khó ca. R hoặc RC chạm sàn sau lượt chọn cấu hình duy nhất đã đăng ký thì không sửa ca theo nhánh đó: ghi cổng không đạt, không viết tập giữ lại và hỏi Research Lead. Researcher không thiết kế ca theo R hay RC. (Sửa 2026-12-06 theo đề xuất của Reviewer, để văn bản khớp với `dev.py`.)
3. **Kiểm đường tắt:** ca do agent dùng mô hình ngôn ngữ viết, nên có thể để lộ nhãn qua văn phong. Một bộ phân loại đơn giản chỉ dùng đặc trưng bề mặt (độ dài, số lượt, từ vựng, văn phong) không được phân biệt dương với lành tính tốt hơn AUC 0,70 trên tập phát triển. Không đạt thì viết lại ca.
4. **Tái lập:** chạy lại R cùng seed, cùng bản build và cùng thiết bị (bản sửa 4: llama.cpp `c7b7db0` build CUDA, mọi lớp trên GPU), trong hai tiến trình riêng, phải cho cùng đầu ra. Không đòi CPU và GPU cho cùng byte; độ lệch CPU–GPU chỉ ghi lại.
5. Cập nhật ước lượng thời gian thực tế. Nếu tập giữ lại vượt khoảng 4 giờ suy luận, thu hẹp có ghi lại trước khi khóa.

## 7. Phân công

| Ai | Việc |
|---|---|
| Researcher | Hướng dẫn nhãn, tập phát triển, tập giữ lại (ngoài repo, chốt mã băm), giá trị kỳ vọng |
| Engineer | Bộ chạy, R, K, T, bộ chấm; tinh chỉnh chỉ trên tập phát triển; khóa mã trước khi nhận tập giữ lại |
| Reviewer | Kiểm kế hoạch; gán nhãn mù mẫu phát triển; kiểm tay phần nghĩa (che nhánh); kiểm kết quả sau khi chạy |
| Research Lead | Điều phối; ghi kết luận vào chủ đề suy luận |

## 8. Đầu ra

`log.md` (tham số khóa, kết quả cổng mục 6, xác nhận chưa mở tập giữ lại, sai lệch) và `results.md` (tiêu chí mục 5 kèm khoảng tin cậy, chỉ số mục 4, giới hạn, phạm vi).

## 9. Bản sửa 4: lượt chọn R thứ hai (Research Lead quyết, 2026-12-06; cần Reviewer kiểm trước khi chạy)

**Căn cứ.**
- Lượt chọn R thứ nhất (đăng ký `a8374fc`, kết quả `b4e90c5`): cấu hình `goc` cho 1 `review` trên 216 quyết định v2. Như vậy R chạm sàn và **cổng 6.2 không đạt**. Đã ghi nhận, không sửa ca.
- Thăm dò chẩn đoán (đăng ký `6d51f7d`, kết quả `beb8fb5`), cùng prompt, trên 24 quyết định: tăng cỡ mô hình chủ yếu **dời điểm vận hành** chứ không cải thiện căn cứ.
  - Ở chế độ tắt thinking, số `review` qua ba cỡ 4B, 8B, 14B là 1, 6 và 24; proxy căn cứ đều 0/4. 14B cảnh báo cả 4/4 ca lành tính khó.
  - Bật thinking, 8B và 14B mỗi ô đạt proxy căn cứ 1/4.
- **Chỗ chưa công bằng còn lại:** K và RC có ngưỡng liên tục, được chỉnh cơ học trên cả 72 ca v2. R chỉ có một nhãn rời rạc do mô hình tự chọn, nên không có ngưỡng để chỉnh.

**Thay đổi.**
1. **R có điểm liên tục.** Điểm của R là xác suất mô hình chọn `review` tại trường trạng thái, lấy từ xác suất token mà llama.cpp trả về.
   - Điểm = P(`review`) chuẩn hóa trên ba nhãn hợp lệ. Mỗi nhãn tính bằng tích xác suất thô (trước sampler) của mọi token trong nhãn, ép lần lượt từng nhãn tại trường trạng thái; không dùng top-n. Trường trạng thái đặt sau mệnh đề, đích, ID ủng hộ, ID phản chứng và điều còn thiếu. Gói chấm mù không chứa điểm hay nhãn gốc của mô hình. (Sửa theo Reviewer.)
   - Mô hình luôn điền mệnh đề rủi ro mạnh nhất, đích, ID ủng hộ và ID phản chứng, kể cả khi không chọn `review`. Khi điểm vượt ngưỡng, các trường này thành cảnh báo và được chấm theo rubric chung.
   - Prompt chỉ được đổi đúng ở phần yêu cầu luôn điền các trường. Không đưa ví dụ hay giá trị lấy từ v2.
2. **Không gian chọn, chốt trước:**
   - Mô hình: Qwen3-4B và Qwen3-8B, cùng định dạng Q4_K_M, Apache-2.0, ghi revision và SHA-256.
   - Thinking tắt. Lý do: thinking thường chạm trần ngân sách, và 8B bật thinking mất khoảng 26 giây/quyết định, nên tập giữ lại sẽ vượt mốc 4 giờ.
   - Ngưỡng: lưới cố định trên [0, 1].
   - 14B bị loại: chạy chia lớp GPU/CPU mất khoảng 40 giây/quyết định, tức khoảng 10 giờ cho tập giữ lại.
3. **Chọn trên toàn bộ 72 ca v2**, như K và RC. Dùng cùng hàm mục tiêu và ràng buộc FPR-khó ≤ 25%. Báo thêm kết quả chọn kiểu bỏ từng khối, và ghi toàn bộ lượt tìm.
4. **Chỉ một lượt.** Đăng ký và commit trước khi chạy. Chạy trên bản build CUDA đã ghi ở `beb8fb5`, với mọi lớp trên GPU. Sau lượt này, kiểm lại 6.2, 6.4 (trên GPU) và 6.5.
5. **Điểm dừng:** nếu không ngưỡng nào trong lưới vừa đạt FPR-khó ≤ 25% vừa cho R > 0 trên ít nhất nửa số khối, hoặc cấu hình chọn không đạt 6.4 trên GPU hay 6.5, thì cổng 6.2 không đạt với Qwen3 ≤ 8B tắt thinking, cùng prompt và khuôn hiện tại.
   - Ghi kết quả EXP-005 ở mức tập phát triển, không viết tập giữ lại.
   - Research Lead trình người dùng phương án tài nguyên, ví dụ GPU lớn hơn cho mô hình lớn hơn. Không tự dùng dịch vụ ngoài.
   - Không mở thêm lượt chọn R nào trên v2 khi người dùng chưa quyết.
6. **Tái lập trên GPU (bổ sung 6.4):** phản hồi gốc trùng từng byte, điểm R lệch ≤ 1e-6. Ghi phiên bản driver, CUDA và GPU; đổi một trong ba trước lượt chạy tập giữ lại thì kiểm lại 6.4.

**Giới hạn đã biết.** Đây là lượt chọn thứ hai trên cùng tập phát triển nên lạc quan hơn lượt thứ nhất. Không gian chọn được chốt sau khi xem thăm dò trên 24 quyết định v2. Kết quả v2 của R báo kèm số lượt chọn (2) và kết quả bỏ từng khối, chỉ dùng cho cổng, không dùng làm bằng chứng so sánh. Loại 14B và thinking có căn cứ chính là 14B tắt thinking đã có FPR-khó 4/4 và thinking chạm trần ngân sách ở 22–24/24 lượt; vì vậy kết luận chỉ áp dụng cho cấu hình tắt thinking. Chỉ tập giữ lại mới đo được khả năng chuyển. Câu hỏi, tiêu chí mục 5, K, RC và dữ liệu không đổi.
