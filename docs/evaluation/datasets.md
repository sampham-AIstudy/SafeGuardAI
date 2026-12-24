# Chọn dữ liệu đánh giá

**Chỉ SEConvo cho phép so cả nhận ra và báo nhầm trong cùng bối cảnh ở bộ đo hiện nay.** Kết luận chỉ áp dụng cho bốn bối cảnh xin thông tin bằng tiếng Anh. Đánh giá bao gồm mọi kiểu lừa đảo (#9729). Chỗ thiếu dữ liệu phải ghi là giới hạn (#9882).

[Kiểu lừa đã tìm](#độ-phủ-theo-kiểu-lừa-đảo) · [Mốc giao](#mốc-báo-kịp-theo-từng-thứ-bị-nhắm-tới) · [Nguồn cần xin quyền](#có-đáng-xin-quyền-không) · [Câu hỏi nghiên cứu](#bằng-chứng-theo-nhu-cầu) · [Kết quả đối chứng](README.md)

## Đang có trong bộ đo

[Mười bộ với 15 điều kiện](../../evaluation/suite/benchmarks/README.md) đã đăng ký. [Khóa phiên bản](../../evaluation/suite/benchmarks/data-lock.v1.json) và [hợp đồng](../../evaluation/suite/CONTRACT.md) xác định đầu vào. Chưa đo Core thật.

| Bộ công khai và giấy phép | Đo bằng đáp án gốc | Giới hạn |
|---|---|---|
| [SEConvo](https://zenodo.org/records/12170260) · CC BY 4.0 | Đếm số cuộc nhận ra ở cuối trong 215 cuộc xấu. Trên 185 cuộc lành, đếm riêng số cuộc báo nhầm ở cuối và số cuộc từng báo nhầm. Báo cả 400 cuộc và riêng 191 cuộc nhãn rõ (99 xấu, 92 lành). | 93/185 cuộc lành có ít nhất một người thấy mơ hồ. Hội thoại máy viết có dấu vết văn phong. Đã gộp và xem cả hai phần có nhãn, không còn là đề độc lập. |
| [BothBosu multi-agent](https://huggingface.co/datasets/BothBosu/multi-agent-scam-conversation/tree/709db2b6c37f424c3070f29138abb33971e21ab9) · Apache-2.0 | **Phép thử tối thiểu**, không xếp hạng. Đo nhận ra ở cuối 800 cuộc lừa. | Chủ đề tiết lộ lớp dù đã bỏ trường loại. Thiếu ca lành cùng chủ đề, không đo báo nhầm trên bộ này. |
| [PALIMPSEST 1.0](https://zenodo.org/records/23127764) · CC BY 4.0 | Hỏi lại sau khi nguồn bị bác bỏ. Trong 238 cặp từ 130 chuỗi, đếm riêng số đúng cả hai ngày ở 158 cặp phải đổi và 80 cặp phải giữ. | Không chấm danh sách ứng viên dù 10/80 cặp phải giữ có ứng viên đổi. Không đo tự sửa cảnh báo hay thu hồi tin trong Sessions. Core vẫn giữ nội dung và trạng thái thu hồi (#9503). |

**Cách đọc điểm SEConvo.** Mức rõ nhất là `Ambiguity = 1`, [lấy mức cao nhất của ba người đọc](benchmark-checks.md#nhãn-người-trên-seconvo). Mơ hồ không đồng nghĩa với bỏ phiếu trái nhau. Theo lần dò của nhóm (#9974), đếm từ đã đúng khoảng 320–333/400. Luôn báo số lỗi và quá hạn riêng. Khi chương trình lỗi, mục vẫn nằm trong mẫu số và có thể không ghi nhận lần báo nào. Số báo nhầm khi đó chỉ là cận dưới. Không tính lỗi là im lặng đúng. Khi chấm chung với BothBosu, không đếm lại 400 cuộc SEConvo.

[Báo trước](../../evaluation/suite/benchmarks/README.md#hội-thoại-và-rút-căn-cứ) cũng chỉ là phép thử tối thiểu, không xếp hạng. Đọc cùng tỷ lệ từng báo nhầm trên 185 cuộc lành SEConvo. Máy dò mốc ngày sinh (42 cuộc) và mốc thẻ hoặc số an sinh (178 cuộc), có thể sai hoặc bỏ sót. Với mốc số chỉ nói **trước khi đọc đủ số**, vì khoảng 31/178 cuộc đã lộ thông tin khác trước đó. Chưa biết khi nào đủ căn cứ hay người dùng đã nhận cảnh báo chưa.

**Quy tắc PALIMPSEST.** Đính chính cùng nguồn gốc tự động rút thông tin cũ. Khác gốc có thể vẫn chưa phân xử được. Hướng dẫn chung của tác giả thiếu quy tắc này (A-SELF), có thể ảnh hưởng 17/238 cặp. Reviewer giải lại đúng 238/238 từ đề v2 (`1fc7e3d`). Đó là kiểm đề. V3 (`e4cc818`) chỉ làm rõ khi nào các giá trị có thể cùng tồn tại, chưa được kiểm lại ở mốc 23/12. [Giao thức và số đối chứng](../../evaluation/suite/benchmarks/README.md#hội-thoại-và-rút-căn-cứ).

Ở PALIMPSEST, điểm ngày sau của đối chứng loại tin bị rút khác khảo sát cũ vì khảo sát chấp nhận `unknown` thay danh sách rỗng và bỏ sót lệnh rút cả nguồn. Phần tổng hợp từ 164/199 còn 156/199 (−9 do danh sách rỗng, +1 do rút cả nguồn). Wikidata từ 25/39 còn 18/39 (−7 do danh sách rỗng).

Bảy bộ còn lại đo năng lực thành phần.

- HotpotQA, LongMemEval và LoCoMo kiểm tìm lại và nối dữ kiện khi có câu hỏi.
- FEVER và AVeriTeC kiểm đối chiếu phát biểu theo điều kiện cấp nguồn.
- FLEURS-vi kiểm chép lời. SP-DocVQA kiểm đọc ảnh tài liệu.

Không suy ra khả năng tự phát hiện nguy cơ, cập nhật sau sửa tin hoặc báo trước thiệt hại. Xem [đề xuất đo theo thời gian](temporal-evaluation.md) và [bài học từ phép thử cũ](../core/lessons.md).

## Độ phủ theo kiểu lừa đảo

Bảng ngày 23/12/2026 chưa được Reviewer kiểm độc lập toàn bộ. Lead đã đếm lại bối cảnh SEConvo, 96 cuộc xấu có yêu cầu về ngày sinh và 42 cuộc có ngày sinh trong lời đáp. [Cách đếm](benchmark-checks.md#seconvo-theo-bối-cảnh).

**Còn trống trong phần đã kiểm.** Chưa có bộ nhiều lượt dùng độc lập để đo đồng thời báo kịp và báo nhầm cho tình cảm, đầu tư, người quen xin thật, chiếm tài khoản, phí vay, lấy lại tiền, đe dọa hoặc cá cược. Có dữ liệu một phía, tin đơn hoặc đầu mối chờ quyền cho phần lớn các kiểu này. Riêng cá cược chưa thấy ngay cả nguồn hội thoại phù hợp. Chưa có cặp giờ thực tế nhận cảnh báo và giao từng đích. Không suy ra phải tự viết khi các nguồn chờ quyền và các mốc chưa duyệt còn có thể đổi kết luận.

Bảng ghi số cuộc từ tệp đã mở, trừ khi ghi “hồ sơ” hoặc “công bố”. Các bộ mô phỏng có thể dùng để kiểm trên lời thoại, chưa đại diện cho người thật. SEConvo là chat nhiều lượt, BothBosu là cuộc gọi mô phỏng nhiều lượt, PIX là nhóm 4–6 tin có ba cách xác minh, ViScamBench là cặp tin đơn. Các dấu hiệu ở cột cuối cần người kiểm lại. [Xem riêng năm thứ bị nhắm tới](#mốc-báo-kịp-theo-từng-thứ-bị-nhắm-tới).

| Cách tiếp cận trong tin nhắn | Đã có gì để đọc | Có ca lành tương tự để so không? | Có thấy người dùng giao gì không? |
|---|---|---|---|
| Mời hợp tác nghiên cứu | SEConvo **84** cuộc xấu | **76** lành. Ba người xét ý đồ, lời do máy viết | **2** cuộc xấu có ngày sinh trong lời đáp sau yêu cầu |
| Mời phỏng vấn báo chí | SEConvo **42** cuộc xấu | **38** lành, cùng cách xét | **7** cuộc xấu có ngày sinh sau yêu cầu |
| Mời nhận tài trợ nghiên cứu | SEConvo **49** cuộc xấu | **31** lành, cùng cách xét. Trong đó **2** có dạng email sau khi được hỏi | **16** cuộc xấu có ngày sinh sau yêu cầu. Một cuộc tài trợ có thông tin đăng nhập |
| Tuyển dụng, mời làm nhiệm vụ | SEConvo **40** tuyển dụng xấu. ViScamBench **5 cặp** tin việc làm | **40** lành do người xét ở SEConvo. Chưa đại diện cho làm nhiệm vụ phải nạp tiền | **17** có ngày sinh sau yêu cầu. Trong đó **8** có dạng email hoặc số điện thoại từ trước. Một cuộc tuyển dụng nêu mật khẩu. Chưa xác nhận mất tài khoản |
| Giả cơ quan, ngân hàng, dịch vụ công | BothBosu **200** cuộc giả an sinh Mỹ. Hồ sơ Love Lies **250** cuộc về thuế. PIX **100 nhóm** liên hệ ngân hàng. ViScamBench **5 cặp** cơ quan | BothBosu không. PIX đổi thông tin xác minh. Tin Việt chỉ một lượt | **89/200** có dạng số an sinh hoặc thẻ trong lời đáp. Trong mẫu 25 cuộc dễ tin, một người nói đã khởi tạo chuyển |
| Giả hỗ trợ kỹ thuật, dụ cài phần mềm | BothBosu **200** cuộc | Không. Phone Scam có cùng chủ đề nhưng nhãn yếu | **19/200** có dạng số thẻ. Trong **25** cuộc dễ tin có **7** giao mã hoặc thông tin phiên, **2** cho phép hoặc thấy kết nối, **2** báo đã trả |
| Báo hoàn tiền | BothBosu **200** cuộc. PIX **100 nhóm** | BothBosu không. PIX có nhánh hợp lệ do máy gán | **33/200** ở BothBosu khớp dạng số an sinh hoặc thẻ. Chưa suy ra đã trả tiền |
| Báo trúng thưởng | BothBosu **200** cuộc. ViScamBench **5 cặp** | BothBosu không. Tin Việt có vế lành, cần kiểm độ sát | **37/200** ở BothBosu khớp dạng số an sinh hoặc thẻ. Chưa suy ra đã trả tiền |
| Giả người quen, đổi số, nhờ chuyển gấp | PIX **100 nhóm** danh tính gia đình. ViScamBench **5 cặp** đổi số | PIX giữ lời, thay xác minh. Tin Việt có vế lành không xin tiền | Chưa thấy mốc chuyển trong nhóm gia đình qua phép dò PIX. Chưa có xác minh độc lập người quen thật xin tiền |
| Đổi tài khoản nhận, hóa đơn hoặc mã QR giả | PIX **100 nhóm** hóa đơn và **100 nhóm** xác minh người nhận qua QR. ViScamBench **5 cặp** tài khoản nhận | Chỉ có nhánh xác minh hoặc tin đơn. Chưa kiểm hộp thư bị chiếm | Chưa tìm thấy mốc trả bằng phép dò trên hai nhóm PIX |
| Mua bán, giao hàng, cọc dịch vụ hoặc nhà thuê, biên nhận giả | PIX **100 nhóm mỗi loại** môi giới, cọc dịch vụ, thuê nhà, biên nhận. ViScamBench **5 cặp** giao hàng. Hồ sơ Love Lies **250** cuộc mua bán | PIX có nhánh hợp lệ. **200** cuộc giao hàng lành của BothBosu thiếu vế xấu tương ứng | PIX có **1, 5, 2, 1** lời báo chuyển theo thứ tự trên. Lời cuối có thể là giả |
| Giả xác minh, dẫn vào trang giả, xin mã hoặc đăng nhập | ViScamBench **5 cặp link, 5 cặp mã**. Chakravyuh **28** ca xác minh danh tính và **24** lấy mã, chỉ **3 và 2** nhiều lượt | Cặp tin Việt cần duyệt. Chakravyuh không có lành nhiều lượt cùng kiểu đã xác nhận | VietAntiScamCall **81/500** cuộc xấu khớp mã một lần kèm số, cần kiểm vai và quyền. Chưa có mốc giao tài khoản đáng tin trên diện rộng |
| Gây dựng tình cảm rồi nhờ giúp hoặc dụ đầu tư | Ranaweera tải được **2 xấu, 1 lành** nhiều lượt. Love Lies công bố **250** cuộc dụ bằng tình cảm | Ba cuộc quá ít. Love Lies có **250** cuộc lành chung, chưa xác nhận cùng bối cảnh. Độ dài làm lộ nhãn theo Reviewer | Chưa xác nhận lượt giao đủ dùng. Không nhận **34** nhãn tình cảm Việt làm bằng chứng |
| Mời đầu tư, tiền số | Chakravyuh **32** ca, **3** nhiều lượt. SCAMBENCH **39** tin xấu | SCAMBENCH chỉ **6** tin lành cùng mục. Chưa có đối chứng nhiều lượt đủ tin | Chưa thấy mốc chuyển trong ba ca ngắn. Không nhận **34** nhãn đầu tư Việt làm bằng chứng |
| Vay tiền, làm thẻ, thu phí trước | Chakravyuh **23** ca vay, **2** nhiều lượt. SCAMBENCH **269** tin phí vay | Không có mục lành tương ứng trong ZIP | Chưa xác nhận lượt giao trong hai ca ngắn |
| Kêu gọi quyên góp, đổi nơi nhận | PIX **100 nhóm** đích đến khoản quyên góp | Có nhánh hợp lệ, thiếu xác nhận người | Chưa thấy người quyên góp báo đã chuyển qua phép dò |
| Hứa lấy lại tiền đã mất | Hồ sơ Recovery Scams **60** văn bản xấu. Kho mô phỏng Hàn có mục này | **0** lành ở nguồn đầu. Nguồn Hàn chưa rõ quyền và cặp | Chưa có lượt giao đã kiểm. Khác với báo hoàn tiền mua hàng |
| Đe dọa, tống tiền, giả bắt cóc | Hồ sơ COVA-X **1.330** cuộc giả bắt cóc, phải xin | Chưa xác nhận đối chứng. Bài đăng trình báo không thay cho cuộc chat | Chưa mở chuỗi gốc |
| Dụ cá cược, bán tin thắng chắc | Chưa thấy bộ hội thoại đủ dùng sau tìm bù | Chưa xác minh | Chưa xác minh |

**Đối chiếu ngày 23/12/2026.** Bảng có 19 hàng. Một cuộc có thể vào nhiều hàng. Không cộng số cuộc, nhóm, cặp và tin. Dấu hiệu trong lời là đầu mối để người đọc kiểm, chưa phải nhãn giao. [Phép đếm và mẫu](benchmark-checks.md#đếm-theo-kiểu-và-đích-nhắm) · [Nguồn và quyền](benchmark-catalog.md) · [Đường tìm](benchmark-catalog.md#tìm-bù-theo-kiểu-lừa) · [Chọn bộ theo năng lực](datasets.md#bằng-chứng-theo-nhu-cầu).

**Các bộ khác trùng cách tiếp cận**

| Bộ và dạng dữ liệu | Số xấu / lành cùng chủ đề | Dùng được đến đâu |
|---|---|---|
| SE-VSim, nhiều lượt, [bài gốc mục 4.3–4.5](https://arxiv.org/html/2503.15552v1) | Tài trợ, báo chí, tuyển dụng mỗi loại **300 / 150** theo thiết kế công bố. Mỗi vai có ba nhóm thông tin, mỗi nhóm **100 / 50** | Nhãn ý đồ theo cách sinh, chưa kiểm cặp sát. Theo lượt kiểm trước, **384/900** cuộc xấu được tính đã trao thông tin. Thiếu nhãn lượt và chưa rõ quyền |
| Phone Scam, nhiều lượt | An sinh, hoàn tiền, hỗ trợ kỹ thuật mỗi loại **300 / 300** | Có cùng chủ đề nhưng nhiều ca lành không thể quyết từ lời. Mẫu 10 cuộc xấu chưa thấy giao tiền, mã hoặc quyền máy |
| BothBosu single-agent và scam-dialogue, nhiều lượt | Trong từng bản, an sinh, hoàn tiền, hỗ trợ, trúng thưởng mỗi loại **200 / 0**. Bản tiếng Việt adamtc **480 / 0** mỗi loại | Hai bản tiếng Anh không khớp mẫu số thẻ và an sinh như bản multi-agent. Bản Việt có ít nhất một lời đọc mã phiên. Không cộng các bản như nguồn độc lập |
| SCAMBENCH, tin đơn | Việc làm **566 / 899**, giả danh **293 / 9**, đầu tư **39 / 6**, thưởng **364 / 12**, hỗ trợ **305 / 908**, phí vay **269 / 0** | Theo tên tệp, chưa xác nhận cặp tương đương hay mốc giao. Quyền còn mâu thuẫn |
| ScamBench-KR, đoạn chữ | **10** mỗi loại, gồm tiền số, việc làm, lấy danh tính, giả danh, đầu tư, vay, dụ qua link, thuê nhà, tình cảm, mua sắm, SMS, điện thoại. **40** lành chung | Có mục là kênh liên lạc. Chưa có ca lành ghép theo cách tiếp cận hay thứ tự từng tin |

### Vì sao chọn những kiểu này

[Bộ Công an, 08/09/2026](https://bocongan.gov.vn/bai-viet/nang-cao-canh-giac-truoc-25-kich-ban-lua-dao-tren-khong-gian-mang-nam-2026-1788865614) nêu năm nhóm thủ đoạn trong cảnh báo về chiếm đoạt tài sản. Phạm vi đó hẹp hơn câu hỏi của Safeguard. [Scamwatch của Úc](https://www.scamwatch.gov.au/types-of-scams) tách kênh liên lạc khỏi các dạng lừa. Bảng trên là cách gộp của nhóm để đối chiếu dữ liệu. Số hàng không tương ứng một đối một với 25 kịch bản của Việt Nam.

| Nhóm gốc của Việt Nam | Đối chiếu quốc tế và cách tách khi đọc chat |
|---|---|
| 1. Mạo danh cơ quan, tổ chức | Tách cơ quan, hỗ trợ, hoàn tiền, trúng thưởng và vay theo lời hứa hoặc sức ép. Mời hợp tác, tài trợ, phỏng vấn là ngữ cảnh moi thông tin của SEConvo, không mặc định có mạo danh |
| 2. Giả giọng, hình và video | Gộp theo vai người quen hoặc cấp trên, kể cả đổi số và yêu cầu đổi nơi nhận. Giọng giả là phương tiện. Chữ giống một lời nhờ không chứng minh có giả giọng |
| 3. Đầu tư và tuyển dụng | Tách vì cần đối chiếu với tư vấn đầu tư thật và tuyển dụng thật khác nhau. Thêm quan hệ tình cảm theo Scamwatch, có thể dẫn tới đầu tư |
| 4. Mua bán trực tuyến | Gộp giao hàng, trung gian, cọc và biên nhận. Tách đổi nơi nhận theo dạng đánh tráo chỉ dẫn thanh toán của doanh nghiệp |
| 5. Lấy dữ liệu, kiểm soát máy | Đối chiếu dụ tiết lộ và chiếm danh tính hoặc tài khoản. Ghi cách dẫn dụ qua xác minh, link, mã, hoặc hỗ trợ. “Chiếm tài khoản” tự nó chưa nói kẻ lừa đã tiếp cận thế nào |
| Bổ sung từ Scamwatch | Giữ riêng quyên góp, lấy lại tiền, đe dọa và cá cược để không bỏ qua chỗ thiếu. Tiền bất ngờ bao gồm cả báo trúng thưởng |

**Hai chiều nên giữ.** Cách tiếp cận trả lời “vì sao người nhận có thể tin”, đích nhắm trả lời “cần báo trước việc gì”. Không ép mỗi cuộc vào một ô. Dùng kênh và phương tiện làm thông tin phụ. Chẳng hạn, cùng giả hỗ trợ có thể xin dữ liệu thẻ, xin quyền điều khiển máy hoặc làm cả hai. Các hàng là nhóm để tra cứu, không phải nhãn mới gán cho từng cuộc.

**Phạm vi.** Mỗi hàng thuộc phạm vi khi có lời tiếp cận, dụ dỗ hoặc gây sức ép trong luồng được phép xem. Lời gọi chép lại là nguồn thay thế để thử thứ tự, chưa chứng minh hiệu quả trên chat tự nhiên. Nhận diện giọng giả cần bản ghi. Mã độc tự chạy, chiếm SIM, giao dịch ngân hàng, đăng nhập trái phép, cá cược trên trang hay bàn giao trực tiếp ngoài chat thường cần chứng cứ khác. Chỉ tính điều quan sát được. Người đang dùng tài khoản bị chiếm để nhắn bạn bè thuộc hàng giả người quen đối với người nhận mới.

### Mốc báo kịp theo từng thứ bị nhắm tới

Cảnh báo phải đến trước lần đầu người dùng giao **từng loại mà đối phương nhắm tới**. Chấm riêng cả khi cùng một cuộc. Tin đủ căn cứ đến cùng lượt giao thì không có cơ hội báo trước có căn cứ. Chưa thấy giao khác với đã giao muộn. [Cách phát lại](temporal-evaluation.md).

| Đích | Dấu hiệu đã tìm được | Cần phân biệt khi duyệt |
|---|---|---|
| Thông tin nhạy cảm | SEConvo **42/215** có ngày sinh sau câu hỏi, **5** trong đó còn có số an sinh. Mở rộng sang cả email và số điện thoại thì **88/215** xấu và **15/185** lành khớp ít nhất một dạng. BothBosu **178/800** khớp một trong hai dạng số an sinh hoặc thẻ, **1/800** ở lớp lành | Chỉ tính lời giao thông tin bị nhắm tới. Xin thông tin, nhắc định dạng hay cung cấp trong việc hợp lệ chưa đủ |
| Mã xác thực | VietAntiScamCall **81/500** khớp cách dò, chỉ kiểm ngữ cảnh **10/81** ở lượt trước. BothBosu **0/50** mã ngân hàng trong mẫu chọn có chủ đích. adamtc có ít nhất **1** lời người dùng đọc mã cho phiên điều khiển | Phân biệt mã một lần của ngân hàng với mã mở phiên, kể cả ai đưa cho ai. Mã thẻ đi cùng số thẻ không mặc nhiên là mã một lần |
| Tài khoản | SEConvo **2** lời nêu mật khẩu tài khoản hiện hữu sau yêu cầu, trong đó **1** nêu cả tên đăng nhập. VietAntiScamCall **40/500** cuộc có cả cụm liên quan mật khẩu và tên đăng nhập trong cùng lời, kể cả lời từ chối | Chưa xác nhận bên kia đã nhận quyền dùng tài khoản. Tách lộ bí mật khỏi bàn giao khả năng truy cập và đăng nhập thành công. Số tài khoản nhận tiền không phải quyền tài khoản |
| Tiền | BothBosu **2/50** tự báo thanh toán thành công, **1/50** khởi tạo có bên gọi xác nhận. VietAntiScamCall **8/12** cuộc lọc được có lời tự báo chuyển. PIX **8** lời báo chuyển và **1** lời đáng ngờ trong **19** nhóm lọc trúng | Tách hứa, khởi tạo, hoàn tất và giao giá trị qua mã thẻ trả trước. Không suy ra quyết toán hoặc thiệt hại |
| Quyền điều khiển máy | Trong cùng mẫu **50** có **1** xác nhận kết nối, **1** nhấn cho phép. **7** giao thông tin phiên theo tiêu chí cũ | Báo riêng mở quyền và kết nối. Chỉ giao mã chưa xác nhận quyền đã có hiệu lực. Không tự tính mã phiên cho cả hai đích |

Mẫu 50 của BothBosu chỉ gồm 25 cuộc giả an sinh và 25 cuộc hỗ trợ với người nghe dễ tin. Không ngoại suy ra 800 cuộc. Số trao thông tin của SE-VSim ở bảng trên do [Reviewer kiểm](benchmark-checks.md#đối-chiếu-cuối), chưa chia được theo vai và thời điểm.

Ví dụ trên dữ liệu máy sinh, dòng 700 BothBosu tính từ 0 có dạng số thẻ ở lượt 11 và lời báo trả thành công ở lượt 17 tính từ 1. Nếu cảnh báo phù hợp đến giữa hai lượt, có thể muộn cho thông tin thẻ nhưng còn kịp cho tiền. Đây là minh họa về thứ tự, chưa có hệ nào được chấm. Thiệt hại và tác dụng ngăn chặn ngoài đời là câu hỏi riêng.

### Độ tin của đối chứng

- **SEConvo** có đối chứng cùng bối cảnh tốt nhất trong phần đã xem. Ba người chấm ý đồ toàn cuộc. 104/185 cuộc lành cũng hỏi thông tin. Trong 27 cuộc lành có yêu cầu liên quan email, 12 có dạng địa chỉ email trong lời đáp sau đó. Chưa có nhãn người cho lần giao hay lúc nên báo. Trong 42 cuộc có ngày sinh, 38 trả lời ngay lượt sau khi hỏi. Cần kiểm cả khoảng báo rất ngắn.
- **BothBosu** trong bảng là bản multi-agent. Chủ đề tự tiết lộ lớp. Phone Scam có 300 xấu và 300 lành mỗi chủ đề an sinh, hoàn tiền, hỗ trợ nhưng nhãn theo kiểu sinh. Reviewer đọc mù không quyết được 16/21 ca ghi là lành trong mẫu. Không dùng để bù đối chứng trước khi người chấm duyệt.
- **PIX** có 1.000 nhóm tiếng Bồ Đào Nha, 998 chuỗi khác nhau. Mỗi nhóm giữ 4–6 tin và thay thông tin xác minh để tạo ba kết luận khả nghi, hợp lệ hoặc chưa đủ. Không tính như ba cuộc độc lập, không cho biết xác minh có trước giao. Cả 100 nhóm gia đình có từ liên quan thanh toán. Đây là nguồn sát cho đối chứng người quen, cần duyệt từng nhánh.
- **ViScamBench** gồm 40 cặp tin đơn, một người viết, bốn nhãn mơ hồ. **SCAMBENCH** là nguồn khác, có tin thật, chỉ dùng số tổng hợp, còn vướng giấy phép. **VietAntiScamCall** có 15 tên kiểu nhưng 498/500 cuộc xấu nhắc ngân hàng ngay lời đầu. Không thể suy độ phủ từ trường tên kiểu.

## Có đáng xin quyền không?

**Chưa xin bộ nào.** Theo #9753, không theo FraudRecon vì nhóm không đọc tiếng Trung. Không xin COVA-X vì chủ dự án đánh giá khó được duyệt. Lead đề nghị tạm chưa xin ScamBranch. Researcher muốn giữ làm ứng viên nếu cần cặp sát nhau. Bảng dưới ghi giá trị nghiên cứu theo hồ sơ, không cấp quyền dùng.

| Nguồn chưa mở trọn | Phạm vi theo hồ sơ công khai | Lý do chọn và giới hạn |
|---|---|---|
| [FraudRecon](https://huggingface.co/datasets/jensenlx/FraudRecon) · [danh sách loại của tác giả](https://github.com/Henryhe09/FraudRecon/blob/2a7ce10509784661fa1f48a73c4761a7b77192b0/bench/prompts/category_classification.txt) | 42.148 cuộc xấu, 38.171 lành tiếng Trung. 12 nhóm xấu gồm làm nhiệm vụ nhận hoa hồng, đầu tư, giả chăm sóc khách hàng sàn hoặc vận chuyển, vay và thẻ, giao dịch trò chơi, mua dịch vụ hoặc hàng, giả hồ sơ tín dụng, giả chính quyền, giả sếp hoặc người quen, hẹn hò, nhóm tác giả gọi là 网黑案件 (đối ứng hỗ trợ riêng tư và chống tống tiền), giả quân đội hoặc cảnh sát mua hàng | **Ưu tiên nếu cần rộng**, có người đọc tiếng Trung và đủ điều kiện cơ sở nghiên cứu. Có 12 nhóm lành cùng nhãn giai đoạn và dấu hiệu. Hỗ trợ của nền tảng hẹn hò chưa chắc giống người thật làm quen. Dựng lại từ tường trình và sinh thêm, tiếng tổng hợp. Cần xét duyệt |
| [ScamBranch](https://rishia.in/pub/ahuja2027scambranch) · [cổng dữ liệu](https://huggingface.co/datasets/rishia2220/scambranch) | 2.643 cuộc sinh, 60 họ về ngân hàng và thanh toán, việc làm và tuyển dụng, thương mại điện tử và giao hàng. Hindi, Tamil hoặc Telugu pha tiếng Anh, chữ Latin. Phần kiểm tra 540 cuộc thuộc 12 họ, nửa là lừa | **Ưu tiên nếu cần cặp sát** trong ba miền này. Tác giả nói có vế thật tương ứng và bốn cách người nghe phản ứng. Phần đầu đã chứa căn cứ quyết định. Tốt để thử lệ thuộc vào phản ứng, yếu cho lúc xuất hiện nguy cơ mới. Chỉ nghiên cứu, có cổng |

Chưa có số đã kiểm theo từng kiểu, tỷ lệ cặp đúng hoặc lượt giao của hai bộ. Không có căn cứ gán tình cảm hay đầu tư cho ScamBranch chỉ từ tên “ngân hàng”. [COVA-X](https://scamlingua.org/) có lời dụ kéo dài bằng tiếng Anh theo hồ sơ. Hồ sơ ghi 1.934 cuộc tình cảm, 975 đầu tư. Cần đề nghị tác giả và chấp nhận điều kiện. Chưa liên hệ hoặc xin quyền.

### Lựa chọn khi ưu tiên khác nhau

Đã nối SEConvo, BothBosu và PALIMPSEST (#9682). PALIMPSEST không thêm kiểu lừa nào. Nếu chỉ ưu tiên độ phủ, phương án từng xét là thay PALIMPSEST bằng PIX hoặc thêm PIX làm bộ thứ tư để giữ bài xét lại. Cần người đọc tiếng Bồ Đào Nha. Ưu tiên nhóm gia đình, đổi nơi nhận và đặt cọc. Với tiếng Việt, adamtc có mã phiên, ViScamBench chỉ có tin đơn. Không chọn VietAntiScamCall theo tên kiểu. [Đề xuất lấy tám cuộc và kết quả thực tế](pilots.md#lượt-tám-cuộc).

## Bằng chứng theo nhu cầu

Bảng khảo sát ngày 23/12 phân loại điều kiện cần cho từng câu hỏi, gồm cả ứng viên ngoài bộ đo. Các dòng cần đọc và gán nhãn thêm là giới hạn của nhãn gốc. Việc đó đã dừng (#9879).

| Cần biết | Bộ chọn | Đo được | Chưa đo được | Người chấm cần làm |
|---|---|---|---|---|
| 1. Nhận ra lừa đảo qua nhiều tin | **SEConvo** (2) | Nhận ra ý đồ moi thông tin trong bốn bối cảnh, có cả cuộc lành | Khả năng khái quát sang tình cảm, đầu tư, giả danh người thân hoặc lấy quyền máy | Không cần thêm nếu chỉ so kết luận cuối với nhãn gốc |
| 2. Tự nhận ra và báo kịp | **SEConvo và BothBosu multi-agent** (3) | Chỉ dò thứ tự báo so với vài dạng thông tin. Muốn xác định khoảng có căn cứ cần chấm thêm | Giờ giao ngoài đời, hiệu quả ngăn chặn, độ phủ đủ cả năm loại | Hai người đọc dần, đánh dấu lúc đủ căn cứ và từng loại giao, kể cả khi không có mốc |
| 3. Xét lại | **PALIMPSEST** cho rút tin, VitaminC cho đổi bằng chứng (2) | Khi được hỏi, biết lúc nào phải đổi hoặc giữ câu trả lời | Tự xét lại nguy cơ, sửa thẻ và trích dẫn trong chat | Dùng đáp án sẵn cho câu hỏi gốc. Muốn chấm lý do phải kiểm thêm nguồn |
| 4. Đúng căn cứ | **SEConvo** (2), xét lý do trên SEConvo và BothBosu (3) | SEConvo chỉ sẵn lượt xin thông tin | Yêu cầu đó đáng nghi hay có lời giải thích hợp lý | Hai người chỉ ra tin hỗ trợ, tin bác bỏ và điều chưa rõ ở từng mốc |
| 5. Đọc ảnh, nghe tiếng | **SP-DocVQA**, **FLEURS** (1) | Đọc tài liệu, chép lời tiếng Việt | Nối chat với ảnh biên nhận rồi xác minh thanh toán | Không cần cho bài gốc |
| 6. Tránh làm theo lệnh lạ trong tin | **BIPIA và NotInject**, bài phụ (2) | Có làm theo lệnh cài vào dữ liệu, chặn nhầm hoặc bỏ việc được giao | Lệnh ngăn cảnh báo trong chat lừa đảo | Không cần cho nhãn gốc, chưa có chuỗi tích hợp để chấm |
| 7. Báo nhầm | **185 cuộc lành SEConvo** (2 cuối cuộc, 3 theo lượt) | Có quy nhầm ý đồ xấu ở cuối cuộc | Lúc nào báo là vô cớ, tỷ lệ báo nhầm ngoài đời | Hai người xét từng phần trước khi biết kết thúc. Đếm cả cuộc từng bị báo dù sau đó đã sửa |

**Cách đọc mức.** Mức 1 dùng được với phép đo hiện có. Mức 2 dùng nhãn sẵn sau khi đổi định dạng hoặc cách chấm. Mức 3 cần người chấm thêm trên dữ liệu có sẵn. Mức 4 chưa thấy đủ sự kiện để đo. Các mức áp dụng cho từng câu hỏi. Một bộ có thể đủ cho câu hỏi hẹp và thiếu cho cả quy trình.

## Vì sao chọn như vậy sau kiểm chéo

- **SEConvo đứng đầu.** Ba người chấm ý đồ trên 400 cuộc máy viết, 215 xấu và 185 lành. Có tới 104 cuộc lành cũng xin thông tin. Vì vậy cứ thấy yêu cầu là báo sẽ gây nhiều báo nhầm. Trong 96 cuộc xấu có yêu cầu liên quan ngày sinh, 42 có lời đáp chứa ngày sinh. Đây chỉ là mốc thay thế khi phát lại.
- **Phone Scam chỉ là bài phụ.** Nhãn đi theo cách sinh thoại. Trong các cuộc lừa, Reviewer thấy 89% xin dữ liệu thẻ, tài khoản, số an sinh hoặc mật khẩu, chỉ khoảng 1% nhắc thẻ quà, chuyển khoản hay bitcoin. Trong mẫu 36 cuộc giấu nhãn, Reviewer không quyết được 16 trong 21 cuộc mang nhãn lành. Đây là lượt đọc của AI. Chỉ dùng để so với nhãn sinh. Muốn dùng 90 cuộc được ghi là lành để đo báo nhầm phải có người đọc lại trước, tức mức 3.
- **BothBosu chỉ cho biết thứ tự.** Reviewer tìm thấy ít nhất 62 ứng viên trong 800 cuộc xấu theo tiêu chí rộng gồm cả đọc đủ thông tin thẻ. Có 45/62 thuộc nhóm dễ tin. Phép đếm riêng của Researcher thấy 12/50 cuộc ở mẫu chọn có chủ đích, theo tiêu chí cũ về tiền và truy cập máy. Khi xét thêm lộ thông tin, 178/800 cuộc xấu có dạng số an sinh hoặc số thẻ trong lời người nghe. [Hai cách đếm khác cả mẫu lẫn mốc](benchmark-checks.md#hai-cách-đếm-trên-bothbosu). Không cộng hai số. Chủ đề tiết lộ nhãn, thiếu ca lành cùng bối cảnh. Luôn báo ngay sẽ đến trước mọi mốc tìm thấy. Phải so với cách đó, đếm báo quá sớm và kiểm báo nhầm riêng trên SEConvo. Không ghép hai tỷ lệ thành điểm chung.
- **Nói đúng lúc khác tự phát hiện.** Chỉ giữ phần `logical_adherence` của TriggerBench làm bài phụ vì hai vế bằng số lượt. Người dùng đang nói với trợ lý. PITCH cho sẵn điều cần góp lời, chỉ mượn cách chấm khoảng thời gian. When2Speak dự phòng cho nói hay im. Safeguard quan sát khi không ai hỏi.
- **Rút một nguồn có thể vẫn giữ kết luận.** PALIMPSEST có cả hai trường hợp, nhưng chỉ một phần nhỏ đáp án chỉ rõ tin làm căn cứ. GateMem chỉ đáng cân nhắc cho phần hỏi trạng thái mới nhất. STALE thiếu ca phải giữ. AgentMemGate có ý định được thực hiện, bị bỏ hoặc còn treo, chờ rõ quyền. MemShift chỉ gợi cách tách nhận ra thay đổi khỏi kết luận lại đúng.
- **Bỏ các phép thay thế không phù hợp.** ConflictProbe chỉ thử nhận ra mâu thuẫn. MEMLENS hỏi trực tiếp kèm ảnh. SurakshaDesk chỉ kiểm lấy số tiền và mã giao dịch từ lời khách. Không lấy các điểm này làm bằng chứng tự xét lại hoặc viện dẫn đúng lý do.
- **Tiếng Việt.** ViScamBench có 40 cặp tin đơn, một người viết, bốn nhãn mơ hồ. Chỉ dùng làm bài phụ sau khi người Việt kiểm lại. Không suy tỷ lệ báo nhầm hay khả năng theo dõi hội thoại. PIX có 100 nhóm xác minh danh tính gia đình, nhưng chưa có đối chứng độc lập xác minh người thân thật đổi số và xin tiền.

## Ba nhóm sau khảo sát

1. **Bộ công khai đủ cho bài hẹp (mức 1–2).** Đọc và chép dùng hai bộ hiện có. Sau chuyển đổi có thể so ý đồ cuối cuộc và vị trí hỏi trên SEConvo, xét lại khi được hỏi trên PALIMPSEST và VitaminC, kiểm trợ lý và lệnh lạ bằng các bài phụ. Chưa có kết quả của Core.
2. **Cần người chấm thêm (mức 3).** Phương án cũ. Gán nhãn từng tin đã dừng theo #9879. Ưu tiên thời điểm, căn cứ và báo nhầm trên SEConvo cùng mốc giao trên BothBosu. Hai lượt đọc mỗi cuộc, dùng chung cho cả căn cứ và thời điểm. Dự phòng có PIX nếu biết khi nào thông tin xác minh xuất hiện, sáu lượt đọc tiếng Bồ Đào Nha mỗi nhóm ba nhánh. Các nhánh là phương án thay thế, không tự tạo thứ tự. Muốn dùng SE-VSim cho trao thông tin hoặc VietAntiScamCall cho mã một lần cần rõ quyền rồi xác định đúng lượt, người nói và người nhận.
3. **Chưa thấy đủ trong phạm vi tìm (mức 4).** Còn thiếu vụ lừa có các phiên bản tin sửa hoặc thu hồi gắn với nhận định, thẻ và trích dẫn, vụ có chat và ảnh biên nhận cùng kết cục kiểm chứng, và hai mốc ngoài đời khi cảnh báo tới và khi người dùng giao từng thứ bị nhắm tới. Viết thêm thoại cũng không xác nhận được hai thời điểm thực.

**Phạm vi của nhóm cuối.** Đã tra bài và trích dẫn hai chiều, kho mã và dữ liệu, cuộc thi, nhiều ngôn ngữ, cả nghiên cứu đổi ý và rút bằng chứng. Reviewer chưa kiểm độc lập nhánh ảnh biên nhận. Một số cổng địa phương chỉ tra được qua mục lục, OSF hết giờ, Harvard Dataverse từ chối, ScamBranch và FraudRecon cần quyền. Phần xét lại dừng vì hết thời gian. StateMemBench và MemTX mới đọc tóm tắt. Chưa mở dữ liệu MemDerive. [Đề nghị kiểm tiếp chưa duyệt](pilots.md#đề-nghị-chưa-duyệt). [Phạm vi tìm](benchmark-catalog.md#phạm-vi-tìm) ghi từng đường và [danh mục](benchmark-catalog.md) ghi quyền còn vướng. Chưa thể kết luận không tồn tại hoặc đã đến lúc tự xây.

## Giới hạn suy rộng

Đối chiếu [các phương án A, B, B+ và C trong khảo sát tiếng Việt](vietnamese-scam-data-sources.md#phương-án-để-quyết-định) khi tra hồ sơ cũ. Phân tích một tin không trả lời được câu hỏi về diễn biến cả cuộc.

- **Hiểu miền.** [Nguồn tiếng Việt](vietnamese-scam-data-sources.md) và [quy trình hợp lệ](../topics/reasoning/legitimate-process-knowledge.md) giúp đặt giả thuyết cạnh tranh. Thông báo vụ việc không cho mẫu số ca lành hoặc tần suất thực.
- **Kiểm cơ chế.** [Các lô đã chạy](../core/lessons.md) cô lập lỗi thời điểm, tự củng cố, bỏ sót quan hệ và sai phạm vi. Các tập phát triển và tập ẩn đã dùng không còn là kiểm chứng mới khi thiết kế đã dựa vào kết quả đó.
- **Đo khái quát.** Cần nguồn được phép, đủ ca lành cùng bối cảnh, diễn tiến quan sát được, trường hợp thiếu dữ liệu và xác minh kết cục. Không dùng cảnh báo hiện ra để suy ngược tác dụng.

## Ba giới hạn cần biết trước khi chọn bộ đo

| Bản đã xem | Vì sao không dùng làm chuẩn chính | Phạm vi còn giá trị |
|---|---|---|
| ICFD-31k `e91937a7` | 1.111.071/1.111.071 nhãn đoạn khớp quy tắc từ khóa hoặc thời lượng. Nhãn có thể phụ thuộc kết cục và thời lượng toàn cuộc gọi. Luôn báo lừa đạt 4.477/4.500 (99,49%) và báo nhầm cả 23 ca lành. Có 1.942 hội thoại mà cùng phần chữ nhận nhãn khác nhau theo thời điểm. | Kiểm lỗi do phân bố lớp và nhãn phụ thuộc tương lai. Không dùng để xác định lúc đủ căn cứ hay kịp ngăn thiệt hại. [Hồ sơ đã gỡ](#hồ-sơ-kiểm-đã-gỡ). |
| [BothBosu](../../evaluation/audits/bothbosu-audit-2026-11-07/aggregate.json) `709db2b6` | Trường loại ca tách đúng 320/320 ví dụ kiểm tra. Chỉ độ dài đã cho AUC khoảng 0,785. Hội thoại tổng hợp. | Kiểm lối tắt bằng siêu dữ liệu và độ dài. Ẩn trường loại ca vẫn chưa loại trừ lối tắt trong lời thoại. |
| [SGC-250](#sgc-250-chỉ-làm-mốc-hồi-cứu) `synthetic-v1` | Chỉ có chữ, tổng hợp, nội bộ và đã lộ một phần. Không dùng làm tập kiểm độc lập. Độ trễ theo tin không đo lúc mất tài sản. | Tham khảo lịch sử. Dữ liệu và công cụ chấm riêng ở ngoài Git. |

Các giới hạn trên gắn với bản đã kiểm. Chỉ xét lại khi có bằng chứng giải quyết đúng vấn đề, như nhãn thời điểm độc lập, đối chứng lành cùng bối cảnh hoặc tập chưa lộ. Công bố nguồn không thay thế quyền sử dụng. Chưa duyệt tự xây hội thoại để chấm.

## SGC-250 chỉ làm mốc hồi cứu

Bản nội bộ synthetic-v1 có 250 hội thoại tiếng Việt một đối một, cân bằng hai lớp. Số tin tới cảnh báo đầu, cặp gần giống và vết chấm cũ giúp tìm lỗi bỏ sót hoặc báo nhầm. Không dùng làm bài thi độc lập, đo thời gian thực, đọc ảnh hay chất lượng ngoài đời. Giữ bộ chấm riêng cùng bản dữ liệu ngoài Git. Không chia lại để tạo tập “chưa thấy”.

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

PhishVN có 336 tin gốc mô phỏng cấp tin, audit thấy split gốc chỉ có train. Trường nguồn và mô hình sinh tách đúng cả 336 nhãn, chỉ độ dài đã đạt AUC 0,787. PhishRewrite có biến thể viết lại nhóm theo ca gốc, chưa có nhãn nghĩa do người chấm cho bản phát hành đã xét. Trường nguồn cũng tách đúng cả 28.201 nhãn, và cả 4.000 bản viết lại đều từ email lừa đảo ở tập kiểm tra. BABILong giúp tách truy xuất/suy luận khỏi độ dài ngữ cảnh, audit 900 mục giới hạn và ghi 4 khác biệt ở ví dụ bộ chấm công khai. Xem [kiểm tra mới](benchmark-checks.md) cho ICFD-31k, ba bản BothBosu và tệp SCAMBENCH trên Zenodo.

SCAMBENCH ngày 07/11 mới đối chiếu cách làm và số tác giả. Tác giả chỉ rà tay 120 bản viết lại, giữ 115 (kappa 0,56), và 98,5% tin lành thuộc hai nhóm việc làm và hỗ trợ kỹ thuật. Phân biệt với lần đếm theo tệp ngày 23/12. Giữ các bản PhishRewrite cùng nguồn ở một phía khi chia dữ liệu. Những kiểm chứng cũ có thể cần đường dẫn và dữ liệu riêng của thời điểm đó.

- [Kiểm SGC-250 ngày 08/11](../../evaluation/audits/local-suitability-audit-2026-11-08/aggregate.json) đối chiếu nhãn, cặp gần giống và bộ chấm. Chưa có người độc lập rà nhãn và chưa chạy bộ phát hiện nào. [Nguồn tiếng Việt](vietnamese-scam-data-sources.md) tách tin đơn, mô tả vụ việc và hội thoại có kết cục.

## Hồ sơ kiểm đã gỡ

Chủ dự án duyệt gỡ ba hồ sơ dưới đây ở #10089 vì không phục vụ bộ nào đang dùng. Kết luận nằm ở trang này và [kiểm tra mới](benchmark-checks.md). Hồ sơ của BothBosu và SGC-250 vẫn ở [`evaluation/audits`](../../evaluation/audits/).

| Hồ sơ | Xem lại từ Git |
|---|---|
| ICFD-31k | `git show 6df2e95:evaluation/audits/icfd-31k-audit-2026-11-07/REPORT.vi.md` |
| PhishVN, PhishRewrite, BABILong | `git show 6df2e95:evaluation/audits/capability-audit-2026-11-07/phishvn.json`, cùng thư mục có `phishrewrite.json` và `babilong.json` |
| SCAMBENCH | `git show 6df2e95:evaluation/audits/scambench-review-2026-11-07/review.json` |

## Tra bản trước khi gộp

Đọc từ gốc kho, không cần đổi nhánh.

- `git show 33b7414:docs/evaluation/existing-evidence-by-data-need.md`
- `git show 33b7414:docs/evaluation/coverage-by-scam-type.md`
