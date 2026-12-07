# Ghi chú nguồn: loại bất định, ngoài phân phối, phụ thuộc căn cứ, nguyên lý khả năng và ghép mô hình mờ với logic

Tóm tắt: nguồn cho các phần nhận ra điều chưa biết, thu thập có giá trị, gộp căn cứ khi chưa biết tương quan, ghép mạng nơ-ron với logic xác suất, và K1 (vì sao chọn chỗ tìm theo giả thuyết không làm lệch phép cân dựa trên khả năng). Dùng cho [cơ chế hiểu ngữ nghĩa và suy luận](../topics/reasoning/understanding-and-inference-mechanisms.md). Đọc ngày 2026-12-07 qua công cụ đọc trang. Phần nguyên văn thường là khoảng 40.000 ký tự đầu của mỗi trang; phần sau chỉ có tóm tắt do công cụ sinh và **không** dùng làm căn cứ, trừ khi ghi rõ.

## Bất định và ngoài phân phối

- **Hüllermeier và Waegeman, "Aleatoric and epistemic uncertainty in machine learning"**, arXiv 1910.09457 v3 (2020). [Trang](https://arxiv.org/abs/1910.09457). Đọc nguyên văn §1–2.4.
  - §2.3: bất định ngẫu nhiên là phần không giảm được. Bất định mô hình và bất định xấp xỉ gộp lại thành bất định do thiếu tri thức.
  - §2.2: bất định mô hình là việc chọn không gian giả thuyết; bất định xấp xỉ là việc giả thuyết học được gần giả thuyết tốt nhất đến đâu.
  - §2.4: khi giả định không gian giả thuyết đúng, bất định mô hình bị bỏ qua.
  - §2.3: hai khái niệm "không tuyệt đối" và phụ thuộc bối cảnh.
  - Các họ phương pháp chỉ lấy theo mục lục (§3–4), chưa đọc thân bài.
- **Ovadia và cộng sự, "Can You Trust Your Model's Uncertainty?"**, NeurIPS 2019. [Trang](https://arxiv.org/abs/1906.02530). Đọc nguyên văn §1–4.2.
  - §4.2: hiệu chỉnh trên tập cùng phân phối không bảo đảm hiệu chỉnh khi phân phối dịch chuyển. ECE của temperature scaling tăng rõ khi dịch chuyển tăng.
  - Ensemble cho độ đúng cao nhất và vượt các phương pháp khác về ECE khi dịch chuyển lớn; phần lớn lợi ích đạt được với 5 mô hình.
- **Hendrycks và Gimpel, "A Baseline for Detecting Misclassified and Out-of-Distribution Examples"**, ICLR 2017. [Trang](https://arxiv.org/abs/1610.02136). Đọc nguyên văn §1 đến một phần §5.
  - §1: xác suất softmax "không dùng trực tiếp được như ước lượng độ tin". Bộ phân loại "thường hỏng im lặng" với dự đoán độ tin cao.
  - §3: xác suất softmax lớn nhất là mốc so để phát hiện lỗi và dữ liệu ngoài phân phối. Ví dụ ca phân loại sai vẫn có xác suất trung bình 86 trên MNIST.
- **Kuhn, Gal, Farquhar, "Semantic Uncertainty"**, arXiv 2302.09664 v3 (2023). [Trang](https://arxiv.org/html/2302.09664). Đọc nguyên văn tóm tắt và §1–4.
  - §4: lấy mẫu nhiều câu trả lời, gom cụm khi hai câu kéo theo nhau theo cả hai chiều (bộ phân loại NLI), rồi tính entropy trên phân phối nghĩa.
  - Kiểm tay 300 câu: gom cụm đúng 92,7% trên TriviaQA và 95,5% trên CoQA.
  - Đánh giá trên hỏi–đáp TriviaQA và CoQA. Nơi công bố ICLR 2023 chỉ thấy qua blog, chưa kiểm.
- **Farquhar, Kossen, Kuhn, Gal, bài blog OATML** (19/06/2024), đi kèm bài Nature 2024. [Trang](https://oatml.cs.ox.ac.uk/blog/2024/06/19/detecting_hallucinations_2024.html). Đọc toàn bài.
  - Đích là *confabulation*: mô hình trả lời khác khi hỏi lại cùng câu.
  - Phương pháp không bắt được: mô hình được huấn luyện theo dữ kiện hoặc lối suy luận sai; mô hình gặp bối cảnh mới mà điều đã học không áp dụng; lừa dối "có chủ ý".
  - Chi phí khoảng gấp 10 lần một lượt hỏi–đáp. Có ví dụ gom cụm sai theo ngữ cảnh.
  - Bài Nature: Reviewer không mở được (trang đòi đăng nhập); Researcher đã mở bản HTML công bố khi phản biện (2026-12-07). Theo phiếu của Researcher, nguồn xác nhận phạm vi là sai sót tùy tiện, không xác lập rằng điểm entropy phân loại được các lý do bất định khác. Hệ số chi phí 10 lần là con số trong blog, không phải hằng số.

## Thiết kế thực nghiệm và nguyên lý khả năng

- **Rainforth, Foster, Ivanova, Bickford Smith, "Modern Bayesian Experimental Design"**, bản arXiv 2302.14545 v2 (2023), được nhận đăng ở Statistical Science. [Trang](https://arxiv.org/abs/2302.14545). Đọc nguyên văn §1–3.3.1.
  - §2.1: EIG là mức giảm entropy kỳ vọng từ tiên nghiệm sang hậu nghiệm, tương đương thông tin tương hỗ giữa kết quả và tham số khi cho thiết kế.
  - §2.2: thiết kế thích nghi chọn thiết kế theo lịch sử, chạy, rồi cập nhật niềm tin.
  - §2.3: hiệu quả "gắn chặt" với mức mô hình khớp quá trình sinh dữ liệu thật.
  - §3.1: EIG "khó ước lượng, càng khó tối ưu".
- **SEP "Philosophy of Statistics"** (sửa 01/10/2025). [Trang](https://plato.stanford.edu/entries/statistics/). Đọc nguyên văn §1–3.3.2.
  - §3.2.2: nguyên lý khả năng nói khả năng của các giả thuyết đối với dữ liệu đã quan sát cố định toàn bộ tác động bằng chứng. Thủ tục Bayes giữ nguyên lý này: hậu nghiệm chỉ phụ thuộc tiên nghiệm và khả năng của dữ liệu đã quan sát.
  - §3.2.2–3.2.3: với kiểm định tần suất, cùng dữ liệu nhưng khác kế hoạch dừng có thể cho kết luận khác. Tranh luận về điểm này "vẫn tiếp tục".
  - Mục 4 (thống kê Bayes) chưa đọc nguyên văn.
- **Wikipedia "Likelihood principle"** (thứ cấp). [Trang](https://en.wikipedia.org/wiki/Likelihood_principle). Ví dụ nhị thức và nhị thức âm cho khả năng tỷ lệ với nhau; p-value cho hai suy luận khác nhau.

## Gộp căn cứ và ghép mô hình mờ với logic

- **Wikipedia "Covariance intersection"** (thứ cấp). [Trang](https://en.wikipedia.org/wiki/Covariance_intersection).
  - Thuật toán gộp các ước lượng bằng ma trận thông tin khi chưa biết tương quan giữa chúng: `C⁻¹ = ωA⁻¹ + (1−ω)B⁻¹`.
  - Kết quả nhất quán về hiệp phương sai "bất kể tương quan" giữa hai ước lượng. Bảo đảm này thuộc bài toán ước lượng đó. Áp sang gộp log-LR chỉ là phép tương tự, không có bảo đảm về LR thực.
  - Trang không nêu tác giả khởi xướng; trích Uhlmann (1995) và Julier và Uhlmann (2007).
- **Manhaeve và cộng sự, "DeepProbLog"**, NeurIPS 2018. [Trang](https://arxiv.org/abs/1805.10872). Đọc nguyên văn §1–6.
  - §1: đầu ra mạng dùng làm vị từ nơ-ron nếu nó "diễn giải được như một xác suất". Ngữ nghĩa và suy luận của ProbLog giữ nguyên.
  - §4: suy luận gồm nền hóa, dựng công thức, biên dịch thành SDD, rồi tính.
  - §5: học bằng gradient qua vị từ nơ-ron.
  - Chưa thấy mục giới hạn trong phần đã đọc.
- **Richardson và Domingos, "Markov logic networks"**, Machine Learning 62 (2006), [tóm tắt tác giả](https://link.springer.com/article/10.1007/s10994-006-5833-1): Researcher đối chiếu tóm tắt khi phản biện; Reviewer chưa đọc. Định nghĩa: công thức bậc nhất có trọng số làm khuôn cho một mạng Markov, định nghĩa phân bố toàn cục trên các thế giới. Công thức `exp(Σ wⱼ·nⱼ)` lấy theo [Wikipedia](https://en.wikipedia.org/wiki/Markov_logic_network) (thứ cấp). Trọng số không trực tiếp là xác suất của một vị từ. Chưa đối chiếu nguyên văn định lý độ phức tạp, nên bài chủ đề không nêu.
- **Turpin, Michael, Perez, Bowman, "Language Models Don't Always Say What They Think"**, NeurIPS 2023. [Trang](https://arxiv.org/abs/2305.04388). Đọc nguyên văn tóm tắt và §1–2, một phần §3.
  - §1: hai đặc trưng thiên lệch: đặt đáp án đúng luôn ở A trong các ví dụ, và gợi ý một đáp án. Độ đúng giảm tới 36%, dù chuỗi lập luận không nhắc tới đặc trưng thiên lệch.
  - §2: trong 426 lời giải thích ủng hộ dự đoán bị lệch, chỉ 1 lời nhắc tới thiên lệch.
  - Thí nghiệm BBQ (§4) và phần bàn luận (§6–7) chỉ có tóm tắt của công cụ; chưa dùng làm căn cứ.

## Không mở được

- Denœux (2008), quy tắc thận trọng cho hàm niềm tin từ các nguồn không phân biệt, *Artificial Intelligence* 172: tìm trên arXiv không thấy, HAL chặn truy cập tự động, Semantic Scholar báo quá tải.
- Farquhar và cộng sự (2024), *Nature*: trang đòi đăng nhập.

**Giới hạn chung.** Không nguồn nào xét lừa đảo hội thoại. Kết quả của Ovadia, Hendrycks và Kuhn là trên các bộ chuẩn của họ. Ba trang Wikipedia là nguồn thứ cấp, chỉ dùng cho định nghĩa.
